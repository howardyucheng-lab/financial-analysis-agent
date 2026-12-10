"""Direct Answer: every question gets an answer assembled from saved results by fixed templates.

Sources are the saved report question (verified_findings, structured_reconciliation,
authorized_explanations, requirements, limitations_follow_up) and the per-question engine record
(Q_<id>.json structured_rows) for row-level verification. Nothing is generated, inferred or
recomputed: figures are the engine's values (formatted for display), explanation sentences are the
engine's authorized claims quoted as saved, and missing information comes from the recorded
requirement statuses and reasons. The engine's status (display_status) is shown unchanged.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation

from .presentation import REJECTION_REASONS

COMPOSITION = {"Q_CA_001": "current assets", "Q_CL_001": "current liabilities"}
RECONCILIATION = {"Q_OCF_003"}
DISCLOSURE = {"Q_INV_002"}
OBJECTIVE = set(COMPOSITION) | RECONCILIATION

# Recorded reason prefixes (scripts/run_s3_mvp.py question evaluation) and what they mean.
GENERIC_INSUFFICIENT = "The evidence retrieved so far is insufficient"
SCOPE_UNCONFIRMED = "No retrieved disclosure could be confirmed for the requested financial scope"
EVALUATION_FAILED = "The evidence evaluation failed"
NOT_MAPPED = "This question's verified financial inputs and evidence requirements"
ROW_FAILURE = "API absent or ambiguous and existing parser fallback unavailable or inconsistent"

# Engine rule for the balance-sheet component questions (run_s3_mvp.question_review_setup):
# R2 is confirmed only when R1 passed; no passage is retrieved or judged for R2.
COMPOSITION_R2_RULE = (
    "Not confirmed because R1 is incomplete. For this question the engine confirms the "
    "consolidated balance sheet and reporting date only when every row of the {section} section "
    "is verified; it does not search filing passages for this. The engine recorded its generic "
    "message here, not a separate finding about scope or date."
)

# The headline metric of each change question (matched case-insensitively against the engine's
# finding labels, so inputs such as revenue in a margin question are not taken as the answer).
HEADLINE = {
    "Q_REV_001": "revenue", "Q_INV_001": "inventor", "Q_AR_001": "receivable",
    "Q_OCF_001": "operating activities", "Q_OCF_002": "operating activities",
    "Q_OPM_001": "operating margin", "Q_OPI_001": "operating income", "Q_NPM_001": "net margin",
    "Q_NET_001": "net income", "Q_CA_002": "current assets", "Q_CL_002": "current liabilities",
    "Q_INT_001": "interest", "Q_DEBT_001": "debt",
}  # fmt: skip

TONE = {
    "Answered": "ok",
    "Partially Answered": "part",
    "Partial Reconciliation": "part",
}


@dataclass
class Figure:
    label: str
    value: str
    unit: str
    period: str
    source: str | None
    verification: str = ""


@dataclass
class Missing:
    requirement: str
    text: str
    recorded: str = ""


@dataclass
class DirectAnswer:
    kind: str  # composition | reconciliation | disclosure | change | undetermined
    status: str  # display_status, unchanged
    tone: str
    lead: list[str] = field(default_factory=list)  # plain sentences (HTML-escaped by the view)
    table_title: str = ""
    rows: list[Figure] = field(default_factory=list)
    total: Figure | None = None
    explanations: list[dict] = field(default_factory=list)  # {"claim", "sources"} as saved
    explanation_note: str = ""
    unverified: list[str] = field(default_factory=list)  # rows the engine could not verify
    missing: list[Missing] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


def _dec(value) -> Decimal | None:
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        return None


def usd_m(value, signed: bool = False) -> str:
    """USD -> USD million as text. Exact: no rounding unless the value has sub-million digits."""
    d = _dec(value)
    if d is None:
        return str(value)
    m = d / Decimal(1_000_000)
    text = f"{abs(m):,.0f}" if m == m.to_integral_value() else f"{abs(m):,.3f}".rstrip("0")
    sign = "−" if m < 0 else ("+" if signed and m > 0 else "")
    return sign + text


def pct(value, unit: str) -> str:
    d = _dec(value)
    if d is None:
        return str(value)
    sign = "−" if d < 0 else "+"
    return f"{sign}{abs(d):.1f}{' pp' if unit == 'percentage points' else '%'}"


def level(value, unit: str) -> str:
    if unit == "USD":
        return f"USD {usd_m(value)} million"
    d = _dec(value)
    return f"{d:.1f}%" if d is not None and unit == "%" else f"{value} {unit}"


def fiscal_label(fiscal: dict, period) -> str:
    for side in ("target", "prior"):
        f = (fiscal or {}).get(side) or {}
        if f.get("period_end") == period and f.get("fiscal_year"):
            return f"FY{f['fiscal_year']}"
    return str(period)


def _metrics(q: dict) -> list[dict]:
    return [f for f in q.get("verified_findings") or [] if f.get("kind") == "financial_metric"]


def _requirements(q: dict) -> dict[str, dict]:
    return {r.get("requirement_id"): r for r in q.get("requirements") or []}


def _status(req: dict | None) -> str | None:
    return ((req or {}).get("llm_evaluation") or {}).get("status")


def _reason(req: dict | None) -> str:
    return ((req or {}).get("llm_evaluation") or {}).get("reason") or ""


def _open_questions(q: dict) -> list[str]:
    return [str(x) for x in (q.get("limitations_follow_up") or {}).get("open_questions") or []]


def row_failures(reason: str) -> list[str]:
    """Rows named in a recorded R1 reason ('Label: why; Label: why; why')."""
    out = []
    for part in (x.strip() for x in reason.split(";")):
        if not part:
            continue
        label, sep, why = part.partition(": ")
        out.append(f"{label} ({why})" if sep and label != part else f"One unlabeled row ({part})")
    return out


def _source(f: dict) -> str | None:
    return (f.get("source_urls") or [None])[0] or f.get("source_url")


def _row_checks(record: dict | None) -> dict[str, str]:
    """Per-row verification text from the engine record, keyed by evidence id."""
    out = {}
    for row in (record or {}).get("structured_rows") or []:
        sources = {v.get("source") for v in (row.get("values") or {}).values() if v.get("source")}
        out[row.get("evidence_id")] = "; ".join(sorted(sources)) or row.get("reason") or ""
    return out


def _missing_narrative(q: dict, rid: str, req: dict) -> Missing:
    status, reason = _status(req), _reason(req)
    description = req.get("description") or ""
    if status == "partial":
        opens = _open_questions(q)
        if q.get("authorized_explanations"):
            text = (
                "Explanation is partial: the authorized statements above cover only part of it. "
                + (
                    "Still unexplained, as recorded by the engine: " + " ".join(opens)
                    if opens
                    else "The engine did not record which part remains unexplained."
                )
            )
        else:
            text = "Partially supported; the engine did not record which part is missing."
        return Missing(rid, text, reason)
    if reason.startswith(SCOPE_UNCONFIRMED):
        codes = sorted({o.get("reason") for o in q.get("review_observations") or []
                        if o.get("stage") == "scope_rejection" and o.get("reason")})  # fmt: skip
        why = " ".join(REJECTION_REASONS.get(c, c) for c in codes)
        text = (
            "A candidate passage was found but not authorized, so it is not used as an answer"
            + (f": {why}" if why else ".")
            + " See candidate evidence below."
        )
    elif reason.startswith(EVALUATION_FAILED):
        text = "The evidence evaluation failed; this requirement was not assessed."
    elif reason.startswith(NOT_MAPPED):
        text = "This question's figures and requirements are not mapped in this version."
    elif reason.startswith(GENERIC_INSUFFICIENT):
        text = (
            "No retrieved filing passage was authorized for this requirement: "
            f"{description.rstrip('.')}."
        )
    else:
        text = reason or description
    return Missing(rid, text, reason)


def _missing(q: dict, record: dict | None) -> tuple[list[Missing], list[str]]:
    qid = q.get("question_id")
    reqs = _requirements(q)
    out, unverified = [], []
    for rid, req in reqs.items():
        status, reason = _status(req), _reason(req)
        if status == "supported":
            continue
        if qid in COMPOSITION and rid == "R1":
            unverified = row_failures(reason) if reason else []
            text = (
                f"{len(unverified)} row(s) of the {COMPOSITION[qid]} section could not be verified "
                "against the filing, so the line items are not confirmed as complete."
                if unverified
                else "No row of the section could be verified."
            )
            out.append(Missing(rid, text, reason))
        elif qid in COMPOSITION and rid == "R2" and _status(reqs.get("R1")) != "supported":
            out.append(Missing(rid, COMPOSITION_R2_RULE.format(section=COMPOSITION[qid]), reason))
        elif qid in OBJECTIVE:
            out.append(Missing(rid, f"Not confirmed. Recorded reason: {reason}", reason))
        else:
            out.append(_missing_narrative(q, rid, req))
    lf = q.get("limitations_follow_up") or {}
    if lf.get("execution_error"):
        out.append(Missing("—", f"Execution error recorded: {lf['execution_error']}"))
    return out, unverified


def _composition(a: DirectAnswer, q: dict, fiscal: dict, company: str, record) -> None:
    section = COMPOSITION[q["question_id"]]
    checks = _row_checks(record)
    figures = []
    for f in _metrics(q):
        eid = (f.get("evidence_ids") or [None])[0]
        figures.append(
            Figure(
                f.get("label"),
                f.get("value"),
                f.get("unit") or "",
                f.get("period") or "",
                _source(f),
                checks.get(eid, ""),
            )  # fmt: skip
        )
    total = next((f for f in figures if (f.label or "").lower().startswith("total")), None)
    a.rows = [f for f in figures if f is not total]
    a.total = total
    a.table_title = "Line items as reported (row-verified)"
    if not figures:
        a.lead.append(f"No {section} line items could be verified for this filing.")
        return
    period = (total or figures[0]).period
    when = f"At {period} ({fiscal_label(fiscal, period)})"
    if a.status == "Answered":
        a.lead.append(
            f"{when}, {company} reported consolidated {section} of {level(total.value, total.unit)}"
            f", made up of {len(a.rows)} line items."
            if total
            else f"{when}, {company} reported the {section} line items below."
        )
    else:
        a.lead.append(
            f"Not confirmed. {when}, {len(figures)} rows of the {section} section were each "
            "verified against the filing, but the engine could not confirm that these line items "
            "are complete or that they come from the consolidated balance sheet at that date."
        )
        if total:
            a.notes.append(
                f"“{total.label}” is the filing's own row ({level(total.value, total.unit)}), "
                "verified like the other rows; S3 did not compute it."
            )


def _reconciliation(a: DirectAnswer, q: dict, fiscal: dict) -> None:
    rec = next(
        (v for v in (q.get("structured_reconciliation") or {}).values() if v.get("rows")), None
    )
    if not rec:
        a.lead.append("No reconciliation rows were verified for this question.")
        return
    rows = rec["rows"]
    start, end = rows[0], rows[-1]
    period = rec.get("period_end")
    to_fig = lambda x: Figure(x.get("label"), x.get("value"), x.get("unit") or "USD",  # noqa: E731
                              x.get("period_end") or "", x.get("source_url"))  # fmt: skip
    a.rows = [to_fig(x) for x in rows]
    a.table_title = f"Reconciling items as reported ({(rec.get('statement') or '').lower()})"
    a.lead.append(
        f"For {fiscal_label(fiscal, period)} (year ended {period}), {start.get('label')} of "
        f"{level(start.get('value'), 'USD')} reconciles to {end.get('label')} of "
        f"{level(end.get('value'), 'USD')}, through the {len(rows) - 2} items below."
    )
    if rec.get("residual_usd") is not None:
        residual = usd_m(rec["residual_usd"])
        a.notes.append(f"Unreconciled residual recorded by the engine: USD {residual} million.")
    if rec.get("reason"):
        a.notes.append(f"Engine check: {rec['reason']}")


def _headline(q: dict) -> tuple[list[dict], dict | None, dict | None]:
    """The question's own metric: two period values, plus its change and rate when recorded.

    The metric is named by the engine's change finding ('X change' / 'X change rate' / 'X YoY');
    period values match that name exactly or by prefix ('Net margin' -> 'Net margin attributable
    to parent'). Other metrics in the findings (inputs such as revenue) are never mixed in.
    """
    metrics = _metrics(q)
    label = lambda f: f.get("label") or ""  # noqa: E731
    anchors = [f for f in metrics if re.search(r" (change rate|change|YoY)$", label(f))]
    key = HEADLINE.get(q.get("question_id"), "")
    anchors.sort(key=lambda f: key not in label(f).lower())  # the question's own metric first
    levels_all = [f for f in metrics if isinstance(f.get("period"), str)]
    for anchor in anchors:
        name = re.sub(r" (change rate|change|YoY)$", "", label(anchor))
        levels = [f for f in levels_all if label(f) == name] or [
            f for f in levels_all if label(f).startswith(name + " ")
        ]
        if len({label(f) for f in levels}) == 1 and len(levels) >= 2:
            base = label(levels[0])
            related = [f for f in anchors if re.sub(r" (change rate|change|YoY)$", "", label(f))
                       in {name, base}]  # fmt: skip
            change = next((f for f in related if label(f).endswith(" change")), None)
            rate = next((f for f in related if re.search(r" (change rate|YoY)$", label(f))), None)
            return sorted(levels, key=lambda f: f["period"])[-2:], change, rate
    if not anchors and levels_all and len({label(f) for f in levels_all}) == 1:
        return sorted(levels_all, key=lambda f: f["period"])[-2:], None, None
    return [], None, None


def _change(a: DirectAnswer, q: dict, fiscal: dict) -> None:
    levels, change, rate = _headline(q)
    if len(levels) == 2:
        prior, current = levels
        unit = current.get("unit") or ""
        moved = _dec(current["value"]) - _dec(prior["value"])
        verb = "rose" if moved > 0 else "fell" if moved < 0 else "was unchanged"
        text = (
            f"{current['label']} {verb} from {level(prior['value'], unit)} "
            f"({fiscal_label(fiscal, prior['period'])}) to {level(current['value'], unit)} "
            f"({fiscal_label(fiscal, current['period'])})"
        )
        if change:
            cu = change.get("unit") or ""
            text += (
                f", a change of USD {usd_m(change['value'], signed=True)} million"
                if cu == "USD"
                else f", a change of {pct(change['value'], cu)}"
            )
        if rate:
            text += f" ({pct(rate['value'], rate.get('unit') or '%')})"
        a.lead.append(text + ".")
    else:
        a.lead.append(
            "The engine did not record a single headline figure for both periods; see the "
            "verified figures in Evidence assessment below."
        )
    a.explanations = list(q.get("authorized_explanations") or [])
    if not a.explanations:
        a.explanation_note = (
            "None authorized. No retrieved filing passage was authorized as management's "
            "explanation, "
            "so no reason is given here."
        )


def _disclosure(a: DirectAnswer, q: dict) -> None:
    a.explanations = list(q.get("authorized_explanations") or [])
    if a.explanations:
        a.lead.append("Yes — the filing discloses this, in the authorized passage(s) below.")
    else:
        a.lead.append(
            "Not confirmed. No retrieved passage was authorized as this disclosure; this does not "
            "mean the company made no such disclosure."
        )


def build(q: dict, fiscal: dict, company: str, record: dict | None = None) -> DirectAnswer:
    qid = q.get("question_id")
    status = q.get("display_status") or ""
    kind = (
        "composition" if qid in COMPOSITION
        else "reconciliation" if qid in RECONCILIATION
        else "disclosure" if qid in DISCLOSURE
        else "change"
    )  # fmt: skip
    a = DirectAnswer(kind=kind, status=status, tone=TONE.get(status, "none"))
    if status == "Undetermined" and not q.get("requirements"):
        a.kind = "undetermined"
        a.lead.append("No answer: the question did not finish, so nothing was assessed.")
    elif kind == "composition":
        _composition(a, q, fiscal, company, record)
    elif kind == "reconciliation":
        _reconciliation(a, q, fiscal)
    elif kind == "disclosure":
        _disclosure(a, q)
    else:
        _change(a, q, fiscal)
    a.missing, a.unverified = _missing(q, record)
    return a


def status_note(q: dict, default: str) -> str:
    """Status line text: objective questions get a financial-verification note, not the RAG one."""
    if q.get("question_id") in OBJECTIVE and q.get("display_status") != "Answered":
        return (
            "Financial verification incomplete: not every required figure or check could be "
            "confirmed. This is an evidence status, not a system error."
        )
    return default
