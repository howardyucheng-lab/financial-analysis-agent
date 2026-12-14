"""Deterministic-control injections and controls for the gate, with fake model answers. Offline."""
import copy

import pytest

import gate
from assessment import build_payload, window

PATH = ["Item 7. MD&A", "Liquidity"]
DOCS = [
    {"id": "p0", "text": "Liquidity overview for the year.", "section_path": PATH},
    {"id": "p1", "text": "Cash from operations increased in 2025 compared to 2024 due to higher earnings.",
     "section_path": PATH},
    {"id": "p2", "text": "The increase was partially offset by:", "section_path": PATH},
    {"id": "p3", "text": "Higher inventory purchases.", "section_path": PATH},
    {"id": "q1", "text": "Unrelated text in another section.", "section_path": ["Item 7. MD&A", "Debt"]},
]
FACTS = {"target_year": 2025, "statement": {"status": "unknown"}, "definitions": {}}


def payload(passage="p1", quote=None, metric="operating_cash_flow", docs=DOCS):
    quote = quote or next(d["text"] for d in docs if d["id"] == passage)
    question = {"company": "Acme", "metric": metric, "scope": "consolidated", "target_year": 2025,
                "comparison_year": 2024, "definitions": {}}
    return build_payload(question, [{"candidate_id": "c1", "passage_id": passage, "quote": quote}], docs)


def answer(data, **changes):
    candidate = data["candidates"][0]
    quote = [{"passage_id": candidate["passage_id"], "text": candidate["quote"]}]
    base = {"judgement": "aligned", "evidence": quote}
    item = {"candidate_id": "c1", "evidence_set": [candidate["passage_id"]],
            "entity": {**base, "explained_entity": "Acme"},
            "period": {**base, "reporting_year": 2025, "comparison_year": 2024, "event_years": []},
            "scope": {**base, "value": "consolidated", "name": None},
            "metric": {**base, "value": data["question"]["metric"]},
            "basis": {"judgement": "aligned", "evidence": [], "value": "not_applicable"},
            "causal": {**base, "value": "stated_cause"}, "support": "direct", "reason": "fake"}
    for key, value in changes.items():
        item[key] = {**item[key], **value} if isinstance(item.get(key), dict) else value
    return {"assessments": [item]}


def decide(data, output, facts=FACTS):
    return gate.authorise(data, output, facts)["c1"]


def test_clean_candidate_is_authorised():
    data = payload()
    assert decide(data, answer(data))["authorised"]


def test_expanded_evidence_set_is_authorised():
    data = payload("p2")
    both = [{"passage_id": "p2", "text": DOCS[2]["text"]}, {"passage_id": "p3", "text": DOCS[3]["text"]}]
    result = decide(data, answer(data, evidence_set=["p2", "p3"], causal={"evidence": both}))
    assert result["authorised"] and result["evidence_set"] == ["p2", "p3"]


def test_comparison_and_event_years_do_not_reject():
    data = payload()
    assert decide(data, answer(data, period={"reporting_year": None, "event_years": [2019]}))["authorised"]


def test_window_stays_inside_the_section():
    assert window(DOCS, "p3") == ["p1", "p2", "p3"]


@pytest.mark.parametrize("changes, reason", [
    ({"evidence_set": ["p1", "q1"]}, "evidence_set_outside_window"),
    ({"evidence_set": ["p1", "p3"]}, "evidence_set_not_adjacent"),
    ({"evidence_set": ["p2"]}, "evidence_set_outside_window"),
    ({"causal": {"evidence": [{"passage_id": "p1", "text": "due to a new contract"}]}}, "evidence_not_verbatim"),
    ({"causal": {"evidence": [{"passage_id": "p3", "text": "Higher inventory purchases."}]}},
     "causal_evidence_outside_set"),
    ({"causal": {"evidence": []}}, "no_substantive_cause"),
    ({"causal": {"value": "composition_only"}}, "no_substantive_cause"),
    ({"causal": {"value": "co_movement"}}, "no_substantive_cause"),
    ({"entity": {"judgement": "uncertain"}}, "entity_uncertain"),
    ({"scope": {"judgement": "mismatch"}}, "scope_mismatch"),
    ({"metric": {"evidence": []}}, "evidence_missing"),
    ({"support": None}, "no_support_level"),
    ({"period": {"reporting_year": 2019}}, "stated_year_conflict"),
    ({"candidate_id": "other"}, "not_assessed"),
    ({"passage_id": "made-up"}, "invalid_output"),
])
def test_injected_violation_is_rejected(changes, reason):
    data = payload()
    result = decide(data, answer(data, **changes))
    assert not result["authorised"] and result["reason"] == reason


def test_bare_lead_in_with_cause_outside_the_set_is_rejected():
    """The shape of H32: the cause cited is the bullet after the nominated lead-in."""
    data = payload("p2")
    outside = [{"passage_id": "p3", "text": DOCS[3]["text"]}]
    assert decide(data, answer(data, causal={"evidence": outside}))["reason"] == "causal_evidence_outside_set"


def test_altered_quote_and_missing_or_duplicate_answers_are_rejected():
    data = payload(quote="Cash from operations doubled.")
    assert decide(data, answer(data))["reason"] == "quote_not_in_passage"
    data = payload()
    assert decide(data, None)["reason"] == "not_assessed"
    twice = answer(data)
    twice["assessments"].append(copy.deepcopy(twice["assessments"][0]))
    assert decide(data, twice)["reason"] == "duplicate_assessment"


@pytest.mark.parametrize("basis, status, reason", [
    ("nci", "unknown", "accounting_basis_conflict"),
    ("including_nci", "nci_present", "accounting_basis_conflict"),
    ("not_stated", "nci_present", "accounting_basis_unresolved"),
    ("not_stated", "unknown", "accounting_basis_unresolved"),
])
def test_net_income_basis(basis, status, reason):
    docs = [{"id": "n1", "text": "Net income rose due to lower taxes.", "section_path": PATH}]
    data = payload("n1", metric="net_income", docs=docs)
    facts = {**FACTS, "statement": {"status": status}}
    assert decide(data, answer(data, basis={"value": basis}), facts)["reason"] == reason
    proven = {**FACTS, "statement": {"status": "no_nci"}}
    assert decide(data, answer(data, basis={"value": "not_stated"}), proven)["authorised"]


def test_defined_subset_heading_is_rejected():
    docs = [{"id": "s1", "text": "Net sales increased due to volume.", "section_path": ["Energy Products"]}]
    data = payload("s1", metric="revenue", docs=docs)
    facts = {**FACTS, "definitions": {"Energy Products": "A segment."}}
    assert decide(data, answer(data), facts)["reason"].startswith("defined_subset")


def test_unaffordable_call_is_not_made():
    data = payload()
    cost = gate.reserve(data)
    assert gate.affordable(data, 0, cost) and not gate.affordable(data, 1, cost)
