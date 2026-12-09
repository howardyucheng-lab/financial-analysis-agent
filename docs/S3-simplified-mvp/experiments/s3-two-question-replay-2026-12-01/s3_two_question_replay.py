"""Replay saved S3 evidence and review decisions through the shared answer builder."""

import json
from pathlib import Path

root = Path.home() / "Desktop/financial-analysis-agent"
experiments = root / "docs/S3-simplified-mvp/experiments"
notebook = root / "notebooks/agent_development/57_s3_qinv_direct_evidence.ipynb"
cells = json.loads(notebook.read_text(encoding="utf-8"))["cells"]
helpers = {}
exec("".join(cells[5]["source"]).split("if RUN_LIVE:", 1)[0], helpers)

def replay(question_id, saved_path, result_key=None):
    saved = json.loads((experiments / saved_path).read_text(encoding="utf-8"))
    if result_key:
        saved = saved[result_key]
    disclosures = saved["disclosures"]
    sources = {row["evidence_id"]: row for row in disclosures}
    answer = helpers["build_answer"](
        saved["financial_context"], list(sources), sources, disclosures,
        saved["unconfirmed"], saved["reviewed_explanations"],
    )
    assert answer == saved, question_id
    status = "gap_retained" if answer["unconfirmed"] else "reviewed_explanation_available"
    return {"question_id": question_id, "status": status, "source_artifact": saved_path, "answer": answer}

items = [
    replay("Q_INV_001", "qinv-topic-first-2026-12-01/03_answer.json"),
    replay("Q_REV_001", "qrev-cross-question-2026-12-01/10_reviewed_answer_replay.json",
           "consolidated_reviewed"),
]
inventory, revenue = [row["answer"] for row in items]
assert inventory["unconfirmed"] and not inventory["reviewed_explanations"]
assert not revenue["unconfirmed"] and len(revenue["reviewed_explanations"]) == 1
assert next(iter(revenue["reviewed_explanations"])).endswith("-p0407")
assert any(row["evidence_id"].endswith("-p0437") for row in revenue["disclosures"])
assert not ({row["evidence_id"] for row in inventory["disclosures"]}
            & {row["evidence_id"] for row in revenue["disclosures"]})
with Path("two-question-result.json").open("x", encoding="utf-8") as output:
    json.dump({"mode": "offline_replay", "api_calls": 0, "items": items}, output, indent=2)
print([(row["question_id"], row["status"]) for row in items])
