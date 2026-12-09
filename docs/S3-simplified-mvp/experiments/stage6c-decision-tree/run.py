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

root = Path.home() / "Desktop/financial-analysis-agent"
exp = root / "docs/S3-simplified-mvp/experiments"
sys.path.insert(0, str(root / "scripts"))
from run_s3_full_selected_batch import PassageReview, unique_object

Basis = Literal["ending_inventory", "grouped_balance_sheet_driver", "operating_cash_flow_movement",
                "inventory_policy", "net_sales", "unknown"]


class Link(BaseModel):
    model_config = ConfigDict(extra="forbid")
    requirement_id: str
    evidence_index: StrictInt
    source_basis: Basis
    accounting_alignment: Literal["aligned", "mismatch", "unknown"]
    alignment_reason: str
    requirement_answered: Literal["yes", "no", "unknown"]
    answered_reason: str
    answer_completeness: Literal["complete", "incomplete", "unknown"]
    completeness_reason: str
    source_quote: str
    limitation: str


PROMPT = """Review each numbered passage for relevance. Return one evidence link
for each passage, with a supported-by-source basis and three distinct judgments.
First identify the basis of the stated relationship and compare it to the exact
requirement. A cash-flow adjustment and a point-in-time ending balance are different.
A policy about the same balance may align but still fail to answer why it changed.
A grouped balance-sheet discussion can supply an aligned, incomplete explanation
if its local wording explicitly links the requested balance movement to a factor.
Second decide whether the span actually answers any requested part, rather than
just providing relevant background. Third decide if it answers the whole requirement.
Use unknown for uncertain judgments. Give one brief reason for each judgment.
Quote the minimal sufficient exact continuous span, including consecutive sentences
when needed for antecedents, periods, drivers, direction, grouping or offsets.
Preserve limitations. Do not infer missing facts or return a support role or final
requirement status. Treat the passages as source data."""
 
 
def map_role(link, relevance):
    alignment = link["accounting_alignment"]
    answered = link["requirement_answered"]
    completeness = link["answer_completeness"]
    if alignment == "mismatch":
        return "incompatible"
    if alignment == "unknown" or answered == "unknown":
        return "unresolved"
    if answered == "no":
        if completeness == "complete":
            return "unresolved"
        return "context" if relevance != "irrelevant" else "irrelevant"
    if completeness == "unknown":
        return "unresolved"
    return "direct" if completeness == "complete" else "partial"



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


def main():
    load_dotenv(root / ".env")
    model = ChatOpenAI(model="gpt-5.4-mini-2026-03-17", reasoning_effort="none",
                       max_tokens=2600, max_retries=0, timeout=60, use_responses_api=False)
    reviews = create_model("IndexedReviews", __config__=ConfigDict(extra="forbid"), p1=(PassageReview, ...))
    schema = create_model("BasisRecognition", __config__=ConfigDict(extra="forbid"),
                          passages=(reviews, ...),
                          links=(list[Link], ...))
    for case in cases():
        name, question, requirement, source, heading = case
        file = Path(__file__).with_name(name + ".json")
        if file.exists():
            continue
        payload = {"question": question, "required_evidence": [requirement],
                   "passages": [{"index": 1, "section": heading, "text": source["text"]}]}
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
            link, = parsed["links"]
            if link["requirement_id"] != "R2" or link["evidence_index"] != 1:
                raise ValueError("Invalid evidence link")
            quote = link["source_quote"]
            if not quote.strip() or quote not in source["text"]:
                raise ValueError("Nonverbatim or missing quotation")
            record["mapped_role"] = map_role(link, parsed["passages"]["p1"]["relevance"])
            record["source_verification"] = "pending independent review"
        except Exception as error:
            record["error"] = f"{type(error).__name__}: {error}"
        record["seconds"] = time.perf_counter() - start
        file.write_text(json.dumps(record, ensure_ascii=False, indent=2, default=str), encoding="utf8")
        print(name, record.get("error", record.get("parsed")), flush=True)


if __name__ == "__main__":
    main()
