"""Contract shared by future financial analysis tools."""

from typing import Protocol

from financial_analysis_agent.domain.models import AnalysisRequest, AnalysisResult


class AnalysisTool(Protocol):
    """A replaceable analysis capability used by the application service."""

    def run(self, request: AnalysisRequest) -> AnalysisResult:
        """Analyze a validated request and return a structured result."""
        ...


class PendingAnalysisTool:
    """Visible placeholder until the first guided tool is implemented."""

    def run(self, request: AnalysisRequest) -> AnalysisResult:
        del request
        raise NotImplementedError(
            "No financial analysis tool has been implemented yet. "
            "Start with roadmap milestone M1."
        )

