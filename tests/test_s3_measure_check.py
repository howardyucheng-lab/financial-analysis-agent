"""BC-60/75/84/90: with S3_MEASURE_CHECK=on (and S3_SECOND_REVIEW=on) the measure the second model names must be the one the question
asks for. Off by default. Model calls are stubbed (harness of the B1 tests); no API calls."""
import importlib.util
import json
from pathlib import Path

import pytest
from test_s3_second_review import mini, roles
from test_s3_semantic_review_b1 import MDA, NCI, NET, REV, app, doc, harness, sol_output  # noqa: F401

from s3_components import measure_check as M

ROOT = Path(__file__).resolve().parents[1]
SCOPE = {"company": "Example Corporation", "several": False, "headings": ["consumer", "paint stores group"],
         "parts": {"consumer": [" consumer "], "paint stores group": [" paint stores group ", " paint "]}}
ELSEWHERE = ["Item 7. MD&A", "Overview", "Total Operating Revenues"]           # no heading the rules know as company-wide
REASON = "Net revenues increased in 2025, driven by higher net pricing."
OPI = "Identify management explanation that directly addresses why operating income changed."
OCF = "Identify management explanation of the operating cash flow change."


@pytest.fixture
def on(harness, monkeypatch):  # noqa: F811
    """Both switches on. What company_index saves once per filing is given here."""
    monkeypatch.setenv(M.SWITCH, "on")
    monkeypatch.setenv(M.NEEDS, "on")
    scope, original = dict(SCOPE), app.run_question
    monkeypatch.setattr(app, "run_question", lambda qid, q, company, *rest: original(qid, q, {**company, "measure_scope": scope}, *rest))
    build, calls = harness
    return build, calls, scope


def reason(rec, identity="p0"):
    return next(r["reason"] for r in rec["scope_authorization"] if r["id"] == identity)


# ---- the names
YES = {"Q_REV_001": "total_net_sales|Consolidated total revenues|company_net_operating_revenues|group_revenues|example_net_revenue|consolidated_net_revenue",
       "Q_OPI_001": "income_from_operations|consolidated_operating_earnings|GAAP operating profit|consolidated_operating_income",
       "Q_OPM_001": "operating_profit_margin|consolidated_operating_margin_rate|consolidated_reported_operating_income_margin",
       "Q_NPM_001": "net_margin|consolidated_net_income_margin", "Q_NET_001": "net_income_attributable_to_common_shareholders|net_earnings_attributable_to_example",
       "Q_INT_001": "total_interest_expense|interest_expense_net_of_interest_capitalized|interest_expense_net_of_capitalized_interest|interest_expense_less_amount_capitalized",
       "Q_OCF_001": "net_cash_provided_by_operating_activities|cash_flows_from_operations|operating_cash_flow", "Q_INV_001": "total_inventories", "Q_AR_001": "accounts_receivable"}
NO = {"Q_REV_001": "consumer_net_sales|paint_stores_group_net_sales|same_store_sales|organic_net_revenue|cost_of_sales|deferred_revenue|north_america_segment_net_revenue|sales_volume|average_selling_price|company_operated_store_revenue|unknown|",
      "Q_OPI_001": "adjusted_operating_income|operating_margin|consolidated_operating_margin|ebitda|gross_profit|operating_expenses|income_before_taxes|segment_operating_income|corporate_operating_loss",
      "Q_OPM_001": "operating_income|segment_operating_margin|gross_margin", "Q_NPM_001": "consolidated|net_income|operating_margin|net_revenue",
      "Q_NET_001": "net_income_including_noncontrolling_interests|net_income_attributable_to_noncontrolling_interests|adjusted_net_income|earnings_per_share|comprehensive_income",
      "Q_INT_001": "interest_expense_net|net_interest_expense|interest_income|interest_expense_net_of_interest_income|capitalized_interest|interest_expense_before_capitalized_interest",
      "Q_OCF_001": "free_cash_flow|cash_used_in_investing_activities|changes_in_working_capital", "Q_INV_001": "inventory_write_downs", "Q_AR_001": "receivables_turnover"}


@pytest.mark.parametrize("wanted, qid, label", [(w, q, x) for w, d in ((True, YES), (False, NO)) for q, s in d.items() for x in s.split("|")])
def test_names(wanted, qid, label):
    state, why, code = M.compare(qid, label, company="Example Corporation", parts=SCOPE["parts"], parent_confirmed=wanted)
    assert (state == M.MATCH) is wanted and (why is None) is wanted and (code is None) is wanted
    assert code is None or code in app.__dict__["generate_report"].__globals__["SCOPE_REVIEW_REASONS"]      # every refusal has a text in the report


# BC-94: the second model repeated a word of the requirement ("as reported in the income statement") and was refused for it.
def own_wording():
    for qid, measure in M.ASKED.items():
        text = M.IN_WORDS[measure]
        short, _, extra = text.partition(" (")
        yield from ((qid, x) for x in dict.fromkeys([short, text, f"{short} {extra.split(',')[0]}"]))


@pytest.mark.parametrize("qid, label", own_wording())
def test_the_comparison_reads_the_words_of_the_requirement(qid, label):
    assert M.compare(qid, label, "Example", parent_confirmed=True) == M.compare(qid, label.replace(" ", "_"), "Example", parent_confirmed=True) == (M.MATCH, None, None)


@pytest.mark.parametrize("wanted, qid, labels", [
    (True, "Q_INT_001", "income_statement_interest_expense|interest_expense_income_statement|consolidated_income_statement_interest_expense"),
    (True, "Q_INV_001", "total_inventory_balance|ending_inventory_balance"), (True, "Q_AR_001", "accounts_receivable_balance"),
    (True, "Q_OPI_001", "consolidated_operating_income_amount"), (True, "Q_OPM_001", "operating_margin_ratio"), (True, "Q_NPM_001", "net_margin_ratio"),
    (False, "Q_INT_001", "income_statement_interest_expense_net|income_statement_net_interest_expense|income_statement_interest_income|north_america_segment_income_statement_interest_expense|income_statement"),
    (False, "Q_INV_001", "inventory_allowance_balance|balance|consumer_inventory_balance|receivables_balance"), (False, "Q_AR_001", "allowance_for_receivables_balance|inventory_balance"),
    (False, "Q_OPI_001", "adjusted_operating_income_amount|operating_income_ratio|operating_margin_ratio|segment_operating_income_amount"),
    (False, "Q_OPM_001", "operating_margin_amount|operating_income_ratio|gross_margin_ratio|segment_operating_margin_ratio"), (False, "Q_NPM_001", "net_income_ratio|operating_margin_ratio"),
    (False, "Q_REV_001", "revenue_balance|deferred_revenue_balance|revenue_ratio")])
def test_these_words_change_nothing_else(wanted, qid, labels):
    for label in labels.split("|"):
        assert (M.compare(qid, label, "Example Corporation", SCOPE["parts"])[0] == M.MATCH) is wanted, label


def test_net_income_needs_the_filing_to_show_the_basis():
    name = "net_income_attributable_to_example"
    assert M.compare("Q_NET_001", name, "Example")[2] == "unconfirmed_accounting_basis"          # the model's word alone is not enough
    assert M.compare("Q_NET_001", name, "Example", parent_confirmed=True)[0] == M.compare("Q_NET_001", "net_income", no_minority=True)[0] == M.MATCH
    assert M.compare("Q_NET_001", "net_income_attributable_to_noncontrolling_interests", parent_confirmed=True, no_minority=True)[0] == M.MISMATCH


def test_the_filing_names_its_own_segments():
    html = ('<html><ix:nonNumeric name="dei:EntityRegistrantName" id="a">Example Corporation</ix:nonNumeric>'
            + "".join(f'<xbrldi:explicitMember dimension="us-gaap:StatementBusinessSegmentsAxis">ex:{n}Member</xbrldi:explicitMember>'
                      for n in ("PaintStoresGroup", "ConsumerSegment", "AllOtherSegments", "CorporateAndEliminations"))
            + "<p>The Paint Stores Group sells to contractors. Our consumer business sells to stores.</p></html>")
    got = M.filing_scope(html)
    assert got["company"] == "Example Corporation" and not got["several"] and json.loads(json.dumps(got)) == got
    assert set(got["parts"]) == {"paint stores group", "consumer"} and got["parts"]["paint stores group"] == [" paint ", " paint stores group "]
    assert M.filing_scope(html + '<ix:nonNumeric name="dei:EntityRegistrantName" id="b">Example Finance LLC</ix:nonNumeric>')["several"]


# ---- the switch
@pytest.mark.parametrize("value, second", [(None, "on"), ("", "on"), ("off", "on"), ("true", "on"), ("1", "on"), ("on", ""), ("on", None)])
def test_nothing_changes_unless_both_switches_are_on(harness, monkeypatch, value, second):  # noqa: F811
    for name, v in ((M.SWITCH, value), (M.NEEDS, second)):
        monkeypatch.delenv(name, raising=False) if v is None else monkeypatch.setenv(name, v)
    build, calls = harness                                                                     # no measure_scope: reading it would fail
    rec, _ = build("Q_REV_001", REV, [doc("p0", REASON, ELSEWHERE)], mini((1, REASON, "direct")), sol_output(1, REASON))
    assert calls == [app.MINI] and roles(rec) == {"p0": None} and "named_measure_check" not in rec["scope_authorization"][0]
    assert M.requirement("Q_REV_001", REV) == REV


def test_the_text_is_added_for_the_second_model_only(on):
    build, calls, _ = on
    rec, ctx = build("Q_OPI_001", OPI, [doc("p0", REASON, MDA)], mini((1, REASON, "direct")), sol_output(1, REASON, basis="consolidated_operating_income"))
    assert rec["sol_input"]["requirement"].startswith(OPI + " Partial means") and "(the amount, not the margin)" in rec["sol_input"]["requirement"]
    assert ctx.descriptions == OPI and rec["sol_input"]["passages"] == ctx.inputs["passages"]
    assert M.requirement("Q_CA_002", OPI) == OPI                                               # a question without a measure to compare


def test_the_text_is_the_one_that_was_checked():
    path = ROOT / "docs/S3-simplified-mvp/experiments/v1.2-prompt-clarity-test/run_test.py"
    assert importlib.util.spec_from_file_location("x", path) and " ".join(M.REQUIREMENT.split()) in " ".join(path.read_text(encoding="utf-8").replace('"\n', "").replace('"', "").split())


# ---- more is accepted: the scope was not confirmed, the measure is
def test_a_passage_with_unconfirmed_scope_is_decided_by_the_named_measure(on):
    build, calls, _ = on
    rec, ctx = build("Q_REV_001", REV, [doc("p0", REASON, ELSEWHERE)], mini((1, REASON, "direct")), sol_output(1, REASON, basis="consolidated_total_operating_revenues", target="something else"))
    row, = rec["scope_authorization"]
    assert calls == [app.MINI, app.SOL] and rec["second_review"]["passages"] == ["p0"]
    assert (row["role"], row["reason"]) == ("partial", "confirmed_by_measure") and row["named_measure_check"]["rule_before"] == "unconfirmed_financial_scope"
    assert ctx.causes["p0"]["spans"][0]["financial_scope_check"] == "confirmed_by_measure"


def test_a_reason_for_interest_expense_named_after_the_income_statement_is_used(on):
    build, _, _ = on
    text = "Interest expense was $230 million in 2025 and $169 million in 2024. The 2025 increase in expense reflects interest on the bonds issued in November 2024."
    said = lambda name: build("Q_INT_001", "Identify management explanation of the interest expense change.", [doc("p0", text, ["PART II", "FINANCIAL OVERVIEW", "Interest Expense"])],  # noqa: E731
                              mini((1, text, "direct")), sol_output(1, text, basis=name))[0]["scope_authorization"][0]
    good, net = said("income_statement_interest_expense"), said("income_statement_interest_expense_net")
    assert good["role"] and good["reason"] == "confirmed_by_measure" and not net["role"] and net["reason"] == "financial_metric_mismatch"


@pytest.mark.parametrize("change", [{"support": "none"}, {"support": None}, {"basis": "unknown"}, {"basis": ""}, {"basis": "consumer_net_sales"}, {"basis": "consolidated_operating_income"}, {"quote": "Net revenues increased for a made up reason."}])
def test_the_name_alone_is_not_enough(on, change):
    build, calls, _ = on
    said = {"quote": REASON, "basis": "consolidated_net_revenue", **change}
    rec, ctx = build("Q_REV_001", REV, [doc("p0", REASON, ELSEWHERE)], mini((1, REASON, "direct")), sol_output(1, said.pop("quote"), **said))
    assert calls == [app.MINI, app.SOL] and not any(roles(rec).values()) and ctx.causes == {}


def test_another_year_is_refused(on):
    build, _, _ = on
    answer = sol_output(1, REASON, basis="consolidated_net_revenue")
    answer["claims"][0]["period_matches"] = False
    assert build("Q_REV_001", REV, [doc("p0", REASON, ELSEWHERE)], mini((1, REASON, "direct")), answer)[1].causes == {}


@pytest.mark.parametrize("path, text, several, sent", [
    (["Item 7. MD&A", "Consumer"], REASON, False, False),                                       # heading of one segment (from the filing's tags): not even sent
    (["Item 7. MD&A", "International operations"], REASON, False, False),                       # heading of a region that the filing does not tag
    (ELSEWHERE, REASON, True, False),                                                          # several companies in one filing
    (ELSEWHERE, "Net revenues in the Consumer business increased, driven by higher prices.", False, True)])  # the sentence is about one segment
def test_one_part_of_the_company_is_refused_even_with_the_right_name(on, path, text, several, sent):
    build, calls, scope = on
    scope["several"] = several
    rec, ctx = build("Q_REV_001", REV, [doc("p0", text, path)], mini((1, text, "direct")), sol_output(1, text, basis="consolidated_net_revenue"))
    assert (app.SOL in calls) is sent and ctx.causes == {} and reason(rec) == "unconfirmed_financial_scope"


def test_a_segment_named_as_the_cause_is_accepted(on):
    build, _, _ = on
    text = "Net revenues increased, driven by higher volume in the Consumer business."
    assert roles(build("Q_REV_001", REV, [doc("p0", text, ELSEWHERE)], mini((1, text, "direct")), sol_output(1, text, basis="consolidated_net_revenue"))[0]) == {"p0": "partial"}


# ---- less is accepted: the scope rule was satisfied, the measure is not the asked one
@pytest.mark.parametrize("qid, basis, code", [
    ("Q_REV_001", "paint_stores_group_net_sales", "different_financial_scope"),                 # BC-75
    ("Q_OPI_001", "consolidated_operating_margin", "financial_metric_mismatch"),               # BC-84
    ("Q_OPI_001", "segment_result", "unconfirmed_financial_metric")])
def test_a_passage_about_something_else_is_refused(on, qid, basis, code):
    build, _, _ = on
    rec, ctx = build(qid, OPI, [doc("p0", REASON, MDA)], mini((1, REASON, "direct")), sol_output(1, REASON, basis=basis, target=basis))
    assert (roles(rec), reason(rec), ctx.causes) == ({"p0": None}, code, {})


def test_without_the_second_answer_nothing_is_accepted(on):
    build, _, _ = on
    rec, _ = build("Q_REV_001", REV, [doc("p0", REASON, MDA)], mini((1, REASON, "direct")), None, sol_error=RuntimeError("stub"))
    assert rec["evaluation_error"] and "scope_authorization" not in rec
    assert M.decide("Q_REV_001", {"support": "direct", "quote": REASON}, {"text": REASON}, "consolidated", "direct", "company_level_section", SCOPE, False, False)[:2] == (None, "semantic_review_unconfirmed")


def test_the_two_texts_of_the_model_are_no_longer_compared(on):
    """BC-90: a parent net income passage was refused because the model wrote the asked measure in other words."""
    build, _, _ = on
    text = "Net income attributable to Example decreased; net income fell due to higher interest."
    for basis, wanted in (("net_income_attributable_to_example", "partial"), ("consolidated_net_income", None), ("consolidated_net_income_including_noncontrolling_interests", None)):
        rec, _ = build("Q_NET_001", NET, [doc("p0", text, MDA)], mini((1, text, "direct")), sol_output(1, text, basis=basis, target="parent_net_income"), statement=NCI)
        assert roles(rec) == {"p0": wanted}, basis


def test_a_conflict_the_first_model_sees_does_not_hide_the_passages_from_the_second(on):
    build, calls, _ = on
    up, down = "Operating cash flow increased due to higher earnings.", "Operating cash flow decreased due to tax payments."
    docs = [doc("p0", up, MDA), doc("p1", down, ELSEWHERE)]
    rec, _ = build("Q_OCF_001", OCF, docs, mini((1, up, "direct"), (2, down, "direct")), sol_output(1, up, basis="consolidated_operating_cash_flow"))
    assert calls == [app.MINI, app.SOL] and rec["second_review"]["passages"] == ["p0", "p1"] and roles(rec) == {"p0": "partial"}


# ---- the filing is read once per run, saved with it, and read again when a saved run is checked
@pytest.mark.parametrize("value", ["", "on"])
def test_the_run_saves_what_the_filing_calls_its_parts(tmp_path, monkeypatch, value):
    from types import SimpleNamespace

    from test_s3_presentation import filing
    monkeypatch.setenv(M.SWITCH, value)
    monkeypatch.setenv(M.NEEDS, "on")
    for name, stub in {"OpenAI": lambda **k: None, "embed": lambda *a: [], "paragraphs": lambda *a: []}.items():
        monkeypatch.setattr(app, name, stub)
    (tmp_path / "EXM.html").write_text(filing(), encoding="utf-8")
    app.company_index(SimpleNamespace(args=SimpleNamespace(ticker="EXM"), out=tmp_path, company={"filing": {}}, info={}))
    saved = json.loads((tmp_path / "structured.json").read_text(encoding="utf-8"))
    assert saved.get("measure_scope") == ({"company": "Example Corp", "several": False, "headings": [], "parts": {}} if value else None)


@pytest.mark.parametrize("value, basis, shown", [("", "total_operating_income", ("related", [])), ("on", "total_operating_income", ("supported", ["p1"])),
                                                 ("on", "consolidated_operating_margin", ("related", []))])
def test_the_report_and_the_rules_use_the_same_comparison(tmp_path, monkeypatch, value, basis, shown):
    from test_s3_presentation import reasons, show, sol
    monkeypatch.setenv(M.SWITCH, value)
    monkeypatch.setenv(M.NEEDS, "on")
    q = show(tmp_path / "run", record=lambda r: r.update(sol=sol(basis=basis)))
    kind, accepted = shown
    assert [e["id"] for e in q["explanations"]] == accepted and (q["explanations"][0]["support"] if accepted else reasons(q)[0]) == kind
