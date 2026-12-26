"""The four sample companies with the switch S3_STATEMENT_FALLBACK off and on, without any model call or network.
The production company step reads the saved filing again; the question records (explanations) are the saved ones, copied unchanged.
Used by sample_and_combinations.py. Nothing is written into the original run folders."""
import contextlib, json, os, shutil, sys, tempfile
from pathlib import Path
from types import SimpleNamespace
HERE = Path(__file__).resolve().parent; EXP = HERE.parent; ROOT = HERE.parents[3]
RUNS = {**{t: EXP / f"v1.2-e2e-paired/runs/primary/F-forced-{t}" for t in ("CF", "DVN", "RTX")}, "SHW": EXP / "bc61-final-e2e/live-SHW"}
ALL = ["Q_REV_001", "Q_OPI_001", "Q_OPM_001", "Q_NET_001", "Q_OCF_001", "Q_INV_001", "Q_INT_001"]


def rerun(ticker, mode, target):
    """Run the engine's company step on the saved filing into `target`, then add the saved question records."""
    sys.path[:0] = [str(EXP / "v1.2-statement-reader"), str(ROOT / "scripts"), str(ROOT / "src")]
    import engine_baseline as EB
    os.environ["S3_STATEMENT_FALLBACK"] = mode; source, target = RUNS[ticker], Path(target); target.mkdir(parents=True, exist_ok=True)
    EB.tempfile = SimpleNamespace(TemporaryDirectory=lambda: contextlib.nullcontext(str(target)))
    try: result = EB.run((ticker, ticker, source))[1]
    finally: EB.tempfile = tempfile; os.environ.pop("S3_STATEMENT_FALLBACK")
    if "error" in result: raise RuntimeError(result["error"])
    for p in [*source.glob("Q_*.json"), source / "settings.json", source / "run.json"]:
        if p.is_file(): shutil.copyfile(p, target / p.name)
    return target


def with_all_questions(report, wanted, titles):
    """Questions that were not run are added as "not run", so that every company answers the same list."""
    have = {q["question_id"] for q in report["questions"]}
    for qid in wanted:
        if qid not in have:
            report["questions"].append({"question_id": qid, "question": titles[qid], "display_status": None, "requirements": [], "verified_findings": [], "authorized_explanations": [], "structured_reconciliation": {},
                                        "evidence_cards": [], "model_review": {}, "limitations_follow_up": {"information_gaps": [], "open_questions": [], "execution_error": None, "untraceable_saved_claims": []}})
    return report
