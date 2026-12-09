"""BC-56: company-wide MD&A headings establish consolidated scope only for quotes without a local scope."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from s3_scope import authorization_role  # noqa: E402

MDA = "Item 7. MD&A"


def role(path, quote, definitions=None, support="direct", target="consolidated"):
    return authorization_role({"section_path": path}, {"quote": quote, "support": support}, target, definitions or {})


def test_unp_operating_activities_is_authorized():
    quote = ("Cash provided by operating activities decreased in 2025 compared to 2024 due to timing of "
             "payments to taxing authorities and purchased tax credits.")
    assert role([MDA, "LIQUIDITY AND CAPITAL RESOURCES", "Operating activities"], quote) == ("direct", "company_level_section")


def test_support_level_is_preserved():
    assert role([MDA, "Summary of Results"], "Net revenues increased due to pricing.", support="partial")[0] == "partial"


@pytest.mark.parametrize("path", [
    [MDA, "RESULTS OF OPERATIONS — FISCAL 2025 COMPARED TO FISCAL 2024", "Segment Information"],
    [MDA, "Results of Operations", "Europe"],
    [MDA, "Overview"],
    ["Item 8. Financial Statements", "Cash Flows"],
    ["Cash Flows"],
])
def test_heading_outside_closed_list_or_outside_mda_stays_rejected(path):
    assert role(path, "Revenue increased due to pricing.") == (None, "unconfirmed_financial_scope")


@pytest.mark.parametrize("quote", [
    "North America operating income decreased due to restructuring costs.",
    "International revenue increased due to new stores.",
    "Segment operating income increased due to pricing.",
    "Our U.S. market revenue increased due to pricing.",
    "Corporate and Other operating loss increased due to severance.",
    "Revenue of our subsidiaries increased due to pricing.",
])
def test_local_scope_named_in_quote_stays_rejected_under_company_heading(quote):
    assert role([MDA, "Financial Highlights"], quote)[0] is None


def test_filing_defined_subset_in_quote_stays_rejected():
    definitions = {"pfna": "is our reportable segment"}
    assert role([MDA, "Summary of Results"], "PFNA net revenue increased due to pricing.", definitions)[0] is None


def test_regional_revenue_quote_is_not_promoted_to_direct():
    quote = "Americas net sales increased primarily due to higher net sales of iPhone."
    assert authorization_role({"section_path": [MDA, "Results of Operations"]}, {"quote": quote, "support": "direct"},
                              "consolidated", {}, regional_revenue=True) != ("direct", "company_level_section")


def test_subset_target_is_not_widened():
    assert role([MDA, "Cash Flows"], "Cash provided by operating activities decreased.", target="pfna")[0] is None
