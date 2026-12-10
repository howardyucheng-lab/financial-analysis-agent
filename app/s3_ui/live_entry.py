"""Subprocess entry for one Live Analysis run: the frozen one-click engine behind a USD hard limit.

Started by live_runner.py as its own process (never imported by the Streamlit app):

  python app/s3_ui/live_entry.py --ledger L --limit-usd 0.20 --stage S one-click TICKER --output O

The engine already has a pre-dispatch spending gate, scripts/s3_acceptance_budget.py (part of the
frozen runtime, used unchanged): before each OpenAI request it reserves a conservative worst-case
cost in a SQLite ledger and refuses the request when committed + reserved would pass the limit.
Its command line fixes that limit at USD 1.00 and re-invokes itself for the graph child. This
wrapper reuses the same Ledger and gated_send but passes the Workbench limit (USD 0.20 per run),
and routes the graph child through this file so the child gets the same limit and ledger.

Exit codes: the engine's own code, or BUDGET_STOP_EXIT (75) when the gate refused a request.
Nothing here reads or prints API keys; the engine loads them from .env itself.
"""

from __future__ import annotations

import argparse
import runpy
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
BUDGET_STOP_EXIT = 75


def nanos(usd: float) -> int:
    return round(usd * 1_000_000_000)


def parse(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ledger", type=Path, required=True)
    parser.add_argument("--limit-usd", type=float, required=True)
    parser.add_argument("--stage", required=True)
    parser.add_argument("target", choices=("one-click", "graph"))
    parser.add_argument("args", nargs=argparse.REMAINDER)
    return parser.parse_args(argv)


def child_command(args: argparse.Namespace, command: list[str]) -> list[str]:
    """Re-route the one-click's graph child through this wrapper (same ledger, same limit)."""
    import s3_acceptance_budget as budget

    if Path(command[1]).resolve() != (SCRIPTS / "run_s3_graph.py").resolve():
        raise budget.BudgetStop("Unexpected child command")
    return [
        sys.executable,
        str(Path(__file__).resolve()),
        "--ledger",
        str(args.ledger.resolve()),
        "--limit-usd",
        repr(args.limit_usd),
        "--stage",
        args.stage,
        "graph",
        *command[2:],
    ]


def main(argv: list[str] | None = None) -> None:
    args = parse(argv)
    sys.path.insert(0, str(SCRIPTS))
    import httpx
    import s3_acceptance_budget as budget

    limit = nanos(args.limit_usd)
    if not 0 < limit <= budget.LIMIT:
        raise SystemExit("The per-run limit must be above 0 and at most USD 1.00.")
    ledger = budget.Ledger(args.ledger, limit=limit)

    class MeteredClient(httpx.Client):
        def send(self, request, **kwargs):
            return budget.gated_send(httpx.Client.send, ledger, args.stage, self, request, **kwargs)

    original_run = subprocess.run

    def child(command, **kwargs):
        return original_run(child_command(args, command), **kwargs)

    try:
        if args.target == "one-click":
            entry = SCRIPTS / "run_s3_one_click.py"
            sys.argv = [str(entry), *args.args]
            with patch.object(subprocess, "run", child):
                runpy.run_path(str(entry), run_name="__main__")
        else:
            sys.argv = [str(SCRIPTS / "run_s3_graph.py"), *args.args]
            import run_s3_graph
            import run_s3_mvp as engine

            sdk, chat = engine.OpenAI, engine.ChatOpenAI
            with (
                MeteredClient(timeout=90, follow_redirects=False) as transport,
                patch.object(engine, "OpenAI", lambda **kw: sdk(http_client=transport, **kw)),
                patch.object(engine, "ChatOpenAI", lambda **kw: chat(http_client=transport, **kw)),
            ):
                run_s3_graph.main()
    except budget.BudgetStop as exc:
        print(f"Budget gate stopped the run: {exc}", file=sys.stderr, flush=True)
        raise SystemExit(BUDGET_STOP_EXIT) from None


if __name__ == "__main__":
    main()
