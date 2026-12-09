"""Conservative claim-level compatibility for an isolated Stage 6C experiment."""
from datetime import date
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator


class EvidenceClaim(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    evidence_id: str = Field(min_length=1)
    target_account: str = Field(min_length=1)
    period: str = Field(min_length=1)
    accounting_basis: Literal["ending_balance", "cash_flow_adjustment", "working_capital", "unknown"]
    explicit_claim: bool
    source_quote: str = Field(min_length=1)
    support_level: Literal["supported", "partial", "context", "unresolved"]
    limitations: list[str]

    @field_validator("period")
    @classmethod
    def valid_period(cls, value):
        date.fromisoformat(value)
        return value


def validate_claim(raw, sources, objective, reviewed_claims=()):
    """Deterministic checks validate provenance, never semantic entailment."""
    try:
        claim = EvidenceClaim.model_validate(raw)
    except Exception as exc:
        return {"status": "unresolved", "issues": ["invalid_schema"], "detail": str(exc)}
    source = sources.get(claim.evidence_id)
    issues = []
    if not source:
        return {"status": "unresolved", "issues": ["unknown_evidence_id"]}
    if not source.get("source_url") or not source.get("locator"):
        issues.append("missing_source_location")
    if not source.get("text") or claim.source_quote not in source["text"]:
        issues.append("quote_not_found")
    if source.get("company") != objective["company"]:
        issues.append("company_mismatch")
    if claim.period != objective["period"] or source.get("filing_period") != objective["period"]:
        issues.append("period_mismatch")
    if claim.target_account != objective["target_account"]:
        issues.append("account_mismatch")
    if claim.accounting_basis == "unknown":
        issues.append("accounting_basis_unknown")
    elif claim.accounting_basis != objective["accounting_basis"]:
        issues.append("accounting_basis_mismatch")
    if not claim.explicit_claim:
        issues.append("no_explicit_claim")
    reviewed = claim.model_dump() in reviewed_claims
    if issues:
        status = "unresolved"
    elif claim.support_level == "context":
        status = "context"
    elif claim.support_level == "partial":
        status = "partial"
    elif claim.support_level == "supported" and reviewed:
        status = "supported"
    else:
        status = "unresolved"
        issues.append("semantic_support_requires_review")
    return {"status": status, "issues": issues, "semantic_reviewed": reviewed,
            "evidence_id": claim.evidence_id, "limitations": claim.limitations}


def aggregate(results):
    """A partial claim cannot become supported merely by aggregation."""
    if any(item["status"] == "supported" for item in results):
        status = "supported"
    elif any(item["status"] == "partial" for item in results):
        status = "partial"
    else:
        status = "unresolved"
    return {"status": status, "evidence_ids": [x["evidence_id"] for x in results
            if x.get("status") in {"supported", "partial"}], "review_required": any(
                x.get("status") == "unresolved" for x in results)}
