"""Offline numerical, provenance, and retrieval audit of the saved one-click run."""

from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path

from bs4 import BeautifulSoup

from run_graph_e2e import HERE, OUTPUT, ROOT, SAVED, MIGRATION, app, read, save, sha


def recompute(values):
    expected = {}
    def test(name, names, predicate):
        rows = [values.get(key) for key in names]
        expected[name] = ("unavailable" if None in rows else
                          "triggered" if predicate(*rows) else "not_triggered")
    def pairs(*metrics):
        return [(m, y) for m in metrics for y in (2024, 2025)]
    for name, stem in (("operating_margin_deterioration", "operating_income"),
                       ("net_margin_deterioration", "net_income")):
        test(name, pairs(stem, "revenue"), lambda a,b,c,d: b/d - a/c <= D("-.02"))
    test("revenue_profit_divergence", pairs("revenue", "operating_income", "net_income"),
         lambda a,b,c,d,e,f: b>a and (d<c or f<e))
    test("weak_cash_conversion", [("operating_cash_flow", 2025), ("net_income", 2025)],
         lambda a,b: a/b < D(".8"))
    test("cash_conversion_deterioration", pairs("operating_cash_flow", "net_income"),
         lambda a,b,c,d: b/d - a/c <= D("-.25"))
    test("income_cash_flow_divergence", pairs("net_income", "operating_cash_flow"),
         lambda a,b,c,d: b>a and d<c)
    for name, stem in (("receivables_outgrow_revenue", "accounts_receivable"),
                       ("inventory_outgrows_revenue", "inventory")):
        test(name, pairs(stem, "revenue"), lambda a,b,c,d: b/a - d/c >= D(".10"))
    test("low_current_ratio", [("current_assets", 2025), ("current_liabilities", 2025)], lambda a,b: a<b)
    test("current_ratio_deterioration", pairs("current_assets", "current_liabilities"),
         lambda a,b,c,d: b/d - a/c <= D("-.15"))
    test("low_interest_coverage", [("operating_income", 2025), ("interest_expense", 2025)], lambda a,b: a/b<3)
    test("interest_coverage_deterioration", pairs("operating_income", "interest_expense"),
         lambda a,b,c,d: (b/d)/(a/c)-1 <= D("-.25"))
    test("cash_flow_debt_deterioration",
         pairs("operating_cash_flow", "current_long_term_debt", "noncurrent_long_term_debt"),
         lambda a,b,c,d,e,f: (b/(d+f))/(a/(c+e))-1 <= D("-.20"))
    return expected


def main():
    execution = read(HERE / "execution.json")
    screening = read(OUTPUT / "screening.json")
    company = read(OUTPUT / "structured.json")
    official = read(MIGRATION / "migration-fingerprint.json")
    assert all(sha(ROOT / file) == digest for file, digest in official["runtime_sha256"].items())
    documents = read(SAVED / "source-hashes.json")
    for name, digest in documents.items():
        assert sha(OUTPUT / name) == digest
    html = (OUTPUT / "SBUX.html").read_text(encoding="utf-8-sig")
    soup = BeautifulSoup(html, "html.parser")
    contexts = app.structured.read_contexts(soup, company["cik"])
    filing = company["filing"]
    parsed = {p["id"]: p for p in app.paragraphs(html, filing)}
    values, audited = {}, []
    for fact in screening["selected_facts"]:
        source, anchor = fact["source_url"].rsplit("#", 1)
        tag = soup.find(id=anchor)
        unit = soup.find("xbrli:unit", id=tag["unitref"])
        raw = D(app.structured.normalized(tag).replace(",", "")) * 10 ** int(tag.get("scale", "0"))
        if tag.get("sign") == "-":
            raw = -raw
        checks = {
            "filing": source == filing["source_url"] and fact["accession"] == filing["accession"],
            "period_and_scope": contexts.get(tag["contextref"]) == (fact["period_start"], fact["period_end"]),
            "unit": [app.structured.normalized(n).lower() for n in unit.find_all("xbrli:measure")] == ["iso4217:usd"],
            "value": raw == D(str(fact["value"])),
            "concept": tag["name"] == (fact["concept"] if ":" in fact["concept"] else "us-gaap:" + fact["concept"]),
        }
        audited.append({"fact": fact, "checks": checks})
        if all(checks.values()):
            values[fact["name"], fact["fiscal_year"]] = raw
    expected = recompute(values)
    actual = {row["name"]: row["status"] for row in screening["screening"]["signals"]}
    counts = defaultdict(lambda: {"calls": 0, "input": 0, "output": 0, "nanodollars": 0, "seconds": 0})
    for row, timing in zip(execution["ledger_calls"], execution["http_timings"], strict=True):
        phase = row["stage"].split("/")[-1]
        target = counts[phase]
        target["calls"] += 1
        target["seconds"] += timing["seconds"]
        if row["usage"]:
            target["input"] += row["usage"]["prompt_tokens"]
            target["output"] += row["usage"].get("completion_tokens", 0)
        target["nanodollars"] += row["charged"] if row["charged"] is not None else row["reserved"]
    questions, requirements = {}, Counter()
    for q in screening["selection"]["questions"]:
        qid = q["question_id"]
        path = OUTPUT / f"{qid}.json"
        if not path.exists():
            continue
        result = read(path)
        ranking = result.get("top15_scores", [])
        candidates = result.get("candidates", [])
        assert [row["id"] for row in ranking] == [row["id"] for row in candidates]
        assert all(parsed[row["id"]]["text"] == row["text"] for row in candidates)
        for row in result.get("registry", {}).get("requirements", []):
            requirements[row["llm_evaluation"]["status"]] += 1
        questions[qid] = {
            "selection": q, "status": result["status"], "ranked_source": [
                {**score, **item} for score,item in zip(ranking,candidates,strict=True)],
            "metrics": result.get("financial_metrics", []),
            "registry": result.get("registry"), "scope": result.get("scope_authorization", []),
            "routing": result.get("routing"), "claims": result.get("claims", []),
            "gaps": result.get("information_gaps", []), "final_trigger": "final" in result,
        }
    save(HERE / "audit.json", {"candidate_fingerprint": official["runtime_tree_sha256"], "facts": audited,
         "signals": [{"signal":k,"expected":v,"actual":actual[k]} for k,v in expected.items()],
         "requirements_distribution": dict(requirements), "questions": questions,
         "stage_usage": dict(counts), "elapsed_seconds": execution["elapsed_seconds"]})


if __name__ == "__main__":
    main()
