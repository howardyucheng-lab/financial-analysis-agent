from financial_analysis_agent.agent.experiments.s3_requirements import (
    not_evaluated_result, validate_and_register_requirements,
)


def reqs():
    return [{"requirement_id":"R1","description":"Use evidence for the correct period."},
            {"requirement_id":"R2","description":"Explain the reported change."}]


def test_missing_evaluation_is_not_evaluated_and_blocks_completion():
    result=validate_and_register_requirements(reqs(),[
        {"requirement_id":"R1","status":"supported","evidence_ids":["p1"],"reason":"Period shown."}
    ],{"p1"})
    assert result["fully_answered"] is False
    assert result["requirements"][1]["llm_evaluation"]["status"]=="not_evaluated"
    assert result["unconfirmed"][0]["requirement_id"]=="R2"


def test_invalid_state_and_ids_are_reported_and_downgraded():
    result=validate_and_register_requirements(reqs(),[
        {"requirement_id":"R1","status":"supported","evidence_ids":["unknown"],"reason":"Claim."},
        {"requirement_id":"R2","status":"made_up","evidence_ids":[],"reason":""},
        {"requirement_id":"R2","status":"partial","evidence_ids":[],"reason":"Duplicate."},
        {"requirement_id":"R9","status":"supported","evidence_ids":["p1"],"reason":"Unknown requirement."},
    ],{"p1"})
    assert result["fully_answered"] is False
    assert result["validation_issues"]
    assert all(row["llm_evaluation"]["status"]!="supported" for row in result["requirements"])


def test_python_scope_constraint_cannot_be_overridden_by_supported_llm():
    result=validate_and_register_requirements(reqs(),[
        {"requirement_id":rid,"status":"supported","evidence_ids":["p1"],"reason":"Model says support."}
        for rid in ("R1","R2")
    ],{"p1"},python_constraints=[{"constraint_id":"C1","status":"scope_mismatch",
                                "reason":"Cash flow adjustment is not balance change."}])
    assert result["fully_answered"] is False
    assert result["unconfirmed"][-1]["type"]=="python_constraint"


def test_unavailable_cache_does_not_invent_llm_results():
    result=not_evaluated_result(reqs(),"No saved requirement-level evaluation for this run.")
    assert not result["fully_answered"]
    assert all(row["llm_evaluation"]["status"]=="not_evaluated" for row in result["requirements"])
