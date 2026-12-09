"""BC-61: net-income evidence must match the R1 basis (net income attributable to parent).

Synthetic iXBRL income statements; excerpts are real filing wording where noted. The check may only veto.
"""
import importlib.util
import sys
from pathlib import Path

import pytest
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from s3_accounting_basis import basis_check, income_statement_basis, named_bases  # noqa: E402

EX = ROOT / "docs/S3-simplified-mvp/experiments"
CIK = 1234
PRIOR, CURRENT = "2024-12-31", "2025-12-31"
spec = importlib.util.spec_from_file_location("bc61_structured", EX / "stage7-costco-holdout/prototype.py")
structured = importlib.util.module_from_spec(spec)
spec.loader.exec_module(structured)

VZ_P0263 = ("The changes in Consolidated Net Income, Consolidated EBITDA and Consolidated Adjusted EBITDA in the table above "
            "during 2025 compared to 2024 were primarily a result of the factors described above in connection with "
            "consolidated operating revenues and consolidated operating expenses.")
MD = ["Item 7. Management's Discussion and Analysis", "Consolidated Results of Operations"]


def context(cid, start, end, cik=CIK, member=False):
    seg = "<xbrli:segment><xbrldi:explicitMember dimension='a'>b</xbrldi:explicitMember></xbrli:segment>" if member else ""
    return (f"<xbrli:context id='{cid}'><xbrli:entity><xbrli:identifier>{cik}</xbrli:identifier>{seg}</xbrli:entity>"
            f"<xbrli:period><xbrli:startDate>{start}</xbrli:startDate><xbrli:endDate>{end}</xbrli:endDate></xbrli:period></xbrli:context>")


def fact(name, cid, value, **attrs):
    extra = "".join(f" {k}='{v}'" for k, v in attrs.items())
    return f"<td><ix:nonFraction name='us-gaap:{name}' contextRef='{cid}' unitRef='usd' scale='6'{extra}>{value}</ix:nonFraction></td>"


def statement(periods, extra_contexts=""):
    """periods: {context_id: {concept: value}}; contexts c24 = FY2024, c25 = FY2025."""
    rows = {"Revenues": "Revenues", "OperatingIncomeLoss": "Operating income", "ProfitLoss": "Net income",
            "NetIncomeLossAttributableToNoncontrollingInterest": "Less: noncontrolling interests",
            "NetIncomeLoss": "Net income attributable to parent"}
    body = ""
    for concept, label in rows.items():
        cells = "".join(fact(concept, cid, v[concept]) if isinstance(v.get(concept), str) else
                        fact(concept, cid, v[concept][0], **v[concept][1]) for cid, v in periods.items() if concept in v)
        if cells:
            body += f"<tr><td>{label}</td>{cells}</tr>"
    html = (f"<html><body><ix:header><ix:resources>{context('c24', '2024-01-01', PRIOR)}{context('c25', '2025-01-01', CURRENT)}"
            f"{extra_contexts}</ix:resources></ix:header><table>{body}</table></body></html>")
    return income_statement_basis(BeautifulSoup(html, "html.parser"), CIK, [PRIOR, CURRENT], structured)


BASE = {"Revenues": "100", "OperatingIncomeLoss": "20"}


def both(**values):
    return {"c24": {**BASE, **values}, "c25": {**BASE, **values}}


def vz():
    return statement({"c24": {**BASE, "ProfitLoss": "17,949", "NetIncomeLossAttributableToNoncontrollingInterest": "443", "NetIncomeLoss": "17,506"},
                      "c25": {**BASE, "ProfitLoss": "17,608", "NetIncomeLossAttributableToNoncontrollingInterest": "434", "NetIncomeLoss": "17,174"}})


# ---- income statement reading -------------------------------------------------------------------------------

def test_vz_values_show_nci_in_both_periods():
    s = vz()
    assert s["status"] == "nci_present"
    assert {e: p["status"] for e, p in s["periods"].items()} == {PRIOR: "differ", CURRENT: "differ"}
    assert s["periods"][CURRENT]["including_nci"] == "17608000000"


def test_missing_profitloss_alone_is_unknown_not_equal():
    s = statement(both(NetIncomeLoss="7,138"))
    assert s["status"] == "unknown"
    assert all(p["status"] == "unknown" for p in s["periods"].values())


def test_equal_requires_positive_evidence_in_every_period():
    assert statement(both(ProfitLoss="500", NetIncomeLoss="500"))["status"] == "no_nci"
    zero_line = statement(both(NetIncomeLossAttributableToNoncontrollingInterest=("—", {"format": "ixt:fixed-zero"}), NetIncomeLoss="500"))
    assert zero_line["status"] == "no_nci"


def test_nci_in_prior_period_only_counts():
    s = statement({"c24": {**BASE, "ProfitLoss": "510", "NetIncomeLoss": "500"},
                   "c25": {**BASE, "ProfitLoss": "600", "NetIncomeLoss": "600"}})
    assert s["status"] == "nci_present"
    assert s["periods"][PRIOR]["status"] == "differ" and s["periods"][CURRENT]["status"] == "equal"


def test_nci_in_current_period_only_counts():
    s = statement({"c24": {**BASE, "ProfitLoss": "500", "NetIncomeLoss": "500"},
                   "c25": {**BASE, "NetIncomeLossAttributableToNoncontrollingInterest": "3", "NetIncomeLoss": "600"}})
    assert s["status"] == "nci_present"


def test_missing_comparative_period_is_unknown():
    s = statement({"c25": {**BASE, "ProfitLoss": "600", "NetIncomeLoss": "600"}})
    assert s["status"] == "unknown"
    assert s["periods"][PRIOR]["status"] == "unknown" and s["periods"][CURRENT]["status"] == "equal"


def test_missing_netincomeloss_is_unknown():
    s = statement({"c24": {**BASE, "ProfitLoss": "500", "NetIncomeLoss": "500"}, "c25": {**BASE, "ProfitLoss": "600"}})
    assert s["status"] == "unknown"


def test_negative_nci_still_differs():
    s = statement(both(ProfitLoss="490", NetIncomeLossAttributableToNoncontrollingInterest=("10", {"sign": "-"}), NetIncomeLoss="500"))
    assert s["status"] == "nci_present"


def test_dimensional_or_other_entity_facts_are_ignored():
    extra = context("seg", "2025-01-01", CURRENT, member=True) + context("other", "2025-01-01", CURRENT, cik=999)
    s = statement({"c24": {**BASE, "ProfitLoss": "500", "NetIncomeLoss": "500"},
                   "c25": {**BASE, "ProfitLoss": "600", "NetIncomeLoss": "600"},
                   "seg": {"ProfitLoss": "900", "NetIncomeLoss": "1"}, "other": {"ProfitLoss": "900", "NetIncomeLoss": "1"}}, extra)
    assert s["status"] == "no_nci"


def test_conflicting_values_are_unknown():
    html_periods = {"c24": {**BASE, "ProfitLoss": "500", "NetIncomeLoss": "500"}, "c25": {**BASE, "ProfitLoss": "600", "NetIncomeLoss": "600"}}
    s = statement(html_periods)
    assert s["status"] == "no_nci"
    soup = BeautifulSoup(f"<html><body><ix:header><ix:resources>{context('c24', '2024-01-01', PRIOR)}{context('c25', '2025-01-01', CURRENT)}"
                         "</ix:resources></ix:header><table><tr><td>Revenues</td>" + fact("Revenues", "c25", "1") + "</tr><tr><td>OI</td>"
                         + fact("OperatingIncomeLoss", "c25", "1") + "</tr><tr><td>NI</td>" + fact("NetIncomeLoss", "c25", "600")
                         + fact("NetIncomeLoss", "c25", "601") + fact("NetIncomeLoss", "c24", "5") + fact("ProfitLoss", "c24", "5")
                         + fact("ProfitLoss", "c25", "600") + "</tr></table></body></html>", "html.parser")
    assert income_statement_basis(soup, CIK, [PRIOR, CURRENT], structured)["periods"][CURRENT]["status"] == "unknown"


def test_statement_not_located_is_unknown():
    soup = BeautifulSoup("<html><body><table><tr><td>x</td></tr></table></body></html>", "html.parser")
    assert income_statement_basis(soup, CIK, [PRIOR, CURRENT], structured)["status"] == "unknown"


# ---- excerpt classification and veto ------------------------------------------------------------------------

NCI = {"status": "nci_present", "periods": {}}
NO_NCI = {"status": "no_nci", "periods": {}}
UNKNOWN = {"status": "unknown", "periods": {}}


def test_negative_vz_p0263_is_basis_mismatch():
    role, reason, check = basis_check("direct", VZ_P0263, ["FORM 10-K", "Consolidated Net Income, Consolidated EBITDA and Consolidated Adjusted EBITDA"], vz())
    assert (role, reason) == (None, "accounting_basis_mismatch")
    assert "17608000000" in check["review_item"] and "attributable to the parent" in check["review_item"]


@pytest.mark.parametrize("quote", [
    "Net income including noncontrolling interests increased $120 million due to higher volume.",
    "Net income attributable to noncontrolling interests increased due to the joint venture.",
    "Consolidated net earnings decreased primarily due to higher interest expense.",
])
def test_negative_nci_inclusive_or_nci_only_wording_is_rejected(quote):
    assert basis_check("direct", quote, MD, NCI)[:2] == (None, "accounting_basis_mismatch")


def test_negative_same_rule_applies_to_another_company_statement():
    pep = statement({"c24": {**BASE, "ProfitLoss": "9,626", "NetIncomeLossAttributableToNoncontrollingInterest": "48", "NetIncomeLoss": "9,578"},
                     "c25": {**BASE, "ProfitLoss": "8,295", "NetIncomeLossAttributableToNoncontrollingInterest": "55", "NetIncomeLoss": "8,240"}})
    assert basis_check("partial", "Consolidated net income decreased due to restructuring charges.", MD, pep)[:2] == (None, "accounting_basis_mismatch")


def test_unqualified_net_income_with_nci_is_unconfirmed():
    assert basis_check("direct", "Net income decreased primarily due to higher tax expense.", MD, NCI)[:2] == (None, "unconfirmed_accounting_basis")


def test_unknown_statement_rejects_consolidated_and_unqualified_as_unconfirmed():
    for quote in ("Consolidated net income increased due to volume.", "Net income increased due to volume."):
        assert basis_check("direct", quote, MD, UNKNOWN)[:2] == (None, "unconfirmed_accounting_basis")


def test_both_bases_in_one_excerpt_is_unconfirmed():
    quote = "Consolidated net income was $17.6 billion, and net income attributable to Verizon decreased due to lower other income."
    assert basis_check("direct", quote, MD, NCI)[:2] == (None, "unconfirmed_accounting_basis")


@pytest.mark.parametrize("statement_status", [NCI, UNKNOWN, NO_NCI])
def test_positive_parent_wording_keeps_authorization(statement_status):
    for quote in ("Net earnings attributable to Mondelēz International decreased due to mark-to-market impacts.",
                  "Net income attributable to Verizon decreased primarily due to higher depreciation."):
        role, reason, check = basis_check("direct", quote, MD, statement_status)
        assert (role, reason) == ("direct", None) and check["result"] == "aligned"


def test_positive_consolidated_or_unqualified_kept_when_equality_shown():
    for quote in ("Consolidated net income increased due to higher volume.", "Net income increased due to higher volume."):
        assert basis_check("direct", quote, MD, NO_NCI)[:2] == ("direct", None)


def test_positive_heading_resolves_unqualified_excerpt():
    path = ["Item 7. MD&A", "Net Earnings Attributable to Mondelēz International"]
    assert basis_check("direct", "Net earnings decreased due to the items below.", path, NCI)[:2] == ("direct", None)


def test_heading_does_not_override_explicit_inclusive_excerpt():
    path = ["Item 7. MD&A", "Net Income Attributable to Verizon"]
    assert basis_check("direct", VZ_P0263, path, NCI)[:2] == (None, "accounting_basis_mismatch")


def test_excerpt_without_net_income_is_not_checked():
    assert basis_check("direct", "Operating revenues increased due to wireless service growth.", MD, NCI) == ("direct", None, None)


def test_veto_only_never_raises_support_or_reauthorizes():
    assert basis_check("partial", "Net income attributable to Verizon decreased due to tax.", MD, NCI)[0] == "partial"
    role, reason, check = basis_check(None, "Net income attributable to Verizon decreased due to tax.", MD, NCI)
    assert role is None and reason is None and check["result"] == "aligned"
    role, reason, check = basis_check(None, VZ_P0263, MD, NCI)
    assert role is None and reason is None and check["result"] == "accounting_basis_mismatch"


def test_named_bases():
    assert named_bases(VZ_P0263) == {"including_nci"}
    assert named_bases("net income attributable to noncontrolling interests") == {"nci"}
    assert named_bases("net (loss) income attributable to common stockholders") == {"parent"}
    assert named_bases("Operating income rose.") == set()


# ---- runner wiring: replay saved bb9bd377 records through run_s3_mvp.question_authorization ---------------

def saved_context(ticker, qid, basis, docs=()):
    from types import SimpleNamespace
    import json
    import run_s3_mvp as app
    path = EX / f"final-e2e/live-{ticker}"
    if not (path / f"{qid}.json").exists():
        pytest.skip(f"Saved {ticker} {qid} record unavailable")
    rec = json.loads((path / f"{qid}.json").read_bytes())
    sol = rec["sol"]["parsed"]
    structured_json = json.loads((path / "structured.json").read_bytes())
    ctx = SimpleNamespace(
        status=sol["status"], reason=sol["reason"], candidates=rec["candidates"], qid=qid, rec={}, causes={}, docs=list(docs),
        links=[{**l, "limitation": "Scope: " + l["basis"]} for l in sol["claims"] if l["period_matches"]],
        args=SimpleNamespace(fiscal_metadata=json.loads((path / "fiscal-metadata.json").read_bytes())),
        scope_definitions=structured_json.get("financial_scope_definitions", {}),
        target_scope=rec["target_financial_scope"], company={**structured_json, "income_statement_basis": basis})
    app.question_authorization(ctx)
    return ctx, rec


def test_runner_vetoes_saved_vz_net_income_authorization():
    ctx, saved = saved_context("VZ", "Q_NET_001", {"status": "nci_present", "periods": {}})
    assert [(x["role"], x["reason"]) for x in saved["scope_authorization"]] == [("direct", "explicit_consolidated")]
    assert [(x["role"], x["reason"]) for x in ctx.rec["scope_authorization"]] == [(None, "accounting_basis_mismatch")]
    assert ctx.causes == {} and ctx.status == "unresolved"


def test_runner_leaves_non_net_income_question_unchanged():
    ctx, saved = saved_context("MDLZ", "Q_OPI_001", {"status": "nci_present", "periods": {}})
    assert ctx.rec["scope_authorization"] == saved["scope_authorization"]


def test_report_lists_basis_rejection_with_human_review_item():
    from s3_delivery_report import append_unapproved_scope_evidence
    _, _, check = basis_check("direct", VZ_P0263, MD, vz())
    lines = []
    append_unapproved_scope_evidence(lines, {"scope_authorization": [
        {"id": "p0263", "role": None, "reason": "accounting_basis_mismatch", "quote": VZ_P0263, "section_path": MD,
         "source_url": "https://www.sec.gov/x.htm", "accounting_basis_check": check}], "candidates": []})
    text = "\n".join(lines)
    assert "different net income basis" in text and "Human review: The excerpt explains net income including" in text
