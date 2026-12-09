"""Replay the two revenue review scenarios without API calls."""

import json
from pathlib import Path

folder = Path(__file__).resolve().parent
root = Path.home() / "Desktop" / "financial-analysis-agent"
experiment = root / "docs/S3-simplified-mvp/experiments/qrev-cross-question-2026-12-01"
notebook = root / "notebooks/agent_development/57_s3_qinv_direct_evidence.ipynb"

def read(name):
    return json.loads((experiment / name).read_text(encoding="utf-8"))

cells = json.loads(notebook.read_text(encoding="utf-8"))["cells"]
helpers = {}
exec("".join(cells[5]["source"]).split("if RUN_LIVE:", 1)[0], helpers)
build_answer = helpers["build_answer"]

original = read("07_revenue_answer.json")
review = read("09_source_review.json")
sources = {row["evidence_id"]: row for row in original["disclosures"]}
consolidated_id = review["consolidated_explanation_id"]
segment_id = next(key for key in sources if key.endswith("-p0437"))
assert sources[consolidated_id]["source_url"] == review["source_url"]
assert sources[consolidated_id]["text"].startswith("Total net revenues increased")
assert sources[segment_id]["text"].startswith("International total net revenues")

def replay(ids):
    explanations = {}
    if consolidated_id in ids:
        explanations[consolidated_id] = review["company_explanation"]
    gaps = [] if explanations else ["The consolidated FY2025 revenue change remains unexplained by the supplied segment evidence."]
    result = build_answer(
        original["financial_context"], ids, sources, list(sources.values()), gaps, explanations
    )
    for disclosure in result["disclosures"]:
        source = sources[disclosure["evidence_id"]]
        for field in ("text", "source_url", "relevance", "reason", "limitation"):
            assert disclosure[field] == source[field], field
    return result

consolidated = replay([consolidated_id, segment_id])
segment_only = replay([segment_id])
assert consolidated["reviewed_explanations"] == {consolidated_id: review["company_explanation"]}
assert not consolidated["unconfirmed"]
assert not segment_only["reviewed_explanations"] and segment_only["unconfirmed"]
result = {"consolidated_reviewed": consolidated, "segment_only": segment_only,
          "review_origin": review["status"], "api_calls": 0}
with (folder / "10_reviewed_answer_replay.json").open("x", encoding="utf-8") as output:
    json.dump(result, output, ensure_ascii=False, indent=2)
print("Both cases passed; zero API calls.")
