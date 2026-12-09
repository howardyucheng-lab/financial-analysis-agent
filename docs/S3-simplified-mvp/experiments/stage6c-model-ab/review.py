"""Compare saved evaluator outputs and replay the same source-review guard."""
import json
import statistics
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
experiments = Path(sys.argv[1]) if len(sys.argv) > 1 else here.parent
sys.path.insert(0, str(experiments / "stage6c-source-basis-replay"))
from replay import guard

cases = {
    "walmart_working_capital": ("ending_inventory", "grouped_balance_sheet_driver", "partial", "partial", "partial",
        "Sales growth and the offset direction are explicit, but inventories and receivables are grouped."),
    "starbucks_cash_flow": ("ending_inventory", "operating_cash_flow_movement", "none", "incompatible", "unsupported",
        "Cash-flow movement is disclosed without a bridge to the ending balance."),
    "starbucks_policy": ("ending_inventory", "inventory_policy", "none", "context", "unsupported",
        "Policy and reserves do not explain the change in the total ending balance."),
    "same_passage_ocf": ("operating_cash_flow_movement", "operating_cash_flow_movement", "direct", "direct", "supported",
        "The explanation includes both drivers and both offsets."),
    "costco_net_sales": ("net_sales", "net_sales", "direct", "direct", "supported",
        "Comparable sales and new warehouses explain the increase, with frequency and ticket detail."),
}
rates = {"A": (0.75, 4.50), "B": (2, 10)}

def read(folder, name):
    return json.loads((folder / f"{name}.json").read_text(encoding="utf8"))

def main():
    rows = {}
    for name, (target, basis, maximum, expected_role, expected_status, reason) in cases.items():
        a = read(experiments / "stage6c-span-test", name)
        b = read(here, name)
        for key in ("payload", "prompt", "id_by_index", "source"):
            assert a[key] == b[key], (name, key)
        rows[name] = {}
        for arm, record in (("A", a), ("B", b)):
            assert not record.get("error")
            link, = record["parsed"]["links"]
            requirement, = record["parsed"]["requirement_evaluations"]
            source = record["source"]
            assert link["evidence_index"] == 1 and source["id"] in record["id_by_index"].values()
            candidate = {**link, "evidence_id": source["id"]}
            review = {"evidence_id": source["id"], "source_quote": link["source_quote"],
                      "basis": basis, "period_matches": True, "maximum_support": maximum, "reason": reason}
            judged = guard(candidate, source, review, target)
            usage = record["usage"]
            input_rate, output_rate = rates[arm]
            rows[name][arm] = {
                "model": record["metadata"]["model_name"], "basis": link["source_basis"],
                "basis_match": link["source_basis"] == basis, "role": link["role"],
                "role_match": link["role"] == expected_role, "requirement": requirement,
                "status_and_citation_match": requirement["status"] == expected_status
                    and requirement["evidence_indices"] == ([] if expected_status == "unsupported" else [1]),
                "quote": link["source_quote"], "verbatim": bool(link["source_quote"]) and link["source_quote"] in source["text"],
                "review": review, "guard_with_review": judged,
                "guard_without_review": guard(candidate, source, None, target),
                "usage": usage, "seconds": record["seconds"],
                "estimated_usd": (usage["input_tokens"] * input_rate + usage["output_tokens"] * output_rate) / 1_000_000,
            }
    totals = {}
    for arm in rates:
        samples = [row[arm] for row in rows.values()]
        totals[arm] = {key: sum(sample[key] for sample in samples)
                       for key in ("basis_match", "role_match", "status_and_citation_match", "verbatim", "estimated_usd")}
        for key in ("input_tokens", "output_tokens", "total_tokens"):
            totals[arm][key] = sum(sample["usage"][key] for sample in samples)
        totals[arm]["reasoning_tokens_reported"] = sum(
            sample["usage"]["output_token_details"]["reasoning"] for sample in samples)
        totals[arm]["median_seconds"] = statistics.median(sample["seconds"] for sample in samples)
    report = {"review_status": "provisional source review", "cases": rows, "totals": totals}
    (here / "comparison.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")
    print(json.dumps(totals, indent=2))

if __name__ == "__main__":
    main()
