"""Evaluate saved table retrieval results with the existing S3 classifier."""
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from financial_analysis_agent.agent.experiments.s3_requirements import validate_and_register_requirements
from financial_analysis_agent.agent.experiments.s3_summary import attach_python_summary

ROOT = Path.home() / "Desktop/financial-analysis-agent"
BASE = ROOT / "docs/S3-simplified-mvp"
sys.path.insert(0, str(ROOT / "scripts"))
from run_s3_full_selected_batch import indexed_classification

source = json.loads((BASE / "experiments/sbux-table-unit-retest/result.json").read_text(encoding="utf-8"))
bank = json.loads((BASE / "question-bank-s3-draft.json").read_text(encoding="utf-8"))
out = Path("table-requirement-validation")
out.mkdir(exist_ok=False)

def save(name, value):
    (out / name).write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")

load_dotenv(ROOT / ".env")
limit = 1800
model_name = os.getenv("OPENAI_MODEL") or "gpt-5.4-mini"
model = ChatOpenAI(model=model_name, reasoning_effort="none", max_tokens=limit,
                   max_retries=0, timeout=60, use_responses_api=False)
results = {}
for qid in ("Q_CA_001", "Q_INT_001"):
    definition = bank["questions"][qid]
    requirements = definition["required_evidence"]
    rows = [r["passage"] for r in source["questions"][qid]["top15"]]
    by_suffix = {row["id"].rsplit("-000114-", 1)[-1]: row for row in rows}
    payload = {"question": definition["question"], "required_evidence": requirements,
               "scope": {k: rows[0][k] for k in ("ticker", "accession", "filing_date", "source_url")},
               "passages": [{"id": p["id"], "text": p["text"]} for p in rows]}
    reviews, evaluations = indexed_classification(
        model, payload, limit, lambda record: save(qid + "-classification.json", record))
    registry = validate_and_register_requirements(requirements, evaluations, {p["id"] for p in rows})
    prefix = payload["scope"]["accession"] + "-"
    def suffix(eid):
        return eid.removeprefix(prefix)

    if qid == "Q_CA_001":
        targets = {"R1": {f"t0025-r{i:03d}" for i in range(5, 10)}, "R2": set()}
        metric_rows = [by_suffix[f"t0025-r{i:03d}"] for i in range(5, 11)]
        assert all(row["unit"] == "USD millions" and "2025-09-28" in row["period_values"]
                   and "CONSOLIDATED BALANCE SHEETS" in row["text"] for row in metric_rows)
    else:
        targets = {"R1": {"t0023-r022"}, "R2": {"p0424"}}
        metric_rows = [by_suffix["t0023-r022"]]
        assert metric_rows[0]["unit"] == "USD millions"
        assert metric_rows[0]["period_values"]["2025-09-28"] == "-542.6"
        assert metric_rows[0]["period_values"]["2024-09-29"] == "-562.0"

    checks = []
    gaps = list(registry["unconfirmed"])
    for item in registry["requirements"]:
        rid = item["requirement_id"]
        evaluation = item["llm_evaluation"]
        cited = {suffix(e) for e in evaluation["evidence_ids"]}
        missing = sorted(targets[rid] - cited)
        scope_ok = True
        if qid == "Q_CA_001" and rid == "R2":
            scope_ok = any(k in by_suffix and k.startswith("t0025-r")
                           and "2025-09-28" in by_suffix[k].get("period_values", {})
                           for k in cited)
        passed = item["python_validation"]["valid"] and evaluation["status"] == "supported" and not missing and scope_ok
        checks.append(dict(requirement_id=rid, passed=passed, missing_expected_citations=missing,
                           reporting_scope_verified=scope_ok))
        if not passed:
            gaps.append({"requirement_id": rid, "status": "review_required",
                         "reason": "Evidence coverage or reporting scope did not pass pilot validation.",
                         "missing_expected_citations": missing})

    metrics = [
        {"metric_id": f"{row['id']}:{period}", "label": row["row_label"],
         "period": period, "value": value, "unit": row["unit"],
         "evidence_ids": [row["id"]], "source_url": row["source_url"]}
        for row in metric_rows for period, value in row["period_values"].items()
        if period == "2025-09-28" or (qid == "Q_INT_001" and period == "2024-09-29")
    ]
    disclosures = [{**row, "evidence_id": row["id"]} for row in rows]
    result = attach_python_summary(
        {"question_id": qid, "answer": {"disclosures": disclosures, "unconfirmed": gaps}},
        metrics,
    )
    result.pop("answer")
    assert result["summary"]["unresolved_items"] == gaps
    results[qid] = {"registry": registry, "pilot_checks": checks,
                    "passed": registry["fully_answered"] and all(c["passed"] for c in checks),
                    "summary": result["summary"]}
    save("result.json", {"model": model_name, "embedding_calls": 0, "questions": results})
    print(qid, results[qid]["passed"], [(r["requirement_id"], r["llm_evaluation"]["status"])
          for r in registry["requirements"]], checks, flush=True)
