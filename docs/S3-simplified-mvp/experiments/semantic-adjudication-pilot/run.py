"""Sol semantic adjudication pilot: B1 (unchanged runtime Sol prompt/schema) vs B2 (same prompt + structured adjudication).

Only the 8 cases Python flags (F1/F3) are sent; each arm 3 repetitions -> 48 Sol calls. Runtime modules are imported
read-only. Every call passes through the acceptance spending gate on a separate ledger with a USD 1.50 hard limit.
No retries: a failed or unparseable call counts as reject. Usage: run.py --dry-run | run.py --execute
"""
import argparse
import hashlib
import json
import sys
import time
from pathlib import Path
from typing import Literal

import httpx
from pydantic import BaseModel

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import run_s3_mvp as app  # noqa: E402
from s3_acceptance_budget import Ledger, gated_send  # noqa: E402
from s3_metric_alignment import QUESTION_METRIC  # noqa: E402

semantic = app.semantic
LEDGER = HERE / "pilot-budget.sqlite"
LIMIT = 1_500_000_000  # USD 1.50 in nanodollars
REPS = 3
REQUIREMENT = {  # R2 descriptions from the frozen question bank, as saved in bc61-final-e2e mini_input
    "Q_REV_001": "Identify management disclosures that explain the consolidated revenue change, including material drivers and offsets.",
    "Q_OPI_001": "Identify management explanation of consolidated operating income change and distinguish segment-only drivers.",
    "Q_OPM_001": "Identify management explanation of consolidated operating margin drivers and preserve basis-point scope.",
    "Q_NET_001": "Identify management explanation that directly addresses net income change and preserve accounting scope.",
}

METRIC = Literal["revenue", "operating_income", "adjusted_operating_income", "operating_margin",
                 "adjusted_operating_margin", "net_income", "other", "unclear"]


class Adjudication(BaseModel):
    index: int
    explained_metric: METRIC
    net_income_basis: Literal["attributable_to_parent", "including_noncontrolling_interests",
                              "noncontrolling_interests", "mixed_or_ambiguous", "not_applicable"]
    causal_direction: Literal["explains_change_in_metric", "metric_is_cause_of_another_metric",
                              "no_causal_explanation", "unclear"]
    evidence_span: str
    reason: str


class AdjudicatedReview(semantic.Review):
    adjudication: list[Adjudication]


B2_PROMPT = semantic.prompt + """

Structured adjudication: for every supplied passage that is not only a lead-in, add one adjudication entry.
- explained_metric: the financial metric whose change this passage's own words explain. Read the passage itself; a lead-in or placement note does not decide it. If the passage could explain more than one metric and its own words do not say which, use unclear. Adjusted (non-GAAP) measures are different metrics from their GAAP counterparts.
- net_income_basis: for net income, whether the passage's own words refer to net income attributable to the parent, including noncontrolling interests, noncontrolling interests only, or mixed_or_ambiguous when it names more than one net income measure without making clear which one is explained; otherwise not_applicable.
- causal_direction: explains_change_in_metric only when the passage states causes of the change in explained_metric; metric_is_cause_of_another_metric when the question's metric appears only as a cause of some other metric.
- evidence_span: an exact continuous verbatim quote from that passage that states the cause.
Use unclear whenever you are not certain."""


def normalize(text):
    return " ".join(text.split())


def passages(row):
    docs = row["sol_payload_passages"]
    out = []
    for i, d in enumerate(docs, 1):
        item = {"index": i, "section": "", "text": d["text"], "section_path": d.get("section_path", [])}
        if len(docs) > 1 and i == len(docs):  # same wording as runtime context_note for an expanded passage
            item["context"] = (f"Added because it follows passage 1 in the same section of the filing, "
                               f"after a lead-in ending 'the following:' (document order {i}). "
                               "Judge it only on its own text; this placement does not establish what it explains.")
        out.append(item)
    return out


def payload(row):
    ps = passages(row)
    target = len(ps)
    mini = {"requirement_id": "R2", "status": "partial", "evidence_indices": [target],
            "reason": "Candidate passage selected for review."}  # stand-in advisory Mini output (disclosed)
    return {"requirement": REQUIREMENT[row["qid"]], "passages": ps, "mini": mini}, target


def b1_decide(parsed, target):
    """Runtime-like authorization: a target-passage claim, direct/partial, period match, basis equals target basis."""
    for c in parsed["claims"]:
        if (c["index"] == target and c["support"] in ("direct", "partial") and c["period_matches"]
                and c["basis"] == parsed["target_basis"] and c["basis"] != "unknown"):
            return "accept", "claim"
    return "reject", "no qualifying claim"


def b2_decide(parsed, target, qid, text):
    first, why = b1_decide(parsed, target)
    if first == "reject":
        return "reject", why, {}
    adj = [a for a in parsed["adjudication"] if a["index"] == target]
    if len(adj) != 1:
        return "reject", "missing adjudication", {}
    a = adj[0]
    checks = {"metric": a["explained_metric"] == QUESTION_METRIC[qid],
              "direction": a["causal_direction"] == "explains_change_in_metric",
              "span_verbatim": bool(a["evidence_span"].strip()) and normalize(a["evidence_span"]) in normalize(text)}
    if qid in ("Q_NET_001", "Q_NPM_001"):
        checks["basis"] = a["net_income_basis"] == "attributable_to_parent"
    failed = [k for k, v in checks.items() if not v]
    return ("reject", "failed: " + ",".join(failed), checks) if failed else ("accept", "all checks", checks)


def call(transport, arm, row, rep):
    body, target = payload(row)
    output, prompt = (semantic.Review, semantic.prompt) if arm == "B1" else (AdjudicatedReview, B2_PROMPT)
    record = {"case": row["id"], "arm": arm, "rep": rep}
    chat_cls = app.ChatOpenAI
    original = app.ChatOpenAI
    app.ChatOpenAI = lambda **kw: chat_cls(http_client=transport, **kw)
    try:
        parsed = app.invoke(app.SOL, "medium", 5200, output, prompt, body, record)
        record["parsed"] = parsed
        text = body["passages"][target - 1]["text"]
        if arm == "B1":
            record["decision"], record["why"] = b1_decide(parsed, target)
        else:
            record["decision"], record["why"], record["checks"] = b2_decide(parsed, target, row["qid"], text)
    except Exception as error:  # no retry; counts as reject
        record.update(decision="reject", why="call_or_parse_failure", error=f"{type(error).__name__}: {error}")
    finally:
        app.ChatOpenAI = original
    return record


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--execute", action="store_true")
    args = ap.parse_args()
    lock = json.loads((HERE / "golden-lock.json").read_bytes())
    assert hashlib.sha256((HERE / "cases.json").read_bytes()).hexdigest() == lock["cases.json"], "Golden changed after lock"
    base = json.loads((HERE / "baseline.json").read_bytes())
    rows = [r for r in base["rows"] if r["flag"]]
    assert [r["id"] for r in rows] == base["flagged"] and len(rows) == 8
    plan = [(rep, arm, r) for rep in range(1, REPS + 1) for r in rows for arm in ("B1", "B2")]  # arms interleaved per case
    if args.dry_run or not args.execute:
        for rep, arm, r in plan[:16]:
            body, target = payload(r)
            n = len(json.dumps(body, ensure_ascii=False).encode()) + len((B2_PROMPT if arm == "B2" else semantic.prompt).encode())
            print(rep, arm, r["id"], r["qid"], "passages", len(body["passages"]), "target", target, "approx bytes", n,
                  "reserve~USD", round(((n + 2500 + 4096 + 64) * 5000 + 5200 * 10000) / 1e9, 4))
        print("calls", len(plan))
        return
    app.load_dotenv(ROOT / ".env")
    ledger = Ledger(LEDGER, limit=LIMIT)
    out = HERE / "raw"
    out.mkdir(exist_ok=True)
    results = []

    class Metered(httpx.Client):
        def send(self, request, **kwargs):
            return gated_send(httpx.Client.send, ledger, stage, self, request, **kwargs)

    with Metered(timeout=90, follow_redirects=False) as transport:
        for rep, arm, r in plan:
            stage = f"pilot/{arm}/{r['id']}/rep{rep}"
            name = out / f"{arm}-{r['id']}-rep{rep}.json"
            if name.exists():
                raise SystemExit(f"{name.name} exists; results are never overwritten")
            start = time.perf_counter()
            try:
                rec = call(transport, arm, r, rep)
            except BaseException as stop:  # BudgetStop is a BaseException
                rec = {"case": r["id"], "arm": arm, "rep": rep, "decision": "reject", "why": "budget_stop", "error": str(stop)}
                app.dump(name, rec)
                results.append(rec)
                break
            rec["wall_seconds"] = time.perf_counter() - start
            app.dump(name, rec)
            results.append(rec)
            print(stage, rec["decision"], rec["why"], flush=True)
    app.dump(HERE / "results-raw-index.json", [{k: v for k, v in x.items() if k in ("case", "arm", "rep", "decision", "why", "error")}
                                               for x in results])


if __name__ == "__main__":
    main()
