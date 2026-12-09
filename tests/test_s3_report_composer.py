import copy
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from s3_report_composer import compose_question, compose_run, markdown, read, write_report

EX = ROOT / "docs/S3-simplified-mvp/experiments"
RUNS = {
    "SBUX": ("sbux-source-replay-e2e/live-01", 11),
    "PEP": ("pep-one-click-candidate-acceptance/live-01", 5),
    "KO": ("ko-e2e-retrieval-evaluation/live-01", 1),
    "CAT": ("final-answer-step5/live/CAT", 1),
    "AAPL": ("final-answer-step5/live/AAPL", 1),
}


@pytest.mark.parametrize("ticker", RUNS)
def test_saved_run_preserves_content(ticker, tmp_path):
    path, total = RUNS[ticker]
    source = EX / path
    if not source.is_dir():
        pytest.skip("Saved acceptance run unavailable")
    originals = {f.name: f.read_bytes() for f in source.iterdir() if f.is_file()}
    report = write_report(source, tmp_path / "first")
    write_report(source, tmp_path / "second")
    assert report["ticker"] == ticker
    assert len(report["questions"]) == total
    for name in ("investigation-report.json", "investigation-report.md"):
        assert (tmp_path / "first" / name).read_bytes() == (tmp_path / "second" / name).read_bytes()
    assert all((source / name).read_bytes() == payload for name, payload in originals.items())
    for q in report["questions"]:
        saved = read(source / (q["question_id"] + ".json"))
        assert q["verified_findings"] == saved.get("financial_metrics", [])
        assert q["requirements"] == saved.get("registry", {}).get("requirements", [])
        assert q["execution_status"] == saved["status"]
        assert [x["claim"] for x in q["authorized_explanations"]] == saved.get("claims", [])
        assert q["limitations_follow_up"]["information_gaps"] == saved.get("information_gaps", [])
        for kind, data in q["structured_reconciliation"].items():
            assert data == saved[kind]
        for obs in q["review_observations"]:
            source_row = next(x for x in saved["candidates"] if x["id"] == obs["id"])
            assert obs["source_url"] == source_row["source_url"]
    if ticker == "SBUX":
        questions = {q["question_id"]: q for q in report["questions"]}
        assert questions["Q_DEBT_001"]["structured_reconciliation"]["debt_reconciliation"]["residual_usd"] == "7900000"
        for key in ("Q_OCF_001", "Q_INT_001"):
            assert any(r["stage"] == "scope_rejection" for r in questions[key]["review_observations"])
        assert all(not questions[key]["authorized_explanations"] for key in (
            "Q_OCF_001", "Q_INT_001", "Q_REV_001", "Q_INV_001", "Q_NET_001", "Q_NPM_001"))


def test_missing_fields_and_rejected_saved_claim(tmp_path):
    (tmp_path / "selection.json").write_text(json.dumps({"questions": ["Q_OCF_001"]}), encoding="utf-8")
    report = compose_run(tmp_path)
    assert report["questions"][0]["execution_status"] == "unavailable"
    assert "No saved question result." in markdown(report)
    record = {"claims": [{"claim": "Model sentence", "evidence_ids": ["a"]}],
              "evidence": [{"id": "a", "source_url": "https://example.test", "text": "Context"}],
              "scope_authorization": [{"id": "a", "source_url": "https://example.test", "quote": "Context",
                                       "reason": "different_financial_scope", "role": None}]}
    before = copy.deepcopy(record)
    q = compose_question("Q_OCF_001", record, {})
    assert not q["authorized_explanations"]
    assert q["limitations_follow_up"]["untraceable_saved_claims"] == record["claims"]
    assert q["review_observations"][0]["quote"] == "Context"
    assert record == before


def test_latest_graph_report_uses_saved_status_and_groups_evidence():
    source = EX / "sbux-final-langgraph-e2e/live-01"
    if not source.is_dir():
        pytest.skip("Saved Graph acceptance run unavailable")
    report = compose_run(source)
    q = {row["question_id"]: row for row in report["questions"]}
    expected = {
        "Q_OPM_001": "Pending Financial Scope Verification",
        "Q_OCF_001": "Pending Financial Scope Verification",
        "Q_INT_001": "Pending Financial Scope Verification",
        "Q_INV_001": "Insufficient Evidence",
        "Q_OPI_001": "Partially Answered",
        "Q_CA_001": "Answered", "Q_CL_001": "Answered",
        "Q_DEBT_001": "Partial Reconciliation",
    }
    for key, status in expected.items():
        assert q[key]["display_status"] == status
    for key, row in q.items():
        original = read(source / f"{key}.json")
        assert row["requirements"] == original["registry"]["requirements"]
        assert row["verified_findings"] == original["financial_metrics"]
        assert [x["claim"] for x in row["authorized_explanations"]] == original["claims"]
        assert row["limitations_follow_up"]["information_gaps"] == original["information_gaps"]
    output = markdown(report)
    ocf = output.split("## Q_OCF_001", 1)[1].split("\n## ", 1)[0]
    assert ocf.count("live-p0327") == 1
    assert ocf.count("unconfirmed_financial_scope") == 1
    assert len(q["Q_OCF_001"]["evidence_cards"]) == 1
    assert "6,095.60" in ocf and "4,747.50" in ocf and "-22.12" in ocf
    assert ocf.index("Investigation Summary") < ocf.index("Candidate Evidence & Review") < ocf.index("Technical Details")
    assert "Structured Reconciliation" not in ocf and "Authorized Explanations" not in ocf
    assert q["Q_INV_001"]["evidence_status"] == "Context Only"
    debt = output.split("## Q_DEBT_001", 1)[1]
    assert "USD million 7.90" in debt and "缺口與後續查核" in debt
    previous = compose_run(EX / "sbux-source-replay-e2e/live-01")
    opm = next(x for x in previous["questions"] if x["question_id"] == "Q_OPM_001")
    assert opm["display_status"] == "Answered" and opm["authorized_explanations"]


def test_card_preserves_cross_stage_span_relationship():
    candidate = {"id": "e1", "text": "Short passage. Longer passage.", "source_url": "https://example.test"}
    record = {"candidates": [candidate], "status": "completed", "mini": {"parsed": {"links": [
        {"evidence_index": 1, "source_quote": "Short passage.", "role": "direct"},
    ]}}, "sol": {"parsed": {"claims": [
        {"index": 1, "quote": "Longer passage.", "support": "partial"},
    ]}}, "scope_authorization": [
        {"id": "e1", "source_url": candidate["source_url"], "quote": "Longer passage.",
         "role": None, "reason": "unconfirmed_financial_scope"},
    ]}
    card, = compose_question("example", record, {})["evidence_cards"]
    assert card["spans"] == ["Short passage.", "Longer passage."]
    assert [(x["stage"], x["quote"]) for x in card["records"]] == [
        ("mini", "Short passage."), ("sol", "Longer passage."), ("scope_rejection", "Longer passage."),
    ]
