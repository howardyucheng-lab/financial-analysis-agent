"""Small, framework-independent domain models.

These models describe the current boundary. They are expected to evolve when the
first real input format and analysis tool are explored.
"""

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class AnalysisRequest:
    """A request to analyze one local source for one company."""

    company_id: str
    source_path: Path
    requested_analysis: str

    def __post_init__(self) -> None:
        if not self.company_id.strip():
            raise ValueError("company_id must not be empty")
        if not self.requested_analysis.strip():
            raise ValueError("requested_analysis must not be empty")


@dataclass(frozen=True)
class Evidence:
    """A reference that lets a reviewer locate supporting information."""

    evidence_id: str
    source_name: str
    locator: str
    excerpt: str | None = None


@dataclass(frozen=True)
class AnalysisResult:
    """A structured result returned by an analysis tool."""

    summary: str
    evidence: tuple[Evidence, ...] = ()
    warnings: tuple[str, ...] = ()
    metrics: dict[str, float | int | str | None] = field(default_factory=dict)

