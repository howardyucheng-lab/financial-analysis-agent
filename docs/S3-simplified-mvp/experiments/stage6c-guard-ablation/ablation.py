"""Replay fixed evaluator outputs against the original guard and conservative policy."""
import ast
import copy
import re
from pathlib import Path
from urllib.parse import urlparse

from financial_analysis_agent.agent.experiments.s3_requirements import validate_and_register_requirements


def load_old_functions(path):
    tree = ast.parse(Path(path).read_text(encoding="utf8"))
    functions = [node for node in tree.body if isinstance(node, ast.FunctionDef)
                 and node.name in {"compatibility", "qualified"}]
    namespace = {"re": re}
    exec(compile(ast.Module(body=functions, type_ignores=[]), str(path), "exec"), namespace)
    return namespace["qualified"]


def source_issues(source, expected):
    """Check only objective, supplied provenance; do not interpret text semantics."""
    issues = []
    url = urlparse(source.get("source_url", ""))
    if url.scheme != "https" or not url.netloc or not source.get("locator"):
        issues.append("source_location_missing_or_invalid")
    if not source.get("text"):
        issues.append("source_text_missing")
    for key in ("ticker", "accession"):
        if not source.get(key):
            issues.append(key + "_not_verifiable")
        elif source[key] != expected.get(key):
            issues.append(key + "_conflict")
    if source.get("accession") and source.get("id") and not source["id"].startswith(source["accession"] + "-"):
        issues.append("evidence_accession_conflict")
    return issues


def replay(requirements, evaluations, sources, expected, old_qualified, constraints=()):
    known = set(sources)
    base = validate_and_register_requirements(requirements, copy.deepcopy(evaluations), known,
                                               python_constraints=constraints)
    old_rows, old_checks = old_qualified(requirements, copy.deepcopy(evaluations), sources)
    arm_a = validate_and_register_requirements(requirements, old_rows, known, python_constraints=constraints)
    citations = {}
    for evaluation in evaluations:
        for eid in evaluation.get("evidence_ids", []):
            if eid in sources:
                citations[eid] = source_issues(sources[eid], expected)
    source_constraints = []
    for eid, issues in citations.items():
        if issues:
            source_constraints.append({"requirement_id": "R2", "status": "unresolved",
                                       "evidence_id": eid, "reason": ", ".join(issues)})
    # No classification or confirmation of accounting semantics is inferred.
    source_constraints.append({"requirement_id": "R2", "status": "not_verifiable",
                               "reason": "Evidence entailment, period and accounting scope need independent review."})
    conservative = validate_and_register_requirements(requirements, copy.deepcopy(evaluations), known,
                   python_constraints=[*constraints, *source_constraints])
    return {"A": arm_a, "A_checks": old_checks, "B": base, "C": conservative,
            "source_checks": citations, "objective_checks": {
                "financial_value_consistency": "not_verifiable_without_claim_level_mapping",
                "period_account_and_causal_entailment": "not_verifiable",
                "quote_supports_claim": "not_verifiable"}}
