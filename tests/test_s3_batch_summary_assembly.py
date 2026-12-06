import json
from pathlib import Path

from financial_analysis_agent.agent.experiments.s3_summary import attach_python_summary


def load_replay(question_id):
    root = Path(__file__).resolve().parents[1]
    experiments = root / "docs/S3-simplified-mvp/experiments"
    if question_id == "Q_REV_001":
        batch = json.loads((experiments / "qrev-cross-question-2026-12-01/10_reviewed_answer_replay.json").read_text(encoding="utf-8"))
        row = batch["consolidated_reviewed"]
        metrics = [
            {"metric_id": "REV_2024", "label": "合併營收", "value": "36,176.2", "unit": "USD million", "period": "FY2024", "evidence_ids": []},
            {"metric_id": "REV_2025", "label": "合併營收", "value": "37,184.4", "unit": "USD million", "period": "FY2025", "evidence_ids": []},
            {"metric_id": "REV_YOY", "label": "合併營收年增率", "value": "2.79", "unit": "%", "period": "FY2025 vs FY2024", "evidence_ids": []},
        ]
        reviewed = row["reviewed_explanations"]
        disclosures = row["disclosures"]
        explanations = [{"evidence_id": evidence_id, "source_url": next(d["source_url"] for d in disclosures if d["evidence_id"] == evidence_id), "text": text} for evidence_id, text in reviewed.items()]
        question_result = {"question_id": question_id, "answer": row}
    elif question_id == "Q_INV_001":
        row = json.loads((experiments / "qinv-relevance-2026-12-01/03_answer.json").read_text(encoding="utf-8"))
        metrics = [
            {"metric_id": "INV_2024", "label": "期末存貨餘額", "value": "1,777.3", "unit": "USD million", "period": "FY2024", "evidence_ids": []},
            {"metric_id": "INV_2025", "label": "期末存貨餘額", "value": "2,185.6", "unit": "USD million", "period": "FY2025", "evidence_ids": []},
            {"metric_id": "INV_YOY", "label": "期末存貨餘額年增率", "value": "22.97", "unit": "%", "period": "FY2025 vs FY2024", "evidence_ids": []},
        ]
        question_result = {"question_id": question_id, "answer": row}
        disclosures = row["disclosures"]
        explanations = []
    elif question_id == "Q_DEBT_001":
        row = json.loads((experiments / "bc28-answer-validation/03_answer.json").read_text(encoding="utf-8"))
        flows = row["financial_context"]["financing_cash_flows"]
        flow_ids = [item["evidence_id"] for item in flows]
        metrics = [
            {"metric_id": "DEBT_2024", "label": "期末長期債務帳面額（含流動部分）", "value": "15,568.4", "unit": "USD million", "period": "FY2024", "evidence_ids": []},
            {"metric_id": "DEBT_2025", "label": "期末長期債務帳面額（含流動部分）", "value": "16,074.8", "unit": "USD million", "period": "FY2025", "evidence_ids": []},
            {"metric_id": "DEBT_CHANGE", "label": "期末長期債務帳面額增幅（含流動部分）", "value": "506.4", "unit": "USD million", "period": "FY2025 vs FY2024", "evidence_ids": []},
            {"metric_id": "DEBT_ISSUANCE", "label": "長期債務發行淨收入", "value": "1,748.5", "unit": "USD million", "period": "FY2025", "evidence_ids": [flow_ids[1]]},
            {"metric_id": "DEBT_REPAYMENT", "label": "長期債務償還（現金流出）", "value": "-1,250.0", "unit": "USD million", "period": "FY2025", "evidence_ids": [flow_ids[0]]},
            {"metric_id": "DEBT_NET", "label": "長期債務發行與償還淨額", "value": "498.5", "unit": "USD million", "period": "FY2025", "evidence_ids": flow_ids},
            {"metric_id": "DEBT_GAP", "label": "期末長期債務帳面額增幅與發行及償還淨額的待調節差額", "value": "7.9", "unit": "USD million", "period": "FY2025 vs FY2024", "evidence_ids": flow_ids},
        ]
        question_result = {"question_id": question_id, "answer": row}
        disclosures = row["disclosures"]
        explanations = []
    else:
        raise ValueError(question_id)
    return question_result, metrics, explanations


def test_saved_revenue_inventory_and_debt_results_attach_python_summary():
    expected_values = {
        "Q_REV_001": {"REV_YOY": "2.79"},
        "Q_INV_001": {"INV_YOY": "22.97"},
        "Q_DEBT_001": {"DEBT_NET": "498.5", "DEBT_GAP": "7.9",
                       "DEBT_2024": "15,568.4", "DEBT_2025": "16,074.8"},
    }
    for question_id, expected in expected_values.items():
        question_result, metrics, explanations = load_replay(question_id)
        attached = attach_python_summary(question_result, metrics, explanations)
        values = {item["metric_id"]: item["value"] for item in attached["summary"]["items"] if item["kind"] == "financial_metric"}
        assert all(values[metric_id] == value for metric_id, value in expected.items())
        assert attached["summary"]["unresolved_items"] == question_result["answer"]["unconfirmed"]
        disclosures = question_result["answer"]["disclosures"]
        assert set(attached["summary"]["used_evidence_ids"]) <= {row["evidence_id"] for row in disclosures}
