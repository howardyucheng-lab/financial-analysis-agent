"""Score provisional source judgments against observed PEP and KO retrieval."""

import json
import re
from decimal import Decimal as D

from bs4 import BeautifulSoup

from run_ko import HERE, OUTPUT, PEP, app, read, save

RUNS = {"PEP": (PEP / "live-01", PEP / "execution.json"), "KO": (OUTPUT, HERE / "execution.json")}
OBJECTIVE = {"Q_CA_001", "Q_CL_001", "Q_OCF_003"}
SEARCH = {
    "Q_REV_001": r"net revenue|net sales|organic revenue|effective net pricing",
    "Q_OPI_001": r"operating (?:income|profit)|rockstar|juice transaction",
    "Q_NET_001": r"net income|net earnings|earnings per share|consolidated results",
}


def ratio(n, d):
    return {"numerator": n, "denominator": d, "value": n / d if d else None}


def retrieval(rows, positive):
    gold = [row for row in rows if row["label"] in positive]
    hits = sorted(row["rank"] for row in gold if row["rank"] is not None)
    ranked = sum(row["rank"] is not None for row in rows)
    if gold:
        mrr = ratio(1, hits[0]) if hits else ratio(0, 1)
        hit_rate = ratio(int(bool(hits)), 1)
    else:
        mrr = hit_rate = ratio(0, 0)
    return {"recall_at_15": ratio(len(hits), len(gold)), "precision_at_15": ratio(len(hits), ranked),
            "hit_rate_at_15": hit_rate, "mrr_at_15": mrr,
            "indexed_recall_at_15": ratio(len(hits), sum(row["indexed"] for row in gold)),
            "hits": [row["id"] for row in gold if row["rank"] is not None],
            "misses": [row["id"] for row in gold if row["rank"] is None]}


def aggregate(per_question):
    out = {}
    for name in ("recall_at_15", "precision_at_15", "hit_rate_at_15", "mrr_at_15", "indexed_recall_at_15"):
        values = [q[name] for q in per_question]
        eligible = [item for item in values if item["value"] is not None]
        out[name] = {"macro": ratio(sum(item["value"] for item in eligible), len(eligible))}
        if name != "mrr_at_15":
            out[name]["micro"] = ratio(sum(item["numerator"] for item in eligible),
                                       sum(item["denominator"] for item in eligible))
    return out


def facts_and_signals(soup, company, screening):
    """Recompute calculable thresholds from independently matched iXBRL values."""
    contexts = app.structured.read_contexts(soup, company["cik"])
    values, check = {}, []
    for fact in screening["selected_facts"]:
        url, ident = fact["source_url"].rsplit("#", 1)
        tag = soup.find(id=ident)
        assert tag and url == company["filing"]["source_url"]
        ctx = contexts[tag["contextref"]]
        unit = soup.find("xbrli:unit", id=tag["unitref"])
        amount = D(app.structured.normalized(tag).replace(",", "")) * 10 ** int(tag.get("scale", "0"))
        if tag.get("sign") == "-":
            amount = -amount
        assert ctx == (fact["period_start"], fact["period_end"])
        assert [app.structured.normalized(m).lower() for m in unit.find_all("xbrli:measure")] == ["iso4217:usd"]
        assert amount == D(str(fact["value"])) and fact["accession"] == company["filing"]["accession"]
        assert tag["name"] == (fact["concept"] if ":" in fact["concept"] else "us-gaap:" + fact["concept"])
        values[fact["name"], fact["fiscal_year"]] = amount
        check.append({"source": fact["source_url"], "value": str(amount), "period": ctx})

    def takes(metric, year):
        return values[metric, year]

    fields = ("revenue", "operating_income", "net_income", "operating_cash_flow", "inventory",
              "current_assets", "current_liabilities")
    r0, o0, n0, c0, i0, a0, l0 = (takes(x, 2024) for x in fields)
    r1, o1, n1, c1, i1, a1, l1 = (takes(x, 2025) for x in fields)
    expected = {
        "operating_margin_deterioration": o1/r1 - o0/r0 <= D("-.02"),
        "net_margin_deterioration": n1/r1 - n0/r0 <= D("-.02"),
        "revenue_profit_divergence": r1 > r0 and (o1 < o0 or n1 < n0),
        "weak_cash_conversion": c1/n1 < D(".8"),
        "cash_conversion_deterioration": c1/n1 - c0/n0 <= D("-.25"),
        "income_cash_flow_divergence": n1 > n0 and c1 < c0,
        "inventory_outgrows_revenue": i1/i0 - r1/r0 >= D(".1"),
        "low_current_ratio": a1/l1 < 1,
        "current_ratio_deterioration": a1/l1 - a0/l0 <= D("-.15"),
    }
    if ("accounts_receivable", 2024) in values and ("accounts_receivable", 2025) in values:
        expected["receivables_outgrow_revenue"] = (
            takes("accounts_receivable", 2025)/takes("accounts_receivable", 2024) - r1/r0 >= D(".1")
        )
    actual = {row["name"]: row["status"] for row in screening["screening"]["signals"]}
    recomputed = {key: "triggered" if flag else "not_triggered" for key, flag in expected.items()}
    assert {key for key, value in actual.items() if value != "unavailable"} == recomputed.keys()
    return check, [{"signal": k, "expected": v, "actual": actual[k]} for k, v in recomputed.items()]


def main():
    judgments = read(HERE / "judgments.json")
    truth, scorecard = {"status": judgments["status"]}, {}
    for ticker, (folder, execution_file) in RUNS.items():
        company = read(folder / "structured.json")
        screening = read(folder / "screening.json")
        execution = read(execution_file)
        raw = (folder / f"{ticker}.html").read_text(encoding="utf-8-sig")
        soup = BeautifulSoup(raw, "html.parser")
        docs = app.paragraphs(raw, company["filing"])
        by_id = {doc["id"].rsplit("-", 1)[-1]: doc for doc in docs}
        selected = [q["question_id"] for q in screening["selection"]["questions"]]
        narrative = [q for q in selected if q not in OBJECTIVE]
        assert set(narrative) == set(judgments[ticker])
        rows, counts, classifications, coverage = {}, {"complete": 0, "partial": 0, "unanswered": 0}, [], []
        for qid in narrative:
            live = read(folder / f"{qid}.json")
            ranks = {x["id"].rsplit("-", 1)[-1]: i for i, x in enumerate(live["candidates"], 1)}
            labels = judgments[ticker][qid]
            assert ranks.keys() <= labels.keys()
            evidence = []
            for key, (label, reason) in labels.items():
                if key.startswith("table-"):
                    table = soup.find_all("table")[int(key.split("-")[1]) - 1]
                    text = app.structured.normalized(table)
                    assert "Effective net pricing" in text and "Total 2" in text
                    doc = {"id": f'{company["filing"]["accession"]}-{key}', "text": text,
                           "source_url": company["filing"]["source_url"],
                           "section_path": ["Item 7. MD&A", "Results of Operations – Segment Review",
                                            "Net Revenue and Organic Revenue Performance"]}
                else:
                    doc = {k: by_id[key][k] for k in ("id", "source_url", "section_path", "text")}
                evidence.append({**doc, "key": key, "label": label, "reason": reason, "rank": ranks.get(key),
                                 "indexed": key in by_id})
            metrics = {"strict": retrieval(evidence, {"Direct"}), "inclusive": retrieval(evidence, {"Direct", "Partial"})}
            rows[qid] = {"evidence": evidence, "metrics": metrics,
                         "full_corpus_lexical_candidates": [x["id"] for x in docs
                             if re.search(SEARCH[qid], x["text"], re.I)]}
            for link in live.get("mini", {}).get("parsed", {}).get("links", []):
                if link["requirement_id"] != "R2" or link["role"] not in {"direct", "partial", "context"}:
                    continue
                index = link["evidence_index"]
                candidate = live["candidates"][index - 1]
                key = candidate["id"].rsplit("-", 1)[-1]
                classifications.append({"qid": qid, "id": candidate["id"], "rank": index,
                                        "mini": link["role"], "provisional": labels[key][0].lower()})
            assert not live.get("claims"), "Claim semantic review required before scoring"
            counts["unanswered"] += 1
            coverage.append({"qid": qid, "answerable_provisional": any(
                row["label"] in {"Direct", "Partial"} for row in evidence),
                "final_triggered": "final" in live, "claims": len(live.get("claims", []))})
        truth[ticker] = {"accession": company["filing"]["accession"], "corpus_paragraphs": len(docs),
                         "objective_excluded": [q for q in selected if q in OBJECTIVE], "questions": rows}
        source_checks, signal_checks = facts_and_signals(soup, company, screening)
        meta = {"original_source": source_checks, "recomputed_signals": signal_checks}
        if ticker == "KO":
            q = read(folder / "Q_OCF_003.json")
            bridge = q["reconciliation"]
            assert bridge["status"] == "verified" and len(bridge["rows"]) == 11
            assert sum(D(r["value"]) for r in bridge["rows"][:-1]) == D(bridge["rows"][-1]["value"]) == D("7408000000")
            meta["verified_reconciliation_rows"] = bridge["rows"]
        scorecard[ticker] = {
            "financial_data_accuracy": ratio(len(source_checks), len(source_checks)),
            "signal_detection_accuracy": ratio(sum(s["actual"] == s["expected"] for s in signal_checks), len(signal_checks)),
            "signal_coverage": ratio(len(signal_checks), 13),
            "retrieval": {kind: aggregate([row["metrics"][kind] for row in rows.values()])
                          for kind in ("strict", "inclusive")},
            "mini_link_classification_accuracy_provisional": ratio(sum(c["mini"] == c["provisional"] for c in classifications),
                                                                  len(classifications)),
            "mini_link_classifications": classifications,
            "narrative_questions": len(narrative), "answerable_manually_confirmed": None,
            "answerable_provisional": sum(q["answerable_provisional"] for q in coverage),
            "narrative_outcomes": counts, "narrative_answer_coverage": ratio(0, len(narrative)),
            "answerable_question_coverage_confirmed": ratio(0, 0),
            "answerable_question_coverage_provisional": ratio(0, sum(q["answerable_provisional"] for q in coverage)),
            "final_trigger_count": sum(q["final_triggered"] for q in coverage),
            "claim_accuracy": ratio(0, 0), "citation_accuracy": ratio(0, 0), "unauthorized_claims": 0,
            "api_cost_usd": sum(c["charged"] for c in execution["ledger_calls"])/1e9,
            "api_calls": len(execution["ledger_calls"]), "elapsed_seconds": execution["elapsed_seconds"],
            "verification": meta, "coverage_by_question": coverage,
        }
    save(HERE / "ground-truth.provisional.json", truth)
    save(HERE / "scorecard.json", scorecard)
    print(json.dumps({ticker: {k: c[k] for k in ("financial_data_accuracy", "signal_detection_accuracy",
                      "signal_coverage", "answerable_provisional", "narrative_questions", "api_cost_usd")}
                      for ticker, c in scorecard.items()}))


if __name__ == "__main__":
    main()
