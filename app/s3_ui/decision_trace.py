"""Evidence Decision Trace: what each engine stage did for one question, from saved records only.

Sources (all written by the frozen engine; nothing here calls a model or infers a reason):
- workflow-trace.json: which graph nodes ran for the question
- Q_<id>.json: candidates and retrieval scores, mini (parsed assessment), routing flags and
  semantic_risk, sol (parsed review), scope_authorization, registry, claims, open_questions

Stage outcomes use one vocabulary (OUTCOMES). Rule descriptions (routing flags, authorization
reason codes) restate the engine's own code; when a record does not hold a reason, the trace
says "Not recorded" instead of supplying one.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from . import presentation as p

OUTCOMES = {
    "supported": ("Supported", "success"),
    "partial": ("Partially Supported", "warning"),
    "unsupported": ("Unsupported", "error"),
    "rejected": ("Rejected", "error"),
    "skipped": ("Skipped", "neutral"),
    "not_applicable": ("Not Applicable", "neutral"),
    "unavailable": ("Unavailable", "dashed"),
}
EXECUTION = {
    "executed": ("Executed", "data"),
    "skipped": ("Skipped", "neutral"),
    "not_applicable": ("Not Applicable", "neutral"),
    "unavailable": ("Unavailable", "dashed"),
}
NOT_RECORDED = "Not recorded"
REGISTRY_ONLY = {"Q_CA_001", "Q_CL_001"}  # scripts/s3_workflow/routing.py review_route

# Engine rule text (scripts/s3_components/routing_rules.py flags, scripts/run_s3_mvp.py
# semantic_risk, awaiting_second_review and needs_sol). T1 is recorded but is not a routing
# condition.
ROUTING_FLAGS = {
    "T1": ("Inventory question whose proposed sources use only conflicting inventory bases", False),
    "T2": ("A proposed source uses a basis known to conflict with the question's metric", True),
    "T3": ("A proposed source's basis is unknown", True),
}
SEMANTIC_RISK = {
    "F3_metric": "Python could not resolve which financial metric the passage explains",
    "F1_basis": "Python could not resolve the passage's net income basis",
}
SECOND_REVIEW = "Only the first review supports the passage; it must be confirmed before it is used"
# scripts/s3_scope.py authorization_role: reasons a passage keeps its role.
PASS_REASONS = {
    "explicit_consolidated": (
        "The passage or its section explicitly refers to consolidated results."
    ),
    "company_level_section": (
        "The passage sits under a company-wide MD&A heading and names no segment or region."
    ),
    "explicit_subset_contribution": (
        "The passage explicitly links a segment's contribution to the consolidated change."
    ),
    "regional_revenue_only": "Regional revenue passage accepted as partial for a revenue question.",
    "sol_confirmed": "SOL confirmed the passage explains the question's metric and basis.",
    "confirmed_by_measure": (
        "SOL named the measure that the reason explains, and it is the question's measure for the "
        "whole company."
    ),
}
MINI_RELEVANCE = {
    "highly_relevant": "Highly relevant",
    "context": "Context",
    "irrelevant": "Irrelevant",
}


@dataclass
class Stage:
    key: str
    title: str
    actor: str
    execution: str  # EXECUTION key
    outcome: str | None  # OUTCOMES key, or None when the stage does not assess support
    result: str  # short factual result, e.g. "15 passages retrieved"
    reason: str  # reason as recorded, or NOT_RECORDED / a statement of what the record shows
    details: list[tuple[str, str]] = field(default_factory=list)
    source: str = ""  # where in the records this comes from


@dataclass
class EvidenceTrace:
    id: str
    index: int
    section: str
    rank: int | None
    cosine: float | None
    mini: dict | None  # relevance / reason / limitation
    mini_link: dict | None  # R2 link: role, source_basis, quote
    sol: dict | None  # claim: support, basis, period_matches, reason
    authorization: dict | None  # role, reason, checks
    in_final: bool
    final: str  # OUTCOMES key for this passage

    @property
    def reached(self) -> bool:
        """Beyond retrieval: proposed by mini, reviewed by SOL or judged by authorization."""
        return bool(
            (self.mini_link and self.mini_link.get("role") in {"direct", "partial"})
            or self.sol
            or self.authorization
            or self.in_final
        )


@dataclass
class QuestionTrace:
    question_id: str
    route: str  # rag | registry | reconciliation | unknown
    nodes: list[str]
    stages: list[Stage]
    evidence: list[EvidenceTrace]
    record_found: bool
    first: str = "MINI"  # LUNA if the run used it as the first model (S3_LUNA=on)


def norm_status(status: str | None) -> str:
    if status == "supported":
        return "supported"
    if status == "partial":
        return "partial"
    if status in {"unsupported", "unresolved", "not_evaluated"}:
        return "unsupported"
    return "unavailable"


def reason_text(code: str | None) -> str:
    if not code:
        return NOT_RECORDED
    text = PASS_REASONS.get(code) or p.REJECTION_REASONS.get(code)
    return f"{code}: {text}" if text else code


def load_record(folder: Path, question_id: str) -> dict | None:
    path = Path(folder) / f"{question_id}.json"
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        return None


def _nodes(trace: dict, qid: str) -> list[str]:
    for q in (trace or {}).get("questions") or []:
        if q.get("question_id") == qid:
            return list(q.get("nodes") or [])
    return []


def _route(qid: str, rec: dict, nodes: list[str]) -> str:
    if "objective_reconciliation" in nodes or "reconciliation" in rec:
        return "reconciliation"
    if qid in REGISTRY_ONLY or (nodes and "r2_registry" in nodes and "mini" not in nodes):
        return "registry"
    if "mini" in rec or "mini" in nodes or "candidates" in rec:
        return "rag"
    return "unknown"


def _r2(requirements: list[dict]) -> dict | None:
    return next((r for r in requirements if r.get("requirement_id") == "R2"), None)


def _seconds(value) -> str:
    return f"{value:.2f} s" if isinstance(value, int | float) else NOT_RECORDED


def _usage(block: dict) -> str:
    u = block.get("usage") or {}
    if not u:
        return NOT_RECORDED
    return f"{u.get('input_tokens', '?')} in · {u.get('output_tokens', '?')} out"


def _model(block: dict) -> str:
    return (block.get("metadata") or {}).get("model_name") or NOT_RECORDED


def _escalated(rec: dict) -> bool:
    flags = rec.get("routing") or {}
    return bool(
        flags.get("T2") or flags.get("T3") or rec.get("semantic_risk") or rec.get("second_review")
    )


ROUTE_NOTE = {
    "registry": "Route recorded: r2_registry. Structured registry question answered from verified "
    "financial rows; this stage does not run.",
    "reconciliation": "Route recorded: objective_reconciliation. Answered from the cash flow "
    "statement rows; this stage does not run.",
}


def build(folder: Path, trace: dict, question: dict) -> QuestionTrace:
    qid = question["question_id"]
    rec = load_record(folder, qid)
    nodes = _nodes(trace, qid)
    if rec is None:
        stages = [
            Stage(k, t, a, "unavailable", "unavailable", "Record not saved", NOT_RECORDED)
            for k, t, a in STAGE_HEADS
        ]
        return QuestionTrace(qid, "unknown", nodes, stages, [], False)
    route = _route(qid, rec, nodes)
    evidence = _evidence(rec)
    stages = [
        _retrieval(rec, route, nodes),
        _mini(rec, route, nodes),
        _routing(rec, route),
        _sol(rec, route, nodes),
        _authorization(rec, route, nodes, evidence),
        _final(rec, route, nodes),
    ]
    first = "LUNA" if rec.get("first_model") == LUNA else "MINI"
    if first == "LUNA":
        stages[1].title, stages[1].actor = f"{first} Initial Assessment", f"AI · {LUNA}"
    elif route in ROUTE_NOTE:  # answered from the statement's rows: name no model, none was called
        first, stages[1].title, stages[1].actor = (
            "First model",
            "Initial Assessment",
            "AI · not used",
        )
    return QuestionTrace(qid, route, nodes, stages, evidence, True, first)


LUNA = "gpt-6-luna"
STAGE_HEADS = [
    ("retrieval", "RAG Retrieval", "Python · embeddings"),
    ("mini", "MINI Initial Assessment", "AI · gpt-5.4-mini"),
    ("routing", "Python Risk-based Routing", "Python"),
    ("sol", "SOL Semantic Review", "AI · Sol"),
    ("authorization", "Python Evidence Authorization", "Python"),
    ("final", "Final R2 Decision", "Python registry"),
]
_HEAD = {k: (t, a) for k, t, a in STAGE_HEADS}


def _stage(key: str, **kw) -> Stage:
    title, actor = _HEAD[key]
    return Stage(key, title, kw.pop("actor", actor), **kw)


def _retrieval(rec: dict, route: str, nodes: list[str]) -> Stage:
    if route == "reconciliation":
        return _stage(
            "retrieval",
            execution="not_applicable",
            outcome="not_applicable",
            result="No passage retrieval",
            reason=ROUTE_NOTE["reconciliation"],
            source="workflow-trace.json",
        )
    candidates = rec.get("candidates")
    if candidates is None:
        return _stage(
            "retrieval",
            execution="unavailable",
            outcome="unavailable",
            result="Retrieval record not saved",
            reason=NOT_RECORDED,
            source="Q_<id>.json › candidates",
        )
    emb = rec.get("query_embedding") or {}
    expanded = rec.get("context_expansion") or []
    scores = rec.get("top15_scores") or []
    details = [
        ("Query", rec.get("retrieval_query") or NOT_RECORDED),
        ("Passages kept", str(len(candidates))),
        ("Top similarity", f"{scores[0]['cosine']:.3f}" if scores else NOT_RECORDED),
        (
            "Context expansion",
            f"{len(expanded)} neighbouring passages added" if expanded else "None",
        ),
        (
            "Query embedding",
            f"{emb.get('calls', '?')} call · {emb.get('tokens', '?')} tokens"
            if emb
            else NOT_RECORDED,
        ),
        ("Retrieval time", _seconds(rec.get("retrieval_seconds"))),
    ]
    if route == "registry":
        details.append(("Use", "Retrieved for the record; the registry route does not assess them"))
    return _stage(
        "retrieval",
        execution="executed",
        outcome=None,
        result=f"{len(candidates)} passages retrieved",
        reason="Retrieval records similarity scores, not reasons (see the details below).",
        details=details,
        source="Q_<id>.json › retrieval_query, candidates, top15_scores, context_expansion",
    )


def _mini(rec: dict, route: str, nodes: list[str]) -> Stage:
    if route in ROUTE_NOTE:
        return _stage(
            "mini",
            execution="not_applicable",
            outcome="not_applicable",
            result="No model assessment",
            reason=ROUTE_NOTE[route],
            source="workflow-trace.json",
        )
    if "evaluation_error" in rec:
        return _stage(
            "mini",
            execution="executed",
            outcome="unavailable",
            result="Assessment failed",
            reason=str(rec.get("evaluation_error")) or NOT_RECORDED,
            source="Q_<id>.json › evaluation_error",
        )
    mini = rec.get("mini") or {}
    parsed = mini.get("parsed")
    if not parsed:
        return _stage(
            "mini",
            execution="unavailable",
            outcome="unavailable",
            result="Assessment record not saved",
            reason=NOT_RECORDED,
            source="Q_<id>.json › mini",
        )
    m = _r2(parsed.get("requirement_evaluations") or []) or {}
    links = [x for x in parsed.get("links") or [] if x.get("requirement_id") == "R2"]
    proposed = [x for x in links if x.get("role") in {"direct", "partial"}]
    rel = {}
    for v in (parsed.get("passages") or {}).values():
        rel[v.get("relevance")] = rel.get(v.get("relevance"), 0) + 1
    return _stage(
        "mini",
        execution="executed",
        outcome=norm_status(m.get("status")),
        result=f"R2 {m.get('status') or 'not recorded'} · {len(proposed)} passages proposed",
        reason=m.get("reason") or NOT_RECORDED,
        details=[
            (
                "Evidence indices cited",
                ", ".join(str(i) for i in m.get("evidence_indices") or []) or "None",
            ),  # fmt: skip
            (
                "Passage relevance",
                " · ".join(f"{MINI_RELEVANCE.get(k, k)} {n}" for k, n in rel.items()) or "None",
            ),
            ("Model", _model(mini)),
            ("Tokens", _usage(mini)),
            ("Time", _seconds(mini.get("seconds"))),
        ],
        source="Q_<id>.json › mini.parsed.requirement_evaluations[R2], passages, links",
    )


def _routing(rec: dict, route: str) -> Stage:
    if route in ROUTE_NOTE:
        return _stage(
            "routing",
            execution="not_applicable",
            outcome="not_applicable",
            result="No routing",
            reason=ROUTE_NOTE[route],
            source="workflow-trace.json",
        )
    if "evaluation_error" in rec:
        return _stage(
            "routing",
            execution="skipped",
            outcome="skipped",
            result="Not routed",
            reason="The assessment failed, so the engine went straight to the registry.",
            source="Q_<id>.json › evaluation_error",
        )
    flags = rec.get("routing")
    if flags is None:
        return _stage(
            "routing",
            execution="unavailable",
            outcome="unavailable",
            result="Routing record not saved",
            reason=NOT_RECORDED,
            source="Q_<id>.json › routing",
        )
    risks = rec.get("semantic_risk") or []
    raised = [k for k in ("T1", "T2", "T3") if flags.get(k)]
    escalated = _escalated(rec)
    reasons = [
        f"{k}: {ROUTING_FLAGS[k][0]}"
        + ("" if ROUTING_FLAGS[k][1] else " (recorded; not a routing condition)")
        for k in raised
    ]
    reasons += [
        f"{r.get('trigger')}: {SEMANTIC_RISK.get(r.get('trigger'), NOT_RECORDED)} ({r.get('id')})"
        for r in risks
    ]
    waiting = (rec.get("second_review") or {}).get("passages") or []  # S3_SECOND_REVIEW=on only
    if waiting:
        reasons.append(f"Second review: {SECOND_REVIEW} ({', '.join(waiting)})")
    details = [
        (k, ("raised" if flags.get(k) else "not raised") + f" — {ROUTING_FLAGS[k][0]}")
        for k in ("T1", "T2", "T3")
    ]
    details.append(("Semantic risk (F1/F3)", f"{len(risks)} passages" if risks else "None"))
    if waiting:
        details.append(("Second review required", f"{len(waiting)} passages"))
    return _stage(
        "routing",
        execution="executed",
        outcome=None,
        result="Escalated to SOL" if escalated else "Not escalated",
        reason="; ".join(reasons)
        if reasons
        else "No routing condition was raised (T2, T3 and semantic risk all absent).",
        details=details,
        source="Q_<id>.json › routing, semantic_risk",
    )


def _sol(rec: dict, route: str, nodes: list[str]) -> Stage:
    if route in ROUTE_NOTE:
        return _stage(
            "sol",
            execution="not_applicable",
            outcome="not_applicable",
            result="No semantic review",
            reason=ROUTE_NOTE[route],
            source="workflow-trace.json",
        )
    sol = rec.get("sol") or {}
    parsed = sol.get("parsed")
    if parsed:
        claims = parsed.get("claims") or []
        support = {}
        for c in claims:
            support[c.get("support")] = support.get(c.get("support"), 0) + 1
        return _stage(
            "sol",
            actor=f"AI · {_model(sol)}",
            execution="executed",
            outcome=norm_status(parsed.get("status")),
            result=f"{parsed.get('status') or 'not recorded'} · {len(claims)} passages reviewed",
            reason=parsed.get("reason") or NOT_RECORDED,
            details=[
                ("Target basis", parsed.get("target_basis") or NOT_RECORDED),
                ("Passage support", " · ".join(f"{k} {n}" for k, n in support.items()) or "None"),
                ("Tokens", _usage(sol)),
                ("Time", _seconds(sol.get("seconds"))),
            ],
            source="Q_<id>.json › sol.parsed",
        )
    if "evaluation_error" in rec:
        return _stage(
            "sol",
            execution="skipped",
            outcome="skipped",
            result="Not run",
            reason="The assessment failed before routing.",
            source="Q_<id>.json › evaluation_error",
        )
    if rec.get("routing") is not None and not _escalated(rec):
        return _stage(
            "sol",
            execution="skipped",
            outcome="skipped",
            result="Not run",
            reason="Routing did not escalate this question (see Python Risk-based Routing).",
            source="Q_<id>.json › routing",
        )
    return _stage(
        "sol",
        execution="unavailable",
        outcome="unavailable",
        result="Review record not saved",
        reason=NOT_RECORDED,
        source="Q_<id>.json › sol",
    )


def _authorization(rec: dict, route: str, nodes: list[str], ev: list[EvidenceTrace]) -> Stage:
    if route in ROUTE_NOTE:
        return _stage(
            "authorization",
            execution="not_applicable",
            outcome="not_applicable",
            result="No narrative passage to authorize",
            reason=ROUTE_NOTE[route],
            source="workflow-trace.json",
        )
    if "evaluation_error" in rec:
        return _stage(
            "authorization",
            execution="skipped",
            outcome="skipped",
            result="Not run",
            reason="The assessment failed, so no passage was proposed for authorization.",
            source="Q_<id>.json › evaluation_error",
        )
    review = rec.get("scope_authorization")
    if review is None:
        return _stage(
            "authorization",
            execution="unavailable",
            outcome="unavailable",
            result="Authorization record not saved",
            reason=NOT_RECORDED,
            source="Q_<id>.json › scope_authorization",
        )
    excluded = rec.get("prior_period_excluded_evidence") or []
    pending = rec.get("candidate_evidence_pending_review") or {}
    roles = [x.get("role") for x in review]
    direct, partial = roles.count("direct"), roles.count("partial")
    rejected = roles.count(None) + len(excluded)
    if pending:
        outcome = "rejected"
    elif direct:
        outcome = "supported"
    elif partial:
        outcome = "partial"
    elif rejected:
        outcome = "rejected"
    else:
        outcome = "unsupported"
    reasons = sorted({reason_text(x.get("reason")) for x in review if x.get("role") is None})
    if excluded:
        reasons.append(reason_text("prior_period_only"))
    if pending:
        reasons.append(
            "Authorized passages were held as candidates pending human review: this question's "
            "verified inputs and evidence requirements are not mapped (registry)."
        )
    if not review and not excluded:
        reason = "No passage was proposed for authorization (the record lists none)."
    else:
        reason = " ".join(reasons) or "All proposed passages kept their role."
    return _stage(
        "authorization",
        execution="executed",
        outcome=outcome,
        result=f"{direct} direct · {partial} partial · {rejected} rejected",
        reason=reason,
        details=[
            ("Passages judged", str(len(review) + len(excluded))),
            ("Prior-period only (excluded)", str(len(excluded))),
            ("Held for human review", str(len(pending))),
        ],
        source="Q_<id>.json › scope_authorization, prior_period_excluded_evidence",
    )


def _final(rec: dict, route: str, nodes: list[str]) -> Stage:
    registry = rec.get("registry") or {}
    reqs = registry.get("requirements") or []
    if not reqs:
        return _stage(
            "final",
            execution="unavailable",
            outcome="unavailable",
            result="Registry record not saved",
            reason=NOT_RECORDED,
            source="Q_<id>.json › registry",
        )
    r2 = _r2(reqs)
    ev = (r2 or {}).get("llm_evaluation") or {}
    status = norm_status(ev.get("status")) if r2 else (
        "supported" if registry.get("fully_answered") else "unsupported"
    )  # fmt: skip
    details = []
    for r in reqs:
        e = r.get("llm_evaluation") or {}
        issues = (r.get("python_validation") or {}).get("issues") or []
        details.append(
            (
                r.get("requirement_id") or "?",
                f"{e.get('status') or NOT_RECORDED} · {len(e.get('evidence_ids') or [])} evidence"
                + (f" · Python issues: {', '.join(map(str, issues))}" if issues else ""),
            )
        )
    details.append(("Fully answered", "Yes" if registry.get("fully_answered") else "No"))
    claims = rec.get("claims") or []
    details.append(("Final answer claims", str(len(claims))))
    for q in rec.get("open_questions") or []:
        details.append(("Open question", str(q)))
    final_ran = "final_answer" in nodes or bool(rec.get("final"))
    details.append(
        (
            "Final answer step",
            "Ran (claims written from authorized evidence only)"
            if final_ran
            else "Not run: no authorized narrative evidence",
        )
    )
    return _stage(
        "final",
        execution="executed",
        outcome=status,
        result=f"R2 {ev.get('status') or 'not recorded'}"
        if r2
        else ("Fully answered" if registry.get("fully_answered") else "Not fully answered"),
        reason=ev.get("reason") or NOT_RECORDED,
        details=details,
        source="Q_<id>.json › registry.requirements, claims, open_questions",
    )


def _evidence(rec: dict) -> list[EvidenceTrace]:
    candidates = rec.get("candidates") or []
    if not candidates:
        return []
    scores = {s.get("id"): s for s in rec.get("top15_scores") or []}
    parsed = (rec.get("mini") or {}).get("parsed") or {}
    passages = parsed.get("passages") or {}
    links = {
        x.get("evidence_index"): x
        for x in parsed.get("links") or []
        if x.get("requirement_id") == "R2"
    }
    sol_claims = {c.get("index"): c for c in ((rec.get("sol") or {}).get("parsed") or {}).get(
        "claims") or []}  # fmt: skip
    auth = {x.get("id"): x for x in rec.get("scope_authorization") or []}
    excluded = set(rec.get("prior_period_excluded_evidence") or [])
    r2 = _r2((rec.get("registry") or {}).get("requirements") or []) or {}
    final_ids = set((r2.get("llm_evaluation") or {}).get("evidence_ids") or [])
    pending = set(rec.get("candidate_evidence_pending_review") or {})
    out = []
    for i, cand in enumerate(candidates, 1):
        cid = cand.get("id")
        a = auth.get(cid)
        if cid in excluded:
            a = {"role": None, "reason": "prior_period_only"}
        link = links.get(i)
        if cid in final_ids:
            role = (a or {}).get("role")
            final = "partial" if role == "partial" else "supported"
        elif a is not None and (a.get("role") is None or cid in pending):
            final = "rejected"
        elif link and link.get("role") in {"direct", "partial"}:
            final = "unsupported"  # proposed but not carried into the final answer
        elif not parsed:
            final = "not_applicable" if not rec.get("mini") else "unavailable"
        else:
            final = "not_applicable"
        s = scores.get(cid) or {}
        out.append(
            EvidenceTrace(
                id=cid or f"#{i}",
                index=i,
                section=" > ".join(cand.get("section_path") or []) or NOT_RECORDED,
                rank=s.get("rank"),
                cosine=s.get("cosine"),
                mini=passages.get(f"p{i}"),
                mini_link=link,
                sol=sol_claims.get(i),
                authorization=a,
                in_final=cid in final_ids,
                final=final,
            )
        )
    return out


def evidence_steps(e: EvidenceTrace, first: str = "MINI") -> list[tuple[str, str, str]]:
    """Per-passage path: (stage, outcome key, recorded text)."""
    steps = [
        (
            "RAG Retrieval",
            "supported" if e.rank else "not_applicable",
            f"Rank {e.rank}, similarity {e.cosine:.3f}"
            if e.rank and e.cosine is not None
            else "Added by context expansion or not ranked",
        )
    ]
    if e.mini:
        rel = MINI_RELEVANCE.get(e.mini.get("relevance"), e.mini.get("relevance") or "?")
        text = f"{rel}: {e.mini.get('reason') or NOT_RECORDED}"
        if e.mini.get("limitation"):
            text += f" Limitation: {e.mini['limitation']}"
        if e.mini_link:
            text += (
                f" · R2 link role {e.mini_link.get('role')}, "
                f"source basis {e.mini_link.get('source_basis') or NOT_RECORDED}"
            )
        key = {"direct": "supported", "partial": "partial"}.get(
            (e.mini_link or {}).get("role"), "not_applicable"
        )
        steps.append((f"{first} Initial Assessment", key, text))
    else:
        steps.append((f"{first} Initial Assessment", "not_applicable", "Not assessed"))
    if e.sol:
        key = {"direct": "supported", "partial": "partial", "none": "unsupported"}.get(
            e.sol.get("support"), "unavailable"
        )
        steps.append(
            (
                "SOL Semantic Review",
                key,
                f"Support {e.sol.get('support')}, basis {e.sol.get('basis')}, period matches "
                f"{e.sol.get('period_matches')}: {e.sol.get('reason') or NOT_RECORDED}",
            )
        )
    else:
        steps.append(("SOL Semantic Review", "skipped", "Not reviewed by SOL"))
    if e.authorization is not None:
        role = e.authorization.get("role")
        key = {"direct": "supported", "partial": "partial"}.get(role, "rejected")
        checks = []
        for name in ("named_measure_check", "financial_metric_check", "accounting_basis_check"):
            c = e.authorization.get(name)
            if c:
                checks.append(f"{name.replace('_', ' ')}: {c.get('result') or NOT_RECORDED}")
        text = f"Role {role or 'none'} · {reason_text(e.authorization.get('reason'))}"
        if checks:
            text += " · " + "; ".join(checks)
        steps.append(("Python Evidence Authorization", key, text))
    else:
        steps.append(
            (
                "Python Evidence Authorization",
                "not_applicable",
                "Not judged: not passed to authorization",
            )
        )
    steps.append(
        (
            "Final R2 Decision",
            e.final,
            "Cited as R2 evidence" if e.in_final else "Not cited as R2 evidence",
        )
    )
    return steps
