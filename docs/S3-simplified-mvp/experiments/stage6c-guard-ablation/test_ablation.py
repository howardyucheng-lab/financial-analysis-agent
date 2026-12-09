from pathlib import Path
from ablation import load_old_functions, replay


OLD = Path.home() / "Desktop/financial-analysis-agent/docs/S3-simplified-mvp/experiments/s3-stage6c-integration/final/stage6c_final.py"
REQUIREMENTS = [{"requirement_id": "R2", "description": "Explain the change in ending inventory"}]
SOURCE = {"id": "x-1", "ticker": "X", "accession": "x", "text": "working capital and inventory",
          "source_url": "https://example.test/source", "locator": "paragraph"}
EXPECTED = {"ticker": "X", "accession": "x"}


def test_partial_retains_reference_but_old_guard_removes_it():
    evaluations = [{"requirement_id": "R2", "status": "partial", "evidence_ids": ["x-1"], "reason": "Only part is disclosed."}]
    result = replay(REQUIREMENTS, evaluations, {"x-1": SOURCE}, EXPECTED, load_old_functions(OLD))
    assert result["A"]["requirements"][0]["llm_evaluation"]["evidence_ids"] == []
    assert result["B"]["requirements"][0]["llm_evaluation"]["evidence_ids"] == ["x-1"]
    assert result["C"]["requirements"][0]["llm_evaluation"]["status"] == "partial"
    assert not result["C"]["fully_answered"]


def test_supported_is_not_approved_without_independent_review():
    evaluations = [{"requirement_id": "R2", "status": "supported", "evidence_ids": ["x-1"], "reason": "Model says yes."}]
    result = replay(REQUIREMENTS, evaluations, {"x-1": SOURCE}, EXPECTED, load_old_functions(OLD))
    assert result["B"]["fully_answered"]
    assert not result["C"]["fully_answered"]
    assert result["C"]["unconfirmed"][-1]["status"] == "not_verifiable"


def test_invalid_evidence_and_source_conflicts_fail_closed():
    evaluations = [{"requirement_id": "R2", "status": "supported", "evidence_ids": ["wrong"], "reason": "Model says yes."}]
    result = replay(REQUIREMENTS, evaluations, {"x-1": SOURCE}, EXPECTED, load_old_functions(OLD))
    assert not result["B"]["fully_answered"]
    evaluations[0]["evidence_ids"] = ["x-1"]
    result = replay(REQUIREMENTS, evaluations, {"x-1": {**SOURCE, "ticker": "Y"}}, EXPECTED, load_old_functions(OLD))
    assert "ticker_conflict" in result["source_checks"]["x-1"]
    assert not result["C"]["fully_answered"]
