import argparse
import hashlib
import json
import re
from collections import Counter
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from urllib.parse import quote

from bs4 import BeautifulSoup
from financial_analysis_agent.ingestion.filing_tables import extract_financial_tables

# Filing identity and fiscal dates are fixture inputs, not extraction rules.
FILINGS = {
    "SBUX": (829224, "0000829224-25-000114", "sbux-20250928", "2025-11-14", "2025-09-28", "2024-09-29"),
    "AAPL": (320193, "0000320193-25-000079", "aapl-20250927", "2025-10-31", "2025-09-27", "2024-09-28"),
    "WMT": (104169, "0000104169-25-000021", "wmt-20250131", "2025-03-14", "2025-01-31", "2024-01-31"),
}
OCF = "NetCashProvidedByUsedInOperatingActivities"
REVENUE = {"Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet"}
INCOME = "OperatingIncomeLoss"
INVENTORY = "InventoryNet"
TOTALS = {"current assets": "AssetsCurrent", "current liabilities": "LiabilitiesCurrent"}
QUESTIONS = {
    "Q_OCF_001": ["ocf"], "Q_REV_001": ["revenue"], "Q_OPM_001": ["revenue", "operating_income"],
    "Q_INV_001": ["inventory"], "Q_CA_001": ["current assets"], "Q_CL_001": ["current liabilities"],
}

def normalized(node):
    return " ".join(node.stripped_strings)

def concept(tag):
    return tag.get("name", "").removeprefix("us-gaap:") if tag.get("name", "").startswith("us-gaap:") else ""

def table_rows(table):
    return table.find_all("tr")


def preceding_table_heading(table, *, skip_cash_flow_caption_details=False):
    details = re.compile(
        r"\(in (?:millions|thousands)\)|"
        r"fiscal years ended [a-z]+ \d{1,2}, \d{4}(?:,?(?: and)? [a-z]+ \d{1,2}, \d{4}){0,2}|"
        r".+ and subsidiaries"
    )
    skipped = 0
    for node in table.find_all_previous(["p", "div"], limit=50):
        if node.find(["p", "div", "table"]) or node.find_parent("table"):
            continue
        heading = " ".join(normalized(node).casefold().split())
        if not heading:
            continue
        if skip_cash_flow_caption_details and skipped < 3 and details.fullmatch(heading):
            skipped += 1
            continue
        return heading
    return ""


def split_cash_flow_tables(tables):
    """Find the operating page of a captioned cash flow statement split across tables."""
    investing = "NetCashProvidedByUsedInInvestingActivities"
    financing = "NetCashProvidedByUsedInFinancingActivities"
    matches = []
    for (index, table, tags), (_, _, next_tags) in zip(tables, tables[1:]):
        names = {concept(tag) for tag in tags}
        next_names = {concept(tag) for tag in next_tags}
        if not {OCF, investing} <= names or financing not in next_names or next_names & {OCF, investing}:
            continue
        heading = preceding_table_heading(table, skip_cash_flow_caption_details=True)
        if not re.fullmatch(r"(?:.+ and subsidiaries )?consolidated statements? of cash flows?(?: \([^()]*\))*", heading):
            continue
        operating_contexts = {tag["contextref"] for tag in tags if concept(tag) == OCF and tag.get("contextref")}
        financing_contexts = {tag["contextref"] for tag in next_tags if concept(tag) == financing and tag.get("contextref")}
        if operating_contexts and operating_contexts <= financing_contexts:
            matches.append(index)
    return matches


def find_statements(soup):
    matches = {"balance": [], "income": [], "flow": []}
    tables = dict(enumerate(soup.find_all("table"), 1))
    tagged_tables = []
    income_without_operating_subtotal = []
    for index, table in tables.items():
        if table.find_parent(["table", "ix:hidden", "ix:header"]):
            continue
        tags = table.find_all("ix:nonfraction")
        if tags:
            tagged_tables.append((index, table, tags))
        names = {concept(tag) for tag in tags}
        if {"Assets", "AssetsCurrent", "LiabilitiesCurrent"} <= names:
            matches["balance"].append(index)
        if {INCOME, "NetIncomeLoss"} <= names and names & REVENUE:
            # Segment tables use dimensions and generally do not contain net income.
            matches["income"].append(index)
        elif {"NetIncomeLoss", "IncomeTaxExpenseBenefit"} <= names and names & REVENUE:
            heading = preceding_table_heading(table)
            if re.fullmatch(
                r"(?:.+ and subsidiaries )?consolidated statements? of (?:income|earnings|operations)(?: \([^()]*\))*",
                heading,
            ):
                income_without_operating_subtotal.append(index)
        if {OCF, "NetCashProvidedByUsedInInvestingActivities", "NetCashProvidedByUsedInFinancingActivities"} <= names:
            matches["flow"].append(index)
    if not matches["flow"]:
        matches["flow"] = split_cash_flow_tables(tagged_tables)
    if not matches["income"]:
        matches["income"] = income_without_operating_subtotal
    return {kind: (found[0], tables[found[0]]) for kind, found in matches.items() if len(found) == 1}, matches

def read_contexts(soup, cik):
    contexts = {}
    for node in soup.find_all("xbrli:context"):
        entity = node.find("xbrli:identifier")
        if not entity or not normalized(entity).isdigit() or int(normalized(entity)) != cik:
            continue
        if node.find(["xbrli:segment", "xbrli:scenario", "xbrldi:explicitmember", "xbrldi:typedmember"]):
            continue
        start = node.find("xbrli:startdate")
        end = node.find("xbrli:enddate")
        instant = node.find("xbrli:instant")
        if instant and not start and not end:
            contexts[node["id"]] = (None, normalized(instant))
        elif start and end and not instant:
            days = (date.fromisoformat(normalized(end)) - date.fromisoformat(normalized(start))).days + 1
            if 350 <= days <= 380:
                contexts[node["id"]] = (normalized(start), normalized(end))
    return contexts

def merge(required, semantic, limit=15):
    protected = {}
    for item in required:
        if item["status"] != "Verified" or not item.get("requirement"):
            raise ValueError("Structured evidence must be Verified and assigned to a requirement")
        protected.setdefault(item["evidence_id"], set()).add(item["requirement"])
    selected = list(protected)[:limit]
    overflow = [{"evidence_id": eid, "requirements": sorted(protected[eid])} for eid in list(protected)[limit:]]
    for eid in semantic:
        if len(selected) >= limit:
            break
        if eid not in selected:
            selected.append(eid)
    return {"selected": selected, "overflow": overflow,
            "error": "structured_evidence_overflow" if overflow else None,
            "unmet_requirements": sorted({r for item in overflow for r in item["requirements"]})}

def amount_facts(row):
    """Read facts from value cells, excluding inline tags in the row label."""
    cells = row.find_all(["td", "th"], recursive=False)
    return [fact for cell in cells[1:] for fact in cell.find_all("ix:nonfraction")]


def verify_row(row, concept_names, contexts, usd, dates, instant, parser_row, gaap, accession, filed, url):
    found = {}
    for tag in amount_facts(row):
        name = concept(tag)
        if concept_names is not None and name not in concept_names:
            continue
        context = contexts.get(tag.get("contextref"))
        if not context or context[1] not in dates or (context[0] is None) != instant:
            continue
        if context[1] in found:
            return None, "duplicate facts for selected period"
        found[context[1]] = (tag, name, context)
    if set(found) != set(dates):
        return None, "missing consolidated monetary fact for a required period"
    output = {}
    for end, (tag, name, (start, _)) in found.items():
        printed = normalized(tag.find_parent(["td", "th"]))
        compact = printed.replace(",", "").replace("$", "").replace(" ", "").replace("\u00a0", "").replace("\u2212", "-")
        literal = normalized(tag).replace(",", "").replace(" ", "")
        scale = tag.get("scale", "0")
        # Read the printed cell independently from the fact sign and scaled API value.
        if not re.fullmatch(r"\d+(\.\d+)?", literal) or compact not in {literal, f"({literal})", f"-{literal}"}:
            return None, f"rendered cell needs review: {printed}"
        if tag.get("unitref") not in usd or scale not in {"3", "6"}:
            return None, "currency or scaling unsupported"
        if tag.get("sign") not in (None, "-"):
            return None, "unknown fact sign"
        printed_number = Decimal(literal) * (-1 if compact.startswith(("(", "-")) else 1)
        tagged_number = Decimal(literal) * (-1 if tag.get("sign") == "-" else 1) * (10 ** int(scale))
        if printed_number * (10 ** int(scale)) != tagged_number:
            return None, "rendered and tagged signs differ"
        eligible = {Decimal(str(f["val"])) for f in gaap.get(name, {}).get("units", {}).get("USD", [])
                    if f.get("accn") == accession and f.get("form") == "10-K" and f.get("filed") == filed and
                    f.get("start") == start and f.get("end") == end}
        if eligible == {tagged_number}:
            source = "Company Facts matched to original rendered iXBRL cell"
        elif eligible and tagged_number not in eligible:
            return None, "API values conflict with original filing"
        else:
            expected_unit = {"3": "USD thousands", "6": "USD millions"}[scale]
            value = (parser_row or {}).get("period_values", {}).get(end)
            if value is None or parser_row.get("unit") != expected_unit or Decimal(value.replace(",", "")) != printed_number:
                return None, "API absent or ambiguous and existing parser fallback unavailable or inconsistent"
            source = "existing HTML parser fallback checked against rendered iXBRL cell"
        output[end] = {"usd": str(tagged_number), "source": source, "concept": tag.get("name"),
                       "period_start": start, "period_end": end, "period_type": "instant" if instant else "annual duration",
                       "scale": int(scale), "dimensions": [], "visible_cell": printed, "api_values": sorted(map(str, eligible)),
                       "context_id": tag.get("contextref"),
                       "citation": url + ("#" + quote(tag["id"]) if tag.get("id") else "")}
    return output, None

def prepare_parser_html(html, statement_indices):
    """Adapt documented filing formats for the unchanged table parser."""
    soup = BeautifulSoup(html, "html.parser")
    adaptations = []
    titles = {"balance": "CONSOLIDATED BALANCE SHEETS",
              "income": "CONSOLIDATED STATEMENTS OF INCOME",
              "flow": "CONSOLIDATED STATEMENTS OF CASH FLOWS"}
    for index, table in enumerate(soup.find_all("table"), 1):
        if index not in statement_indices:
            continue
        title = soup.new_tag("div")
        title.string = titles[statement_indices[index]]
        table.insert_before(title)
        adaptations.append({"table": index, "verified_statement_type": statement_indices[index]})
        rows = table.find_all("tr")
        for row in rows:
            cells = row.find_all(["td", "th"], recursive=False)
            if len(cells) > 1 and amount_facts(row):
                for tag in cells[0].find_all("ix:nonfraction"):
                    tag.unwrap()
        headers = [cell for row in rows[:5] for cell in row.find_all(["td", "th"], recursive=False)]
        nearby = [node for node in table.find_all_previous(["div", "p"], limit=8)
                  if not node.find(["table", "div", "p"]) and not node.find_parent("table")]
        declarations = []
        for node in [*headers, *nearby]:
            match = re.fullmatch(r"\((?:amounts\s+)?in\s+(millions|thousands)(?:, except [^()]*)?\)",
                                 normalized(node), re.I)
            if match:
                declarations.append(match[1].lower())
        if len(set(declarations)) == 1:
            marker = soup.new_tag("div")
            marker.string = f"(in {declarations[0]})"
            table.insert_before(marker)
            adaptations.append({"table": index, "monetary_scale": declarations[0]})

        # Explicit month/day appears on a header row above the standalone years.
        month_day = None
        for row in rows[:5]:
            for cell in row.find_all(["td", "th"], recursive=False):
                value = normalized(cell)
                match = re.fullmatch(r"(?:(?:fiscal )?years? ended|as of)?\s*([A-Za-z]+ \d{1,2}),?", value, re.I)
                if match:
                    try:
                        datetime.strptime(f"{match[1]}, 2000", "%B %d, %Y")
                    except ValueError:
                        month_day = None
                    else:
                        month_day = match[1]
                elif month_day and re.fullmatch(r"\d{4}", value) and not cell.find("ix:nonfraction"):
                    header = f"{month_day}, {value}"
                    try:
                        datetime.strptime(header, "%B %d, %Y")
                    except ValueError:
                        continue
                    cell.clear()
                    cell.append(header)
                    adaptations.append({"table": index, "printed_year": value, "parser_header": header})
    return str(soup), adaptations

def run_company(folder, ticker, spec, *, force_fallback=False):
    cik, accession, stem, filed, current, prior = spec
    htmlfile, factsfile = folder / f"{ticker}.html", folder / f"{ticker}.json"
    url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{accession.replace('-', '')}/{stem}.htm"
    html = htmlfile.read_bytes()
    response = None if force_fallback or not factsfile.is_file() else json.loads(factsfile.read_bytes())
    if response is not None and response["cik"] != cik:
        raise ValueError("Company Facts CIK mismatch")
    soup = BeautifulSoup(html.decode("utf-8-sig"), "html.parser")
    cover = {t.get("name"): normalized(t) for t in soup.find_all("ix:nonnumeric") if t.get("name", "").startswith("dei:")}
    if int(cover["dei:EntityCentralIndexKey"]) != cik or cover["dei:DocumentType"] != "10-K":
        raise ValueError("Original filing identity mismatch")
    cover_date = re.sub(r"\s+,", ",", " ".join(cover["dei:DocumentPeriodEndDate"].split())).replace(".", "")
    dates_on_cover = set()
    for fmt in ("%B %d, %Y", "%b %d, %Y", "%Y-%m-%d"):
        try:
            dates_on_cover.add(datetime.strptime(cover_date, fmt).date().isoformat())
        except ValueError:
            continue
    if current not in dates_on_cover:
        raise ValueError("Filing cover period mismatch")
    gaap = {} if response is None else response["facts"]["us-gaap"]
    statements, discovered = find_statements(soup)
    contexts = read_contexts(soup, cik)
    usd = {u["id"] for u in soup.find_all("xbrli:unit") if [normalized(x).lower() for x in u.find_all("xbrli:measure")] == ["iso4217:usd"]}
    filing = {"ticker": ticker, "accession": accession, "filing_date": filed, "source_url": url}
    parser_html, adaptations = prepare_parser_html(html.decode("utf-8-sig"), {i: kind for kind, (i, _) in statements.items()})
    parsed, pending = extract_financial_tables(parser_html, filing)
    fallback = {r["id"]: r for r in parsed}
    units = []
    scopes = {
        "flow": {"ocf": {OCF}},
        "income": {"revenue": REVENUE, "operating_income": {INCOME}},
        "balance": {"inventory": {INVENTORY}},
    }
    for statement, (ti, table) in statements.items():
        section = None
        if statement == "income":
            revenue_names = {concept(tag) for tag in table.find_all("ix:nonfraction")
                             if tag.get("contextref") in contexts} & REVENUE
            if "Revenues" in revenue_names:
                revenue_names = {"Revenues"}
            scopes["income"]["revenue"] = revenue_names
        for ri, row in enumerate(table_rows(table), 1):
            label_cell = row.find(["td", "th"])
            label = normalized(label_cell) if label_cell else ""
            heading = label.lower().rstrip(":").strip()
            tags = amount_facts(row)
            tags_in_scope = {concept(t) for t in tags if t.get("contextref") in contexts}
            if statement == "balance" and not tags:
                if heading in TOTALS:
                    section = heading
                elif heading and section:
                    section = None
                continue
            jobs = [(k, names) for k, names in scopes[statement].items() if tags_in_scope & names]
            if section and tags:
                jobs.append((section, None))
            eid = f"{accession}-t{ti:04d}-r{ri:03d}"
            for metric, names in jobs:
                dates = [current] if metric in TOTALS else [prior, current]
                values, error = verify_row(row, names, contexts, usd, dates, statement == "balance",
                                           fallback.get(eid), gaap, accession, filed, url)
                units.append({"metric": metric, "evidence_id": eid, "statement": statement, "section": section,
                              "table_number": ti, "row_number": ri, "label": label, "status": "Verified" if values else "Unresolved",
                              "values": values, "reason": error or "unique statement and original row, consolidated context and exact value match"})
            if section and TOTALS[section] in tags_in_scope:
                section = None
    if "balance" in statements:
        ti, table = statements["balance"]
        units.extend(current_section_fallback(
            table, ti, contexts, usd, current, fallback, gaap, accession, filed, url))
    return {"filing": filing, "cik": cik, "dates": [prior, current], "source_hashes": {
                file.name: hashlib.sha256(file.read_bytes()).hexdigest() for file in (htmlfile, factsfile) if file.is_file()},
            "company_facts_available": response is not None,
            "statement_matches": discovered, "parser_adaptations": adaptations, "parser_fallback_rows": len(fallback), "rows": units}

# Only recognize subtotals with a known concept and matching adjacent components.
SUBTOTAL_COMPONENTS = {
    "us-gaap:CashCashEquivalentsAndShortTermInvestments": (
        "us-gaap:CashAndCashEquivalentsAtCarryingValue", "us-gaap:ShortTermInvestments",
    ),
}
NONCURRENT_BALANCE_CONCEPTS = {
    "Assets", "Liabilities", "Goodwill", "PropertyPlantAndEquipmentNet",
    "IntangibleAssetsNetExcludingGoodwill", "StockholdersEquity",
}


def current_section_fallback(table, table_number, contexts, usd, end, parsed, gaap, accession, filed, url):
    """Verify an uninterrupted group between a balance-sheet heading and its current total."""
    rows = table_rows(table)
    labels = [" ".join(normalized(r.find(["td", "th"])).split()) if r.find(["td", "th"]) else "" for r in rows]
    headings = [label.casefold().replace("’", "'").rstrip(":").strip() for label in labels]
    tags = [amount_facts(row) for row in rows]
    sections = {"current assets": {"assets"},
                "current liabilities": {"liabilities", "liabilities and equity",
                                        "liabilities and shareholders' equity", "liabilities and stockholders' equity"}}
    results = []
    for metric, broad in sections.items():
        if any(heading == metric and not tagged for heading, tagged in zip(headings, tags, strict=True)):
            continue  # The explicit financial section keeps its existing behavior.
        starts = [i for i, heading in enumerate(headings) if heading in broad and not tags[i]]
        totals = [i for i, tagged in enumerate(tags) if any(concept(tag) == TOTALS[metric] for tag in tagged)]
        if len(starts) != 1 or len(totals) != 1 or starts[0] + 1 >= totals[0]:
            continue
        first, last = starts[0] + 1, totals[0]
        if headings[last] != f"total {metric}":
            continue
        verified = []
        for i in range(first, last + 1):
            label = headings[i]
            if not tags[i] and not normalized(rows[i]).strip():
                continue
            row_concepts = {concept(tag) for tag in tags[i]}
            if i != last and (
                not label or not tags[i] or label.startswith(("total ", "subtotal", "noncurrent", "non-current"))
                or ("long-term" in label and "current" not in label)
                or row_concepts & NONCURRENT_BALANCE_CONCEPTS
                or any("noncurrent" in name.casefold() for name in row_concepts)
            ):
                break
            eid = f"{accession}-t{table_number:04d}-r{i+1:03d}"
            values, _ = verify_row(rows[i], {TOTALS[metric]} if i == last else None, contexts, usd, [end],
                                   True, parsed.get(eid), gaap, accession, filed, url)
            if not values:
                break
            verified.append({"metric": metric, "evidence_id": eid, "statement": "balance", "section": metric,
                             "table_number": table_number, "row_number": i + 1, "label": labels[i],
                             "status": "Verified", "values": values,
                             "reason": "original row validated inside a reconciled current subtotal group"})
        else:
            if len(verified) > 1:
                reconciliation = reconcile_current_components(verified, verified[-1], end)
                if Decimal(reconciliation["component_sum_usd"]) == Decimal(reconciliation["reported_total_usd"]):
                    results.extend(verified)
    return results


def reconcile_current_components(rows, total, end):
    components = [row for row in rows if row is not total]
    counted, excluded = [], []
    for row in components:
        fact = row["values"][end]
        parts = SUBTOTAL_COMPONENTS.get(fact["concept"])
        if parts and len(counted) >= len(parts):
            previous = counted[-len(parts):]
            concepts = tuple(item["values"][end]["concept"] for item in previous)
            amount = sum(Decimal(item["values"][end]["usd"]) for item in previous)
            if concepts == parts and amount == Decimal(fact["usd"]):
                excluded.append({"subtotal": row["evidence_id"],
                                 "children": [item["evidence_id"] for item in previous]})
                continue
        counted.append(row)
    return {"component_sum_usd": str(sum(Decimal(row["values"][end]["usd"]) for row in counted)),
            "reported_total_usd": total["values"][end]["usd"], "excluded_subtotals": excluded}


def evaluate(company):
    results = {}
    for question, metrics in QUESTIONS.items():
        matches = [r for r in company["rows"] if r["metric"] in metrics]
        issues = []
        reconciliation = None
        for metric in metrics:
            matching = [r for r in matches if r["metric"] == metric]
            if metric in TOTALS:
                totals = [r for r in matching if r["label"].lower().startswith("total current")]
                if len(totals) != 1:
                    issues.append(f"{metric}: missing or ambiguous source subtotal")
                elif all(r["status"] == "Verified" for r in matching):
                    end = company["dates"][-1]
                    reconciliation = reconcile_current_components(matching, totals[0], end)
                    if Decimal(reconciliation["component_sum_usd"]) != Decimal(reconciliation["reported_total_usd"]):
                        issues.append(f"{metric}: components do not reconcile to source subtotal")
            elif len(matching) != 1:
                issues.append(f"{metric}: expected one source row, found {len(matching)}")
        issues.extend(f'{r["label"]}: {r["reason"]}' for r in matches if r["status"] != "Verified")
        derived = {}
        if question == "Q_OPM_001" and not issues:
            by_metric = {r["metric"]: r["values"] for r in matches}
            for end in company["dates"]:
                rev, op = by_metric["revenue"][end], by_metric["operating_income"][end]
                if rev["period_start"] != op["period_start"] or Decimal(rev["usd"]) == 0:
                    issues.append("Operating margin inputs are not comparable")
                    break
                derived[end] = str(Decimal(op["usd"]) / Decimal(rev["usd"]))
            if not issues:
                derived["percentage_point_change"] = str(
                    (Decimal(derived[company["dates"][1]]) - Decimal(derived[company["dates"][0]])) * 100)
        protected = [dict(r, requirement="R1") for r in matches if r["status"] == "Verified"]
        merged = merge(protected, [])
        results[question] = {"R1": {"status": "Unresolved" if issues else "Pass", "rows": matches,
                                     "issues": issues, "derived_margin": derived, "merger": merged,
                                     "reconciliation": reconciliation},
                             "R2": {"status": "Pass" if protected else "Unresolved",
                                    "source": [r["evidence_id"] for r in protected],
                                    "reason": "Consolidated balance-sheet and reporting-date context checked"}
                                    if question in {"Q_CA_001", "Q_CL_001"} else
                                    {"status": "Unresolved", "reason": "Management explanation outside numerical prototype; not part of numeric coverage"}}
    return results

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source_cache", type=Path)
    parser.add_argument("result", type=Path)
    parser.add_argument("--experiments", type=Path, required=True)
    args = parser.parse_args()
    results = {}
    for ticker, spec in FILINGS.items():
        company = run_company(args.source_cache, ticker, spec)
        company["requirements"] = evaluate(company)
        results[ticker] = company
    sample = [{"status": "Verified", "evidence_id": str(i), "requirement": f"R{i}"} for i in range(16)]
    overflow = merge(sample, ["semantic"])
    assert len(overflow["selected"]) == 15 and overflow["unmet_requirements"] == ["R15"] and overflow["error"]
    try:
        merge([{"status": "Unresolved", "evidence_id": "bad", "requirement": "R1"}], [])
    except ValueError as exc:
        overflow["invalid_evidence_error"] = str(exc)
    else:
        raise AssertionError("Invalid evidence was accepted")
    stage6 = json.loads((args.experiments / "s3-stage6-pilot/reranked.json").read_text(encoding="utf8"))["questions"]
    stage6a = json.loads((args.experiments / "s3-stage6a-protection/result.json").read_text(encoding="utf8"))["questions"]
    regression = {}
    for q, previous in stage6a.items():
        requirement = results["SBUX"]["requirements"][q]["R1"]
        protected = [dict(row, requirement="R1") for row in requirement["rows"] if row["status"] == "Verified"]
        actual = merge(protected, [row["id"] for row in stage6[q]["semantic_reranked"]])
        expected = previous["human_verified_baseline_evidence"]
        regression[q] = {"expected": expected, "lost": [eid for eid in expected if eid not in actual["selected"]], **actual}
    fallback_results = {}
    for ticker, spec in FILINGS.items():
        company = run_company(args.source_cache, ticker, spec, force_fallback=True)
        fallback_results[ticker] = {"counts": Counter(r["status"] for r in company["rows"]),
                                    "requirements": evaluate(company), "parser_adaptations": company["parser_adaptations"]}
    counts = Counter(q["R1"]["status"] for co in results.values() for q in co["requirements"].values())
    args.result.write_text(json.dumps({"companies": results, "numeric_requirement_counts": counts,
                                      "coverage": {"denominator": 18, "passed": counts["Pass"],
                                                   "failed": 18 - counts["Pass"], "not_disclosed": 0,
                                                   "not_applicable": 0, "scope": "six numeric R1 requirements per filing"},
                                      "overflow_test": overflow, "regression": regression,
                                      "forced_api_unavailable_test": fallback_results},
                                     indent=2), encoding="utf8")
    for ticker, company in results.items():
        print(ticker, company["statement_matches"], {q:(r["R1"]["status"],r["R1"]["issues"]) for q,r in company["requirements"].items()})

if __name__ == "__main__":
    main()
