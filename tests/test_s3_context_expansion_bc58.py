"""BC-58: conditional context expansion after a causal lead-in, plus its adversarial boundaries."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from s3_context_expansion import expand  # noqa: E402
from s3_scope import authorization_role  # noqa: E402

SECTION = ["Item 7. MD&A", "Consolidated Results of Operations"]
LEAD = "Operating income decreased $2,797 million (44.1%) to $3,548 million in 2025 due to the following:"


def doc(n, text, section=SECTION):
    return {"id": f"x-live-p{n:04d}", "text": text, "section_path": list(section)}


def ids(passages):
    return [p["id"][-5:] for p in passages]


def test_following_causes_in_same_section_are_added_with_metadata():
    docs = [doc(1, LEAD), doc(2, "Higher net pricing was more than offset by increased input costs."),
            doc(3, "Selling, general and administrative expenses decreased $266 million."),
            doc(4, "Currency-related items increased operating income by $94 million.")]
    out, audit = expand([docs[0]], docs)
    assert ids(out) == ["p0001", "p0002", "p0003", "p0004"]
    added = out[1]
    assert added["retrieval_method"] == "context_expansion" and added["trigger_passage_id"] == docs[0]["id"]
    assert added["relationship"] == "follows_causal_lead_in" and added["document_order"] == 2
    assert added["section_path"] == SECTION and [a["added"][-5:] for a in audit] == ["p0002", "p0003", "p0004"]


def test_at_most_three_following_passages():
    docs = [doc(1, LEAD)] + [doc(n, f"Cause number {n} explained in plain words here.") for n in range(2, 7)]
    out, _ = expand([docs[0]], docs)
    assert ids(out) == ["p0001", "p0002", "p0003", "p0004"]


def test_new_section_stops():
    docs = [doc(1, LEAD), doc(2, "Higher pricing raised results this year.", ["Item 7. MD&A", "Liquidity"])]
    out, audit = expand([docs[0]], docs)
    assert ids(out) == ["p0001"] and audit[0]["reason"] == "new_section"


def test_different_financial_topic_stops():
    docs = [doc(1, LEAD), doc(2, "Higher pricing raised operating results."),
            doc(3, "Income Taxes - Our 2025 effective tax rate was 25.9%, compared with 23.5%.")]
    out, audit = expand([docs[0]], docs)
    assert ids(out) == ["p0001", "p0002"] and audit[-1]["reason"] == "new_topic"


def test_local_scope_stops():
    docs = [doc(1, LEAD), doc(2, "North America segment operating income increased due to pricing.")]
    out, audit = expand([docs[0]], docs)
    assert ids(out) == ["p0001"] and audit[0]["reason"] == "local_scope"


def test_footnote_is_skipped_and_not_counted():
    docs = [doc(1, LEAD), doc(2, "(1)Refer to the Non-GAAP Financial Measures section for more."),
            doc(3, "Higher pricing was offset by input costs."), doc(4, "Lower overhead costs helped."),
            doc(5, "Currency items added $94 million.")]
    out, _ = expand([docs[0]], docs)
    assert ids(out) == ["p0001", "p0003", "p0004", "p0005"]


@pytest.mark.parametrize("text", [
    "Operating income decreased $2,797 million in 2025.",                  # no lead-in
    "The components of other current assets were as follows:",             # lead-in, not causal
    "Refer to the following:",                                             # no change statement
])
def test_no_causal_lead_in_does_not_expand(text):
    docs = [doc(1, text), doc(2, "Higher pricing was offset by input costs.")]
    out, audit = expand([docs[0]], docs)
    assert ids(out) == ["p0001"] and audit == []


def test_existing_candidates_are_not_duplicated():
    docs = [doc(1, LEAD), doc(2, "Higher pricing was offset by input costs."), doc(3, "SG&A decreased.")]
    out, _ = expand([docs[0], docs[2]], docs)
    assert ids(out) == ["p0001", "p0003", "p0002"]


def test_context_metadata_never_grants_scope_authorization():
    docs = [doc(1, LEAD, ["Item 7. MD&A", "Overview"]), doc(2, "Higher pricing was offset by input costs.",
                                                            ["Item 7. MD&A", "Overview"])]
    out, _ = expand([docs[0]], docs)
    expanded = out[1]
    span = {"quote": expanded["text"], "support": "direct"}
    plain = {k: v for k, v in expanded.items() if k not in {"retrieval_method", "trigger_passage_id",
                                                           "relationship", "document_order"}}
    assert authorization_role(expanded, span, "consolidated", {}) == authorization_role(plain, span, "consolidated", {})
    assert authorization_role(expanded, span, "consolidated", {})[0] is None


def test_mdlz_p0347_adds_p0349_and_p0351():
    path = ROOT / "docs/S3-simplified-mvp/experiments/three-company-bc56-e2e/live-MDLZ"
    if not (path / "MDLZ.html").exists():
        pytest.skip("Saved MDLZ sources unavailable")
    import run_s3_mvp as app
    filing = json.loads((path / "structured.json").read_bytes())["filing"]
    docs = app.paragraphs((path / "MDLZ.html").read_text(encoding="utf-8-sig"), filing)
    saved = json.loads((path / "Q_OPI_001.json").read_bytes())["candidates"]
    out, audit = expand(saved, docs)
    assert ids(out[len(saved):]) == ["p0349", "p0351"]  # p0350 is already a candidate
    assert [a.get("added", a.get("stopped_at"))[-5:] for a in audit if a["trigger_passage_id"].endswith("p0347")] == [
        "p0349", "p0351"]
