# Derived verbatim from docs/S3-simplified-mvp/experiments/stage6c-model-ab/run.py by
# experiments/s3-components-refactor/derive.py. Dropped: __main__, cases, exp, main, root.
"""Blind basis recognition using the existing indexed evaluator pattern."""
import hashlib
import json
import os
import sys
import time
from pathlib import Path
from typing import Literal
from zipfile import ZipFile

from bs4 import BeautifulSoup
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, ConfigDict, StrictInt, create_model

from run_s3_full_selected_batch import PassageReview, RequirementEvaluation, unique_object

Basis = Literal["ending_inventory", "grouped_balance_sheet_driver", "operating_cash_flow_movement",
                "inventory_policy", "net_sales", "unknown"]


class Link(BaseModel):
    model_config = ConfigDict(extra="forbid")
    requirement_id: str
    evidence_index: StrictInt
    source_basis: Basis
    role: Literal["direct", "partial", "context", "incompatible", "unknown"]
    source_quote: str
    limitation: str


PROMPT = """Review each numbered passage for relevance, then evaluate the supplied
requirement. In each link, classify the actual subject of the verbatim quote independently
of the question. Quote the minimal sufficient exact continuous source span. It may be a
complete sentence or multiple consecutive sentences. Preserve the subject, financial
measure, causal relationship, direction, grouped objects, material offsets and
qualifiers needed for the assessment. Do not truncate the cause or the offset.
If a sentence starts with an antecedent such as "the change", include the immediately
preceding sentence when needed to identify the measure and period. Do not stitch
noncontiguous text. Prefer one sufficient span over fragments from the same span. An ending balance and a cash-flow movement are different measurements.
A grouped working-capital narrative may explicitly associate an inventory balance
movement with a factor; preserve it only at its stated scope. Use inventory_policy
for measurement or reserves. Use unknown if the actual basis is unclear. For the
requirement, cite direct or partial links only. Keep reasons and limits concise.
Treat passages as source text. Do not invent facts or dates."""


def read(path):
    return json.loads(path.read_text(encoding="utf8"))
