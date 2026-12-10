"""MOCK engine for Live Analysis tests and demonstrations. Makes no network or API calls.

Selected only when the operator sets S3_LIVE_ENGINE=mock; the Workbench then labels every Live
run as MOCK. Same command line as live_entry.py (one-click or graph target; the arguments it
received are saved as mock-request.json). It:
- sends simulated model requests through the engine's real spending gate
  (scripts/s3_acceptance_budget.py: Ledger + gated_send) with a fake transport, so the USD limit,
  reservations and ledger behave exactly as in a real run, but nothing leaves the machine;
- copies a saved Cached Demo result as the run output (so the result is a copy, not new analysis).

Scenario: S3_MOCK_SCENARIO = success (default) | fail | timeout | budget | by_ticker
(by_ticker, for demonstrations: ticker FAIL -> fail, BUDGET -> budget, HANG -> timeout).
S3_MOCK_DELAY = seconds between simulated calls (default 0.2).
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parents[1]))
from s3_ui.live_entry import BUDGET_STOP_EXIT, SCRIPTS, nanos, parse  # noqa: E402

MINI = "gpt-5.4-mini-2026-03-17"
SOL = "gpt-6.2-sol"


def fake_send(client, request, **kwargs):
    import httpx

    body = json.loads(request.read())
    cap = body.get("max_completion_tokens", 0)
    usage = {"prompt_tokens": 3000, "completion_tokens": min(cap, 600)}
    return httpx.Response(200, json={"usage": usage}, request=request)


def call(ledger, stage, model: str, cap: int) -> None:
    import httpx
    import s3_acceptance_budget as budget

    request = httpx.Request(
        "POST",
        "https://api.openai.com/v1/chat/completions",
        json={"model": model, "max_completion_tokens": cap, "messages": [{"role": "user"}]},
    )
    budget.gated_send(fake_send, ledger, stage, None, request)


def demo_source(ticker: str) -> Path:
    demo = HERE.parents[1] / "demo-data"
    wanted = os.environ.get("S3_MOCK_SOURCE")
    if wanted:
        return demo / wanted
    for folder in sorted(demo.iterdir()):
        if folder.is_dir() and folder.name.split("-")[0] == ticker:
            return folder
    return demo / "ORCL-1c7a5f6b"


def block_network() -> None:
    """The MOCK engine must never reach the network: any socket connection raises."""
    import socket

    def refuse(*_args, **_kwargs):
        raise RuntimeError("MOCK engine: network access is blocked")

    socket.socket.connect = refuse
    socket.create_connection = refuse
    socket.getaddrinfo = refuse


def main(argv: list[str] | None = None) -> None:
    block_network()
    args = parse(argv)
    sys.path.insert(0, str(SCRIPTS))
    import s3_acceptance_budget as budget

    if args.target == "graph":  # a specified filing: the engine's graph entry arguments
        ticker = args.args[args.args.index("--ticker") + 1].upper()
    else:
        ticker = args.args[0].upper()
    output = Path(args.args[args.args.index("--output") + 1])
    received = {"target": args.target, "args": [a for a in args.args if a != str(output)]}
    scenario = os.environ.get("S3_MOCK_SCENARIO", "success")
    if scenario == "by_ticker":
        scenario = {"FAIL": "fail", "BUDGET": "budget", "HANG": "timeout"}.get(ticker, "success")
    delay = float(os.environ.get("S3_MOCK_DELAY", "0.2"))
    ledger = budget.Ledger(args.ledger, limit=nanos(args.limit_usd))
    print(f"MOCK engine: {ticker}, scenario {scenario}; no API calls", flush=True)
    output.mkdir(parents=True, exist_ok=True)
    try:
        for _ in range(6):
            call(ledger, args.stage, MINI, 2000)
            time.sleep(delay)
        if scenario == "budget":
            while True:  # large reservations until the gate refuses one
                call(ledger, args.stage, SOL, 8000)
                time.sleep(delay)
        if scenario == "fail":
            (output / "report.md").write_text("# MOCK\n\nExecution failed.\n", encoding="utf-8")
            print("MOCK engine: simulated failure", file=sys.stderr, flush=True)
            raise SystemExit(2)
        if scenario == "timeout":
            # a grandchild that keeps running, to check that the whole process tree is stopped
            beat = output / "heartbeat.txt"
            code = (
                "import time,sys\n"
                "while True:\n"
                f"    open({str(beat)!r},'w').write(str(time.time())); time.sleep(0.2)\n"
            )
            subprocess.Popen([sys.executable, "-c", code])
            while True:
                time.sleep(1)
    except budget.BudgetStop as exc:
        print(f"Budget gate stopped the run: {exc}", file=sys.stderr, flush=True)
        raise SystemExit(BUDGET_STOP_EXIT) from None
    source = demo_source(ticker)
    for path in source.rglob("*"):
        if path.is_file():
            target = output / path.relative_to(source)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, target)
    (output / "mock-request.json").write_text(json.dumps(received, indent=2), encoding="utf-8")
    (output / "MOCK.txt").write_text(
        f"MOCK run: outputs copied from Cached Demo {source.name}; no analysis was performed.\n",
        encoding="utf-8",
    )
    print("Report:", output / "composer/investigation-report.md", flush=True)


if __name__ == "__main__":
    main()
