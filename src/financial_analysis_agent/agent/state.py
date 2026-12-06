"""State shared by the financial investigation workflow."""

from typing import NotRequired, TypedDict
from financial_analysis_agent.ingestion.sec import PartialFactsResult

class CheckResult(TypedDict):
    """Result produced by one workflow check. Include in scope_check and data_check."""

    status: str
    checked_stage: str
    reasons: list[str]
    missing_data: list[str]
    limitations: list[str]


class AnalysisState(TypedDict):
    """Request inputs and results added during the workflow."""
    import_result: NotRequired[PartialFactsResult]
    # TODO: Declare scope_check and data_check using NotRequired.
    ticker: str
    previous_year : int
    current_year : int
    analysis_goal : str
    filed_on_or_before : str
    scope_check: NotRequired[CheckResult]
    data_check: NotRequired[CheckResult]
    screening_report : NotRequired[dict]
    investigation_plan : NotRequired[dict]
    investigation_review : NotRequired[dict]
    investigation_result : NotRequired[dict]
    


