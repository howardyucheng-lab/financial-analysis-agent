"""Free pre-check before a paid M4 run: does the latest annual filing select a RAG question?

  python docs/S3-simplified-mvp/experiments/m4-live-orcl/screen_free.py SBUX

Runs the frozen one-click engine through app/s3_ui/live_entry.py with a spending limit of one
nanodollar: every OpenAI request is refused by the engine's own gate *before* it is sent, so the
run makes SEC requests only (free) and stops at the first model request. Company-level outputs
(screening.json, selection.json) are written before any question runs.

RAG question: any selected question except Q_CA_001 and Q_CL_001, which the engine routes to the
structured registry path (scripts/s3_workflow/routing.py, review_route); the others go through
retrieval and LLM review.
"""

from __future__ import annotations

import json
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
REGISTRY_ONLY = {"Q_CA_001", "Q_CL_001"}


def main() -> None:
    ticker = sys.argv[1].upper()
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    folder = HERE / "var" / f"screen-{ticker}-{stamp}"
    output = folder / "output"
    folder.mkdir(parents=True)
    cmd = [
        sys.executable, str(ROOT / "app/s3_ui/live_entry.py"),
        "--ledger", str(folder / "ledger.sqlite"), "--limit-usd", "0.000000001",
        "--stage", "m4-free-screen", "one-click", ticker, "--output", str(output),
    ]  # fmt: skip
    with (folder / "engine.log").open("w", encoding="utf-8") as log:
        code = subprocess.run(cmd, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT).returncode
    sys.path.insert(0, str(ROOT / "app"))
    from s3_ui.live_runner import ledger_summary

    selection = json.loads((output / "selection.json").read_text(encoding="utf-8"))
    fiscal = json.loads((output / "fiscal-metadata.json").read_text(encoding="utf-8"))
    screening = json.loads((output / "screening.json").read_text(encoding="utf-8"))["screening"]
    qids = [q.get("question_id") or q.get("id") for q in selection.get("questions", [])]
    rag = [q for q in qids if q not in REGISTRY_ONLY]
    statuses = {}
    for s in screening.get("signals", []):
        statuses[s.get("status")] = statuses.get(s.get("status"), 0) + 1
    result = {
        "ticker": ticker,
        "exit_code": code,
        "ledger": ledger_summary(folder / "ledger.sqlite"),
        "fiscal": fiscal,
        "signal_status_counts": statuses,
        "triggered": [
            s.get("name") for s in screening.get("signals", []) if s.get("status") == "triggered"
        ],  # fmt: skip
        "selected_questions": qids,
        "rag_questions": rag,
        "paid_run_justified": bool(rag),
        "folder": str(folder.relative_to(HERE)),
    }
    (folder / "screen-result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
