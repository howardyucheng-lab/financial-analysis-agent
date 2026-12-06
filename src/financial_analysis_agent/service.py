"""Application-level orchestration kept independent from UI and storage."""

from financial_analysis_agent.domain.models import AnalysisRequest, AnalysisResult
from financial_analysis_agent.tools.base import AnalysisTool


class AnalysisService:
    """Send a request to a configured analysis tool."""

    def __init__(self, tool: AnalysisTool) -> None:
        self._tool = tool

    def analyze(self, request: AnalysisRequest) -> AnalysisResult:
        return self._tool.run(request)

