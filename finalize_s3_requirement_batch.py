import json
from pathlib import Path

root = Path.home() / "Desktop/financial-analysis-agent"
experiment = root / "docs/S3-simplified-mvp/experiments/s3-requirements-2026-12-02"
run = root / "s3-req-live-20261202"
bank = json.loads((root / "docs/S3-simplified-mvp/question-bank-s3-draft.json").read_text(encoding="utf-8"))
batch = json.loads((run / "batch-result.json").read_text(encoding="utf-8"))
detail = {row["question_id"]: row for row in batch["questions"]}
requirements_summary = []
for item in batch["selection"]["questions"]:
    qid = item["question_id"]
    required = bank["questions"][qid]["required_evidence"]
    row = detail.get(qid, {})
    known_ids = {entry["evidence_id"] for entry in row.get("evidence", [])}
    registry = row.get("requirement_evaluation")
    if registry is None:
        unevaluated = [{"requirement_id": requirement["requirement_id"],
                        "status": "not_evaluated",
                        "evidence_ids": [],
                        "reason": "The question classification did not complete, so requirements were not evaluated."}
                       for requirement in required]
        from financial_analysis_agent.agent.experiments.s3_requirements import validate_and_register_requirements
        registry = validate_and_register_requirements(required, unevaluated, known_ids)
    summary = {"question_id": qid, "question": item["question"],
               "signal_ids": item["signal_ids"],
               "evidence_classification": row.get("evidence", []),
               "requirement_evaluation": registry,
               "final_answer_status": "fully_answered" if registry["fully_answered"] else "incomplete_or_not_evaluated",
               "unconfirmed": registry["unconfirmed"],
               "execution_status": row.get("status", "missing")}
    requirements_summary.append(summary)
assert len(requirements_summary) == 11
assert all(
    summary["final_answer_status"] == (
        "fully_answered" if summary["requirement_evaluation"]["fully_answered"]
        else "incomplete_or_not_evaluated"
    ) for summary in requirements_summary
)
result = {"source_run": "s3-full-live-2026-12-02",
          "selected_questions": len(requirements_summary),
          "evaluated_requirements": sum(len(row["requirement_evaluation"]["requirements"]) for row in requirements_summary),
          "llm_evaluated_questions": sum(row["execution_status"] == "classification_complete" for row in requirements_summary),
          "requirement_results": requirements_summary}
(experiment / "requirement-gap-registry-and-final-output.json").write_text(
    json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print("Questions:", result["selected_questions"], "requirements:", result["evaluated_requirements"],
      "LLM evaluations:", result["llm_evaluated_questions"])
