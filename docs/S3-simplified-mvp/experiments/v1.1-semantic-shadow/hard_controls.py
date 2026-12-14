"""Deterministic hard constraints and a replay of the current authorisation rules. Offline, no model call.

Both reuse the engine's own functions unchanged. Entity identity and numerical validation are not exercised
here: every case quotes the company it asks about, and no case authorises a number.

  python hard_controls.py        development set: four designs with hard constraints, against current rules
"""
import json
import re
import sys
from pathlib import Path

from bs4 import BeautifulSoup

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(ROOT / "scripts"), str(HERE)]
import build_dev_cases as build  # noqa: E402
import run_s3_mvp as engine  # noqa: E402
import run_shadow as shadow  # noqa: E402
from s3_scope import authorization_role, normalize  # noqa: E402

QUESTION = {metric: qid for qid, metric in build.METRIC.items()}


def saved_record(path):
    """The earlier run record of a case; a case rebuilt straight from a filing has none."""
    return json.loads((ROOT / path).read_text(encoding="utf-8")) if str(path or "").endswith(".json") else {}


def filing_context(passage_text, record_path, documents, cache):
    """Paragraph ids, governing lead-ins and income-statement basis for the filing that holds the passage."""
    record = saved_record(record_path)
    fiscal = record.get("fiscal_metadata") or {}
    for number, document in enumerate(documents):
        match = next((p for p in document["paragraphs"]
                      if build.normal(p["text"]) == build.normal(passage_text)), None)
        if match is None:
            continue
        if number not in cache:
            cache[number] = {"governed": engine.metric_governance(document["paragraphs"])}
        entry = cache[number]
        ends = [fiscal.get(k, {}).get("period_end") for k in ("prior", "target")]
        url = next((c.get("source_url", "") for c in record.get("candidates") or []), "")
        if "basis" not in entry and all(ends) and "/data/" in url:
            entry["basis"] = engine.income_statement_basis(
                BeautifulSoup(document["html"], "html.parser"), int(url.split("/data/")[1].split("/")[0]),
                ends, engine.structured)
        return match["id"], entry["governed"], entry.get("basis") or {"status": "unknown"}, fiscal
    return None, {}, {"status": "unknown"}, fiscal


def case_facts(case, documents, cache):
    data = case["input"]
    path = [p for p in data["heading"].split(" > ") if p]
    source = {"text": data["passage"], "section_path": path}
    if case["origin"] == "authored":
        docs = [{"id": f"{case['passage_id']}-{i}", "text": t, "section_path": path}
                for i, t in enumerate([*data["previous"], data["passage"]])]
        identifier, governed, basis, fiscal = docs[-1]["id"], engine.metric_governance(docs), {"status": "unknown"}, {}
    else:
        identifier, governed, basis, fiscal = filing_context(data["passage"], case["record"], documents, cache)
    # A heading names the term without its abbreviation: "Machinery, Power & Energy (MP&E)".
    definitions = {normalize(re.sub(r"\s*\([^)]*\)", "", k)): v for k, v in data["definitions"].items()}
    return {"source": source, "id": identifier, "governed": governed, "basis": basis, "fiscal": fiscal,
            "definitions": definitions, "qid": QUESTION[data["target_metric"]], "quote": data["quote"]}


def prior_only(facts):
    fiscal = facts["fiscal"]
    return bool(fiscal.get("prior")) and engine.prior_only_disclosure(facts["quote"], fiscal)


def net_income_question(qid):
    return "net_income" in engine.SIX_R1_INPUTS.get(qid, ())


def hard_veto(facts):
    """Reason a model may not authorise this quote, or None. Models can never override these."""
    if build.normal(facts["quote"]) not in build.normal(facts["source"]["text"]):
        return "quote_not_in_passage"
    if prior_only(facts):
        return "prior_period_only"
    if net_income_question(facts["qid"]):
        _, reason, _ = engine.basis_check("direct", facts["quote"], facts["source"]["section_path"], facts["basis"])
        if reason in ("accounting_basis_mismatch", "unconfirmed_accounting_basis"):
            return reason
    if any(normalize(h) in facts["definitions"] for h in facts["source"]["section_path"]):
        role, reason = authorization_role(facts["source"], {"quote": facts["quote"], "support": "direct"},
                                          "consolidated", facts["definitions"])
        if role is None:
            return f"defined_subset:{reason}"
    return None


def current_rules(facts):
    """(authorised, reason) as question_authorization would decide this nomination without a Sol confirmation."""
    if build.normal(facts["quote"]) not in build.normal(facts["source"]["text"]):
        return False, "quote_not_in_passage"
    if prior_only(facts):
        return False, "prior_period_only"
    qid, quote = facts["qid"], facts["quote"]
    role, reason = authorization_role(facts["source"], {"quote": quote, "support": "direct"}, "consolidated",
                                      facts["definitions"], regional_revenue=qid == "Q_REV_001")
    role, metric_reason, _ = engine.metric_check(role, qid, facts["id"], quote, facts["governed"])
    if metric_reason == engine.SEMANTIC_REVIEW:
        role, metric_reason = None, metric_reason
    reason = metric_reason or reason
    if net_income_question(qid):
        role, basis_reason, _ = engine.basis_check(role, quote, facts["source"]["section_path"], facts["basis"])
        if basis_reason == engine.SEMANTIC_REVIEW:
            role = None
        reason = basis_reason or reason
    return role is not None, reason


def score_system(rows, labels, vetoes, rules):
    """Model designs with hard constraints applied, beside the current rules."""
    by_case = {}
    for row in rows:
        by_case.setdefault(row["case_id"], {})[row["arm"]] = row
    authorised = {name: {} for name in ("R", "M", "S", "C", "I")}
    for case_id, arms in by_case.items():
        for name, value in shadow.architectures(arms["mini"], arms["sol"]).items():
            authorised[name][case_id] = value and vetoes[case_id] is None
        authorised["R"][case_id] = rules[case_id][0]
    result = {}
    for name, decided in authorised.items():
        result[name] = {
            "false_authorisation": sorted(c for c, a in decided.items() if a and labels[c]["判定"] != "應授權"),
            "false_rejection": sorted(c for c, a in decided.items() if not a and labels[c]["判定"] == "應授權")}
    return result


def main():
    cases, labels = shadow.load_cases(), shadow.load_labels()
    documents, cache = build.filings(), {}
    facts = {c["case_id"]: case_facts(c, documents, cache) for c in cases}
    vetoes = {k: hard_veto(v) for k, v in facts.items()}
    rules = {k: current_rules(v) for k, v in facts.items()}
    saved = json.loads((HERE / "dev-results-v1.json").read_text(encoding="utf-8"))
    rows = shadow.regrade(saved["rows"], cases)
    result = {"hard_vetoes": {k: v for k, v in vetoes.items() if v},
              "current_rules": {k: {"authorised": a, "reason": r} for k, (a, r) in rules.items()},
              "system": score_system(rows, labels, vetoes, rules),
              "not_located_in_a_saved_filing": sorted(k for k, v in facts.items() if v["id"] is None)}

    # Fidelity: where the earlier live run saved a rule decision for the same quote, the replay should match it.
    agree, differ = 0, []
    for case in cases:
        record = saved_record(case["record"])
        for item in record.get("scope_authorization") or []:
            if item.get("id") == case["passage_id"] and build.normal(item.get("quote")) == build.normal(case["input"]["quote"]):
                now = rules[case["case_id"]]
                if bool(item.get("role")) == now[0]:
                    agree += 1
                else:
                    differ.append([case["case_id"], item.get("reason"), now[1]])
    result["replay_fidelity"] = {"same_decision": agree, "different": differ}
    (HERE / "dev-system-results.json").write_text(json.dumps(result, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("hard_vetoes", "system", "not_located_in_a_saved_filing",
                                             "replay_fidelity")}, ensure_ascii=False))
    print("rules", {k: (int(v[0]), v[1]) for k, v in rules.items()})


if __name__ == "__main__":
    main()
