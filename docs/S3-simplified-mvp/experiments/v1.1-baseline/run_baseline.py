"""V1.1 baseline: run the frozen engine's extraction stages only. No model calls, no engine changes.

Usage: python run_baseline.py TICKER CIK ACCESSION
Stops after question selection; the first model call (embedding) is in company_index, which is not invoked.
"""
import json
import os
import sys
import time
import traceback
from pathlib import Path
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
os.environ["OPENAI_API_KEY"] = "disabled-for-baseline"

from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / ".env")  # does not override the disabled OpenAI key
import run_s3_mvp as engine  # noqa: E402


def blocked(*_args, **_kwargs):
    raise RuntimeError("Model calls are disabled in the baseline run")


engine.OpenAI = engine.ChatOpenAI = blocked


def arguments(ticker, cik, accession, out):
    agent = os.getenv("SEC_USER_AGENT") or os.getenv("EDGAR_USER_AGENT")
    request = Request(f"https://data.sec.gov/submissions/CIK{cik:010d}.json", headers={"User-Agent": agent})
    with urlopen(request, timeout=40) as response:
        recent = json.load(response)["filings"]["recent"]
    annual = [i for i, form in enumerate(recent["form"]) if form == "10-K"]
    at = next(i for i in annual if recent["accessionNumber"][i] == accession)
    prior = next(i for i in annual if recent["reportDate"][i] < recent["reportDate"][at])
    stem = recent["primaryDocument"][at].rsplit(".", 1)[0]
    return ["--ticker", ticker, "--cik", str(cik), "--accession", accession, "--stem", stem,
            "--filed", recent["filingDate"][at], "--current", recent["reportDate"][at],
            "--prior", recent["reportDate"][prior], "--output", str(out)]


def main():
    ticker, cik, accession = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    out = HERE / f"live-{ticker}"
    result = {"ticker": ticker, "cik": cik, "accession": accession, "stage": "metadata", "status": "error"}
    start = time.perf_counter()
    try:
        argv = arguments(ticker, cik, accession, out)
        ctx = engine.company_context(engine.parse_arguments(argv))
        for name in ("company_acquisition", "company_validation", "company_screening", "company_selection"):
            result["stage"] = name
            getattr(engine, name)(ctx)
        result.update(stage="done", status="completed",
                      questions=ctx.args.questions)
    except BaseException as error:  # record every failure, including parser exits
        result.update(error=f"{type(error).__name__}: {error}"[:500],
                      where=traceback.format_exc().strip().splitlines()[-6:])
    result["seconds"] = round(time.perf_counter() - start, 1)
    out.mkdir(parents=True, exist_ok=True)
    (out / "baseline-result.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=True))


if __name__ == "__main__":
    main()
