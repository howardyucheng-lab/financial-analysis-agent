"""AC4 and section 12.6: presentation rules, checked on the saved Cached Demo outputs."""

import importlib.util
import json
import re

import pytest
from s3_ui import presentation as p
from s3_ui import run_store

RUN_IDS = [
    "MDLZ-da2f8ed9",
    "UNP-1c7a5f6b",
    "ORCL-1c7a5f6b",
    "SHW-bb9bd377",
    "SHW-1c7a5f6b",
    "VZ-bb9bd377",
    "VZ-1c7a5f6b",
]


def _engine_module(name):
    path = run_store.APP.parent / "scripts" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"_ui_parity_{name}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def runs():
    return {t: run_store.load_demo(t) for t in RUN_IDS}


def test_disclaimer_is_fixed():
    assert "Review aid only" in p.DISCLAIMER
    assert "not confirmed financial risks" in p.DISCLAIMER
    assert "does not make credit decisions" in p.DISCLAIMER


def test_authorized_and_unauthorized_are_separate(runs):
    for run in runs.values():
        for q in run.questions:
            split = p.split_cards(q)
            ids = [{c["id"] for c in split[k]} for k in ("authorized", "candidates", "context")]
            assert not (ids[0] & ids[1] or ids[0] & ids[2] or ids[1] & ids[2])
            for card in split["candidates"]:
                view = p.candidate_view(card)
                assert view["reasons"] and all(r["text"] for r in view["reasons"])


def test_candidate_rejection_reason_codes_are_shown():
    vz = run_store.load_demo("VZ-1c7a5f6b").question("Q_NET_001")
    codes = {
        r["code"] for c in p.split_cards(vz)["candidates"] for r in p.candidate_view(c)["reasons"]
    }
    assert "accounting_basis_mismatch" in codes


@pytest.mark.parametrize(
    "run_id,qid",
    [
        ("MDLZ-da2f8ed9", "Q_NPM_001"),
        ("MDLZ-da2f8ed9", "Q_NET_001"),
        ("UNP-1c7a5f6b", "Q_NET_001"),
        ("VZ-1c7a5f6b", "Q_REV_001"),
    ],
)
def test_refusals_read_as_not_disclosed(run_id, qid):
    q = run_store.load_demo(run_id).question(qid)
    assert q["display_status"] in p.REFUSAL_STATUSES
    assert p.answer_mode(q) == "refusal"
    assert p.REFUSAL_TEXT == "Not directly disclosed in the filing / could not be confirmed"
    label, tone, _ = p.status_label(q["display_status"])
    assert tone == "neutral" and "error" not in label.lower()


def test_objective_only_questions(runs):
    q = runs["MDLZ-da2f8ed9"].question("Q_CA_001")
    assert p.answer_mode(q) == "objective_only"


def test_no_metric_is_labelled_gaap(runs):
    texts = []
    for run in runs.values():
        for name in run.signal_order:
            s = run.signals[name]
            texts += [p.signal_label(name), p.rule_text(s), p.observed_text(s), p.result_text(s)]
        for q in run.questions:
            texts += [p.question_title(q["question_id"]), *p.rationale(q["question_id"]).values()]
            texts += [p.status_label(q["display_status"])[0]]
    assert not [t for t in texts if re.search(r"\bGAAP\b", t)]
    assert "non-GAAP" in p.NON_GAAP_NOTE


def test_status_labels_cover_composer_statuses():
    composer = _engine_module("s3_report_composer")
    assert set(composer.STATUS_LABELS) == set(p.STATUS)
    assert set(p.REFUSAL_STATUSES) <= set(p.STATUS)


def test_rejection_reasons_match_delivery_report():
    delivery = _engine_module("s3_delivery_report")
    for code, text in delivery.SCOPE_REVIEW_REASONS.items():
        assert p.REJECTION_REASONS[code] == text


def test_engine_value_matches_composer(runs):
    composer = _engine_module("s3_report_composer")
    for run in runs.values():
        for q in run.questions:
            for f in q["verified_findings"]:
                ours = p.engine_value(f["value"], f["unit"])
                theirs = composer.formatted(f["value"], f["unit"])
                assert ours[0] == theirs[0]
                if f["unit"] == "USD":
                    assert ours[1] == theirs[1]


def test_signal_values_follow_screening(runs):
    meta = p.signal_meta()
    for run in runs.values():
        for name in run.signal_order:
            s = run.signals[name]
            rule = s.get("rule") or {}
            if rule.get("operator") != "directional":
                kind = meta["rule_units"][rule["unit"]]
                assert p.fmt(rule["threshold"], kind) in p.rule_text(s)
            for row in p.signal_rows(s):
                for key in ("value", "previous", "current"):
                    if key in row and row[key] is None:
                        assert p.fmt(row[key], row["kind"]) == "Not available"
            if s["status"] == "unavailable":
                assert all(m in p.result_text(s) for m in s.get("missing") or [])
            label = p.signal_status(s["status"])[0]
            assert "risk" not in label.lower()


def test_two_period_values_scale_only():
    signal = {
        "name": "operating_margin_deterioration",
        "status": "triggered",
        "rule": {"operator": "lte", "threshold": -0.02, "unit": "margin_change"},
        "values": {
            "previous_margin": 0.17411706594220797,
            "current_margin": 0.0920673638321613,
            "margin_change": -0.08204970211004667,
        },
    }
    assert p.rule_text(signal) == "Change in operating margin at or below −2.0 pp"
    assert p.observed_text(signal) == "−8.2 pp"
    assert [p.fmt(r["value"], r["kind"]) for r in p.signal_rows(signal)] == ["17.4%", "9.2%"]


def test_key_figures_come_from_screening(runs):
    rows = {r["label"]: r for r in run_store.key_figures(runs["MDLZ-da2f8ed9"])}
    values = runs["MDLZ-da2f8ed9"].signals["revenue_profit_divergence"]["values"]
    assert rows["Revenue"]["previous"] == values["previous_revenue"]
    assert p.fmt(rows["Revenue"]["change"], "rel_pct", signed=True) == "+5.8%"
    assert (
        rows["Operating margin"]["change"]
        == runs["MDLZ-da2f8ed9"].signals["operating_margin_deterioration"]["values"][
            "margin_change"
        ]
    )


def test_period_label():
    fiscal = {
        "target": {"fiscal_year": 2025, "period_end": "2025-12-31"},
        "prior": {"fiscal_year": 2024, "period_end": "2024-12-31"},
    }
    assert p.period_label("2025-12-31", fiscal) == "FY2025 (2025-12-31)"
    assert p.period_label(["2024-12-31", "2025-12-31"], fiscal).count("FY") == 2
    assert p.period_label(None, fiscal) == "Period not recorded"


def test_report_json_is_unchanged_by_loading(runs):
    for run in runs.values():
        raw = json.loads(
            (run.folder / "composer/investigation-report.json").read_text(encoding="utf-8")
        )
        assert raw["questions"] == run.questions
