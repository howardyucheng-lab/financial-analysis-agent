"""BC-62: a passage governed by a causal lead-in may support only the financial metric that lead-in names.

Governance comes from document structure (BC-58 trigger and stop rules), not from how a passage reached the
candidates. Excerpts are MDLZ FY2025 10-K wording. The check may only veto.
"""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from s3_metric_alignment import governance, metric_check, metrics_named  # noqa: E402

EX = ROOT / "docs/S3-simplified-mvp/experiments"
MDA = ["Item 7. MD&A", "Consolidated Results of Operations"]
P0347 = ("Operating Income – Operating income decreased $2,797 million (44.1%) to $3,548 million in 2025, Adjusted Operating "
         "Income (1) decreased $822 million (13.9%) to $5,074 million and Adjusted Operating Income on a constant currency "
         "basis decreased $916 million (15.5%) to $4,980 million due to the following:")
P0349 = ("During 2025, we realized higher net pricing, which was more than offset by increased input costs and unfavorable "
         "volume/mix.")
P0350 = "Total selling, general and administrative expenses decreased $266 million from 2024, which was net of several unfavorable factors."
P0351 = ("Currency-related items, due to favorable currency translation rate changes and the impact of extreme pricing in "
         "Argentina increased operating income by $94 million.")


def doc(pid, text, path=MDA):
    return {"id": pid, "text": text, "section_path": path}


def mdlz_docs():
    return [doc("p0338", "Net Revenues – Net revenues increased in 2025, driven by higher net pricing."),
            doc("p0347", P0347), doc("p0348", "(1) Adjusted Operating Income is a non-GAAP financial measure."),
            doc("p0349", P0349), doc("p0350", P0350), doc("p0351", P0351),
            doc("p0352", "Operating income margin decreased from 17.4% in 2024 to 9.2% in 2025.")]


GOV = governance(mdlz_docs())


def check(role, qid, pid, quote, gov=GOV):
    return metric_check(role, qid, pid, quote, gov)


def test_governance_follows_bc58_window_and_skips_footnote():
    assert set(GOV) == {"p0349", "p0350", "p0351"}
    assert GOV["p0349"]["lead_metrics"] == ["adjusted_operating_income", "operating_income"]


def test_lexicon_keeps_related_metrics_apart():
    assert metrics_named("Operating income margin decreased") == ["operating_margin"]
    assert metrics_named("Adjusted Operating Income decreased") == ["adjusted_operating_income"]
    assert metrics_named("Net revenues and operating income rose") == ["operating_income", "revenue"]
    assert metrics_named("higher net pricing and input costs") == []


# ---- negative ------------------------------------------------------------------------------------------------

def test_p0349_rejected_for_revenue():
    role, reason, c = check("partial", "Q_REV_001", "p0349", P0349)
    assert (role, reason) == (None, "financial_metric_mismatch")
    assert c["lead_in_id"] == "p0347" and c["question_metric"] == "revenue" and "p0347" in c["review_item"]


def test_p0350_from_top15_is_governed_too():
    assert check("partial", "Q_REV_001", "p0350", P0350)[:2] == (None, "financial_metric_mismatch")


def test_p0351_names_operating_income_not_revenue():
    assert check("partial", "Q_REV_001", "p0351", P0351)[:2] == (None, "financial_metric_mismatch")


def test_operating_income_is_not_operating_margin():
    assert check("partial", "Q_OPM_001", "p0349", P0349)[:2] == (None, "financial_metric_mismatch")


@pytest.mark.parametrize("qid", ["Q_NET_001", "Q_NPM_001", "Q_OCF_001"])
def test_governed_passages_rejected_for_other_questions(qid):
    assert check("partial", qid, "p0349", P0349)[:2] == (None, "financial_metric_mismatch")


def test_adjusted_only_lead_in_does_not_support_operating_income():
    docs = [doc("a", "Adjusted Operating Income decreased $822 million due to the following:"), doc("b", "Higher raw material costs.")]
    assert check("partial", "Q_OPI_001", "b", "Higher raw material costs.", governance(docs))[:2] == (None, "financial_metric_mismatch")


# ---- positive ------------------------------------------------------------------------------------------------

def test_p0351_kept_for_operating_income():
    role, reason, c = check("partial", "Q_OPI_001", "p0351", P0351)
    assert (role, reason) == ("partial", None) and c["basis"] == "quote_names_question_metric"


def test_p0349_kept_for_operating_income_through_lead_in():
    role, reason, c = check("partial", "Q_OPI_001", "p0349", P0349)
    assert (role, reason) == ("partial", None) and c["basis"] == "lead_in_names_question_metric" and c["multi_metric"]


def test_ungoverned_passage_and_unmapped_question_are_not_checked():
    assert check("direct", "Q_REV_001", "p0338", "Net revenues increased") == ("direct", None, None)
    assert check("direct", "Q_REV_001", "p0347", P0347) == ("direct", None, None)
    assert check("partial", "Q_CA_001", "p0349", P0349) == ("partial", None, None)


# ---- multi-metric, topic change, unclear ----------------------------------------------------------------------

def test_lead_in_naming_two_metrics_does_not_authorize_an_unlabelled_passage():
    # B1/F3b (developer instruction 2026-12-09): a multi-metric lead-in alone cannot attribute the passage.
    docs = [doc("a", "Net revenues and operating income increased due to the following:"), doc("b", "Higher volume in snacks.")]
    gov = governance(docs)
    for qid in ("Q_REV_001", "Q_OPI_001"):
        role, reason, c = check("partial", qid, "b", "Higher volume in snacks.", gov)
        assert (role, reason) == (None, "ambiguous_financial_metric") and c["multi_metric"]


def test_topic_header_ends_governance():
    docs = [doc("a", P0347), doc("b", P0349), doc("c", "Income Taxes – Our effective tax rate increased.")]
    assert set(governance(docs)) == {"b"}


@pytest.mark.parametrize("docs", [
    [doc("a", P0347), doc("b", P0349, ["Item 7. MD&A", "Liquidity"])],
    [doc("a", P0347), doc("b", "Segment results in North America declined.")],
])
def test_new_section_or_local_scope_ends_governance(docs):
    assert governance(docs) == {}


def test_lead_in_without_metric_is_unconfirmed():
    docs = [doc("a", "The change increased compared with the prior year due to the following:"), doc("b", "Higher pricing.")]
    assert check("partial", "Q_REV_001", "b", "Higher pricing.", governance(docs))[:2] == (None, "unconfirmed_financial_metric")


def test_window_is_three_passages():
    docs = [doc("a", P0347)] + [doc(f"b{i}", f"Driver {i}.") for i in range(5)]
    assert set(governance(docs)) == {"b0", "b1", "b2"}


# ---- veto only ------------------------------------------------------------------------------------------------

def test_veto_only():
    assert check(None, "Q_OPI_001", "p0351", P0351)[:2] == (None, None)
    role, reason, c = check(None, "Q_REV_001", "p0349", P0349)
    assert (role, reason) == (None, None) and c["result"] == "financial_metric_mismatch"
    assert check("partial", "Q_OPI_001", "p0349", P0349)[0] == "partial"


# ---- runner wiring on saved MDLZ records ------------------------------------------------------------------------

@pytest.fixture(scope="module")
def mdlz_saved_docs():
    path = EX / "bc61-final-e2e/live-MDLZ"
    if not (path / "MDLZ.html").exists():
        pytest.skip("Saved MDLZ sources unavailable")
    import run_s3_mvp as app
    filing = json.loads((path / "structured.json").read_bytes())["filing"]
    return app.paragraphs((path / "MDLZ.html").read_text(encoding="utf-8-sig"), filing)


def _ctx(qid, docs):
    from types import SimpleNamespace
    import run_s3_mvp as app
    path = EX / "bc61-final-e2e/live-MDLZ"
    rec = json.loads((path / f"{qid}.json").read_bytes())
    sol = (rec.get("sol") or {}).get("parsed")
    if sol:
        status, reason = sol["status"], sol["reason"]
        links = [{**l, "limitation": "Scope: " + l["basis"]} for l in sol["claims"] if l["period_matches"]]
    else:  # Mini-only route: rebuild links exactly as question_mini does
        m, = [r for r in rec["mini"]["parsed"]["requirement_evaluations"] if r["requirement_id"] == "R2"]
        status, reason = m["status"], m["reason"]
        filtered = [l for l in rec["mini"]["parsed"]["links"] if l["requirement_id"] == "R2"]
        links = app.cause_links({**m, "passages": rec["mini"]["parsed"]["passages"]}, filtered, len(rec["candidates"]))
    structured = json.loads((path / "structured.json").read_bytes())
    ctx = SimpleNamespace(status=status, reason=reason, candidates=rec["candidates"], qid=qid,
                          rec={"sol": rec["sol"]} if sol else {}, causes={}, links=links,
                          docs=docs, args=SimpleNamespace(fiscal_metadata=json.loads((path / "fiscal-metadata.json").read_bytes())),
                          scope_definitions=structured.get("financial_scope_definitions", {}),
                          target_scope=rec["target_financial_scope"], company=structured)
    app.question_authorization(ctx)
    return ctx, rec


def roles(entries):
    return {e["id"][-5:]: (e["role"], e["reason"]) for e in entries}


def test_runner_rejects_saved_p0349_for_revenue(mdlz_saved_docs):
    ctx, saved = _ctx("Q_REV_001", mdlz_saved_docs)
    before, after = roles(saved["scope_authorization"]), roles(ctx.rec["scope_authorization"])
    assert before["p0349"] == ("partial", "explicit_consolidated")
    assert after["p0349"] == (None, "financial_metric_mismatch")
    assert {k: v for k, v in after.items() if k != "p0349"} == {k: v for k, v in before.items() if k != "p0349"}
    assert "0001628280-26-005345-live-p0349" not in ctx.causes and "0001628280-26-005345-live-p0338" in ctx.causes


def test_runner_keeps_saved_p0351_for_operating_income(mdlz_saved_docs):
    ctx, saved = _ctx("Q_OPI_001", mdlz_saved_docs)
    assert roles(ctx.rec["scope_authorization"]) == roles(saved["scope_authorization"])
