"""Review the saved A/B span outputs using the unchanged source guard."""
import json
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
experiments = Path.home() / "Desktop/financial-analysis-agent/docs/S3-simplified-mvp/experiments"
base = experiments / "stage6c-span-test"
sys.path.insert(0, str(experiments / "stage6c-source-basis-replay"))
from replay import guard

# Provisional source judgments for this run's emitted B spans.
reviews = {
    "walmart_working_capital": ("ending_inventory", "grouped_balance_sheet_driver", "partial",
        "Sales growth and the partial offset direction are explicit. Inventories are grouped with receivables."),
    "starbucks_cash_flow": ("ending_inventory", "operating_cash_flow_movement", "none",
        "The paragraph discusses a cash-flow movement, without an ending balance bridge."),
    "starbucks_policy": ("ending_inventory", "inventory_policy", "none",
        "Measurement and reserves are background, with no ending balance cause."),
    "same_passage_ocf": ("operating_cash_flow_movement", "operating_cash_flow_movement", "direct",
        "The continuous span identifies both periods, lower net earnings and increased inventory, and both stated offsets."),
    "costco_net_sales": ("net_sales", "net_sales", "direct",
        "The span includes comparable sales, shopping frequency, ticket size and new warehouse sales."),
}

def read(p):
    return json.loads(p.read_text(encoding="utf8"))

def main():
    prior = read(base / "comparison.json")["cases"]
    totals = {"A": 0, "B": 0}
    results = {}
    for name, (target, basis, maximum, reason) in reviews.items():
        a = read(base / f"{name}.json")
        b = read(here / f"{name}.json")
        assert a["id_by_index"] == b["id_by_index"]
        assert all(a["payload"][k] == b["payload"][k] for k in ("question", "required_evidence"))
        assert a["payload"]["passages"][0]["text"] == b["source"]["text"]
        assert a["payload"]["passages"][0]["section"] == b["payload"]["passages"][0]["section"]
        assert "".join(x["text"] for x in b["payload"]["passages"][0]["sentences"]) == b["source"]["text"]
        assert a["metadata"]["model_name"] == b["metadata"]["model_name"]
        assert not b.get("error")
        src = b["source"]
        link, = b["parsed"]["links"]
        candidate = {**link, "evidence_id": src["id"]}
        adjudication = {"evidence_id": src["id"], "source_quote": link["source_quote"],
                        "basis": basis, "period_matches": True, "maximum_support": maximum, "reason": reason}
        judged = guard(candidate, src, adjudication, target)
        assessment, = b["parsed"]["requirement_evaluations"]
        results[name] = {"A": prior[name]["B"], "B": {"assessment": assessment, "link": link,
            "basis_match": link["source_basis"] == basis, "verbatim": link["source_quote"] in src["text"],
            "unsupported_with_citation": assessment["status"] == "unsupported" and bool(assessment["evidence_indices"]),
            "review": adjudication, "guard_with_review": judged, "guard_without_review": guard(candidate, src, None, target)},
            "usage": {arm: record["usage"] for arm, record in (("A", a), ("B", b))},
            "seconds": {arm: record["seconds"] for arm, record in (("A", a), ("B", b))}}
        for arm, record in (("A", a), ("B", b)):
            totals[arm] += record["usage"]["total_tokens"]
        print(name, judged["status"], results[name]["B"]["basis_match"], results[name]["B"]["verbatim"],
              a["usage"]["total_tokens"], b["usage"]["total_tokens"])
    (here / "comparison.json").write_text(json.dumps({"cases": results, "total_tokens": totals,
        "review_status": "Provisional source review by assistant"}, indent=2), encoding="utf8")
    print(totals)

if __name__ == "__main__":
    main()
