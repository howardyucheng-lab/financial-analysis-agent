"""Conditional decisions shared by the Graph and the sequential CLI baseline."""


def objective_reconciliation(ctx):
    return ctx.qid == "Q_OCF_003"


def review_route(ctx):
    return "r2_registry" if ctx.qid in {"Q_CA_001", "Q_CL_001"} else "mini"


def needs_sol(ctx):
    if ctx.failed_evaluation:
        return False
    flags = ctx.rec["routing"]
    # B1: a Python-detected semantic risk (F1/F3) also needs Sol; an existing Sol route is reused, not duplicated.
    # BC-83: so does a passage that only the first review supports (recorded only with S3_SECOND_REVIEW=on).
    return flags["T2"] or flags["T3"] or bool(ctx.rec.get("semantic_risk")) or bool(ctx.rec.get("second_review"))


def needs_final(ctx):
    return bool(ctx.causes)


def after_r1(state):
    return "objective_reconciliation" if objective_reconciliation(state["execution"]) else "retrieval"


def after_review_setup(state):
    return review_route(state["execution"])


def after_mini(state):
    ctx = state["execution"]
    if ctx.failed_evaluation:
        return "r2_registry"
    return "sol" if needs_sol(ctx) else "authorization"


def after_sol(state):
    return "r2_registry" if state["execution"].failed_evaluation else "authorization"


def after_registry(state):
    ctx = state["execution"]
    return "r3" if any(req["requirement_id"] not in {"R1", "R2"} for req in ctx.reqs) else "registry_finalize"


def after_final_gate(state):
    return "final_answer" if needs_final(state["execution"]) else "question_result"


def after_selection(state):
    return "document_index_preparation" if state["args"].questions else "report_composer"


def after_collection(state):
    return "question_subgraph" if state["question_index"] < len(state["args"].questions) else "report_composer"
