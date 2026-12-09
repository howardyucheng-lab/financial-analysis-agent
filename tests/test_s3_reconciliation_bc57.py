"""BC-57: NetIncomeLoss starts the cash-flow reconciliation only when ProfitLoss and NCI are absent."""
import importlib.util
import json
import re
import sys
from decimal import Decimal
from pathlib import Path
from urllib.parse import unquote

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from s3_reconciliation import reconciliation  # noqa: E402

EX = ROOT / "docs/S3-simplified-mvp/experiments"
HTML = EX / "three-company-golden-preflight/sources/UNP.html"
RUN = EX / "three-company-bc56-e2e/live-UNP"


@pytest.fixture(scope="module")
def unp():
    if not HTML.exists() or not (RUN / "structured.json").exists():
        pytest.skip("Saved UNP sources unavailable")
    spec = importlib.util.spec_from_file_location("bc57_structured", EX / "stage7-costco-holdout/prototype.py")
    structured = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(structured)
    filing = json.loads((RUN / "structured.json").read_bytes())["filing"]
    return HTML.read_bytes().decode("utf-8-sig"), filing, structured


def run(unp, html=None, current="2025-12-31", income_basis=None):
    source, filing, structured = unp
    return reconciliation(html or source, filing, current, 100885, structured, income_basis=income_basis)


def tag_id(row):
    return unquote(row["source_url"].split("#", 1)[1])


def retag(html, element_id, name):
    pattern = re.compile(r'(<ix:nonFraction[^>]*\bid="' + re.escape(element_id) + r'"[^>]*>)')
    tag, = pattern.findall(html)
    return html.replace(tag, re.sub(r'name="[^"]+"', f'name="{name}"', tag))


def test_unp_fallback_verifies_ten_rows_with_zero_residual(unp):
    result = run(unp)
    assert result["status"] == "verified"
    rows = result["rows"]
    assert len(rows) == 10
    assert (rows[0]["label"], rows[0]["concept"], rows[0]["value"]) == ("Net income", "us-gaap:NetIncomeLoss", "7138000000")
    assert rows[-1]["value"] == "9290000000"
    assert sum(Decimal(r["value"]) for r in rows[:-1]) == Decimal(rows[-1]["value"])
    assert len({r["evidence_id"] for r in rows}) == 10 and all("#" in r["source_url"] for r in rows)
    assert result["start_concept"] == {"expected": "us-gaap:ProfitLoss", "used": "us-gaap:NetIncomeLoss",
                                       "income_statement_basis": "unknown",
                                       "fallback_reason": "The cash flow statement has no ProfitLoss and no noncontrolling-interest "
                                                          "fact; the income statement could not confirm whether a noncontrolling "
                                                          "interest exists."}


def test_profitloss_takes_priority_when_present(unp):
    start = run(unp)["rows"][0]
    result = run(unp, retag(unp[0], tag_id(start), "us-gaap:ProfitLoss"))
    assert result["status"] == "verified" and result["rows"][0]["concept"] == "us-gaap:ProfitLoss"
    assert "start_concept" not in result  # no fallback, output unchanged from ac22c780


def test_noncontrolling_interest_refuses_fallback(unp):
    adjustment = run(unp)["rows"][1]
    html = retag(unp[0], tag_id(adjustment), "us-gaap:NetIncomeLossAttributableToNoncontrollingInterest")
    result = run(unp, html)
    assert result["status"] == "data_unavailable" and "noncontrolling" in result["reason"]


def test_duplicate_start_row_is_rejected(unp):
    adjustment = run(unp)["rows"][1]
    result = run(unp, retag(unp[0], tag_id(adjustment), "us-gaap:NetIncomeLoss"))
    assert result["status"] == "data_unavailable" and "uniquely located" in result["reason"]


def test_wrong_period_is_rejected(unp):
    assert run(unp, current="2023-06-30")["status"] == "data_unavailable"


def test_nonzero_residual_is_rejected(unp):
    source = unp[0]
    depreciation = run(unp)["rows"][1]
    pattern = re.compile(r'(<ix:nonFraction[^>]*\bid="' + re.escape(tag_id(depreciation)) + r'"[^>]*>)2,465')
    assert len(pattern.findall(source)) == 1
    result = run(unp, pattern.sub(r"\g<1>2,466", source))
    assert result["status"] == "data_unavailable" and result["reported"] == "9290000000"


# ---- independent review follow-up (2026-12-09): NCI that appears only in the income statement -------------------

def test_fallback_refused_when_income_statement_shows_nci(unp):
    result = run(unp, income_basis={"status": "nci_present", "periods": {}})
    assert result == {"status": "data_unavailable", "reason": "NetIncomeLoss fallback refused: the income statement shows "
                                                              "net income attributable to noncontrolling interests."}


def test_fallback_with_income_statement_no_nci_states_it(unp):
    result = run(unp, income_basis={"status": "no_nci", "periods": {}})
    assert result["status"] == "verified" and len(result["rows"]) == 10
    assert result["start_concept"]["income_statement_basis"] == "no_nci"
    assert result["start_concept"]["fallback_reason"].endswith("the income statement shows no noncontrolling interest.")


def test_runner_reads_income_statement_basis_before_reconciliation():
    source = (ROOT / "scripts/run_s3_mvp.py").read_text(encoding="utf8")
    basis, recon = source.index('company["income_statement_basis"]=income_statement_basis('), source.index(
        'company["cash_flow_reconciliation"]=reconciliation(')
    assert basis < recon and 'income_basis=company["income_statement_basis"]' in source


def test_reviewer_counterexample_nci_only_in_income_statement_is_refused(unp):
    """Reviewer R5: one income-statement fact retagged as NCI. The BC-61 reading must now block the fallback."""
    from bs4 import BeautifulSoup
    from s3_accounting_basis import income_statement_basis
    source, filing, structured = unp
    soup = BeautifulSoup(source, "html.parser")
    _, matches = structured.find_statements(soup)
    income = soup.find_all("table")[matches["income"][0] - 1]
    tag = next(t for t in income.find_all("ix:nonfraction") if "incometax" in t.get("name", "").lower())
    mutated = retag(source, tag["id"], "us-gaap:NetIncomeLossAttributableToNoncontrollingInterest")
    assert run(unp, mutated)["status"] == "verified"  # without the income statement reading (pre-fix behaviour)
    basis = income_statement_basis(BeautifulSoup(mutated, "html.parser"), 100885, ["2024-12-31", "2025-12-31"], structured)
    assert basis["status"] == "nci_present"
    assert run(unp, mutated, income_basis=basis)["status"] == "data_unavailable"
