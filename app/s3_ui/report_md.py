"""Markdown review edition of a run: the same Direct Answers as the Investigation page.

Every answer comes from answer.build() (the function the page uses), so the page, this report and
the review package (which embeds this report) cannot disagree. Figures, authorized explanations,
requirements, candidate evidence and gaps are copied from the saved engine output; review
decisions, notes and audit information come from the review store and audit trail. Nothing is
generated. The original engine report follows unchanged as an appendix.
"""

from __future__ import annotations

from . import answer as ans
from . import categories as cat
from . import presentation as p
from .decision_trace import load_record
from .review import DECISIONS, IDENTITY_NOTE, NOTE_CATEGORIES, ReviewService

ORIGIN = (
    "Direct answers are assembled from saved results by the same fixed templates as the "
    "Investigation page: figures are the engine's values (USD million, percentages to one "
    "decimal), explanation sentences are the engine's authorized claims quoted as saved, and "
    "missing items come from the recorded requirement statuses. No text is generated."
)


def cell(value) -> str:
    return str("" if value is None else value).replace("|", "\\|").replace("\n", " ").strip()


def _table(head: list[str], rows: list[list], right: set[int] = frozenset()) -> list[str]:
    align = ["---:" if i in right else "---" for i in range(len(head))]
    out = ["| " + " | ".join(head) + " |", "| " + " | ".join(align) + " |"]
    out += ["| " + " | ".join(cell(c) for c in row) + " |" for row in rows]
    return out + [""]


def _link(url: str | None, label: str = "source") -> str:
    return f"[{label}]({url})" if url else "source not saved"


def direct_answer(run, q: dict) -> list[str]:
    a = ans.build(q, run.fiscal, run.company, load_record(run.folder, q["question_id"]))
    label = p.status_label(a.status)[0]
    out = [f"**Direct answer** — AI status: **{label}**", ""]
    out += [f"{x}" for x in a.lead] + [""]
    figures = a.rows + ([a.total] if a.total else [])
    if figures:
        signed = a.kind == "reconciliation"
        rows = []
        for i, f in enumerate(figures):
            ends = signed and i in (0, len(figures) - 1)
            value = ans.usd_m(f.value, signed=signed and not ends) if f.unit == "USD" else f.value
            rows.append([f"**{f.label}**" if f is a.total or ends else f.label, value,
                         f.verification, _link(f.source, "iXBRL")])  # fmt: skip
        out += [f"_{a.table_title}_", ""]
        out += _table(["Line item", "USD million", "Verification", "Source"], rows, {1})
    out += [n for n in a.notes] + ([""] if a.notes else [])
    if a.explanations:
        out += ["Management's explanation (authorized passages only):", ""]
        for e in a.explanations:
            out.append(f"- {cell((e.get('claim') or {}).get('claim'))}")
            for s in e.get("sources") or []:
                if s.get("text"):
                    out.append(f"  > {cell(s.get('text'))}")
                out.append(f"  — {_link(run.link_for(s.get('id')))} `{s.get('id')}`")
        out.append("")
    elif a.explanation_note:
        out += [f"Management's explanation: {a.explanation_note}", ""]
    if a.unverified:
        out += ["Rows the engine could not verify (names as recorded; no values were saved):", ""]
        out += [f"- {x}" for x in a.unverified] + [""]
    if a.missing:
        out += ["Missing or not confirmed:", ""]
        out += [f"- **{m.requirement}** {m.text}" for m in a.missing] + [""]
    return out


def evidence_assessment(run, q: dict) -> list[str]:
    out = ["**Evidence assessment**", ""]
    reqs = []
    for r in q.get("requirements") or []:
        ev = r.get("llm_evaluation") or {}
        reqs.append([r.get("requirement_id"), r.get("description"), ev.get("status"),
                     ev.get("reason")])  # fmt: skip
    if reqs:
        out += _table(["ID", "Requirement", "AI evaluation", "Recorded reason"], reqs)
    figs = []
    for f in q.get("verified_findings") or []:
        value, unit = p.engine_value(f.get("value"), f.get("unit"))
        src = (f.get("source_urls") or [None])[0]
        figs.append([f.get("label"), p.period_label(f.get("period"), run.fiscal), value, unit,
                     _link(src, "iXBRL")])  # fmt: skip
    out += ["Verified financial figures:", ""]
    out += (
        _table(["Line item", "Period", "Value", "Unit", "Source"], figs, {2})
        if figs
        else ["None recorded.", ""]
    )
    candidates = p.split_cards(q)["candidates"]
    if candidates:
        out += [
            f"Candidate evidence — not authorized ({len(candidates)}); {p.NOT_AUTHORIZED_NOTE}",
            "",
        ]
        for card in candidates:
            v = p.candidate_view(card)
            reasons = "; ".join(f"{r['code']}: {r['text']}" for r in v["reasons"])
            out.append(f"- {cell(v['section'])} — {reasons} {_link(run.link_for(v['id']))}")
        out.append("")
    gaps = p.gaps(q)
    out += ["Recorded gaps (engine text, unchanged):", ""]
    out += [f"- {cell(g)}" for g in gaps] if gaps else ["- None recorded."]
    return out + [""]


def human_review(service: ReviewService, q: dict) -> list[str]:
    d = service.decisions().get(q["question_id"])
    out = ["**Human review**", ""]
    if d:
        out.append(
            f"- Decision: **{DECISIONS[d['decision']]}** by {d['reviewer']} (self-entered) at "
            f"{d['created_at']}" + (f" — {cell(d['note'])}" if d.get("note") else "")
        )
    else:
        out.append("- Decision: Not reviewed")
    notes = service.store.notes(service.scope, q["question_id"])
    for n in notes:
        out.append(
            f"- Note ({NOTE_CATEGORIES.get(n['category'], n['category'])}, on {n['target']}) by "
            f"{n['reviewer']} at {n['created_at']}: {cell(n['text'])}"
        )
    if not notes:
        out.append("- Reviewer notes: none")
    return out + [""]


def audit_section(service: ReviewService, fingerprint: dict) -> list[str]:
    ok, problems = service.audit.verify()
    events = service.audit.events()
    run = service.run
    out = ["# Audit information", ""]
    out.append(
        f"- Audit trail: {len(events)} event(s); hash chain "
        + (
            "verified (tamper-evident, not tamper-proof)"
            if ok
            else "FAILED: " + "; ".join(problems)
        )
    )
    if events:
        out.append(f"- Last event: #{events[-1]['seq']} `{events[-1]['event']}` at "
                   f"{events[-1]['time']}, hash `{events[-1]['hash'][:16]}…`")  # fmt: skip
    out.append(f"- AI report SHA-256: `{run.report_sha256}`")
    match = "matches" if fingerprint.get("matches_freeze") else "DOES NOT match"
    out.append(
        f"- Workbench runtime fingerprint `{str(fingerprint.get('computed_runtime'))[:12]}` "
        f"{match} the freeze record `{str(fingerprint.get('frozen_runtime'))[:12]}`"
    )
    out.append(f"- {IDENTITY_NOTE}")
    return out + [""]


def review_edition(service: ReviewService, fingerprint: dict) -> str:
    run = service.run
    four = any(cat.shown(run, q["question_id"]) for q in run.questions)
    filing = run.filing or {}
    target = (run.fiscal or {}).get("target") or {}
    prior = (run.fiscal or {}).get("prior") or {}
    out = [
        f"# Investigation findings — {run.company} ({run.ticker})",
        "",
        f"- Filing: 10-K `{filing.get('accession', '')}` · FY{target.get('fiscal_year', '?')} "
        f"(period end {target.get('period_end', '?')}) compared with "
        f"FY{prior.get('fiscal_year', '?')} (period end {prior.get('period_end', '?')})",
        f"- {cat.ORIGIN if four else ORIGIN}",
        "",
    ]
    if not run.questions:
        out += ["No investigation question was selected by the engine for this run.", ""]
    for i, q in enumerate(run.questions, 1):
        out += [f"## {i}. {q['question_id']} — {cell(q.get('question'))}", ""]
        four = cat.shown(run, q["question_id"])
        if four:
            out += cat.to_markdown(run, four)
        else:
            out += [cat.UNAVAILABLE, ""] if cat.enabled() else []
            out += direct_answer(run, q)
            out += evidence_assessment(run, q)
        out += human_review(service, q)
    out += [
        "# Limitations",
        "",
        f"- {p.DISCLAIMER}",
        f"- {p.NON_GAAP_NOTE}",
        "- Answers cover only what the engine verified or authorized in this run; a missing "
        "explanation means none was authorized, not that none exists.",
        "",
    ]
    out += audit_section(service, fingerprint)
    return "\n".join(out)
