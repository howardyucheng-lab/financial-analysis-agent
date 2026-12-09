"""Offline, isolated Stage 6C guard-coverage audit."""
import json
import re
import sys
from copy import deepcopy
from decimal import Decimal
from pathlib import Path
from urllib.parse import urldefrag
from zipfile import ZipFile

from bs4 import BeautifulSoup
from financial_analysis_agent.agent.experiments.s3_requirements import validate_and_register_requirements

here = Path(__file__).resolve().parent
repo = Path.home() / "Desktop/financial-analysis-agent"
exp = repo / "docs/S3-simplified-mvp/experiments"
sys.path.insert(0, str(exp / "stage6c-source-basis-replay"))
from replay import guard

sections = {"Q_CA_001": "current assets", "Q_CL_001": "current liabilities"}
# Provisional, source-reviewed fixtures. These IDs are not runtime rule exceptions.
narrative_reviews = {
    "SBUX-Q_OPM_001": ("p0399", "consolidated_operating_margin", "fiscal 2025", "710 basis points",
                      "The current-year consolidated margin paragraph gives restructuring, deleverage, labor investment, and inflation."),
    "WMT-Q_REV_001": ("p0410", "consolidated_total_revenue", "fiscal 2025", "Membership and other income",
                     "The total revenue narrative gives net sales and membership income with FX impact; it is wider than net_sales."),
}

def read(path):
    return json.loads(path.read_text(encoding="utf8"))

def normalized(text):
    return " ".join(text.split())

def value_text(node):
    return normalized(node.get_text()).strip() if node else ""

def balance_review(rows, evidence_by_id, company, section, soup):
    """Confirm compiled provenance against archived original filing structure."""
    date_nodes = soup.find_all(attrs={"name": "dei:DocumentPeriodEndDate"})
    expected_dates = {value_text(n) for n in date_nodes}
    # Inline date formatting varies from the normalized XBRL context. Compare the
    # document-period date after parsing its visible representation.
    from datetime import datetime
    dates = set()
    for value in expected_dates:
        for pattern in ("%Y-%m-%d", "%B %d, %Y", "%b %d, %Y"):
            try:
                dates.add(datetime.strptime(value, pattern).date().isoformat())
                break
            except ValueError:
                continue
    ciks = {value_text(n).lstrip("0") for n in soup.find_all(attrs={"name": "dei:EntityCentralIndexKey"})}
    issues, citations, located_tables = [], [], set()
    for row in rows:
        eid = row["evidence_id"]
        original = evidence_by_id.get(eid, {})
        reason = None
        if (row["ticker"] != company or row["status"] != "Verified" or row["statement"] != "balance"
                or row["section"] != section or row["unit"] != "USD" or row["source_url"] != original.get("source_url")):
            reason = "verified row metadata or candidate source mismatch"
        if not reason and not eid.startswith(row["accession"] + "-"):
            reason = "candidate accession mismatch"
        if not reason and (len(row["values"]) != 1 or set(row["values"]) != dates):
            reason = "date does not match original filing reporting date"
        if reason:
            issues.append({"id": eid, "reason": reason})
            continue
        # PDF/HTML cache sources are deduplicated at the accession level.
        date, fact = next(iter(row["values"].items()))
        base, fragment = urldefrag(fact["citation"])
        n = soup.find(id=fragment) if fragment else None
        context = soup.find("xbrli:context", id=fact["context_id"])
        t = n.find_parent("table") if n else None
        if (base != row["source_url"] or t is None or context is None
                or row["accession"].replace("-", "") not in base
                or n.get("contextref") != fact["context_id"] or fact["period_end"] != date
                or value_text(context.find("xbrli:instant")) != date or fact["period_type"] != "instant"
                or fact["period_start"] is not None or fact["dimensions"]
                or context.find(["xbrli:segment", "xbrli:scenario"])
                or value_text(context.find("xbrli:identifier")).lstrip("0") not in ciks):
            issues.append({"id": eid, "reason": "filing anchor, company, date, or consolidated instant context mismatch"})
            continue
        original_unit = soup.find("xbrli:unit", id=n.get("unitref"))
        if (value_text(original_unit.find("xbrli:measure") if original_unit else None).lower() != "iso4217:usd"
                or n.get("name", "").lower() != fact["concept"].lower()):
            issues.append({"id": eid, "reason": "original XBRL unit or concept mismatch"})
            continue
        row_labels = [normalized(td.get_text(" ", strip=True)).casefold()
                      for td in n.find_parent("tr").find_all("td", recursive=False)]
        table_rows = t.find_all("tr")
        current_row = next(i for i, tr in enumerate(table_rows) if tr is n.find_parent("tr"))
        labels = [normalized(tr.find("td").get_text(" ", strip=True)).casefold().rstrip(":")
                  if tr.find("td") else "" for tr in table_rows]
        headers = [i for i, label in enumerate(labels) if label == section]
        totals = [i for i, label in enumerate(labels) if label == "total " + section]
        if len(headers) != 1 or len(totals) != 1 or not headers[0] < current_row <= totals[0]:
            issues.append({"id": eid, "reason": "row outside the current section boundaries in original table"})
            continue
        expected_label = normalized(row["label"]).casefold()
        cell = Decimal(value_text(n).replace(",", ""))
        scaled = cell.scaleb(int(n.get("scale", "0"))) * (-1 if n.get("sign") == "-" else 1)
        if scaled != Decimal(fact["usd"]) or expected_label not in row_labels:
            issues.append({"id": eid, "reason": "original rendered row label or scaled amount mismatch"})
            continue
        local_headings = {normalized(node.get_text()).casefold()
                          for node in t.find_all_previous(["div", "span"], limit=55)}
        if "consolidated balance sheets" not in local_headings and "consolidated balance sheet" not in local_headings:
            issues.append({"id": eid, "reason": "consolidated balance-sheet heading not located"})
            continue
        located_tables.add(id(t))
        citations.append({"id": eid, "date": date, "source": fact["citation"], "context": fact["context_id"],
                          "statement": "Consolidated Balance Sheets", "section": section, "usd": str(scaled)})
    if len(located_tables) != 1:
        issues.append({"reason": "verified anchors did not resolve to one consolidated table"})
    status = "supported" if rows and not issues and len(citations) == len(rows) else "unresolved"
    return {"status": status, "issues": issues, "citations": citations,
            "evidence_ids": [x["id"] for x in citations] if status == "supported" else []}

def narrative_review(name, saved, sources, original_text):
    suffix, basis, date_anchor, scope_anchor, reason = narrative_reviews[name]
    src, = (src for src in sources if src["id"].endswith("-" + suffix))
    candidate, = (l for l in saved["guard_links"] if l["evidence_id"] == src["id"])
    link = {**candidate["original"], "evidence_id": src["id"]}
    # Compare the complete paragraph and period with the archived filing, then bind
    # only that review to the precise text span returned by the Evaluator.
    full = normalized(src["text"]).lstrip("\u2022").strip()
    located = any(full in rendering for rendering in original_text)
    checked = located and date_anchor in full and scope_anchor in link["source_quote"] and link["source_quote"] in src["text"]
    review = {"evidence_id": src["id"], "source_quote": link["source_quote"], "basis": basis,
              "period_matches": True, "maximum_support": "direct", "reason": reason} if checked else None
    verdict = guard(link, src, review, basis)
    return {"result": verdict, "review": review, "model_basis": link["source_basis"],
            "source_url": src["source_url"], "paragraph_in_archive": located, "scope_and_quote_checked": checked}

def main():
    stage = exp / "stage6c-e2e-regression"
    regression = read(exp / "s3-stage6c-integration/regression.json")["cases"]
    prior_audit = read(stage / "claim-audit.json")["cases"]
    archive = exp / "s3-stage6b-cross-company/source-cache.zip"
    with ZipFile(archive) as zipped:
        soups = {c: BeautifulSoup(zipped.read(c + ".html"), "html.parser") for c in regression}
    original_text = {c: (normalized(s.get_text()), normalized(s.get_text(" "))) for c, s in soups.items()}
    results, checks = {}, {}
    for path in sorted((stage / "raw").glob("*.json")):
        name = path.stem
        company, qid = name.split("-", 1)
        previous = read(path)
        registry = previous["registry"]
        old = registry["requirements"][1]["llm_evaluation"]
        reqs = [{"requirement_id": r["requirement_id"], "description": r["description"]}
                for r in registry["requirements"]]
        source_rows = previous["final_inputs"]["evidence"]
        sources = {s["id"]: s for s in source_rows}
        evidence = regression[company][qid]["verified_evidence"]
        detail = {}
        updated = {"requirement_id": "R2", **old}
        if qid in sections:
            detail = balance_review(evidence, sources, company, sections[qid], soups[company])
            if detail["status"] == "supported":
                updated.update(status="supported", evidence_ids=detail["evidence_ids"],
                               reason="Archived consolidated balance sheet, filing reporting date and verified iXBRL anchors match.")
        elif name in narrative_reviews:
            detail = narrative_review(name, previous, source_rows, original_text[company])
            verdict = detail["result"]
            if verdict["status"] == "supported":
                updated.update(status="supported", evidence_ids=verdict["supporting_ids"], reason=verdict["reason"])
        elif name == "WMT-Q_OPM_001":
            context = [{"id": src["id"], "source_url": src["source_url"],
                        "in_original": any(normalized(src["text"]) in rendering for rendering in original_text[company])}
                       for src in source_rows if src["id"].endswith(("-p0382", "-p0371", "-p0411", "-p0426"))]
            detail = {"reason": "Cited p0382/p0371 set a strategy. p0411 and p0426 supply different-scope context. No independently reviewed claim directly establishes a realized consolidated margin driver.",
                      "state": "unresolved", "historical_partial": "provisional; not a verified partial citation",
                      "reviewed_context_sources": context}
        new_registry = validate_and_register_requirements(
            reqs, [{"requirement_id": "R1", **registry["requirements"][0]["llm_evaluation"]}, updated], set(sources))
        assert not new_registry["validation_issues"]
        assert new_registry["requirements"][0] == registry["requirements"][0]
        results[name] = {"raw_model_r2": previous["checked_evaluator"]["requirements"]["R2"]["model"],
                         "before_r2": old, "after_r2": updated, "detail": detail,
                         "registry": new_registry, "prior_reference": prior_audit[name]["r2_reference"]}
        if name == "SBUX-Q_CA_001":
            for key, change in (("wrong_company", {"ticker": "OTHER"}), ("noncurrent", {"section": "noncurrent"}),
                                ("wrong_accession", {"accession": "0000000000-00-000000"})):
                rows = deepcopy(evidence)
                rows[0].update(change)
                assert balance_review(rows, sources, company, sections[qid], soups[company])["status"] == "unresolved"
                checks[key] = "passed"
            for key, change in (("wrong_date", {"period_end": "2000-01-01"}), ("dimensions", {"dimensions": ["segment"]}),
                                ("wrong_citation", {"citation": evidence[0]["source_url"] + "#no-such-fact"})):
                rows = deepcopy(evidence)
                next(iter(rows[0]["values"].values())).update(change)
                assert balance_review(rows, sources, company, sections[qid], soups[company])["status"] == "unresolved"
                checks[key] = "passed"
    assert len(results) == 18
    inv = [row for name, row in results.items() if name.endswith("-Q_INV_001")]
    assert all(row["after_r2"]["status"] == "unsupported" and not row["after_r2"]["evidence_ids"]
               and row["registry"]["unconfirmed"] for row in inv)
    checks["ending_inventory_cause_not_promoted"] = "passed for all three"
    guard_controls = read(exp / "stage6c-model-ab/comparison.json")["cases"]
    controls = {}
    for name in ("walmart_working_capital", "starbucks_cash_flow", "starbucks_policy"):
        row = guard_controls[name]["B"]
        saved = read(exp / "stage6c-model-ab" / (name + ".json"))
        src = saved["source"]
        original, = saved["parsed"]["links"]
        link = {**original, "evidence_id": src["id"]}
        controls[name] = guard(link, src, row["review"], "ending_inventory")
        assert guard(link, src, None, "ending_inventory")["status"] == "unresolved"
        assert guard({**link, "source_quote": "a fabricated quotation"}, src, row["review"],
                     "ending_inventory")["status"] == "unresolved"
    assert [row["status"] for row in controls.values()] == ["partial", "incompatible", "context"]
    assert all(c["gap_open"] for c in controls.values())
    recovered = [n for n, r in results.items() if r["before_r2"]["status"] != "supported"
                 and r["after_r2"]["status"] == "supported"]
    assert set(recovered) == {n for n in results if n.split("-", 1)[1] in sections} | narrative_reviews.keys()
    checks["review_removed_keeps_gap"] = "passed for three fixed controls"
    checks["fabricated_quote_rejected"] = "passed for three fixed controls"
    checks["source_review_preserves_partial_and_gap"] = "passed for Walmart p0443 control outside the Top 15"
    out = {"cases": results, "negative_checks": checks, "additional_fixed_controls": controls, "model_calls": 0}
    (here / "audit.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf8")
    for name, row in results.items():
        print(name, row["before_r2"]["status"], "->", row["after_r2"]["status"],
              row["detail"].get("issues", row["detail"].get("paragraph_in_archive", "")))

if __name__ == "__main__":
    main()
