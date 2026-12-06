"""Offline replay with source-reviewed accounting scope, no model calls."""
import json
from pathlib import Path


def inventory_basis(row):
    values = list(row["values"].values())
    if (row["status"] == "Verified" and row["statement"] == "balance" and values
            and all(x["concept"] == "us-gaap:InventoryNet" and x["period_type"] == "instant"
                    for x in values)):
        return "ending_inventory"
    return "unknown"


def guard(link, source, review, required_basis="ending_inventory"):
    """Consume independent quote-level review. A model role cannot approve itself."""
    if (not source.get("source_url") or link["evidence_id"] != source["id"]
            or not link["source_quote"].strip() or link["source_quote"] not in source["text"]):
        return {"status": "unresolved", "reason": "Invalid quotation or provenance", "gap_open": True}
    if not review or any(review[k] != link[k] for k in ("evidence_id", "source_quote")):
        return {"status": "unresolved", "reason": "Source basis needs review", "gap_open": True}
    basis = review["basis"]
    if not review["period_matches"] or basis == "unknown":
        return {"status": "unresolved", "reason": "Unconfirmed or mismatched period or basis", "gap_open": True}
    if basis == "inventory_policy":
        status = "context"
    elif basis == required_basis and review["maximum_support"] == "direct" and link["role"] == "direct":
        status = "supported"
    elif basis in {required_basis, "grouped_balance_sheet_driver"} and review["maximum_support"] == "partial":
        status = "partial"
    elif basis != required_basis and basis != "grouped_balance_sheet_driver":
        status = "incompatible"
    else:
        status = "unresolved"
    return {"status": status, "gap_open": status != "supported",
            "supporting_ids": [source["id"]] if status in {"partial", "supported"} else [],
            "reason": review["reason"]}


def main():
    ex = Path.home() / "Desktop/financial-analysis-agent/docs/S3-simplified-mvp/experiments"
    numeric = json.loads((ex / "stage7-costco-holdout/result.json").read_text(encoding="utf8"))
    balances = []
    for ticker in ("WMT", "COST"):
        rows = numeric["companies"][ticker]["company_facts"]["requirements"]["Q_INV_001"]["R1"]["rows"]
        row, = rows
        kind = inventory_basis(row)
        assert kind == "ending_inventory"
        balances.append({"ticker": ticker, "original_label": row["label"], "basis": kind, "row": row})
    fixtures = [
        ("walmart_working_capital", "grouped_balance_sheet_driver", "partial", "partial",
         "Inventories and receivables are grouped and linked to sales growth, partly offsetting the deficit increase. No separate attribution."),
        ("starbucks_cash_flow", "operating_cash_flow_movement", "none", "incompatible",
         "Inventory movement explains operating cash flow, not the ending inventory balance."),
        ("starbucks_policy", "inventory_policy", "none", "context",
         "The disclosure describes measurement and reserves, not a period-specific driver."),
    ]
    examples = []
    for name, basis, maximum, expected, reason in fixtures:
        path = ex / "stage6c-requirement-evidence/prompt-retest" / f"{name}.json"
        record = json.loads(path.read_text(encoding="utf8"))
        links = record["R2"]["links_by_index"]["1"]
        for link in links:
            reviewed = {k: link[k] for k in ("evidence_id", "source_quote")}
            reviewed.update(basis=basis, period_matches=True, maximum_support=maximum, reason=reason)
            result = guard(link, record["source"], reviewed)
            assert result["status"] == expected
            assert result["gap_open"]
            assert guard(link, record["source"], None)["status"] == "unresolved"
            assert guard(link, record["source"], {**reviewed, "period_matches": False})["status"] == "unresolved"
            assert guard({**link, "source_quote": "fabricated quotation"}, record["source"], reviewed)["status"] == "unresolved"
            examples.append({"case": name, "input_artifact": path.name, "source": record["source"],
                             "saved_model_link": link, "provisional_source_review": reviewed, "result": result})
    out = {"verified_numeric_rows": balances, "reviewed_links": examples, "new_model_calls": 0,
           "review_type": "Source-adjudicated fixture replay, not automated semantic validation"}
    Path(__file__).with_name("result.json").write_text(json.dumps(out, indent=2), encoding="utf8")
    print(f"{len(balances)} numeric names mapped; {len(examples)} quote decisions verified; missing review, incorrect period and invalid quotation checks passed")


if __name__ == "__main__":
    main()
