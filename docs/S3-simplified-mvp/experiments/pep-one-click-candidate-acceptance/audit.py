"""Audit the one completed run without issuing requests."""

import json
from collections import defaultdict
from decimal import Decimal

from bs4 import BeautifulSoup

from run import EX, HERE, OUTPUT, ROOT, app, read, save, sha


def main():
    frozen = read(HERE / "fingerprint.json")
    assert all(sha(ROOT / name) == expected for name, expected in frozen["runtime_sha256"].items())
    assert sha(HERE / "regression.xml") == frozen["regression"]["sha256"]
    execution = read(HERE / "execution.json")
    screening = read(OUTPUT / "screening.json")
    company = read(OUTPUT / "structured.json")
    html = (OUTPUT / "PEP.html").read_text(encoding="utf-8-sig")
    soup = BeautifulSoup(html, "html.parser")
    contexts = app.structured.read_contexts(soup, company["cik"])
    expected_url = company["filing"]["source_url"]
    docs = {p["id"]: p for p in app.paragraphs(html, company["filing"])}
    report = (OUTPUT / "report.md").read_text(encoding="utf-8")

    def check_anchor(url, end, value):
        filing, anchor = url.split("#")
        assert filing == expected_url
        tag = soup.find(id=anchor)
        assert contexts[tag["contextref"]][1] == end
        unit = soup.find("xbrli:unit", id=tag["unitref"])
        assert [app.structured.normalized(m).lower() for m in unit.find_all("xbrli:measure")] == ["iso4217:usd"]
        amount = Decimal(app.structured.normalized(tag).replace(",", "")) * (10 ** int(tag.get("scale", "0")))
        if tag.get("sign") == "-":
            amount = -amount
        assert amount == Decimal(str(value))

    facts = screening["selected_facts"]
    for fact in facts:
        assert fact["unit"] == "USD" and fact["accession"] == company["filing"]["accession"]
        check_anchor(fact["source_url"], fact["period_end"], fact["value"])
    signals = screening["screening"]["signals"]
    selected = [q["question_id"] for q in screening["selection"]["questions"]]
    assert len(signals) == 13 and sum(s["status"] != "unavailable" for s in signals) == 9
    assert selected == ["Q_REV_001", "Q_OPI_001", "Q_NET_001", "Q_CA_001", "Q_CL_001"]
    facts_checked, scopes_checked = [], []
    items = {}
    for qid in selected:
        record = read(OUTPUT / f"{qid}.json")
        assert record["status"] == "completed"
        for item in record["financial_metrics"]:
            if isinstance(item["period"], str) and item["unit"] == "USD":
                url, = item["source_urls"]
                check_anchor(url, item["period"], item["value"])
                facts_checked.append({"question": qid, "anchor": url, "value": item["value"], "date": item["period"]})
        ranks = {c["id"]: rank for rank, c in enumerate(record["candidates"], 1)}
        for candidate in record["candidates"]:
            assert candidate["text"] == docs[candidate["id"]]["text"]
            assert candidate["section_path"] == docs[candidate["id"]]["section_path"]
        for item in record.get("scope_authorization", []):
            source = docs[item["id"]]
            assert item["quote"] in source["text"] and item["source_url"] == source["source_url"]
            assert item["section_path"] == source["section_path"]
            assert item["role"] is None and item["reason"] == "unconfirmed_financial_scope"
            assert all(s in report for s in (item["id"], item["quote"], item["reason"], item["section_path"][-1]))
            assert item["id"] not in {e["id"] for e in record["evidence"]}
            scopes_checked.append({"question": qid, "rank": ranks[item["id"]], **item})
        assert not record["claims"] and "final_input" not in record and "final" not in record
        items[qid] = {
            "requirement_results": record["registry"]["requirements"], "ranked_ids": list(ranks),
            "routing": record.get("routing"), "mini": record.get("mini", {}).get("parsed"),
            "sol": record.get("sol", {}).get("parsed"), "gaps": record["information_gaps"],
            "latency": {key: record[key]["seconds"] for key in ("query_embedding", "mini", "sol") if key in record}
            | {"retrieval_seconds": record["retrieval_seconds"]},
            "final_claim_review": "not_observable_no_authorized_narrative",
        }
    opi = items["Q_OPI_001"]["ranked_ids"]
    rev = items["Q_REV_001"]["ranked_ids"]
    assert not any(id_.endswith("-p0276") for id_ in opi) and rev[12].endswith("-p0275")
    counts = defaultdict(lambda: {"calls": 0, "input": 0, "output": 0, "cost_nano": 0, "seconds": 0})
    for call, timing in zip(execution["ledger_calls"], execution["http_timings"], strict=True):
        assert call["stage"] == timing["stage"] and call["status"] == "settled"
        stage = counts[call["stage"].split("/")[-1]]
        stage["calls"] += 1
        stage["input"] += call["usage"]["prompt_tokens"]
        stage["output"] += call["usage"].get("completion_tokens", 0)
        stage["cost_nano"] += call["charged"]
        stage["seconds"] += timing["seconds"]
    assert execution["status"] == "completed" and len(scopes_checked) == 6
    save(HERE / "audit.json", {"facts_verified": facts, "answer_numeric_anchors_verified": facts_checked,
         "signals": signals, "questions": items, "scope_rejections_verified": scopes_checked,
         "known_retrieval_check": {"consolidated_operating_income_p0276_in_top15": False,
                                    "revenue_section_pointer_p0275_rank": 13},
         "stage_usage": dict(counts), "end_to_end_seconds": execution["elapsed_seconds"]})
    print(json.dumps({"facts": len(facts), "metric_anchor_checks": len(facts_checked),
                      "scope_rejections": len(scopes_checked), "usage": counts}, ensure_ascii=False))


if __name__ == "__main__":
    main()
