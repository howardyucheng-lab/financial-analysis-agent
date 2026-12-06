import pytest

from financial_analysis_agent.agent.experiments.s3_summary import build_final_summary


def test_python_metrics_keep_exact_precision_and_management_text_is_separate():
    metrics = [{"metric_id": "REV_YOY", "label": "Revenue growth", "value": "2.79",
                "unit": "%", "period": "FY2025 vs FY2024", "evidence_ids": []}]
    disclosures = [{"evidence_id": "p0407", "text": "Revenue increased approximately 3%.",
                    "source_url": "sec-url", "relevance": "highly_relevant",
                    "reason": "Consolidated revenue explanation.", "limitation": ""}]
    explanations = [{"evidence_id": "p0407", "text": disclosures[0]["text"],
                     "source_url": "sec-url"}]
    result = build_final_summary(metrics, explanations, disclosures, [])
    assert result["items"][0]["value"] == "2.79"
    assert result["items"][1]["kind"] == "management_disclosure"
    assert result["used_evidence_ids"] == ["p0407"]


def test_invalid_reference_is_rejected():
    with pytest.raises(ValueError, match="unknown evidence_id"):
        build_final_summary([], [{"evidence_id": "missing", "text": "x", "source_url": "u"}], [], [])


def test_explanation_is_linked_to_source_limitation():
    source = {"evidence_id": "p1", "text": "Reported wording.", "source_url": "u",
              "limitation": "Limited scope."}
    result = build_final_summary([], [{"evidence_id": "p1", "text": "Management said ...",
                                      "source_url": "u"}], [source], [])
    assert result["items"][0]["limitation"] == "Limited scope."
