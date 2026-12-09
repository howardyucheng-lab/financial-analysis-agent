"""Compose one question from the shared S3 stages."""

from langgraph.graph import END, START, StateGraph

import run_s3_mvp as engine
from . import routing
from .state import QuestionState


def stage(node_id, operation=None, *, evaluation=False):
    """Adapt one existing business stage and append its stable node ID."""
    def invoke(state: QuestionState):
        ctx = state["execution"]
        if evaluation:
            engine.question_evaluation(operation, ctx)
        elif operation is not None:
            operation(ctx)
        return {"execution": ctx, "trace": (*state["trace"], node_id)}
    return invoke


def finish(ctx):
    ctx.rec["status"] = "partial_execution" if "evaluation_error" in ctx.rec else "completed"


def build_question_graph():
    graph = StateGraph(QuestionState)
    stages = {
        "r1": engine.question_r1,
        "objective_reconciliation": engine.question_objective_reconciliation,
        "retrieval": engine.question_retrieval,
        "review_setup": engine.question_review_setup,
        "mini": engine.question_mini,
        "sol": engine.question_sol,
        "authorization": engine.question_authorization,
        "r2_registry": engine.question_registry,
        "r3": engine.question_reconciliation,
        "registry_finalize": engine.question_registry_finalize,
        "final_answer_gate": None,
        "final_answer": engine.question_final,
        "question_result": finish,
    }
    for key, operation in stages.items():
        graph.add_node(key, stage(key, operation, evaluation=key in {"mini", "sol", "authorization"}))
    graph.add_edge(START, "r1")
    graph.add_conditional_edges("r1", routing.after_r1, ["objective_reconciliation", "retrieval"])
    graph.add_edge("objective_reconciliation", "question_result")
    graph.add_edge("retrieval", "review_setup")
    graph.add_conditional_edges("review_setup", routing.after_review_setup, ["mini", "r2_registry"])
    graph.add_conditional_edges("mini", routing.after_mini, ["sol", "authorization", "r2_registry"])
    graph.add_conditional_edges("sol", routing.after_sol, ["authorization", "r2_registry"])
    graph.add_edge("authorization", "r2_registry")
    graph.add_conditional_edges("r2_registry", routing.after_registry, ["r3", "registry_finalize"])
    graph.add_edge("r3", "registry_finalize")
    graph.add_edge("registry_finalize", "final_answer_gate")
    graph.add_conditional_edges("final_answer_gate", routing.after_final_gate, ["final_answer", "question_result"])
    graph.add_edge("final_answer", "question_result")
    graph.add_edge("question_result", END)
    return graph.compile()
