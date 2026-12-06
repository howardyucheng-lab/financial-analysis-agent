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


class AttributionReview(BaseModel):
    outcome: str = Field(min_length=1)
    factor: str = Field(min_length=1)
    scope: Literal["one_of_multiple_factors", "primary_factor", "relationship_not_established"]
    evidence_ids: list[str]
    reason: str = Field(min_length=1)


class AttributionBatch(BaseModel):
    items: list[AttributionReview] = Field(max_length=3)
    omitted_relevant: bool
    omission_note: str


def validate_attribution_reviews(reviews, evidence):
    """Validate shape and provenance. Human review is required for meaning."""
    passages = {passage["id"]: passage["text"] for passage in evidence}
    seen = set()
    for review in reviews:
        if not review.outcome.strip() or not review.factor.strip() or not review.reason.strip():
            raise CitationMismatchError("Attribution fields must not be blank.")
        pair = (review.outcome.casefold().strip(), review.factor.casefold().strip())
        if pair in seen:
            raise CitationMismatchError("Duplicate attribution pair.")
        seen.add(pair)
        if review.scope == "relationship_not_established":
            if review.evidence_ids:
                raise CitationMismatchError("An unestablished relationship must not cite support.")
        else:
            if not review.evidence_ids or len(review.evidence_ids) != len(set(review.evidence_ids)):
                raise CitationMismatchError("Supported attribution needs distinct source IDs.")
            if not set(review.evidence_ids) <= passages.keys():
                raise CitationMismatchError("Attribution cites an unknown passage.")
    return reviews


class ClaimScopeReview(BaseModel):
    claim_id: str
    attribution_ids: list[str]
    status: Literal["consistent", "inconsistent", "unclear", "not_applicable"]
    reason: str = Field(min_length=1)


def validate_claim_scope_reviews(reviews, claims, attributions):
    """Check full coverage and attribution references, without verifying meaning."""
    expected = {f"claim_{i}" for i in range(1, len(claims) + 1)}
    received = [review.claim_id for review in reviews]
    if len(received) != len(set(received)) or set(received) != expected:
        raise ValueError("Claim scope reviews must cover each claim exactly once.")
    by_id = {row["attribution_id"]: row for row in attributions}
    allowed = set(by_id)
    for review in reviews:
        if not review.reason.strip():
            raise ValueError("Claim scope review requires a reason.")
        if len(review.attribution_ids) != len(set(review.attribution_ids)):
            raise ValueError("Claim scope review contains duplicate attribution IDs.")
        if not set(review.attribution_ids) <= allowed:
            raise ValueError("Claim scope review refers to an unknown attribution ID.")
        if review.status in {"consistent", "inconsistent"} and not review.attribution_ids:
            raise ValueError("A scope decision requires an attribution ID.")
        if review.status == "not_applicable" and review.attribution_ids:
            raise ValueError("A non-attribution claim must not cite attribution IDs.")
        claim_index = int(review.claim_id.removeprefix("claim_")) - 1
        claim_sources = set(claims[claim_index].evidence_ids)
        for attribution_id in review.attribution_ids:
            sources = set(by_id[attribution_id]["evidence_ids"])
            if sources and not sources.intersection(claim_sources):
                raise ValueError("Claim and attribution must share an evidence source.")
    return reviews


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



def run_rag(question, passages, vectors, ticker, cutoff, embed_query, generate_answer, company_context=None, *, financial_context=None, compare_financial=None, review_attributions=None, review_claim_scopes=None, question_item=None, assess_question=None):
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
    attribution_result = None
    if review_attributions is not None:
        try:
            reviews = review_attributions(question, evidence, financial_context)
        except LengthFinishReasonError as error:
            raise EvidenceOutputLimitError("attribution_review") from error
        except ValueError as error:
            raise CitationMismatchError("Invalid attribution review output.") from error
        if isinstance(reviews, AttributionBatch):
            batch = reviews
            if batch.omitted_relevant and not batch.omission_note.strip():
                raise CitationMismatchError("Omitted relevant attributions require a note.")
            if not batch.omitted_relevant and batch.omission_note.strip():
                raise CitationMismatchError("Omission note conflicts with omission status.")
            items = batch.items
            omissions = {"omitted_relevant": batch.omitted_relevant,
                         "omission_note": batch.omission_note}
        else:
            # Compatibility for existing injected reviewers: no omission claim is inferred.
            items = reviews
            if len(items) > 3:
                raise CitationMismatchError("Attribution review exceeds three items.")
            omissions = {"omitted_relevant": None, "omission_note": ""}
        validate_attribution_reviews(items, evidence)
        evidence_by_id = {passage["id"]: passage for passage in evidence}
        attribution_items = []
        for index, review in enumerate(items, start=1):
            item = {"attribution_id": f"attr_{index}", **review.model_dump()}
            item["source_records"] = [deepcopy(evidence_by_id[pid]) for pid in review.evidence_ids]
            attribution_items.append(item)
        attribution_result = {
            "items": attribution_items,
            "review_status": "pending_human_review",
            **omissions,
        }
        # The answer already receives the evidence texts separately.
        payload["attribution_review"] = {
            **attribution_result,
            "items": [{key: value for key, value in item.items() if key != "source_records"}
                      for item in attribution_items],
        }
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
    if attribution_result is not None:
        result['attribution_review'] = attribution_result
    if review_claim_scopes is not None and attribution_result is not None:
        if not answer.claims:
            result["claim_scope_review"] = {"items": [], "review_status": "no_claims"}
        else:
            try:
                reviews = review_claim_scopes(answer.claims, attribution_result["items"])
                validate_claim_scope_reviews(reviews, answer.claims, attribution_result["items"])
            except Exception as error:
                result["claim_scope_review"] = {
                    "items": [], "review_status": "unavailable", "error_type": type(error).__name__,
                }
            else:
                result["claim_scope_review"] = {
                    "items": [review.model_dump() for review in reviews],
                    "review_status": "pending_human_review",
                }
    if comparison_result is not None:
        result['financial_comparison'] = comparison_result
    if "claim_scope_review" in result and answer.claims:
        review_data = result["claim_scope_review"]
        by_claim = {row["claim_id"]: row for row in review_data["items"]}
        for index, claim in enumerate(result["answer"]["claims"], start=1):
            review = by_claim.get(f"claim_{index}")
            claim["scope_review"] = review if review is not None else {
                "claim_id": f"claim_{index}", "attribution_ids": [],
                "status": "unavailable", "reason": "Scope review could not be completed.",
            }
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
                    if result.get("attribution_review", {}).get("omitted_relevant") is True
                    or result.get("question_sufficiency", {}).get("status") == "unavailable"
                    or result.get("claim_scope_review", {}).get("review_status") == "unavailable"
                    or any(row["status"] in {"inconsistent", "unclear"}
                           for row in result.get("claim_scope_review", {}).get("items", []))
                    else "completed"
                ),
                "evidence": result["evidence"],
                "answer": result["answer"],
                **({"question_sufficiency": result["question_sufficiency"]} if "question_sufficiency" in result else {}),
                **({"attribution_review": result["attribution_review"]} if "attribution_review" in result else {}),
                **({"claim_scope_review": result["claim_scope_review"]} if "claim_scope_review" in result else {}),
                **({"financial_comparison": result["financial_comparison"]} if "financial_comparison" in result else {}),
                **({"financial_context": result["financial_context"],
                    "numeric_verification_status": result["numeric_verification_status"]}
                   if "financial_context" in result else {}),
                    })


    return {"investigation_result": {"items": results}}