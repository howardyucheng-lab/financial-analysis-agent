"""Review the saved claim and isolate the changed OPM excerpt offline."""

from decimal import Decimal

from run_graph_e2e import EX, HERE, OUTPUT, app, read, save


def main():
    baseline = EX / "sbux-source-replay-e2e/live-01"
    old = read(baseline / "Q_OPM_001.json")
    new = read(OUTPUT / "Q_OPM_001.json")
    company = read(OUTPUT / "structured.json")
    assert old["mini_input"] == new["mini_input"]
    assert [x["id"] for x in old["candidates"]] == [x["id"] for x in new["candidates"]]
    claim1, = old["sol"]["parsed"]["claims"]
    claim2, = new["sol"]["parsed"]["claims"]
    assert claim1["index"] == claim2["index"] and claim1["support"] == claim2["support"] == "direct"
    source = new["candidates"][claim1["index"] - 1]
    simulated = {}
    for name, row in (("sequential", claim1), ("graph", claim2)):
        assert row["quote"] in source["text"]
        role, reason = app.authorization_role(source, row, "consolidated", company["financial_scope_definitions"])
        simulated[name] = {"quote": row["quote"], "role": role, "reason": reason}
    assert simulated["sequential"]["role"] == "direct"
    assert simulated["graph"]["reason"] == "unconfirmed_financial_scope"
    assert not new["claims"] and "final_input" not in new

    opi = read(OUTPUT / "Q_OPI_001.json")
    claim, = opi["claims"]
    submitted = {x["id"]: x for x in opi["final_input"]["evidence"]}
    refs = [submitted[i] for i in claim["evidence_ids"]]
    assert len(refs) == 3
    narrative, = [r for r in refs if r["id"].endswith("-p0273")]
    numbers = {m["period"]: Decimal(m["value"]) for m in opi["financial_metrics"]
               if m["label"] == "Operating income" and isinstance(m["period"], str)}
    assert numbers == {"2024-09-29": Decimal("5408800000"), "2025-09-28": Decimal("2936600000")}
    assert "Consolidated operating income decreased to $2.9 billion" in narrative["text"]
    assert "$5.4 billion in fiscal 2024" in narrative["text"]
    assert all(ref.get("source_url") for ref in refs)
    all_generated = [(p.stem, c) for p in OUTPUT.glob("Q_*.json") for c in read(p)["claims"]]
    assert all_generated == [("Q_OPI_001", claim)]
    save(HERE / "claim-and-scope-review.json", {"claim_review": [{
        "question": "Q_OPI_001", "claim": claim, "supported": True, "checked_citations": refs,
        "review": "Company, consolidated operating income, FY2024/FY2025 and approximate figures agree with p0273 and both actual statement rows. It makes no causal claim.",
    }], "claim_accuracy": [1, 1], "citation_accuracy": [3, 3],
    "unauthorized_causal_claims": 0, "opm_scope_differential_replay": simulated})


if __name__ == "__main__":
    main()
