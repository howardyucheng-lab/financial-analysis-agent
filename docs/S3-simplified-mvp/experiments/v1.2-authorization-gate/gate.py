"""The deterministic authorisation gate and the affordability check. Offline; reuses engine functions unchanged.

The gate compares what the model said with text, structure and verified metadata. Passing it does not show the
model read the text correctly.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]
import s3_acceptance_budget as budget  # noqa: E402
from s3_accounting_basis import basis_check  # noqa: E402
from s3_scope import authorization_role, normalize  # noqa: E402

from assessment import HEADING, PROMPT, Assessments  # noqa: E402

SOL = "gpt-6.2-sol"
MAX_OUTPUT = 2500
CAUSES = {"stated_cause", "contribution", "offset"}
NET_METRICS = {"net_income", "net_margin"}


def plain(text):
    return " ".join((text or "").split())


def reserve(payload):
    """What the engine's gate would hold before dispatching this call, in nanodollars."""
    body = json.dumps({"model": SOL, "messages": [PROMPT, json.dumps(payload, ensure_ascii=False)],
                       "schema": Assessments.model_json_schema()}, ensure_ascii=False).encode()
    rate_in, rate_out, _, _ = budget.RATES[SOL]
    return (len(body) + 4096 + 64) * rate_in + MAX_OUTPUT * rate_out


def affordable(payload, committed, limit):
    return committed + reserve(payload) <= limit


def refuse(reason, detail=None):
    return {"authorised": False, "reason": reason, **({"detail": detail} if detail else {})}


def check(candidate, answer, payload, facts):
    """Decide one candidate. facts: target_year (verified or None), statement (income statement basis), definitions."""
    passages = {p["passage_id"]: p for p in payload["passages"]}
    home = passages[candidate["passage_id"]]
    if plain(candidate["quote"]) not in plain(home["text"]):
        return refuse("quote_not_in_passage")

    chosen = answer.evidence_set
    window = candidate["adjacent_ids"]
    if candidate["passage_id"] not in chosen or len(set(chosen)) != len(chosen) or not set(chosen) <= set(window):
        return refuse("evidence_set_outside_window")
    positions = sorted(window.index(i) for i in chosen)
    if positions != list(range(positions[0], positions[-1] + 1)):
        return refuse("evidence_set_not_adjacent")

    for name in ("entity", "period", "scope", "metric", "basis", "causal"):
        for quote in getattr(answer, name).evidence:
            source = home["heading"] if quote.passage_id == HEADING else passages.get(quote.passage_id, {}).get("text")
            if quote.passage_id != HEADING and quote.passage_id not in window:
                source = None
            if not plain(quote.text) or source is None or plain(quote.text) not in plain(source):
                return refuse("evidence_not_verbatim", name)
    if any(q.passage_id not in chosen for q in answer.causal.evidence):
        return refuse("causal_evidence_outside_set")
    if answer.causal.value not in CAUSES or not answer.causal.evidence:
        return refuse("no_substantive_cause", answer.causal.value)

    for name in ("entity", "period", "scope", "metric", "basis", "causal"):
        dimension = getattr(answer, name)
        if name != "causal" and name != "basis" and not dimension.evidence:
            return refuse("evidence_missing", name)
        if dimension.judgement != "aligned":
            return refuse(f"{name}_{dimension.judgement}")
    if answer.support is None:
        return refuse("no_support_level")

    # Model-stated values against verified metadata: only a stated conflict rejects, silence does not.
    year, target = answer.period.reporting_year, facts.get("target_year")
    if year is not None and target is not None and year != target:
        return refuse("stated_year_conflict", f"{year}!={target}")

    combined = " ".join(passages[i]["text"] for i in window if i in chosen)
    if payload["question"]["metric"] in NET_METRICS:
        statement = facts.get("statement") or {"status": "unknown"}
        basis, status = answer.basis.value, statement.get("status", "unknown")
        if basis == "nci" or (basis == "including_nci" and status == "nci_present"):
            return refuse("accounting_basis_conflict")
        if basis != "parent" and status != "no_nci":
            return refuse("accounting_basis_unresolved")
        # The existing text veto stays until the new design has been measured against it.
        _, reason, _ = basis_check("direct", combined, home["heading"].split(" > "), statement)
        if reason in ("accounting_basis_mismatch", "unconfirmed_accounting_basis"):
            return refuse(reason)

    definitions = {normalize(k): v for k, v in (facts.get("definitions") or {}).items()}
    path = [h for h in home["heading"].split(" > ") if h]
    if any(normalize(h) in definitions for h in path):
        role, reason = authorization_role({"text": combined, "section_path": path},
                                          {"quote": combined, "support": "direct"}, "consolidated", definitions)
        if role is None:
            return refuse(f"defined_subset:{reason}")
    return {"authorised": True, "reason": "passed", "support": answer.support, "evidence_set": chosen}


def authorise(payload, output, facts):
    """Decide every candidate of one question. output is the parsed model reply as a dict, or None."""
    ids = [c["candidate_id"] for c in payload["candidates"]]
    if output is None:
        return {i: refuse("not_assessed") for i in ids}
    try:
        answers = Assessments.model_validate(output).assessments
    except ValueError:
        return {i: refuse("invalid_output") for i in ids}
    result = {}
    for candidate in payload["candidates"]:
        mine = [a for a in answers if a.candidate_id == candidate["candidate_id"]]
        result[candidate["candidate_id"]] = (check(candidate, mine[0], payload, facts) if len(mine) == 1
                                             else refuse("not_assessed" if not mine else "duplicate_assessment"))
    return result
