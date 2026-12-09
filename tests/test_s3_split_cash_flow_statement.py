import importlib.util
from pathlib import Path

import pytest
from bs4 import BeautifulSoup


PROTOTYPE = (Path(__file__).resolve().parents[1] /
             "docs/S3-simplified-mvp/experiments/stage7-costco-holdout/prototype.py")
spec = importlib.util.spec_from_file_location("split_cash_flow_structured", PROTOTYPE)
structured = importlib.util.module_from_spec(spec)
spec.loader.exec_module(structured)


def split_statement(heading, financing_context):
    return f"""
        <div>{heading}</div>
        <table><tr><td>
          <ix:nonfraction name="us-gaap:{structured.OCF}" contextref="annual">20</ix:nonfraction>
          <ix:nonfraction name="us-gaap:NetCashProvidedByUsedInInvestingActivities"
                          contextref="annual">10</ix:nonfraction>
        </td></tr></table>
        <table><tr><td>Page footer</td></tr></table>
        <table><tr><td>
          <ix:nonfraction name="us-gaap:NetCashProvidedByUsedInFinancingActivities"
                          contextref="{financing_context}">5</ix:nonfraction>
        </td></tr></table>
    """


@pytest.mark.parametrize(("heading", "context", "expected"), [
    ("Example and subsidiaries Consolidated Statements of Cash&nbsp;Flows (USD in millions)", "annual", [1]),
    ("Selected cash flow information", "annual", []),
    ("Consolidated Statements of Cash Flows", "different", []),
    ("Consolidated Statement of Cash Flows</div><div>Example, Inc. and Subsidiaries</div>"
     "<div>Fiscal years ended December 27, 2025, December 28, 2024 and December 30, 2023</div>"
     "<div>(in millions)", "annual", [1]),
    ("Consolidated Statement of Cash Flows</div><div>Selected disclosure</div>"
     "<div>(in millions)", "annual", []),
])
def test_split_statement_requires_caption_and_matching_continuation(heading, context, expected):
    statements, candidates = structured.find_statements(
        BeautifulSoup(split_statement(heading, context), "html.parser")
    )
    assert candidates["flow"] == expected
    assert ("flow" in statements) == bool(expected)


def test_multiple_split_statements_remain_ambiguous():
    statement = split_statement("Consolidated Statements of Cash Flows", "annual")
    statements, candidates = structured.find_statements(BeautifulSoup(statement * 2, "html.parser"))
    assert candidates["flow"] == [1, 4]
    assert "flow" not in statements
