from pathlib import Path

import pytest

from financial_analysis_agent.domain.models import AnalysisRequest


def test_analysis_request_rejects_empty_company_id() -> None:
    with pytest.raises(ValueError, match="company_id"):
        AnalysisRequest(
            company_id=" ",
            source_path=Path("sample.csv"),
            requested_analysis="variance",
        )


def test_analysis_request_rejects_empty_analysis_name() -> None:
    with pytest.raises(ValueError, match="requested_analysis"):
        AnalysisRequest(
            company_id="DEMO",
            source_path=Path("sample.csv"),
            requested_analysis=" ",
        )

