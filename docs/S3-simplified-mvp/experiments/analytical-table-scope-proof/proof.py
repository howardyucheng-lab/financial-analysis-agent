"""Recheck an analytical revenue table's scope without authorizing an R2 claim."""

import json
import re
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

from bs4 import BeautifulSoup

HERE = Path(__file__).resolve().parent
EX = HERE.parent
sys.path.insert(0, str(EX / "final-retrieval-ablation"))
from ablation import PEP, ROOT, app, cells, hash_bytes, index_tables, read, save
from s3_scope import normalize


class ScopeUnconfirmed(ValueError):
    pass


def require(condition, reason):
    if not condition:
        raise ScopeUnconfirmed(reason)


def cleaned(node):
    return " ".join(node.get_text(" ", strip=True).split())


def narrative_nodes(tree):
    return [n for n in tree.find_all(["div", "p"]) if not n.find(["div", "p", "table"])
            and not n.find_parent(["table", "ix:hidden", "ix:header"])]


def display_decimal(text):
    value = text.replace(",", "")
    return -Decimal(value[1:-1]) if value.startswith("(") and value.endswith(")") else Decimal(value)


def annual_segment_lists(nodes):
    """Read the filing's own enumerated segment labels, retaining declared aliases."""
    list_start = re.compile(r"\borganized into .+ reportable segments, as follows", re.I)
    item_pattern = re.compile(r"^(\d+)\) (.+?),\s+which\b", re.I)
    results = []
    for i, node in enumerate(nodes):
        if not list_start.search(cleaned(node)):
            continue
        found = []
        for following in nodes[i + 1:i + 24]:
            text = cleaned(following)
            item = item_pattern.match(text)
            if item and int(item[1]) == len(found) + 1:
                label = item[2]
                alias = re.search(r"\(([^()]+)\)$", label)
                found.append({"label": alias[1] if alias else label, "source_text": text})
        if found:
            results.append({"intro": cleaned(node), "entries": found})
    return results


def verify(context, table_id, row_number, pointer_id):
    filing, docs, by_id, nodes, html_tables, candidate_tables, period, verified_values = context
    require(pointer_id is not None, "missing_consolidated_cross_reference")
    pointer = by_id.get(pointer_id)
    require(pointer is not None, "cross_reference_not_in_filing")
    pointer_heading = pointer["section_path"][-1]
    require("consolidated" in normalize(pointer_heading).split()
            and re.search(r"\bnet revenue\b", pointer_heading, re.I), "reference_not_in_consolidated_revenue_heading")
    destination = re.search(r'\bsee\s+[“"]([^”"]+)[”"]\s+for .+\bdrivers of net revenue\b',
                            pointer["text"], re.I)
    require(destination is not None, "reference_does_not_identify_revenue_driver_section")
    table = candidate_tables.get(table_id)
    require(table is not None, "table_not_in_verified_source")
    require(normalize(destination[1]) in {normalize(h) for h in table["section_path"]}
            and re.search(r"\bnet revenue\b", table["section_path"][-1], re.I),
            "revenue_table_does_not_match_referenced_section")
    number = int(table["id"].rsplit("-", 1)[-1])
    raw_table = html_tables[number - 1]
    require(hash_bytes(str(raw_table).encode()) == table["source_html_sha256"], "original_table_hash_mismatch")
    grid = [cells(r) for r in raw_table.find_all("tr") if r.find_parent("table") is raw_table]
    require(1 <= row_number <= len(grid), "row_out_of_range")
    row = grid[row_number - 1]
    require(row.get(0, (None, ""))[1].casefold() == "total", "row_is_not_the_reported_table_total")
    all_total = [i for i, r in enumerate(grid, 1) if r.get(0, (None, ""))[1].casefold() == "total"]
    require(all_total == [row_number], "total_row_is_ambiguous")
    header_index, header = next((i, r) for i, r in enumerate(grid, 1)
                                if any("reported % change, gaap measure" in text.casefold() for _, text in r.values()))
    row_regions = [r["label"] for r in table["rows"] if r["label"].casefold() != "total"]
    defined = [entry for entry in annual_segment_lists(nodes)
               if [normalize(x["label"]) for x in entry["entries"]] == [normalize(x) for x in row_regions]]
    require(defined, "table_rows_do_not_match_filing_reportable_segments")
    require(table["reporting_year_headers"] == [str(period["target"]["fiscal_year"])],
            "analytical_table_fiscal_header_mismatch")
    anchor_nodes = [n for n in nodes if " ".join(n.get_text().split()) == pointer["text"]]
    require(len(anchor_nodes) == 1, "consolidated_reference_is_ambiguous")
    match = anchor_nodes[0].find_previous("table")
    require(match is not None, "missing_consolidated_comparison_table")
    placement = next((node for node in match.find_all_previous(["p", "div"], limit=20)
                      if cleaned(node) == pointer_heading and not node.find_parent("table")), None)
    require(placement is not None, "comparison_table_not_under_source_consolidated_heading")
    source_grids = [cells(r) for r in match.find_all("tr") if r.find_parent("table") is match]
    revenue_lines = [(i, r) for i, r in enumerate(source_grids, 1)
                     if r.get(0, (None, ""))[1].casefold() == "net revenue"]
    require(len(revenue_lines) == 1, "missing_unique_consolidated_revenue_row")
    comp_line, comparison = revenue_lines[0]
    captions = [r for r in source_grids[:comp_line - 1] if [value for _, value in r.values()] ==
                [str(period["target"]["fiscal_year"]), str(period["prior"]["fiscal_year"]), "Change"]]
    require(len(captions) == 1, "comparison_table_fiscal_columns_mismatch")
    column_values = []
    for start, (width, title) in captions[0].items():
        content = [value for key, (_, value) in comparison.items() if start <= key < start + width]
        numbers = [display_decimal(v) for v in content if re.fullmatch(r"\(?[\d,.]+\)?", v)]
        require(len(numbers) == 1 and ("%" if title == "Change" else "$") in content,
                "comparison_table_unit_or_cell_mismatch")
        column_values.append(numbers[0])
    unit_context = next((cleaned(n) for n in nodes if re.search(r"tabular dollars are in millions", cleaned(n), re.I)), None)
    require(unit_context is not None, "comparison_dollar_scale_unconfirmed")
    require(all(column_values[i] * 1_000_000 == Decimal(verified_values[period[k]["period_end"]]["usd"])
                for i, k in enumerate(("target", "prior"))), "comparison_and_original_statement_values_differ")
    actual_pct = (column_values[0] / column_values[1] - 1) * 100
    reported_offset, = [pos for pos, (_, label) in header.items() if "reported % change, gaap measure" in label.casefold()]
    require(display_decimal(row[reported_offset][1]) == column_values[2]
            == actual_pct.quantize(Decimal(1), rounding=ROUND_HALF_UP), "reported_gaap_change_does_not_match")
    excerpt = " ".join(value for _, value in row.values())
    require(excerpt in table["source_text"], "row_not_verbatim_in_original")
    role, reason = app.authorization_role(table, {"quote": excerpt, "support": "direct"},
                                          "consolidated", {}, regional_revenue=True)
    comparison_number = next(i for i, t in enumerate(html_tables, 1) if t is match)
    return {
        "status": "verified_scope_only", "semantic_authorization": "not_determined_by_this_proof",
        "financial_scope": "consolidated", "measure": "reported net revenue",
        "filing": filing, "periods": period,
        "cross_reference": pointer, "reference_destination": destination[1], "document_segment_list": defined[0],
        "table": {"id": table_id, "number": number, "header_row": header_index, "row": row_number,
                  "literal_row": excerpt, "section_path": table["section_path"], "source_url": table["source_url"],
                  "table_sha256": table["source_html_sha256"], "scope_not_inferred_from_total_label": True,
                  "cells": [{"column_offset_1_based": i + 1, "header": label, "literal_value": row[i][1],
                             "unit": "% or percentage-point contribution per original column"}
                            for i, (_, label) in header.items() if i > 0]},
        "corroboration": {"table_number": comparison_number, "row": comp_line,
                          "original_cells": [v for _, v in comparison.values()],
                          "dollar_scale_source_text": unit_context, "original_reported_revenue_facts": verified_values,
                          "computed_gaap_pct": str(actual_pct), "filing_displayed_gaap_pct": str(column_values[2])},
        "current_scope_gate": {"role": role, "reason": reason, "scope_proof_transmission": "not wired"},
    }


def main():
    frozen = read(PEP / "fingerprint.json")
    assert all(hash_bytes((ROOT / file).read_bytes()) == sha for file, sha in frozen["runtime_sha256"].items())
    run = PEP / "live-01"
    prior_poc = EX / "analytical-table-bypass-poc/result.json"
    fixture, = read(prior_poc)["cases"]["PEP/Q_REV_001"]["additional_candidates"]
    saved = read(run / "settings.json")
    spec = tuple(saved[k] for k in ("cik", "accession", "stem", "filed", "current", "prior"))
    company = app.structured.run_company(run, saved["ticker"], spec)
    req = app.structured.evaluate(company)["Q_REV_001"]["R1"]
    assert req["status"] == "Pass"
    verified_row, = req["rows"]
    html = (run / "PEP.html").read_text(encoding="utf-8-sig")
    tree = BeautifulSoup(html, "html.parser")
    filing = company["filing"]
    docs = app.paragraphs(html, filing)
    tables, _ = index_tables(html, filing, docs)
    by_id = {row["id"]: row for row in docs}
    fiscal = read(run / "fiscal-metadata.json")
    assert all(x["status"] == "verified" and x["period_end"] in verified_row["values"] for x in fiscal.values())
    html_tables = tree.find_all("table")
    context = (filing, docs, by_id, narrative_nodes(tree), html_tables,
               {t["id"]: t for t in tables}, fiscal, verified_row["values"])
    table_id = fixture["id"]
    pointer_id = fixture["scope_source"]["id"]
    proof = verify(context, table_id, fixture["row_number"], pointer_id)
    assert proof["current_scope_gate"]["reason"] == "unconfirmed_financial_scope"
    table = html_tables[proof["table"]["number"] - 1]
    raw_rows = table.find_all("tr")
    negatives = []
    for n, raw_row in enumerate(raw_rows, 1):
        if proof["table"]["header_row"] < n < proof["table"]["row"]:
            try:
                verify(context, table_id, n, pointer_id)
            except ScopeUnconfirmed as failure:
                negatives.append({"control": "same_table_segment", "row": n,
                                  "label": cleaned(raw_row.find(["td", "th"])), "reason": str(failure)})
            else:
                raise AssertionError("Segment passed consolidated scope proof.")
    try:
        verify(context, table_id, fixture["row_number"], None)
    except ScopeUnconfirmed as failure:
        negatives.append({"control": "total_without_cross_reference", "reason": str(failure)})
    else:
        raise AssertionError("Total passed without a link.")
    assert len(negatives) == len(proof["document_segment_list"]["entries"]) + 1
    save(HERE / "scope-proof.json", {
        "positive": proof, "negative_controls": negatives, "api_calls": 0,
        "candidate_runtime_sha256": frozen["runtime_tree_sha256"],
        "input_sha256": {f.relative_to(ROOT).as_posix(): hash_bytes(f.read_bytes())
                         for f in (run / "PEP.html", run / "PEP.json", run / "fiscal-metadata.json", prior_poc)},
    })
    print(json.dumps({"positive": proof["status"], "negative_controls_rejected": len(negatives),
                      "current_scope_gate": proof["current_scope_gate"]}))


if __name__ == "__main__":
    main()
