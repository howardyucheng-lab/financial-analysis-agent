from pathlib import Path

import pytest

from financial_analysis_agent.domain.models import AnalysisRequest, AnalysisResult
from financial_analysis_agent.service import AnalysisService
from financial_analysis_agent.tools.base import PendingAnalysisTool


class StubTool:
    def run(self, request: AnalysisRequest) -> AnalysisResult:
        return AnalysisResult(summary=f"Received {request.company_id}")


def make_request() -> AnalysisRequest:
    return AnalysisRequest(
        company_id="DEMO",
        source_path=Path("sample.csv"),
        requested_analysis="variance",
    )


def test_service_returns_tool_result() -> None:
    service = AnalysisService(tool=StubTool())

    result = service.analyze(make_request())

    assert result.summary == "Received DEMO"


def test_pending_tool_makes_unimplemented_scope_explicit() -> None:
    service = AnalysisService(tool=PendingAnalysisTool())

    with pytest.raises(NotImplementedError, match="milestone M1"):
        service.analyze(make_request())

