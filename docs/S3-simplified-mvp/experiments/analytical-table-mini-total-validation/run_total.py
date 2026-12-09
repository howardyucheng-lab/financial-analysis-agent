"""Re-use the single-call Mini harness with one literal header/Total candidate."""

import copy
import hashlib
import importlib.util
import json
from pathlib import Path
from unittest.mock import patch

from bs4 import BeautifulSoup

HERE = Path(__file__).resolve().parent
EX = HERE.parent
previous = EX / "analytical-table-mini-validation"
spec = importlib.util.spec_from_file_location("previous_mini_harness", previous / "run_mini.py")
harness = importlib.util.module_from_spec(spec)
spec.loader.exec_module(harness)


def main():
    poc_file = EX / "analytical-table-bypass-poc/result.json"
    poc = harness.read(poc_file)
    candidate, = poc["cases"]["PEP/Q_REV_001"]["additional_candidates"]
    proof = harness.read(EX / "analytical-table-scope-proof/scope-proof.json")["positive"]
    table = proof["table"]
    assert candidate["id"] == table["id"]
    source_path = harness.PEP / "live-01/PEP.html"
    soup = BeautifulSoup(source_path.read_text(encoding="utf-8-sig"), "html.parser")
    raw = soup.find_all("table")[table["number"] - 1]
    assert hashlib.sha256(str(raw).encode()).hexdigest() == table["table_sha256"]
    rows = raw.find_all("tr")
    header = " ".join(" ".join(row.stripped_strings) for row in rows[:table["header_row"]]).strip()
    total = " ".join(rows[table["row"] - 1].stripped_strings)
    original_text = candidate["source_text"]
    assert total == table["literal_row"] and header in original_text and total in original_text
    # Keep the row break explicit. A match across it is not a literal source span.
    text = header + "\n" + total
    modified = copy.deepcopy(poc)
    row, = modified["cases"]["PEP/Q_REV_001"]["additional_candidates"]
    row.update(text=text, source_text=text)
    original_read = harness.read
    harness.HERE = HERE
    harness.STAGE = "analytical-table-mini-total-validation"
    if (HERE / "input.json").exists():
        raise SystemExit("Controlled test already started; no second dispatch.")
    harness.save("provenance.json", {"filing_url": table["source_url"], "table": table["number"],
        "table_sha256": table["table_sha256"], "header_rows": [1, table["header_row"]],
        "total_row": table["row"], "header": header, "total": total,
        "input_groups_are_noncontiguous_in_original": True,
        "baseline_mini_input_sha256": hashlib.sha256((previous / "input.json").read_bytes()).hexdigest()})
    with patch.object(harness, "read", lambda path: modified if path == poc_file else original_read(path)):
        harness.main()
    result = harness.read(HERE / "result.json")
    before = harness.read(previous / "input.json")
    after = harness.read(HERE / "input.json")
    for field in ("model", "output_cap", "temperature_or_reasoning", "official_fingerprint"):
        assert before[field] == after[field]
    assert before["payload"]["passages"][:15] == after["payload"]["passages"][:15]
    assert {k:v for k,v in before["payload"].items() if k != "passages"} == {
        k:v for k,v in after["payload"].items() if k != "passages"}
    citations = []
    for link in result.get("table_links", []):
        quote = link["source_quote"]
        citations.append({"quote": quote, "role": link["role"],
                          "literal_in_original_full_table": bool(quote and quote in original_text),
                          "literal_in_single_source_group": bool(quote and (quote in header or quote in total)),
                          "exact_total_row": quote == total})
    harness.save("comparison.json", {"baseline": original_read(previous / "result.json")["table_assessment"],
        "row_level": result.get("table_assessment"), "row_level_citations": citations,
        "fixed_first_15": True, "sol_calls": 0, "final_answer_calls": 0})


if __name__ == "__main__":
    main()
