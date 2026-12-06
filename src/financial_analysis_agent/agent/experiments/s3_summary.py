"""Deterministic S3 numeric discrepancy classification and summary assembly."""

from decimal import Decimal, InvalidOperation


DISCREPANCY_CLASSES = {
    "consistent", "rounding_difference", "scope_mismatch",
    "unexplained_difference", "insufficient_metadata",
}


def classify_numeric_discrepancy(metric, disclosure):
    """Compare only metadata-qualified values. Missing semantics stay unconfirmed."""
    required_metric = ("value", "unit", "period", "accounting_basis", "source_fact_ids")
    required_disclosure = ("value", "unit", "period", "accounting_basis",
                           "evidence_id", "source_url", "precision")
    if any(key not in metric or metric[key] in (None, "", []) for key in required_metric):
        return {"classification": "insufficient_metadata", "unconfirmed": True,
                "reason": "Python metric lacks comparison metadata."}
    if any(key not in disclosure or disclosure[key] in (None, "", []) for key in required_disclosure):
        return {"classification": "insufficient_metadata", "unconfirmed": True,
                "reason": "Disclosure lacks verified value, period, unit, basis, source, or precision metadata."}
    if metric["period"] != disclosure["period"] or metric["unit"] != disclosure["unit"] or metric["accounting_basis"] != disclosure["accounting_basis"]:
        return {"classification": "scope_mismatch", "unconfirmed": True,
                "reason": "Period, unit, or accounting basis differs. Present the values separately."}
    try:
        python_value = Decimal(str(metric["value"]))
        disclosed_value = Decimal(str(disclosure["value"]))
        precision = Decimal(str(disclosure["precision"]))
        if not all(value.is_finite() for value in (python_value, disclosed_value, precision)) or precision <= 0:
            raise InvalidOperation
    except (InvalidOperation, ValueError):
        return {"classification": "insufficient_metadata", "unconfirmed": True,
                "reason": "Values or disclosure precision are not valid finite decimals."}
    difference = abs(python_value - disclosed_value)
    if difference == 0:
        classification = "consistent"
    elif difference <= precision / 2:
        classification = "rounding_difference"
    else:
        classification = "unexplained_difference"
    return {"classification": classification,
            "unconfirmed": classification == "unexplained_difference",
            "python_value": str(python_value), "disclosed_value": str(disclosed_value),
            "absolute_difference": str(difference), "disclosure_precision": str(precision),
            "metric_id": metric["metric_id"], "evidence_id": disclosure["evidence_id"],
            "reason": "Compared verified values with matching period, unit, and accounting basis."}


def build_final_summary(metrics, explanations, disclosures, unresolved_items, numeric_disclosures=()):
    metric_by_id = {metric["metric_id"]: metric for metric in metrics}
    disclosure_by_id = {item["evidence_id"]: item for item in disclosures}
    if len(metric_by_id) != len(metrics):
        raise ValueError("Duplicate metric_id")
    assembled = []
    used_evidence = set()
    for metric in metrics:
        cited = metric.get("evidence_ids", [])
        if not set(cited) <= disclosure_by_id.keys():
            raise ValueError(f"Metric cites an unknown evidence_id: {metric['metric_id']}")
        assembled.append({
            "kind": "financial_metric",
            **metric,
        })
        used_evidence.update(cited)
    for explanation in explanations:
        evidence_id = explanation["evidence_id"]
        if evidence_id not in disclosure_by_id:
            raise ValueError(f"Explanation cites an unknown evidence_id: {evidence_id}")
        source = disclosure_by_id[evidence_id]
        if explanation.get("source_url") != source.get("source_url"):
            raise ValueError("Explanation source_url does not match its evidence")
        assembled.append({
            "kind": "management_disclosure",
            **explanation,
            "relevance": source.get("relevance"),
            "reason": source.get("reason"),
            "limitation": source.get("limitation", ""),
        })
        used_evidence.add(evidence_id)
    discrepancies = []
    for comparison in numeric_disclosures:
        metric = metric_by_id.get(comparison.get("metric_id"))
        if metric is None:
            raise ValueError(f"Unknown metric_id in disclosure comparison: {comparison.get('metric_id')}")
        result = classify_numeric_discrepancy(metric, comparison)
        discrepancies.append(result)
        if result["unconfirmed"]:
            unresolved_items = [*unresolved_items, result["reason"]]
    return {
        "items": assembled,
        "unresolved_items": list(unresolved_items),
        "used_evidence_ids": sorted(used_evidence),
        "numeric_discrepancies": discrepancies,
    }


def attach_python_summary(question_result, metrics, explanations=()):
    """Attach deterministic financial output and reviewed disclosures to one result."""
    answer = question_result.get("answer", {})
    summary = build_final_summary(
        metrics,
        explanations,
        answer.get("disclosures", []),
        answer.get("unconfirmed", []),
    )
    return {**question_result, "summary": summary}
