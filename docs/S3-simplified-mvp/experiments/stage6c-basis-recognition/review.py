"""Apply the unchanged Guard after independent review of the emitted quotes."""
import json
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
experiments = Path.home() / "Desktop/financial-analysis-agent/docs/S3-simplified-mvp/experiments"
sys.path.insert(0, str(experiments / "stage6c-source-basis-replay"))
from replay import guard

# Source review of the exact emitted spans, separate from the blind model prompt.
# Full-passage judgment is recorded separately from the adequacy of each short quote.
REVIEWS = {
    "walmart_working_capital": ("ending_inventory", "partial", "grouped_balance_sheet_driver", [
        ("none", "The quote captures the deficit offset but drops the sales-growth factor.")]),
    "starbucks_cash_flow": ("ending_inventory", "incompatible", "operating_cash_flow_movement", [
        ("none", "Operating cash flow adjustment does not establish ending inventory causation.")]),
    "starbucks_policy": ("ending_inventory", "context", "inventory_policy", [
        ("none", "Inventory measurement policy says nothing about causes of the period change.")]),
    "same_passage_ocf": ("operating_cash_flow_movement", "direct", "operating_cash_flow_movement", [
        ("partial", "One genuine cash flow driver, other drivers and offsets omitted."),
        ("none", "The offset introducer contains no factor."),
        ("partial", "This amount is an additional stated cash flow driver, not the full explanation.")]),
    "costco_net_sales": ("net_sales", "direct", "net_sales", [
        ("none", "The sales increase alone provides no cause."),
        ("partial", "Comparable sales explain one component of the overall increase."),
        ("partial", "Frequency and average ticket are subdrivers of comparable sales."),
        ("partial", "Sales at new warehouses explain the remaining increase.")]),
}

def main():
    rows = {}
    totals = {"calls": 0, "total_tokens": 0, "input_tokens": 0, "output_tokens": 0}
    for name, (required, role, basis, approvals) in REVIEWS.items():
        raw = json.loads((here / (name + ".json")).read_text(encoding="utf8"))
        assert not raw.get("error")
        model = raw["parsed"]
        source = raw["source"]
        results = []
        for link, (maximum, reason) in zip(model["links"], approvals, strict=True):
            assert link["source_quote"] in source["text"]
            candidate = {**link, "evidence_id": source["id"]}
            independent = {"evidence_id": source["id"], "source_quote": link["source_quote"],
                           "basis": basis, "period_matches": True,
                           "maximum_support": maximum, "reason": reason}
            results.append({"model_link": candidate, "source_review": independent,
                            "verbatim": True, "without_review": guard(candidate, source, None, required),
                            "with_review": guard(candidate, source, independent, required)})
        assessment, = model["requirement_evaluations"]
        totals["calls"] += 1
        for key in ("total_tokens", "input_tokens", "output_tokens"):
            totals[key] += raw["usage"][key]
        rows[name] = {"required_basis": required, "reviewed_full_passage_role": role,
                      "model_assessment": assessment,
                      "inconsistent_unsupported_citation": assessment["status"] == "unsupported"
                                                          and bool(assessment["evidence_indices"]),
                      "links": results, "raw_file": name + ".json"}
    stats = {"schema_passed": len(rows),
             "basis_passed": sum(all(x["model_link"]["source_basis"] == x["source_review"]["basis"]
                                     for x in r["links"]) for r in rows.values()),
             "verbatim_quotes": sum(len(r["links"]) for r in rows.values())}
    (here / "comparison.json").write_text(json.dumps({"statistics": stats, "usage": totals, "cases": rows,
         "review_status": "Independent of model output labels; adjudicated by the same assistant against source, provisional"},
         indent=2), encoding="utf8")
    print(stats, totals)


if __name__ == "__main__":
    main()
