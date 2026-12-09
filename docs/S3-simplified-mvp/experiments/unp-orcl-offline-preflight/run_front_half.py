"""Replay the formal Company Graph front half for UNP and ORCL from saved SEC files.

Runs sec_acquisition -> financial_validation -> signal_screening -> question_selection
with the frozen runtime. Every SEC request is served from saved bytes; any other URL
stops the run. Document indexing and the Question Subgraph (the first model calls)
are not invoked, and OpenAI credentials are removed from the process.
"""

import argparse
import hashlib
import io
import json
import os
import sys
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
EX = HERE.parent
PRE = EX / "three-company-golden-preflight"
sys.path.insert(0, str(ROOT / "scripts"))

import run_s3_mvp as app  # noqa: E402


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Blocked(RuntimeError):
    pass


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--tickers", nargs="+", default=["UNP", "ORCL"])
    cli.add_argument("--mappings", nargs="*", default=[], help="TICKER=path to reviewed concept mappings")
    cli.add_argument("--out", default="front-half")
    cli.add_argument("--fingerprint", default="bc53-current-subtotal-boundaries/reviewed-candidate-fingerprint.json",
                     help="Runtime fingerprint, relative to the experiments folder")
    opts = cli.parse_args()
    mappings = dict(item.split("=", 1) for item in opts.mappings)
    for key in ("OPENAI_API_KEY", "OPENAI_BASE_URL"):
        os.environ.pop(key, None)
    freeze = read(EX / opts.fingerprint)
    hashes = freeze["runtime_sha256"]
    assert hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest() == freeze["runtime_tree_sha256"]
    assert all(sha(ROOT / p) == h for p, h in hashes.items()), "runtime drift from frozen candidate"
    filings = read(PRE / "filings.json")
    saved = read(HERE / "sources.json")["companies"]
    out_root = HERE / opts.out
    out_root.mkdir(exist_ok=False)
    summary = {"runtime_tree_sha256": freeze["runtime_tree_sha256"], "model_calls": 0, "companies": {}}
    for ticker in opts.tickers:
        filing, src = filings[ticker], saved[ticker]
        current = PRE / "sources" / f"{ticker}.html"
        assert sha(current) == filing["sha256"]
        served = {filing["url"]: current}
        for kind in ("company_facts", "submissions", "prior_10k"):
            path = ROOT / src[kind]["file"]
            assert sha(path) == src[kind]["sha256"], f"{ticker} {kind} changed"
            served[src[kind]["url"]] = path
        requested = []

        def local(request, **kw):
            url = request.full_url if hasattr(request, "full_url") else request
            if url not in served:
                raise Blocked(f"request outside saved inputs: {url}")
            requested.append(url)
            body = io.BytesIO(served[url].read_bytes())
            body.status = 200
            return body

        argv = ["--ticker", ticker, "--cik", str(filing["cik"]), "--accession", filing["accession"],
                "--stem", filing["stem"], "--filed", filing["filed"], "--current", filing["current"],
                "--prior", filing["prior"], "--output", str(out_root / ticker)]
        if ticker in mappings:
            argv += ["--concept-mappings", str(HERE / mappings[ticker])]
        args = app.parse_arguments(argv)
        ctx = app.company_context(args)
        with patch.object(app, "urlopen", local), patch.dict(os.environ, {"OPENAI_API_KEY": ""}):
            app.company_acquisition(ctx)
            for key in ("OPENAI_API_KEY", "OPENAI_BASE_URL"):
                os.environ.pop(key, None)  # .env is reloaded by acquisition; keep the replay offline.
            app.company_validation(ctx)
            app.company_screening(ctx)
            app.company_selection(ctx)
        signals = ctx.screening["signals"] if getattr(ctx, "screening", None) else []
        requirements = ctx.company["requirements"]
        summary["companies"][ticker] = {
            "requests_served_from_saved_files": requested,
            "fiscal_metadata": {k: {f: v.get(f) for f in ("fiscal_year", "period_end", "status", "issue")}
                                for k, v in args.fiscal_metadata.items()},
            "structured_status": {qid: requirements[qid]["R1"]["status"] for qid in requirements},
            "structured_unresolved": [
                {"metric": r["metric"], "label": r["label"], "reason": r["reason"]}
                for r in ctx.company["rows"] if r["status"] != "Verified"],
            "signals": {s["name"]: s["status"] for s in signals},
            "questions": args.questions,
            "selected_facts": len(ctx.selected_facts),
            "missing": [m.name for m in ctx.imported.missing],
            "concept_diagnostics": len(ctx.original_mismatches),
        }
    summary["concept_mappings"] = mappings
    (HERE / f"{opts.out}-summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
