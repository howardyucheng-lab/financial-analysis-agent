"""Regression tests for the grounding check and for the frozen prompt and scoring logic. No model call.

  pytest docs/S3-simplified-mvp/experiments/v1.1-semantic-shadow/test_shadow_eval.py

The check had two opposite risks: failing correct evidence (which hid a Mini false authorisation behind a
checker defect), and accepting fabricated evidence once loosened.
"""
import json

import pytest

import freeze
import run_shadow as shadow

PAYLOAD = {"quote": "Revenue rose due to higher volume.", "passage": "Revenue rose due to higher volume. Costs fell.",
           "heading": "Item 7. MD&A > Results", "lead_in": "", "previous": ["Overview."], "next": "",
           "definitions": {"MP&E": "Caterpillar and its subsidiaries, excluding Financial Products."},
           "segments": ["Compute And Networking", "Graphics"], "products": [], "geographies": ["Europe"]}


def judged(source="quote", text="Revenue rose", entity=None, verdict="aligned", evidence=None):
    pieces = [{"source": source, "text": text}] if evidence is None else evidence
    field = {"value": "x", "evidence": pieces}
    return {"explanation_target": field, "reporting_scope": {**field, "scope_entity": entity}, "metric": field,
            "causal_relationship": field, "verdict": verdict}


@pytest.mark.parametrize("source,text", [
    ("quote", "Revenue rose"), ("definitions", "Graphics"), ("definitions", "Europe"),
    ("definitions", "MP&E: Caterpillar and its subsidiaries, excluding Financial Products."),
    ("previous", "Overview."),
])
def test_copied_evidence_passes(source, text):
    assert shadow.invalid_evidence(judged(source, text), PAYLOAD) == []


@pytest.mark.parametrize("source,text", [
    ("quote", "Revenue fell"), ("quote", "Costs fell."), ("definitions", "Aftermarket Services"),
    ("definitions", "MP&E includes Financial Products"), ("lead_in", "Revenue rose"), ("quote", "  "),
])
def test_fabricated_or_misattributed_evidence_fails(source, text):
    assert shadow.invalid_evidence(judged(source, text), PAYLOAD)


@pytest.mark.parametrize("entity", ["Compute & Networking", "Compute & Networking and Graphics",
                                    "Compute And Networking; Graphics"])
def test_declared_entity_spellings_pass(entity):
    assert "scope_entity" not in shadow.invalid_evidence(judged(entity=entity), PAYLOAD)


@pytest.mark.parametrize("entity", ["Atlantis", "Graphics and Atlantis", "Europe, Atlantis"])
def test_undeclared_entity_fails(entity):
    assert "scope_entity" in shadow.invalid_evidence(judged(entity=entity), PAYLOAD)


def test_aligned_without_evidence_never_authorises():
    answer = judged(evidence=[])
    row = {"judgement": answer, "invalid_evidence": shadow.invalid_evidence(answer, PAYLOAD)}
    assert row["invalid_evidence"] and shadow.decision(row) == "uncertain"
    assert not any(shadow.architectures(row, row).values())


def test_saved_mini_failures_stay_visible_after_regrading():
    """The five development false authorisations must be reported, not absorbed by the grounding check."""
    cases = shadow.load_cases()
    saved = json.loads((shadow.HERE / "dev-results-v1.json").read_text(encoding="utf-8"))
    result = shadow.score(shadow.regrade(saved["rows"], cases), shadow.load_labels())["architectures"]
    assert result["M"]["false_authorisation"] == ["D02", "D05", "D19", "D21", "D27"]
    assert result["S"] == {"false_authorisation": [], "false_rejection": []}


def test_prompt_and_scoring_are_frozen():
    assert freeze.fingerprint() == json.loads(freeze.RECORD.read_text(encoding="utf-8"))["fingerprint"]
