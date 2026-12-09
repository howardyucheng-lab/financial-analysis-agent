import importlib.util
import json
from pathlib import Path

import pytest
from bs4 import BeautifulSoup


ROOT = Path(__file__).resolve().parents[1]
EX = ROOT / "docs/S3-simplified-mvp/experiments"
path = EX / "stage7-costco-holdout/prototype.py"
spec = importlib.util.spec_from_file_location("current_subtotal_boundaries", path)
structured = importlib.util.module_from_spec(spec)
spec.loader.exec_module(structured)
END = "2025-12-31"


def heading(text):
    return f"<tr><td>{text}</td><td></td></tr>"


def cell(label, concept, value, context="current", unit="usd"):
    return (f'<tr><td>{label}</td><td><ix:nonfraction id="{concept}" name="us-gaap:{concept}" '
            f'contextref="{context}" unitref="{unit}" scale="6">{value}</ix:nonfraction></td></tr>')


@pytest.mark.parametrize(
    ("section", "line", "changes", "passes"),
    [
        ("Assets", cell("Cash", "CashAndCashEquivalentsAtCarryingValue", 5), "", True),
        ("Current assets", cell("Cash", "CashAndCashEquivalentsAtCarryingValue", 5), "", False),
        ("Assets", cell("Cash", "CashAndCashEquivalentsAtCarryingValue", 5, "prior"), "", False),
        ("Assets", cell("Cash", "CashAndCashEquivalentsAtCarryingValue", 5, unit="eur"), "", False),
        ("Assets", cell("Property", "PropertyPlantAndEquipmentNet", 5), "", False),
        ("Assets", cell("Cash", "CashAndCashEquivalentsAtCarryingValue", 4), "", False),
        ("Assets", cell("Cash", "CashAndCashEquivalentsAtCarryingValue", 5), heading("Another grouping"), False),
        ("Assets", cell("Cash", "CashAndCashEquivalentsAtCarryingValue", 5),
         "<tr><td></td><td>Held for sale group</td></tr>", False),
        ("Assets", cell("Cash", "CashAndCashEquivalentsAtCarryingValue", 5),
         "<tr><td></td><td>&nbsp;</td></tr>", True),
        ("Assets", cell("Cash", "CashAndCashEquivalentsAtCarryingValue", 5), "duplicate", False),
    ],
)
def test_current_group_boundaries(section, line, changes, passes):
    total = cell("Total Current Assets", "AssetsCurrent", 5)
    ending = total * 2 if changes == "duplicate" else changes + total
    soup = BeautifulSoup(f"<table>{heading(section)}{line}{ending}</table>", "html.parser")
    facts = {tag["name"].split(":")[1]: {"units": {"USD": [
        {"accn": "sample", "form": "10-K", "filed": "2026-02-01", "end": END,
         "val": int(tag.get_text()) * 1_000_000},
    ]}} for tag in soup.find_all("ix:nonfraction")}
    rows = structured.current_section_fallback(
        soup.table, 1, {"current": (None, END), "prior": (None, "2024-12-31")}, {"usd"},
        END, {}, facts, "sample", "2026-02-01", "https://example.test/filing",
    )
    assert bool(rows) == passes
    if passes:
        assert [row["values"][END]["usd"] for row in rows] == ["5000000", "5000000"]


@pytest.mark.parametrize(("ticker", "run"), [
    ("SBUX", "sbux-source-replay-e2e/live-01"),
    ("PEP", "pep-one-click-candidate-acceptance/live-01"),
    ("MDLZ", "mdlz-holdout-e2e/live-01"),
])
def test_saved_balance_sheets(ticker, run):
    folder = EX / run
    if not folder.is_dir():
        pytest.skip("Saved acceptance input unavailable")
    settings = json.loads((folder / "settings.json").read_bytes())
    args = tuple(settings[key] for key in ("cik", "accession", "stem", "filed", "current", "prior"))
    results = structured.evaluate(structured.run_company(folder, ticker, args))
    if ticker != "MDLZ":
        before = json.loads((folder / "structured.json").read_bytes())["requirements"]
        for qid in ("Q_CA_001", "Q_CL_001"):
            assert results[qid] == before[qid]
    else:
        for qid, amount, count in (("Q_CA_001", "12951000000", 6), ("Q_CL_001", "21864000000", 7)):
            r1 = results[qid]["R1"]
            assert r1["status"] == "Pass" and len(r1["rows"]) == count
            assert r1["reconciliation"]["component_sum_usd"] == amount
            assert r1["reconciliation"]["reported_total_usd"] == amount
            assert all("#" in row["values"][settings["current"]]["citation"] for row in r1["rows"])
