"""Presentation rules for the S3 Workbench (UI layer only).

The UI formats what the engine wrote; it never recomputes a signal, re-decides an authorization or
creates a
new completeness score. Rules kept here so they can be unit-tested without Streamlit:

- Authorized explanations and unauthorized candidates are separate, and every candidate carries a
  reason.
- A question without an authorized explanation reads "Not directly disclosed in the filing / could
  not be
  confirmed": an evidence status, not an error and not "no cause".
- The disclaimer is fixed. No metric is labelled GAAP; a fixed note says figures quoted in
  management
  explanations may include non-GAAP measures that the system does not label (known limitation).
- Signals read "Flagged for review", "Not flagged" or "Not computable", never "risk".
"""

from __future__ import annotations

import json
from decimal import Decimal, InvalidOperation
from functools import lru_cache
from pathlib import Path

METADATA_DIR = Path(__file__).resolve().parents[1] / "metadata"

DISCLAIMER = (
    "Review aid only. Figures and interpretations require analyst review. Screening signals are "
    "not "
    "confirmed financial risks. This tool does not make credit decisions."
)
PROJECT_AUTHOR = "Personal project by Yu-Hao Cheng."
PROJECT_LIMITS = "Not affiliated with the companies shown. Not investment advice."
PROJECT_NOTE = f"{PROJECT_AUTHOR} {PROJECT_LIMITS}"
NON_GAAP_NOTE = (
    "Management explanations may quote non-GAAP measures (for example adjusted figures). The "
    "system does "
    "not label them; check the measure's definition in the filing."
)
REFUSAL_TEXT = "Not directly disclosed in the filing / could not be confirmed"
REFUSAL_NOTE = (
    "This is an evidence status, not a system error. It does not mean there was no cause: no "
    "explanation "
    "in the retrieved filing passages was authorized for this question's metric, period and scope."
)
NOT_AUTHORIZED_NOTE = "Not a supported conclusion. Shown for human review only."

# display_status values come from the report composer; labels follow the UI/UX design (section 2).
STATUS = {
    "Answered": (
        "Answered",
        "success",
        "Every evidence requirement is supported by verified figures or authorized passages.",
    ),
    "Partially Answered": (
        "Partially answered",
        "warning",
        "Some requirements are supported; see information gaps.",
    ),
    "Insufficient Evidence": ("Evidence insufficient", "neutral", REFUSAL_NOTE),
    "Pending Financial Scope Verification": (
        "Scope pending",
        "neutral",
        "A candidate passage could not be confirmed for the requested financial scope.",
    ),
    "Partial Reconciliation": (
        "Partial reconciliation",
        "warning",
        "The structured reconciliation left a residual; figures are incomplete.",
    ),
    "Undetermined": (
        "Undetermined",
        "neutral",
        "The question did not finish; no answer was formed.",
    ),
}
REFUSAL_STATUSES = {"Insufficient Evidence", "Pending Financial Scope Verification"}

SIGNAL_STATUS = {
    "triggered": ("Flagged for review", "warning"),
    "not_triggered": ("Not flagged", "neutral"),
    "unavailable": ("Not computable", "dashed"),
}

# Rejection reasons: English text as in scripts/s3_delivery_report.py SCOPE_REVIEW_REASONS
# (kept in step by a parity test), plus the composer's period and pending codes.
_SOURCE = "The source"
REJECTION_REASONS = {
    "different_financial_scope": f"{_SOURCE} scope differs from the investigation target.",
    "unconfirmed_financial_scope": (
        f"{_SOURCE} scope could not be confirmed for the investigation target."
    ),
    "conflicting_ocf_direction": (
        "The evidence contains conflicting operating cash flow directions."
    ),
    "accounting_basis_mismatch": f"{_SOURCE} uses a different net income basis from the question.",
    "unconfirmed_accounting_basis": (
        f"{_SOURCE}'s net income basis could not be confirmed for the question."
    ),
    "financial_metric_mismatch": (
        f"{_SOURCE} explains a different financial metric from the question."
    ),
    "unconfirmed_financial_metric": (
        "The financial metric the source explains could not be confirmed for the question."
    ),
    "ambiguous_financial_metric": (
        "The lead-in names several financial metrics and the source does not say which one it "
        "explains."
    ),
    "semantic_review_unconfirmed": (
        "Semantic review did not confirm that the source explains the question's metric and basis."
    ),
    "prior_period_only": "The excerpt only describes an earlier year.",
    "pending_human_review": "The mapping is waiting for human confirmation.",
}
NO_AUTHORIZATION_SAVED = (
    "A model nominated this passage, but no authorization result was saved for it. Confirm it "
    "supports the "
    "same period, metric and scope before relying on it."
)
REJECTION_STAGES = {"scope_rejection", "period_rejection", "pending_review"}

ROLES = {
    "primary_demo": "Primary demo",
    "development": "Development",
    "held_out_official": "Held-out · official (original)",
    "held_out_rerun": "Held-out · re-run after BC-61",
    "live": "Live Analysis",
    "live_mock": "Live Analysis · MOCK engine (copied demo result)",
}


@lru_cache(maxsize=1)
def signal_meta() -> dict:
    return json.loads((METADATA_DIR / "signal-display.draft.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def question_meta() -> dict:
    return json.loads((METADATA_DIR / "question-rationale.draft.json").read_text(encoding="utf-8"))


def metadata_is_draft() -> bool:
    return any(
        str(m.get("status", "")).startswith("draft") for m in (signal_meta(), question_meta())
    )


# ---------- numbers ----------


def _num(value):
    if value is None or isinstance(value, bool):
        return None
    try:
        amount = Decimal(str(value))
    except InvalidOperation:
        return None
    return amount if amount.is_finite() else None


def engine_value(value, unit) -> tuple[str, str]:
    """Composer's rule: change presentation units only (USD -> USD million, 2 decimals)."""
    amount = _num(value)
    if amount is not None:
        if unit == "USD":
            return f"{amount / Decimal(1000000):,.2f}", "USD million"
        if unit in {"%", "percentage points", "pp", "bps"}:
            return f"{amount:,.2f}", unit
    return (str(value) if value is not None else "Missing"), (unit or "Not recorded")


def fmt(value, kind: str, signed: bool = False) -> str:
    """Format a screening value by its display unit. Returns 'Not available' for null."""
    amount = _num(value)
    if amount is None:
        return "Not available"
    sign = "+" if signed and amount > 0 else ""
    minus = "−"
    if kind == "fraction_pct":
        text = f"{amount * 100:,.1f}%"
    elif kind == "pp":
        text = f"{sign}{amount * 100:,.1f} pp"
    elif kind == "rel_pct":
        text = f"{sign}{amount * 100:,.1f}%"
    elif kind == "ratio_x":
        text = f"{sign}{amount:,.2f}x"
    elif kind == "usd":
        text = f"{amount / Decimal(1000000):,.0f}"
    else:
        text = f"{amount}"
    return text.replace("-", minus)


def scaled(value, kind: str) -> float | None:
    """Numeric value in display units, for charts (same scaling as fmt)."""
    amount = _num(value)
    if amount is None:
        return None
    factor = {"fraction_pct": 100, "pp": 100, "rel_pct": 100, "usd": Decimal("0.000001")}.get(
        kind, 1
    )
    return float(amount * Decimal(factor))


def unit_suffix(kind: str) -> str:
    return {
        "usd": "USD million",
        "fraction_pct": "%",
        "pp": "pp",
        "rel_pct": "%",
        "ratio_x": "x",
    }.get(kind, "")


def period_label(value, fiscal: dict) -> str:
    years = {
        x["period_end"]: x.get("fiscal_year")
        for x in (fiscal or {}).values()
        if isinstance(x, dict) and x.get("period_end")
    }
    if isinstance(value, list):
        return " → ".join(period_label(x, fiscal) for x in value)
    if value in years and years[value]:
        return f"FY{years[value]} ({value})"
    return value or "Period not recorded"


# ---------- signals ----------


def signal_label(name: str) -> str:
    return (signal_meta()["signals"].get(name) or {}).get("label") or name


def signal_status(status: str) -> tuple[str, str]:
    return SIGNAL_STATUS.get(status, (status or "Unknown", "neutral"))


def _change_field(meta: dict):
    fields = meta.get("fields") or {}
    if "change" in fields:
        return fields["change"]
    return fields.get("current")


def rule_text(signal: dict) -> str:
    """Screening rule in words, from the engine's rule (operator, threshold, unit)."""
    meta = signal_meta()
    sm = meta["signals"].get(signal["name"]) or {}
    rule = signal.get("rule") or {}
    op = rule.get("operator")
    if op == "directional":
        text = rule.get("description") or sm.get("formula") or ""
        return text[:1].upper() + text[1:]
    op_text = meta["operators"].get(op, op or "?")
    kind = meta["rule_units"].get(rule.get("unit"), "")
    threshold = fmt(rule.get("threshold"), kind)
    metric = sm.get("metric") or signal_label(signal["name"])
    unit = rule.get("unit")
    lowered = metric[:1].lower() + metric[1:]
    if unit in {"margin_change", "ratio_change"}:
        subject = f"Change in {lowered}"
    elif unit == "relative_change":
        subject = f"Relative change in {lowered}"
    else:
        subject = metric
    return f"{subject} {op_text} {threshold}"


def observed_text(signal: dict) -> str:
    sm = signal_meta()["signals"].get(signal["name"]) or {}
    values = signal.get("values") or {}
    if sm.get("chart") == "directional_pairs":
        parts = []
        for label, prev_key, cur_key, _kind in sm.get("pairs") or []:
            parts.append(f"{label} {direction(values.get(prev_key), values.get(cur_key))}")
        return ", ".join(parts)
    field = _change_field(sm)
    if not field:
        return "Not available"
    signed = "change" in (sm.get("fields") or {})
    return fmt(values.get(field[0]), field[1], signed=signed)


def direction(previous, current) -> str:
    a, b = _num(previous), _num(current)
    if a is None or b is None:
        return "Not available"
    return "▲ rose" if b > a else ("▼ fell" if b < a else "unchanged")


def result_text(signal: dict) -> str:
    status = signal.get("status")
    if status == "triggered":
        return "Rule met — flagged for review (not a confirmed financial risk)"
    if status == "not_triggered":
        return "Rule not met — not flagged"
    missing = ", ".join(signal.get("missing") or []) or "not recorded"
    return f"Not computable — missing: {missing}"


def signal_rows(signal: dict) -> list[dict]:
    """Labelled values for one signal (for tables and charts). Null values stay 'Not available'."""
    sm = signal_meta()["signals"].get(signal["name"]) or {}
    values = signal.get("values") or {}
    rows = []
    if sm.get("chart") == "directional_pairs":
        for label, prev_key, cur_key, kind in sm.get("pairs") or []:
            rows.append(
                {
                    "label": label,
                    "previous": values.get(prev_key),
                    "current": values.get(cur_key),
                    "kind": kind,
                }
            )
        return rows
    fields = sm.get("fields") or {}
    if sm.get("chart") == "growth_comparison":
        for key in ("a", "b"):
            name, kind, label = fields[key]
            rows.append({"label": label, "value": values.get(name), "kind": kind})
        return rows
    for key in ("previous", "current"):
        if key in fields:
            name, kind = fields[key][:2]
            rows.append({"label": key, "value": values.get(name), "kind": kind})
    return rows


# ---------- questions ----------


def question_title(question_id: str, fallback: str = "") -> str:
    meta = question_meta()["questions"].get(question_id) or {}
    return meta.get("title") or fallback or question_id


def rationale(question_id: str) -> dict:
    meta = question_meta()["questions"].get(question_id) or {}
    return {key: meta.get(key) or "Not available" for key in ("title", "lens", "why", "objective")}


def status_label(display_status: str) -> tuple[str, str, str]:
    return STATUS.get(display_status, (display_status or "Unknown", "neutral", ""))


def answer_mode(question: dict) -> str:
    """'explained', 'objective_only' or 'refusal' (Evidence insufficient)."""
    if question.get("authorized_explanations"):
        return "explained"
    reqs = [
        (r.get("llm_evaluation") or {}).get("status") for r in question.get("requirements") or []
    ]
    if reqs and all(r == "supported" for r in reqs):
        return "objective_only"
    return "refusal"


def support_role(record: dict):
    model = record.get("model_item") or {}
    return model.get("role") or model.get("support")


def candidate_view(card: dict) -> dict:
    """One unauthorized candidate: excerpt, section, model judgements and rejection reasons."""
    records = card.get("records") or []
    judgements = sorted(
        {
            f"{r.get('model_label') or r['stage'].upper()}: {support_role(r) or '-'}"
            for r in records
            if r.get("stage") in {"mini", "sol"}
        }
    )
    codes = list(
        dict.fromkeys(
            r["reason"] for r in records if r.get("stage") in REJECTION_STAGES and r.get("reason")
        )
    )
    reasons = [
        {"code": c, "text": REJECTION_REASONS.get(c, "This excerpt was not authorized.")}
        for c in codes
    ]
    if not reasons:
        reasons = [{"code": "no_authorization_saved", "text": NO_AUTHORIZATION_SAVED}]
    spans = card.get("spans") or []
    return {
        "id": card.get("id"),
        "section": " > ".join(card.get("section_path") or []) or "Section not recorded",
        "excerpt": spans[0] if spans else "",
        "judgements": judgements,
        "reasons": reasons,
    }


def split_cards(question: dict) -> dict[str, list[dict]]:
    cards = question.get("evidence_cards") or []
    return {
        "authorized": [c for c in cards if c.get("state") == "Authorized"],
        "candidates": [c for c in cards if c.get("state") == "Pending Review"],
        "context": [c for c in cards if c.get("state") == "Context Only"],
    }


def gaps(question: dict) -> list[str]:
    lf = question.get("limitations_follow_up") or {}
    out = []
    for gap in lf.get("information_gaps") or []:
        if isinstance(gap, dict):
            head = " ".join(x for x in (gap.get("requirement_id"), gap.get("status")) if x)
            out.append(f"{head}: {gap.get('reason') or gap.get('description') or ''}".strip(": "))
        else:
            out.append(str(gap))
    out += [str(x) for x in lf.get("open_questions") or []]
    if lf.get("execution_error"):
        out.append(f"Execution error: {lf['execution_error']}")
    if lf.get("untraceable_saved_claims"):
        out.append(
            f"{len(lf['untraceable_saved_claims'])} saved claim(s) could not be traced to a source."
        )
    return out


# ---------- provenance ----------


def role_label(role: str) -> str:
    return ROLES.get(role, role or "Not recorded")


def is_held_out(role: str | None) -> bool:
    return bool(role) and role.startswith("held_out")


def run_option_label(entry: dict) -> str:
    """Selector label: company and years; a result of an earlier version says so."""
    if entry.get("version"):
        return " · ".join(entry[k] for k in ("ticker", "company", "periods", "version"))
    return (
        f"{entry['ticker']} · {entry['company']} · Earlier version {entry['runtime'][:8]} · "
        f"{role_label(entry.get('role'))}"
    )


def provenance_lines(entry: dict) -> list[str]:
    """Lines shown under 'Result provenance' for a Cached Demo entry."""
    lines = [f"Produced by runtime {entry['runtime'][:8]} ({entry['source_experiment']})."]
    lines.append(entry.get("equivalence") or "")
    if is_held_out(entry.get("role")):
        lines.append(entry.get("official_result") or "")
    lines.append(entry.get("rerun_note") or "")
    lines.append(entry.get("note") or "")
    return [line for line in lines if line]
