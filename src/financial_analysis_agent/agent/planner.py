"""Prepare, request and validate a financial investigation plan."""

from collections.abc import Callable
from copy import deepcopy

from financial_analysis_agent.agent.state import AnalysisState

from pydantic import BaseModel, Field

PlanGenerator = Callable[[dict], dict]


def summarize_signal(signal):
    '''Return the five fields the planner needs.'''
    return {
        'name': signal['name'],
        'status': signal['status'],
        'rule': signal['rule'],
        'values': signal['values'],
        'missing': signal['missing'],
    }
    


def build_planner_input(state):
    """Return the planner input as a State update."""
    data_check = state["data_check"]
    report = state['screening_report']
    
    signals = []
    for signal in report['signals']:
        signals.append(summarize_signal(signal))
        
    return {
        'ticker': state['ticker'],
        'previous_year': state['previous_year'],
        'current_year': state['current_year'],
        'analysis_goal': state['analysis_goal'],
        'data_status': data_check['status'],
        'limitations': data_check['limitations'],
        'signals': signals,
    }
        



class InvestigationItem(BaseModel):
    # TODO: Define question, signal_names, and reason.
    question:str = Field(min_length=1)
    signal_names:list[str] = Field(min_length=1)
    reason:str = Field(min_length=1)



class InvestigationPlan(BaseModel):
    # TODO: Define items.
    items:list[InvestigationItem] = Field(max_length = 3)
    

def validate_plan(raw, payload):
    """Validate shape, check names against the supplied report, and return a dict."""
    # Validate the shape of the plan
    plan = InvestigationPlan.model_validate(raw) 
    
    # Check that all signal names in the plan exist in the payload
    allowed_names = set()
    for signal in payload["signals"]:
        allowed_names.add(signal["name"])
        
    for item in plan.items:
        for name in item.signal_names:
            if name not in allowed_names:
                raise ValueError(f"Unknown signal name '{name}'")
            
    return plan.model_dump()
    


def plan_investigation(state: AnalysisState, generate_plan: PlanGenerator, question_bank=None, *, enable_supplement=True):
    """Return the validated investigation plan as a State update."""
    payload = build_planner_input(state)
    if question_bank is None:
        raw_plan = generate_plan(payload)
        return {"investigation_plan": validate_plan(raw_plan, payload)}

    mandatory = []
    unavailable = []
    for signal in payload["signals"]:
        if signal["status"] == "unavailable":
            unavailable.append({"signal_id": signal["name"], "missing": signal["missing"]})
        if signal["status"] != "triggered":
            continue
        directions = question_bank.get(signal["name"])
        if not directions or not any(row.get("mandatory") for row in directions):
            raise ValueError(f"No mandatory questions for triggered signal '{signal['name']}'")
        for row in directions:
            if row.get("mandatory"):
                mandatory.append({
                    "question_id": row["id"],
                    "question": row["question"],
                    "signal_names": [signal["name"]],
                    "reason": row["need"],
                    "mandatory": True,
                    "suggested_evidence": row["suggested_evidence"],
                    "evidence_requirements": deepcopy(row.get("evidence_requirements", [])),
                    "answer_criteria": deepcopy(row.get("answer_criteria", {})),
                })
    ids = [item["question_id"] for item in mandatory]
    if len(set(ids)) != len(ids):
        raise ValueError("Mandatory question IDs must be unique.")
    payload["mandatory_questions"] = deepcopy(mandatory)
    if not enable_supplement:
        return {"investigation_plan": {
            "items": mandatory, "unavailable_signals": unavailable,
            "supplement_generation_status": "skipped",
        }}
    try:
        raw_plan = generate_plan(payload)

    except Exception as error:
        supplemental = []
        generation_status = "failed"
        generation_error = type(error).__name__
        failure_stage = 'generation'
        
    else:
        try:
            validated_plan = validate_plan(raw_plan, payload)
            supplemental = validated_plan["items"]
            generation_status = "completed"
            
        except Exception as error:
            supplemental =[]
            generation_status = "failed"
            generation_error = type(error).__name__
            failure_stage = 'validation'
    seen = {" ".join(row["question"].casefold().split()).rstrip("?") for row in mandatory}
    supplemental_number = 0
    for row in supplemental:
        key = " ".join(row["question"].casefold().split()).rstrip("?")
        if key not in seen:
            seen.add(key)
            supplemental_number += 1
            question_id = f"llm_supplement_{supplemental_number}"
            if question_id in ids:
                raise ValueError(f"Supplement question ID conflicts with question bank: {question_id}")
            mandatory.append({**row, "question_id": question_id, "mandatory": False})
    result = {"items": mandatory, "unavailable_signals": unavailable,
              "supplement_generation_status": generation_status}
    if generation_status == "failed":
        result["supplement_generation_error"] = generation_error
        result["supplement_failure_stage"] = failure_stage
    return {"investigation_plan": result}
    
    

def review_links(items, statuses):

    reviews = []
    
    for item in items:
        signal_statuses = {}
        
        for name in item["signal_names"]:
            signal_statuses[name] = statuses[name]
            
        reviews.append({
            "question": item["question"],
            "signal_statuses": signal_statuses
            })
        
    return reviews


def review_investigation_plan(state: AnalysisState):
    items = state["investigation_plan"]["items"]
    
    statuses={}
    for signal in state["screening_report"]["signals"]:
        statuses[signal["name"]] = signal["status"]
        
    reviews = review_links(items, statuses)
    
    questions_with_gaps =[]
    for review in reviews:
        if 'unavailable' in review["signal_statuses"].values():
            questions_with_gaps.append(review["question"])
            
    return{
        "investigation_review":{
            "items": reviews,
            "questions_with_gaps": questions_with_gaps

        }
    }

        
