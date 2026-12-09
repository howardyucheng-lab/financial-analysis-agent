# Derived verbatim from docs/S3-simplified-mvp/experiments/s3-stage6c-integration/stage6c_adapter.py by
# experiments/s3-components-refactor/derive.py. Dropped: __main__, main.
"""Stage 6C adapter and offline merger regression."""
import argparse
import json
import sys
from decimal import Decimal
from pathlib import Path

from financial_analysis_agent.agent.experiments.s3_summary import build_final_summary

from .table_merge import merge


def adapt(company, question_id):
    requirement = company["requirements"][question_id]["R1"]
    filing = company["filing"]
    evidence, gaps = [], list(requirement["issues"])
    for row in requirement["rows"]:
        if row["status"] != "Verified":
            gaps.append(row["reason"])
            continue
        if not row["evidence_id"].startswith(filing["accession"] + "-") or not row["values"]:
            raise ValueError("Verified row missing matching filing provenance")
        for end, fact in row["values"].items():
            if fact["period_end"] != end or fact["dimensions"] or (
                fact["citation"].split("#")[0] != filing["source_url"]
            ) or not fact["context_id"]:
                raise ValueError("Verified fact has inconsistent provenance")
        evidence.append({**filing, **row, "question_id": question_id, "requirement": "R1", "unit": "USD"})
    return evidence, list(dict.fromkeys(gaps))


def numeric_summary(rows, selected, gaps, derived):
    rows = [row for row in rows if row["evidence_id"] in selected]
    metrics = []
    for row in rows:
        eid = row["evidence_id"]
        for end, fact in row["values"].items():
            metrics.append({"metric_id": f"{eid}:{end}", "label": row["label"],
                            "value": fact["usd"], "period": end, "unit": "USD",
                            "period_start": fact["period_start"],
                            "accounting_basis": row["section"] or row["statement"],
                            "evidence_ids": [eid], "source_urls": [fact["citation"]]})
        if row["metric"] in {"ocf", "revenue", "inventory"} and len(row["values"]) == 2:
            prior, current = sorted(row["values"])
            a, b = (Decimal(row["values"][end]["usd"]) for end in (prior, current))
            if a > 0:
                metrics.append({"metric_id": f"{eid}:yoy", "label": row["label"] + " YoY",
                                "value": str((b-a)/a*100), "unit": "%", "period": [prior, current],
                                "evidence_ids": [eid],
                                "source_urls": [row["values"][end]["citation"] for end in (prior,current)]})
    if derived and {row["metric"] for row in rows} >= {"revenue", "operating_income"}:
        inputs = [row for row in rows if row["metric"] in {"revenue", "operating_income"}]
        for key, value in derived.items():
            is_change = key == "percentage_point_change"
            metrics.append({"metric_id": f"operating-margin:{key}", "label": "Operating margin change" if is_change else "Operating margin",
                            "value": value if is_change else str(Decimal(value)*100),
                            "unit": "percentage points" if is_change else "%",
                            "period": sorted(inputs[0]["values"]) if is_change else key,
                            "evidence_ids": [row["evidence_id"] for row in inputs],
                            "source_urls": [fact["citation"] for row in inputs for end, fact in row["values"].items()
                                            if is_change or end == key]})
    return build_final_summary(metrics, [], rows, gaps)
