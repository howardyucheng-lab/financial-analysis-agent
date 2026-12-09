"""Render verified numbers from frozen Stage 6C evidence without a model call."""
import argparse
import json
from decimal import Decimal
from pathlib import Path


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def assemble(case, saved):
    rows = {row["evidence_id"]: row for row in case["verified_evidence"]}
    selected = set(saved["selected"])
    assert rows.keys() <= selected
    assert all(row["status"] == "Verified" for row in rows.values())
    final = saved["final_answer"]
    registry = saved["registry"]
    gaps = [{"requirement_id": gap.get("requirement_id"), "reason": gap["reason"]}
            for gap in registry["unconfirmed"]]
    metrics = case["numeric_summary_only"]["items"]
    assert metrics
    for metric in metrics:
        sources = metric["evidence_ids"]
        assert sources and set(sources) <= rows.keys()
        applicable_dates = metric["period"] if isinstance(metric["period"], list) else [metric["period"]]
        cited_facts = [rows[eid]["values"][end] for eid in sources for end in applicable_dates]
        assert set(metric["source_urls"]) == {fact["citation"] for fact in cited_facts}
        if metric["unit"] == "USD":
            assert len(cited_facts) == 1 and Decimal(metric["value"]) == Decimal(cited_facts[0]["usd"])
    facts = saved["payload"]["verified_python_metrics"]
    assert metrics == facts
    if not any(gap.get("requirement_id") == "R2" for gap in gaps):
        gaps.append({"requirement_id": "R2", "reason": "See independent source review before treating model support as verified."})
    return {"verified_financial_metrics": metrics, "r2_model_evaluation": registry["requirements"][1]["llm_evaluation"],
            "unconfirmed": gaps, "saved_answer_open_questions": final["open_questions"],
            "generated_claims_pending_review": final["claims"], "blocked_claims": final["blocked_claims"]}


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("experiment", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    base = load(args.experiment / "regression.json")
    result = {}
    for ticker, questions in base["cases"].items():
        for qid, case in questions.items():
            key = f"{ticker}-{qid}"
            old = load(args.experiment / "final" / f"{key}-integration.json")
            result[key] = assemble(case, old)
    inventory = result["SBUX-Q_INV_001"]
    values = inventory["verified_financial_metrics"]
    assert {Decimal(x["value"]) for x in values if x["unit"] == "USD"} == {Decimal("1777300000"), Decimal("2185600000")}
    assert next(Decimal(x["value"]).quantize(Decimal(".01")) for x in values if x["unit"] == "%") == Decimal("22.97")
    assert inventory["r2_model_evaluation"]["status"] == "unsupported"
    assert any(g["requirement_id"] == "R2" for g in inventory["unconfirmed"])
    assert len(result) == 18
    out = {"status": "Partial", "metric_coverage": "18/18", "r2_source_verification": "prior review only",
           "llm_calls": 0, "cases": result}
    args.output.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print("verified numeric assembly: 18/18; inventory balances, YoY, source links and R2 gap checked")


if __name__ == "__main__":
    main()
