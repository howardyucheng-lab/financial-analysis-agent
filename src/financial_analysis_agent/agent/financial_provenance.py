"""Traceable financial values and a deterministic two-period calculation."""

from dataclasses import asdict
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import json

from financial_analysis_agent.ingestion import FinancialFact


def structured_fact(fact: FinancialFact) -> dict:
    """Preserve the selected XBRL fact and identify its exact filing context."""
    record = asdict(fact)
    encoded = json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    record["fact_id"] = "xbrl:" + sha256(encoded.encode("utf-8")).hexdigest()
    record["type"] = "structured"
    record["verification_status"] = "source_selected"
    return record


def disclosed_fact(*, value: str, unit: str, period: str, description: str,
                   ticker: str, passage_id: str, source_url: str, excerpt: str) -> dict:
    """Register a candidate extracted from a document, pending human verification."""
    for field in (value, unit, period, description, ticker, passage_id, source_url, excerpt):
        if not isinstance(field, str) or not field.strip():
            raise ValueError("All disclosed fact fields must be nonempty strings.")
    try:
        amount = Decimal(value)
    except InvalidOperation as error:
        raise ValueError("The disclosed amount must be a decimal string.") from error
    if not amount.is_finite():
        raise ValueError("The disclosed amount must be finite.")
    record = {
        "type": "disclosed",
        "value": value,
        "unit": unit,
        "period": period,
        "description": description,
        "ticker": ticker,
        "source_passage_id": passage_id,
        "source_url": source_url,
        "source_excerpt": excerpt,
        "verification_status": "pending_review",
    }
    encoded = json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    record["fact_id"] = "disclosed:" + sha256(encoded.encode("utf-8")).hexdigest()
    return record


def calculate_change(previous: dict, current: dict) -> dict:
    """Calculate current minus previous for two compatible structured facts."""
    if any(row.get("type") != "structured" for row in (previous, current)):
        raise ValueError("A two-period change requires structured facts.")
    for key in ("ticker", "name", "unit"):
        if previous.get(key) != current.get(key) or not previous.get(key):
            raise ValueError(f"Facts must share the same {key}.")
    if previous["fiscal_year"] >= current["fiscal_year"]:
        raise ValueError("Previous fiscal year must be before current fiscal year.")
    if previous["period_start"] is None or current["period_start"] is None:
        raise ValueError("Flow facts must have both period start dates.")
    from datetime import date
    for row in (previous, current):
        start = date.fromisoformat(row["period_start"])
        end = date.fromisoformat(row["period_end"])
        if not 350 <= (end - start).days + 1 <= 380:
            raise ValueError("Only comparable annual flow periods are supported.")
    if previous["period_end"] >= current["period_start"]:
        raise ValueError("Financial periods must not overlap.")
    a = Decimal(str(previous["value"]))
    b = Decimal(str(current["value"]))
    if not a.is_finite() or not b.is_finite():
        raise ValueError("Financial values must be finite.")
    result = {
        "type": "derived",
        "metric": current["name"],
        "ticker": current["ticker"],
        "unit": current["unit"],
        "formula": "current - previous",
        "input_fact_ids": [previous["fact_id"], current["fact_id"]],
        "previous_period": [previous["period_start"], previous["period_end"]],
        "current_period": [current["period_start"], current["period_end"]],
        "value": str(b - a),
    }
    encoded = json.dumps(result, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    result["fact_id"] = "derived:" + sha256(encoded.encode("utf-8")).hexdigest()
    return result
