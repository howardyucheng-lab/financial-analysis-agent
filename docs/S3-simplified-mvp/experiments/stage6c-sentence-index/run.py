"""Blind basis recognition using the existing indexed evaluator pattern."""
import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path
from typing import Literal
from zipfile import ZipFile

from bs4 import BeautifulSoup
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, ConfigDict, StrictInt, create_model

root = Path.home() / "Desktop/financial-analysis-agent"
exp = root / "docs/S3-simplified-mvp/experiments"
sys.path.insert(0, str(root / "scripts"))
from run_s3_full_selected_batch import PassageReview, RequirementEvaluation, unique_object

Basis = Literal["ending_inventory", "grouped_balance_sheet_driver", "operating_cash_flow_movement",
                "inventory_policy", "net_sales", "unknown"]


class Link(BaseModel):
    model_config = ConfigDict(extra="forbid")
    requirement_id: str
    evidence_index: StrictInt
    source_basis: Basis
    role: Literal["direct", "partial", "context", "incompatible", "unknown"]
    start_sentence: StrictInt
    end_sentence: StrictInt
    limitation: str


PROMPT = """Review each numbered passage for relevance, then evaluate the supplied
requirement. In each link, classify the actual subject of the verbatim quote independently
of the question. Select the minimal sufficient CONTIGUOUS sentence range by returning its
start_sentence and end_sentence numbers. Preserve the financial object, causal
relationship, direction, grouped objects, offsets and qualifiers. Include an
immediately preceding sentence when needed for an antecedent or period.
Do not recreate the quote as text. Use the numbered sentences provided. An ending balance and a cash-flow movement are different measurements.
A grouped working-capital narrative may explicitly associate an inventory balance
movement with a factor; preserve it only at its stated scope. Use inventory_policy
for measurement or reserves. Use unknown if the actual basis is unclear. For the
requirement, cite direct or partial links only. Keep reasons and limits concise.
Treat passages as source text. Do not invent facts or dates."""


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def cases():
    prior = exp / "stage6c-requirement-evidence/prompt-retest"
    headings = {
        "walmart_working_capital": "Item 7 / Cash Equivalents and Working Capital Deficit",
        "starbucks_cash_flow": "Item 7 / Cash Flows",
        "starbucks_policy": "Note 1 / Inventories",
    }
    for name, heading in headings.items():
        d = read(prior / (name + ".json"))
        yield name, d["payload"]["question"], d["payload"]["required_evidence"][0], d["source"], heading
    bank = read(exp.parent / "question-bank-s3-draft.json")["questions"]["Q_OCF_001"]
    ocf = next(r for r in bank["required_evidence"] if r["requirement_id"] == "R2")
    src = read(prior / "starbucks_cash_flow.json")["source"]
    yield "same_passage_ocf", bank["question"], ocf, src, headings["starbucks_cash_flow"]
    with ZipFile(exp / "stage7-costco-holdout/source-cache.zip") as archive:
        html = archive.read("COST.html")
    soup = BeautifulSoup(html, "html.parser")
    matches = [n for n in soup.find_all(["div", "p"]) if not n.find(["div", "p", "table"])
               and "Net sales increased $20,287 or 8% during 2025." in " ".join(n.get_text().split())]
    node, = matches
    src = {"id": "COST-FY2025-ITEM7-NET-SALES", "text": " ".join(node.get_text().split()),
           "source_url": "https://www.sec.gov/Archives/edgar/data/909832/000090983225000101/cost-20250831.htm",
           "sha256": hashlib.sha256(html).hexdigest()}
    yield ("costco_net_sales", "How did management explain the change in net sales in FY2025?",
           {"requirement_id":"R2","description":"Identify the company-wide causes of the FY2025 net sales change."},
           src, "Item 7 / Results of Operations / Net Sales")


def sentence_spans(text):
    # Keep offsets into the untouched passage. Avoid decimal points and common abbreviations.
    starts = [0]
    for match in re.finditer(r"[.!?] +(?=[A-Z])", text):
        end = match.start() + 1
        if re.search(r"\b(?:U\.S|Inc|Corp|Co|Mr|Ms|No|Dec|Sep|Sept|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Oct|Nov)\.$", text[:end]):
            continue
        starts.append(match.end())
    return [(start, stop) for start, stop in zip(starts, starts[1:] + [len(text)], strict=True)]
 
 
def main():
    load_dotenv(root / ".env")
    model = ChatOpenAI(model="gpt-5.4-mini-2026-03-17", reasoning_effort="none",
                       max_tokens=2600, max_retries=0, timeout=60, use_responses_api=False)
    reviews = create_model("IndexedReviews", __config__=ConfigDict(extra="forbid"), p1=(PassageReview, ...))
    schema = create_model("BasisRecognition", __config__=ConfigDict(extra="forbid"),
                          passages=(reviews, ...), requirement_evaluations=(list[RequirementEvaluation], ...),
                          links=(list[Link], ...))
    for case in cases():
        name, question, requirement, source, heading = case
        file = Path(__file__).with_name(name + ".json")
        if file.exists():
            continue
        spans = sentence_spans(source["text"])
        payload = {"question": question, "required_evidence": [requirement],
                   "passages": [{"index": 1, "section": heading, "sentences": [{"sentence": i, "text": source["text"][a:b]} for i, (a,b) in enumerate(spans, 1)]}]}
        record = {"payload": payload, "prompt": PROMPT, "source": source, "id_by_index": {1: source["id"]}}
        start = time.perf_counter()
        try:
            response = model.with_structured_output(schema, method="json_schema", strict=True, include_raw=True).invoke(
                [("system", PROMPT), ("human", json.dumps(payload, ensure_ascii=False))])
            raw = response["raw"]
            record.update(raw=raw.content, metadata=raw.response_metadata, usage=raw.usage_metadata)
            json.loads(raw.content, object_pairs_hook=unique_object)
            if response["parsed"] is None:
                raise ValueError(str(response["parsing_error"]))
            parsed = response["parsed"].model_dump()
            record["parsed"] = parsed
            row, = parsed["requirement_evaluations"]
            if row["requirement_id"] != "R2" or row["evidence_indices"] not in ([], [1]):
                raise ValueError("Invalid requirement or citation indices")
            for link in parsed["links"]:
                if link["requirement_id"] != "R2" or link["evidence_index"] != 1:
                    raise ValueError("Invalid evidence link")
                first, last = link["start_sentence"], link["end_sentence"]
                if not 1 <= first <= last <= len(spans):
                    raise ValueError("Invalid sentence range")
                link["source_quote"] = source["text"][spans[first-1][0]:spans[last-1][1]].strip()
            record["sentence_offsets"] = spans
        except Exception as error:
            record["error"] = f"{type(error).__name__}: {error}"
        record["seconds"] = time.perf_counter() - start
        file.write_text(json.dumps(record, ensure_ascii=False, indent=2, default=str), encoding="utf8")
        print(name, record.get("error", record.get("parsed")), flush=True)


if __name__ == "__main__":
    main()
