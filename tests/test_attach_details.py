from copy import deepcopy

import pytest

from financial_analysis_agent.tools.attach_details import attach_details


@pytest.fixture
def sample():
    source = {"ticker": "TEST", "fiscal_year": 2025, "value": 10}
    signal = {"name": "cash", "status": "triggered", "sources": [source], "missing": []}
    report = {"ticker": "TEST", "signals": [signal], "counts": {"triggered": 1}}
    detail = {**deepcopy(signal), "rule": {"threshold": 1}, "values": {"ratio": 0.5}}
    return report, [detail]


def test_attach_preserves_inputs_and_returns_independent_data(sample):
    report, details = sample
    original_report, original_details = deepcopy(report), deepcopy(details)
    result = attach_details(report, details)
    assert result["signals"][0]["values"]["ratio"] == 0.5
    result["signals"][0]["sources"][0]["value"] = 999
    result["signals"][0]["rule"]["threshold"] = 2
    assert report == original_report
    assert details == original_details


@pytest.mark.parametrize("field", ["status", "sources", "missing"])
def test_mismatched_context_is_rejected(sample, field):
    report, details = sample
    details[0][field] = {"status": "not_triggered", "sources": [], "missing": ["x"]}[field]
    with pytest.raises(ValueError, match="mismatch"):
        attach_details(report, details)


def test_duplicate_and_unknown_names_rejected(sample):
    report, details = sample
    with pytest.raises(ValueError, match="Duplicate detail"):
        attach_details(report, details + details)
    with pytest.raises(ValueError, match="absent"):
        attach_details(report, [dict(details[0], name="other")])
    report["signals"].append(deepcopy(report["signals"][0]))
    with pytest.raises(ValueError, match="Duplicate signal"):
        attach_details(report, details)


def test_unmatched_signals_and_empty_details_are_preserved(sample):
    report, _ = sample
    assert attach_details(report, []) == report
