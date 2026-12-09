import pytest
from claim_guard import aggregate, validate_claim


OBJECTIVE = {"company": "TEST", "period": "2025-12-31", "target_account": "inventory",
             "accounting_basis": "ending_balance"}
TEXT = "Inventories increased as the company stocked new stores."
SOURCES = {"e1": {"company": "TEST", "filing_period": "2025-12-31", "source_url": "https://example.test/filing",
                  "locator": "section 1", "text": TEXT}}
BASE = {"evidence_id": "e1", "target_account": "inventory", "period": "2025-12-31",
        "accounting_basis": "ending_balance", "explicit_claim": True, "source_quote": TEXT,
        "support_level": "supported", "limitations": []}


def check(**updates):
    return validate_claim({**BASE, **updates}, SOURCES, OBJECTIVE)


def test_claim_is_not_automatically_semantically_verified():
    result = check()
    assert result["status"] == "unresolved"
    assert "semantic_support_requires_review" in result["issues"]
    assert validate_claim(BASE, SOURCES, OBJECTIVE, [BASE])["status"] == "supported"


def test_partial_does_not_promote():
    item = check(support_level="partial", limitations=["No quantified attribution"])
    assert item["status"] == "partial"
    assert aggregate([item])["status"] == "partial"


@pytest.mark.parametrize("change, issue", [
    ({"evidence_id": "missing"}, "unknown_evidence_id"),
    ({"source_quote": "not in source"}, "quote_not_found"),
    ({"period": "2024-12-31"}, "period_mismatch"),
    ({"target_account": "revenue"}, "account_mismatch"),
    ({"accounting_basis": "unknown"}, "accounting_basis_unknown"),
    ({"accounting_basis": "cash_flow_adjustment"}, "accounting_basis_mismatch"),
    ({"explicit_claim": False}, "no_explicit_claim"),
])
def test_unverified_or_mismatched_claim(change, issue):
    result = check(**change)
    assert result["status"] == "unresolved"
    assert issue in result["issues"]


def test_missing_text_and_location_cannot_pass():
    source = {"e1": {**SOURCES["e1"], "text": "", "locator": ""}}
    result = validate_claim(BASE, source, OBJECTIVE, [BASE])
    assert result["status"] == "unresolved"
    assert {"missing_source_location", "quote_not_found"} <= set(result["issues"])


def test_different_company_and_policy():
    source = {"e1": {**SOURCES["e1"], "company": "OTHER"}}
    assert "company_mismatch" in validate_claim(BASE, source, OBJECTIVE)["issues"]
    assert check(support_level="context")["status"] == "context"
