"""Python validation and gap registry for S3 required-evidence evaluations."""

ALLOWED_STATUSES = {"supported", "partial", "unsupported", "not_evaluated"}


def validate_and_register_requirements(requirements, evaluations, known_evidence_ids,
                                       python_constraints=()):
    """Validate model rows against fixed requirements and preserve every gap."""
    requirement_ids = [row["requirement_id"] for row in requirements]
    issues = []
    if len(requirement_ids) != len(set(requirement_ids)):
        issues.append({"type": "duplicate_requirement_id"})
    expected = set(requirement_ids)
    received = {}
    for row in evaluations:
        requirement_id = row.get("requirement_id")
        if requirement_id not in expected:
            issues.append({"type": "unknown_requirement_id", "requirement_id": requirement_id})
            continue
        if requirement_id in received:
            issues.append({"type": "duplicate_evaluation", "requirement_id": requirement_id})
            continue
        received[requirement_id] = dict(row)

    validated = []
    gaps = []
    for requirement in requirements:
        rid = requirement["requirement_id"]
        row = received.get(rid)
        errors = []
        if row is None:
            row = {"requirement_id": rid, "status": "not_evaluated",
                   "evidence_ids": [], "reason": "No evaluation was returned."}
            errors.append("missing_evaluation")
        status = row.get("status")
        if status not in ALLOWED_STATUSES:
            errors.append("invalid_status")
            row["status"] = "not_evaluated"
        ids = row.get("evidence_ids")
        if not isinstance(ids, list) or len(ids) != len(set(ids)):
            errors.append("invalid_or_duplicate_evidence_ids")
            ids = []
        invalid_ids = [evidence_id for evidence_id in ids if evidence_id not in known_evidence_ids]
        if invalid_ids:
            errors.append("unknown_evidence_id")
            ids = [evidence_id for evidence_id in ids if evidence_id in known_evidence_ids]
            row["status"] = "not_evaluated"
        if row["status"] == "supported" and not ids:
            errors.append("supported_without_evidence")
            row["status"] = "not_evaluated"
        if not isinstance(row.get("reason"), str) or not row["reason"].strip():
            errors.append("missing_reason")
            row["reason"] = "Evaluation reason was not supplied."
        row["evidence_ids"] = ids
        result = {"requirement_id": rid, "description": requirement["description"],
                  "llm_evaluation": {"status": row["status"], "evidence_ids": ids,
                                     "reason": row["reason"]},
                  "python_validation": {"valid": not errors, "issues": errors}}
        validated.append(result)
        if row["status"] != "supported" or errors:
            gaps.append({"requirement_id": rid, "description": requirement["description"],
                         "status": row["status"], "reason": row["reason"],
                         "python_issues": errors})
        if errors:
            issues.extend({"requirement_id": rid, "type": error} for error in errors)

    constraints = [dict(item) for item in python_constraints]
    for item in constraints:
        if item.get("status") != "supported":
            gaps.append({"type": "python_constraint", **item})
    fully_answered = bool(requirements) and not gaps and all(
        row["llm_evaluation"]["status"] == "supported" and row["python_validation"]["valid"]
        for row in validated
    )
    return {"requirements": validated, "python_constraints": constraints,
            "fully_answered": fully_answered, "unconfirmed": gaps,
            "validation_issues": issues}


def not_evaluated_result(requirements, reason):
    rows = [{"requirement_id": row["requirement_id"], "status": "not_evaluated",
             "evidence_ids": [], "reason": reason} for row in requirements]
    return validate_and_register_requirements(requirements, rows, set())
