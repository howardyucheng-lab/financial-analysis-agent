"""Separate company-run state from the state of one investigation question."""

from argparse import Namespace
from types import SimpleNamespace
from typing import NotRequired, TypedDict


class QuestionState(TypedDict):
    execution: SimpleNamespace
    trace: tuple[str, ...]


class CompanyState(TypedDict):
    args: Namespace
    execution: NotRequired[SimpleNamespace]
    question_index: int
    had_error: bool
    trace: tuple[str, ...]
    question_traces: tuple[dict, ...]
    current_result: NotRequired[dict]
    current_trace: NotRequired[tuple[str, ...]]
