"""Run a single filing and its selected questions sequentially."""

from langgraph.graph import END, START, StateGraph

import run_s3_mvp as engine
from s3_presentation import write_after_report
from s3_report_composer import write_report
from . import routing
from .question import build_question_graph
from .state import CompanyState


def traced(state, node, **changes):
    return {**changes, "trace": (*state["trace"], node)}


def acquisition(state: CompanyState):
    ctx = engine.company_context(state["args"])
    engine.company_acquisition(ctx)
    return traced(state, "sec_acquisition", execution=ctx)


def company_stage(node, operation):
    def invoke(state: CompanyState):
        operation(state["execution"])
        return traced(state, node, execution=state["execution"])
    return invoke


def collect(state: CompanyState):
    ctx = state["execution"]
    index = state["question_index"]
    qid = ctx.args.questions[index]
    result = state["current_result"]
    engine.company_collect(ctx, qid, result)
    entries = (*state["question_traces"], {"question_id": qid, "nodes": state["current_trace"],
                                         "status": result["status"]})
    return traced(state, "result_collection", question_index=index + 1, question_traces=entries,
                  had_error=state["had_error"] or result["status"] != "completed")


def report_composer(state: CompanyState):
    out = state["execution"].out
    engine.generate_report(out)
    write_report(out, out / "composer")
    write_after_report(out)                                 # only with S3_REPORT_VIEW=four; never changes the report
    updates = traced(state, "report_composer")
    engine.dump(out / "workflow-trace.json", {"company_nodes": updates["trace"],
                "questions": state["question_traces"]})
    return updates


def build_company_graph():
    question_graph = build_question_graph()

    def run_question(state: CompanyState):
        ctx = state["execution"]
        qid = ctx.args.questions[state["question_index"]]
        record = {}
        work = engine.question_context(qid, ctx.bank[qid], ctx.company, ctx.docs, ctx.vectors,
                                       ctx.client, ctx.args, record)
        visited = ()
        try:
            # Stream only local state snapshots, never re-invoke a node to collect its trace.
            for update in question_graph.stream({"execution": work, "trace": ()}, stream_mode="values"):
                visited = update["trace"]
        except Exception as error:
            record.update(status="error", error=f"{type(error).__name__}: {error}")
        return traced(state, "question_subgraph", current_result=record, current_trace=visited)

    graph = StateGraph(CompanyState)
    graph.add_node("sec_acquisition", acquisition)
    for node, operation in (
        ("financial_validation", engine.company_validation),
        ("signal_screening", engine.company_screening),
        ("question_selection", engine.company_selection),
        ("document_index_preparation", engine.company_index),
    ):
        graph.add_node(node, company_stage(node, operation))
    graph.add_node("question_subgraph", run_question)
    graph.add_node("result_collection", collect)
    graph.add_node("report_composer", report_composer)
    graph.add_edge(START, "sec_acquisition")
    graph.add_edge("sec_acquisition", "financial_validation")
    graph.add_edge("financial_validation", "signal_screening")
    graph.add_edge("signal_screening", "question_selection")
    graph.add_conditional_edges("question_selection", routing.after_selection,
                                ["document_index_preparation", "report_composer"])
    graph.add_edge("document_index_preparation", "question_subgraph")
    graph.add_edge("question_subgraph", "result_collection")
    graph.add_conditional_edges("result_collection", routing.after_collection, ["question_subgraph", "report_composer"])
    graph.add_edge("report_composer", END)
    return graph.compile()
