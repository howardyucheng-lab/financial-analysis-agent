"""Retrieve filing passages and generate an answer with checked citations."""

from typing import Literal

import numpy as np
from pydantic import BaseModel, Field
from openai import LengthFinishReasonError

from financial_analysis_agent.agent import state
from financial_analysis_agent.agent.financial_provenance import calculate_change, structured_fact
from copy import deepcopy


def scope_retrieval(passages, vectors, ticker, cutoff):
    '''Filter the passages by ticker and filing date, and return the eligible passages and their corresponding vectors.'''
    eligible_passages = []
    eligible_indices = []
    
    for index, passages in enumerate(passages):
        if ticker == passages["ticker"] and passages["filing_date"] <= cutoff:
            eligible_passages.append(passages)
            eligible_indices.append(index)
            
    return eligible_passages, vectors[eligible_indices]


def rank_passages(passages, vectors, query_vector, top_k=5):
    '''Rank the passages by cosine similarity to the query vector and return the top_k passages with their scores.'''
    matrix = np.asarray(vectors, dtype = float)
    query = np.asarray(query_vector, dtype = float)
    
    dot_products = matrix @ query
    passage_norms = np.linalg.norm(matrix, axis=1)
    query_norm = np.linalg.norm(query)
    scores = dot_products/(passage_norms * query_norm)
    
    ranked_indices = np.argsort(-scores,kind = 'stable')[:top_k]
    return [(passages[i], scores[i]) for i in ranked_indices]


class EvidenceClaim(BaseModel):
    kind: Literal["reported", "estimate"]
    claim: str = Field(min_length=1)
    evidence_ids: list[str] = Field(min_length=1)


class EvidenceAnswer(BaseModel):
    claims: list[EvidenceClaim]
    open_questions: list[str]


class FinancialComparison(BaseModel):
    status: Literal["supports", "possible_conflict", "not_mentioned", "unclear"]
    evidence_id: str
    excerpt: str
    reason: str


def validate_financial_comparison(comparison, evidence):
    """Check passage identity and literal quotation; interpretation remains reviewable."""
    passages = {passage["id"]: passage for passage in evidence}
    if comparison.evidence_id not in passages:
        raise CitationMismatchError("Comparison refers to an unknown passage ID.")
    if comparison.excerpt and comparison.excerpt not in passages[comparison.evidence_id]["text"]:
        raise CitationMismatchError("Comparison excerpt does not match the cited passage.")
    if comparison.status in {"supports", "possible_conflict"} and not comparison.excerpt.strip():
        raise CitationMismatchError("A support or conflict comparison requires a source excerpt.")
    return comparison


class QuestionEvidenceAssessment(BaseModel):
    status: Literal["supported", "partial", "missing"]
    evidence_ids: list[str]
    reason: str
    gap: str


def aggregate_question_evidence(assessment, evidence):
    """Aggregate one question assessment while preserving unresolved evidence."""
    allowed_ids = {passage["id"] for passage in evidence}
    if not assessment.reason.strip():
        raise ValueError("Evidence assessment requires a reason.")
    if len(assessment.evidence_ids) != len(set(assessment.evidence_ids)):
        raise ValueError("Evidence assessment has duplicate citation IDs.")
    if not set(assessment.evidence_ids) <= allowed_ids:
        raise ValueError("Evidence assessment cites an unknown passage.")
    if assessment.status in {"supported", "partial"} and not assessment.evidence_ids:
        raise ValueError("Supported or partial assessment requires a citation.")
    if assessment.status != "supported" and not assessment.gap.strip():
        raise ValueError("Partial or missing assessment requires a gap.")
    status = {"supported": "answered", "partial": "partial",
              "missing": "insufficient"}[assessment.status]
    return {"status": status, "assessment": assessment.model_dump(),
            "review_status": "pending_human_review"}


def build_evidence_payload(question, evidence, *, company_context=None, financial_context=None):
    '''Build a payload containing the question and the retrieved evidence passages for further processing or answer generation.'''
    passages = []
    for passage in evidence:
        passages.append({
            'id':passage['id'],
            'text':passage['text'],
        })
        
    payload = {
        'question': question,
        'evidence': passages,
    }
    if company_context is not None:
        payload['company_context'] = company_context
    if financial_context is not None:
        payload['financial_context'] = financial_context
    return payload

class EvidenceOutputLimitError(ValueError):
    """A single question exceeded a model output limit."""

    def __init__(self, stage):
        self.stage = stage
        super().__init__(f"Model output exceeded its limit during {stage}.")


class CitationMismatchError(ValueError):
    """A generated answer cited a passage outside the retrieval result."""
    
def check_citation_ids(answer, evidence):
    allowed = {p["id"] for p in evidence}
    for claim in answer.claims:
        for citation in claim.evidence_ids:
            if citation not in allowed:
                raise CitationMismatchError(f"Unknown evidence ID: {citation}")
    return answer


def duplicate_key(passage):
    return(
        passage["ticker"],
        passage["accession"],
        passage["filing_date"],
        " ".join(passage['text'].split()),
    )
    
    
def deduplicate_ranked(ranked, top_k=5):
    # TODO: Group by key, preserving the first and all duplicate records.
    groups = {}
    results = []
    
    for passage, score in ranked:
        key = duplicate_key(passage)
        if key not in groups:
            row ={
                'passage': deepcopy(passage),
                'score': score,
                'duplicates': []
            }
            
            groups[key] = row
            results.append(row)
        else:
            groups[key]['duplicates'].append(deepcopy(passage))
    return results[:top_k]



def run_rag(question, passages, vectors, ticker, cutoff, embed_query, generate_answer, company_context=None, *, financial_context=None, compare_financial=None, question_item=None, assess_question=None):
    '''Run the retrieval-augmented generation (RAG) process to answer a question based on relevant filing passages.'''
    eligible, eligible_vectors = scope_retrieval(
        passages, vectors, ticker, cutoff
    )
    if not eligible:
        raise ValueError('No passage match the company and filing cutoff.')
    query_vector= embed_query(question)
    ranked = rank_passages(eligible, eligible_vectors, query_vector, top_k=len(eligible))
    unique_ranked = deduplicate_ranked(ranked, top_k=5)
    evidence =[]
    
    for row in unique_ranked:
        passage = row['passage'].copy()
        passage['duplicates'] = row['duplicates']
        evidence.append(passage)
  
    payload = build_evidence_payload(
        question, evidence, company_context=company_context, financial_context=financial_context
    )
    comparison_result = None
    if compare_financial is not None and financial_context is not None:
        cash_changes = [row for row in financial_context.get("calculations", [])
                        if row.get("metric") == "operating_cash_flow"]
        if len(cash_changes) == 1:
            from decimal import Decimal
            change = Decimal(cash_changes[0]["value"])
            direction = "increased" if change > 0 else "decreased" if change < 0 else "unchanged"
            observation = {**cash_changes[0], "direction": direction}
            try:
                comparisons = compare_financial(observation, evidence)
            except LengthFinishReasonError as error:
                raise EvidenceOutputLimitError("financial_comparison") from error
            if len(comparisons) != len(evidence):
                raise CitationMismatchError("Every retrieved passage requires one comparison.")
            if {row.evidence_id for row in comparisons} != {row["id"] for row in evidence}:
                raise CitationMismatchError("Comparison results must cover distinct retrieved passages.")
            for comparison in comparisons:
                validate_financial_comparison(comparison, evidence)
            comparison_result = {"observation": observation,
                                 "items": [row.model_dump() for row in comparisons],
                                 "review_status": "pending_human_review"}
        else:
            comparison_result = {"observation": None, "items": [],
                                 "review_status": "unavailable"}
        payload["financial_comparison"] = comparison_result
    question_sufficiency = None
    if assess_question is not None and question_item is not None:
        if question_item.get("answer_criteria") and question_item.get("evidence_requirements"):
            try:
                assessment = assess_question(question_item, evidence, financial_context)
                question_sufficiency = aggregate_question_evidence(assessment, evidence)
            except Exception as error:
                question_sufficiency = {
                    "status": "unavailable", "review_status": "unavailable",
                    "error_type": type(error).__name__,
                }
        else:
            question_sufficiency = {"status": "unavailable", "review_status": "unavailable",
                                    "reason": "Question assessment criteria are unavailable."}
        payload["question_sufficiency"] = question_sufficiency
    try:
        answer = generate_answer(payload)
    except LengthFinishReasonError as error:
        raise EvidenceOutputLimitError("answer_generation") from error
    answer = check_citation_ids(answer, evidence)
    
    result = {
        'evidence': evidence,
        'answer': answer.model_dump(),
    }
    if question_sufficiency is not None:
        result['question_sufficiency'] = question_sufficiency
    if comparison_result is not None:
        result['financial_comparison'] = comparison_result
    if financial_context is not None:
        result['financial_context'] = financial_context
        result['numeric_verification_status'] = 'pending_review'
    return result


def build_financial_context(state):
    """Build traceable inputs; unavailable calculations remain explicit."""
    facts = [structured_fact(fact) for fact in state["import_result"].facts]
    previous_year = state["previous_year"]
    current_year = state["current_year"]
    selected = {
        row["fiscal_year"]: row for row in facts
        if row["name"] == "operating_cash_flow"
        and row["fiscal_year"] in (previous_year, current_year)
    }
    calculations = []
    limitations = []
    if len(selected) == 2:
        try:
            calculations.append(calculate_change(selected[previous_year], selected[current_year]))
        except ValueError as error:
            limitations.append(f"Operating cash flow change unavailable: {error}")
    else:
        limitations.append("Operating cash flow change unavailable: one or both periods are missing.")
    return {"facts": facts, "calculations": calculations, "limitations": limitations}


def answer_investigation(state, rag_runner):
    """Answer the first planned question and return its evidence and answer."""
    items = state["investigation_plan"]["items"]

    if not items:
        return {}
    
    results = []
    ticker = state["ticker"]
    cutoff = state["filed_on_or_before"]

    financial_context = build_financial_context(state) if getattr(rag_runner, "accepts_financial_context", False) else None
    for item in items:
        try:
            if financial_context is not None:
                if getattr(rag_runner, "accepts_question_item", False):
                    result = rag_runner(item["question"], ticker, cutoff, financial_context=financial_context, question_item=item)
                else:
                    result = rag_runner(item["question"], ticker, cutoff, financial_context=financial_context)
            else:
                result = rag_runner(item["question"], ticker, cutoff)
        
        except EvidenceOutputLimitError as error:
                results.append({"item": item,
                                "status": "error",
                                "error": str(error),
                                "error_type": "output_limit",
                                "error_stage": error.stage})
        except CitationMismatchError as error:
                results.append({"item": item,
                            "status":"error" ,
                            "error":str(error),
                            })

        else:

                results.append({
                "item": item,
                "status": (
                    "review_required"
                    if result.get("question_sufficiency", {}).get("status") == "unavailable"
                    else "completed"
                ),
                "evidence": result["evidence"],
                "answer": result["answer"],
                **({"question_sufficiency": result["question_sufficiency"]} if "question_sufficiency" in result else {}),
                **({"financial_comparison": result["financial_comparison"]} if "financial_comparison" in result else {}),
                **({"financial_context": result["financial_context"],
                    "numeric_verification_status": result["numeric_verification_status"]}
                   if "financial_context" in result else {}),
                    })


    return {"investigation_result": {"items": results}}