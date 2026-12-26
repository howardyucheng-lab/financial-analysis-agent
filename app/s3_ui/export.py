"""Downloads: Markdown report, the unchanged AI JSON, and the review package (zip).

- Markdown: the human-review status block; the review edition (report_md: the same Direct
  Answers as the Investigation page, evidence assessment, decisions and notes, limitations and
  audit information); then, as an appendix, composer/investigation-report.md byte for byte.
  Until the report has a decision in force, the file name and the first line say UNREVIEWED.
- AI JSON: composer/investigation-report.json exactly as the engine saved it.
- Review package: only when the report has a decision in force. It holds the report, the AI JSON,
  every decision and note (history included), the audit trail with its verification result, and a
  manifest with the file hashes and the runtime fingerprint compared with the freeze record.
  With the four-category view it also holds composer/presentation.json, the data of that view.
"""

from __future__ import annotations

import hashlib
import io
import json
import zipfile
from datetime import UTC, datetime

from . import categories as cat
from . import presentation as p
from . import report_md, runtime_check
from .review import DECISIONS, IDENTITY_NOTE, ReviewService, signal_groups

UNREVIEWED = "UNREVIEWED"
UNREVIEWED_LINE = (
    "UNREVIEWED \u2014 no human report decision is in force. This file is the AI analysis only."
)


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _tag(service: ReviewService) -> str:
    status = service.report_status()
    return {
        "approved": "APPROVED",
        "rejected": "RETURNED-REJECTED",
        "further_investigation": "RETURNED-FURTHER-INVESTIGATION",
    }.get(status.state, UNREVIEWED)


def status_text(run, q: dict) -> str:
    four = cat.shown(run, q["question_id"])
    if four:
        return f"Numbers: {cat.numbers_badge(four)[0]}; reason: {cat.cause_badge(four)[0]}"
    return p.status_label(q.get("display_status"))[0]


def status_block(service: ReviewService) -> str:
    run = service.run
    status = service.report_status()
    decisions = service.decisions()
    lines = []
    if not status.decided:
        lines += [f"> **{UNREVIEWED_LINE}**", ""]
    lines += [
        "# Human review status",
        "",
        f"- Run: `{run.run_id}` ({run.ticker}, {run.company})",
        f"- Report decision: **{status.label}**",
    ]
    if status.current:
        c = status.current
        lines.append(
            f"- Decided by {c['reviewer']} (self-entered, not verified) at {c['created_at']}"
        )
        if c["note"]:
            lines.append(f"- Report note: {c['note']}")
    if status.superseded:
        lines.append(f"- Earlier report decisions superseded: {len(status.superseded)}")
    if service.zero_questions:
        g = signal_groups(run)
        lines.append("- Investigation questions: none selected by the engine")
        lines.append(f"- Signals flagged: {', '.join(g['triggered']) or 'none'}")
        not_flagged = ", ".join(g["not_triggered"]) or "none"
        lines.append(f"- Signals not flagged (rule evaluated, not met): {not_flagged}")
        for name, missing in g["unavailable"]:
            lines.append(
                f"- Signal not computable (not evaluated): {name}; missing {', '.join(missing)}"
            )
        if status.current and status.current.get("acknowledged_signals"):
            lines.append(
                f"- Not-computable signals acknowledged by the reviewer: "
                f"{status.current['acknowledged_signals']}"
            )
    lines.append(f"- {IDENTITY_NOTE}")
    lines.append(f"- {p.DISCLAIMER}")
    lines += [
        "",
        "| Question | AI status | Human decision | Reviewer | Notes |",
        "| --- | --- | --- | --- | --- |",
    ]
    for q in run.questions:
        d = decisions.get(q["question_id"])
        cells = [
            q["question_id"],
            status_text(run, q),
            DECISIONS[d["decision"]] if d else "Not reviewed",
            d["reviewer"] if d else "",
            (d["note"] if d else "").replace("|", "\\|").replace("\n", " "),
        ]
        lines.append("| " + " | ".join(cells) + " |")
    lines += ["", "---", ""]
    return "\n".join(lines)


APPENDIX = (
    "\n---\n\n# Appendix: original AI analysis\n\n"
    "Reproduced unchanged from the saved engine output (composer/investigation-report.md).\n\n"
    "---\n\n"
)


def markdown_report(service: ReviewService) -> tuple[str, bytes]:
    original = (service.run.folder / "composer/investigation-report.md").read_bytes()
    body = (
        status_block(service) + "\n" + report_md.review_edition(service, fingerprint()) + APPENDIX
    )
    data = body.encode("utf-8") + original
    return f"{service.run.run_id}-report-{_tag(service)}.md", data


def ai_json(service: ReviewService) -> tuple[str, bytes]:
    data = (service.run.folder / "composer/investigation-report.json").read_bytes()
    return f"{service.run.run_id}-investigation-report.ai.json", data


def fingerprint() -> dict:
    check = runtime_check.check()
    freeze = json.loads((runtime_check.FREEZE_DIR / "freeze.json").read_text(encoding="utf-8"))
    return {
        "frozen_runtime": freeze["runtime_tree_sha256"],
        "computed_runtime": check.actual,
        "matches_freeze": check.ok and check.actual == freeze["runtime_tree_sha256"],
        "files_checked": check.files,
        "freeze_record": (runtime_check.FREEZE_DIR / "freeze.json")
        .relative_to(runtime_check.ROOT)
        .as_posix(),
    }


def review_package(service: ReviewService, entry: dict | None = None) -> tuple[str, bytes]:
    status = service.report_status()
    if not status.decided:
        raise ValueError("The review package is available after a report decision.")
    run = service.run
    md_name, md = markdown_report(service)
    json_name, ai = ai_json(service)
    ok, problems = service.audit.verify()
    audit_bytes = service.audit.path.read_bytes() if service.audit.path.is_file() else b""
    review = {
        "run_id": run.run_id,
        "report_state": status.state,
        "report_decision": status.current,
        "report_decisions_history": service.store.report_decisions(service.scope),
        "question_decisions_current": service.decisions(),
        "question_decisions_history": service.store.decision_history(service.scope),
        "notes": service.store.notes(service.scope),
        "identity": IDENTITY_NOTE,
        "audit_verification": {"ok": ok, "problems": problems},
    }
    review_bytes = (json.dumps(review, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    files = {
        md_name: md,
        f"ai/{json_name}": ai,
        "review/review.json": review_bytes,
        "review/audit-trail.jsonl": audit_bytes,
    }
    if cat.enabled() and run.presentation:
        name = f"ai/{run.run_id}-four-categories.json"
        files[name] = (run.folder / "composer/presentation.json").read_bytes()
    manifest = {
        "package": "S3 Workbench review package",
        "generated_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "run_id": run.run_id,
        "ticker": run.ticker,
        "report_state": status.state,
        "report_sha256": run.report_sha256,
        "produced_by_runtime": (entry or {}).get("runtime"),
        "source_experiment": (entry or {}).get("source_experiment"),
        "runtime_fingerprint": fingerprint(),
        "files": {name: _sha(data) for name, data in files.items()},
        "disclaimer": p.DISCLAIMER,
    }
    files["manifest.json"] = (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode()
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, data in files.items():
            zf.writestr(name, data)
    return f"{run.run_id}-review-package-{_tag(service)}.zip", buf.getvalue()
