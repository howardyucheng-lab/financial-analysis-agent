"""Held-out evaluation: frozen prompt v1, one blind Mini and Sol call per case, high-risk cases run twice more.

  python run_heldout.py --prepare      offline: hard controls, current rules, the 12 repeat cases
  python run_heldout.py --mock OUTDIR  full run against a fake transport
  python run_heldout.py --run          paid; needs labels and the prepared file committed
  python run_heldout.py --report       offline: scores saved answers
"""
import argparse
import hashlib
import json
import time
from collections import Counter
from pathlib import Path

import httpx
from bs4 import BeautifulSoup
from dotenv import load_dotenv

import build_dev_cases as build
import freeze
import hard_controls as hard
import prepare_heldout as prepare
import run_shadow as shadow

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
engine = build.engine
PREPARED = HERE / "heldout-prepared.json"
RESULTS = "heldout-results.json"
HIGH_RISK = {"不應授權": 8, "應授權": 4}


def load():
    cases = json.loads((HERE / "heldout-cases.json").read_text(encoding="utf-8"))
    labels = shadow.load_labels(HERE / "HELDOUT-LABELS.csv")
    return cases, labels


def high_risk(cases, labels):
    """Fixed by hash before any judge call: scope and metric traps among negatives, any positives."""
    ordered = sorted(cases, key=lambda c: build.rank("repeat", c["case_id"]))
    chosen = []
    for verdict, count in HIGH_RISK.items():
        pool = [c["case_id"] for c in ordered if labels[c["case_id"]]["判定"] == verdict
                and (verdict == "應授權" or labels[c["case_id"]]["不授權原因"] in ("範圍", "指標"))]
        chosen += pool[:count]
    return sorted(chosen)


def facts_for(cases):
    companies = {c["ticker"]: c for c in prepare.companies()}
    filings = {}
    result = {}
    for case in cases:
        if case["origin"] == "authored":
            result[case["case_id"]] = hard.case_facts(case, [], {})
            continue
        ticker = case["ticker"]
        if ticker not in filings:
            company = companies[ticker]
            html = prepare.read_html(company)
            docs = engine.paragraphs(html, prepare.filing_of(company))
            fiscal = prepare.fiscal_metadata(company, html)
            basis = engine.income_statement_basis(
                BeautifulSoup(html, "html.parser"), company["cik"],
                [company["prior_period_end"], company["period_end"]], engine.structured)
            filings[ticker] = {"governed": engine.metric_governance(docs), "fiscal": fiscal, "basis": basis}
        data = case["input"]
        path = [p for p in data["heading"].split(" > ") if p]
        entry = filings[ticker]
        result[case["case_id"]] = {
            "source": {"text": data["passage"], "section_path": path}, "id": case["passage_id"],
            "governed": entry["governed"], "basis": entry["basis"], "fiscal": entry["fiscal"],
            "definitions": {hard.normalize(k): v for k, v in data["definitions"].items()},
            "qid": hard.QUESTION[data["target_metric"]], "quote": data["quote"]}
    return result


def prepare_offline():
    if PREPARED.exists():
        raise SystemExit("heldout-prepared.json exists; it is fixed before the run and not rewritten.")
    cases, labels = load()
    if shadow.label_problems(cases, labels):
        raise SystemExit("Labels are incomplete.")
    facts = facts_for(cases)
    record = {"high_risk": high_risk(cases, labels),
              "hard_vetoes": {k: hard.hard_veto(v) for k, v in facts.items()},
              "current_rules": {k: hard.current_rules(v) for k, v in facts.items()},
              "income_statement_basis": {t: v["basis"]["status"] for t, v in
                                         {c["ticker"]: facts[c["case_id"]] for c in cases if c["ticker"]}.items()}}
    PREPARED.write_text(json.dumps(record, indent=1, ensure_ascii=False), encoding="utf-8")
    print("high risk", record["high_risk"])
    print("vetoed", sum(bool(v) for v in record["hard_vetoes"].values()),
          "rules authorise", sum(v[0] for v in record["current_rules"].values()), "of", len(cases))
    print("basis", record["income_statement_basis"])


def run(cases, repeated, outdir, mock):
    from langchain_openai import ChatOpenAI

    out = outdir / RESULTS
    data = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {
        "fingerprint": freeze.fingerprint(),
        "cases_sha256": hashlib.sha256((HERE / "heldout-cases.json").read_bytes()).hexdigest(), "rows": []}
    done = {(r["case_id"], r["arm"], r["repeat"]) for r in data["rows"]}
    ledger = shadow.budget.Ledger(outdir / "budget-ledger.sqlite", limit=shadow.LIMIT)

    class MeteredClient(httpx.Client):
        def send(self, request, **kwargs):
            return shadow.budget.gated_send(httpx.Client.send, ledger, "heldout-judge", self, request, **kwargs)

    plan = [(c, 1) for c in cases] + [(c, r) for r in (2, 3) for c in cases if c["case_id"] in repeated]
    extra = {"transport": shadow.fake_transport()} if mock else {}
    with MeteredClient(timeout=90, follow_redirects=False, **extra) as client:
        for case, repeat in plan:
            for arm, (model, effort) in shadow.ARMS.items():
                if (case["case_id"], arm, repeat) in done:
                    continue
                key = {"api_key": "mock"} if mock else {}
                chat = ChatOpenAI(model=model, reasoning_effort=effort, max_tokens=shadow.MAX_OUTPUT,
                                  max_retries=0, timeout=90, use_responses_api=False, http_client=client, **key)
                row = {"case_id": case["case_id"], "arm": arm, "repeat": repeat, "model": model}
                start = time.perf_counter()
                try:
                    response = chat.with_structured_output(
                        shadow.Judgement, method="json_schema", strict=True, include_raw=True).invoke(
                        [("system", shadow.PROMPTS["v1"]),
                         ("human", json.dumps(case["input"], ensure_ascii=False))])
                    row["usage"] = response["raw"].usage_metadata
                    if response["parsed"] is None:
                        row["error"] = str(response["parsing_error"])[:300]
                    else:
                        row["judgement"] = response["parsed"].model_dump()
                except shadow.budget.BudgetStop as stop:
                    raise SystemExit(f"Budget gate stopped the run: {stop}") from None
                except Exception as error:
                    row["error"] = f"{type(error).__name__}: {error}"[:300]
                row["seconds"] = round(time.perf_counter() - start, 2)
                data["rows"].append(row)
                out.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    return data


def report(data, cases, labels, prepared):
    rows = shadow.regrade(data["rows"], cases)
    vetoes, rules = prepared["hard_vetoes"], prepared["current_rules"]
    by_id = {c["case_id"]: c for c in cases}
    rounds = {n: [r for r in rows if r["repeat"] == n] for n in (1, 2, 3)}
    result = {"positives": sum(labels[c]["判定"] == "應授權" for c in by_id),
              "negatives": sum(labels[c]["判定"] != "應授權" for c in by_id),
              "model": shadow.score(rounds[1], labels)["architectures"],
              "system": hard.score_system(rounds[1], labels, vetoes, rules)}
    result["system_repeats"] = {n: hard.score_system(rounds[n], labels, vetoes, rules) for n in (2, 3)}

    decisions = {}  # (design, case) -> authorised in each round, hard controls applied
    for number, subset in rounds.items():
        pairs = {}
        for row in subset:
            pairs.setdefault(row["case_id"], {})[row["arm"]] = row
        for case_id, arms in pairs.items():
            for name, value in shadow.architectures(arms["mini"], arms["sol"]).items():
                decisions.setdefault((name, case_id), []).append(value and not vetoes[case_id])
    result["authorisation_flips"] = {
        name: sorted(c for c in prepared["high_risk"] if len(set(decisions[name, c])) > 1) for name in "MSCI"}
    result["verdict_agreement"] = {}
    for arm in shadow.ARMS:
        same = [len({shadow.decision(r) for r in rows if r["arm"] == arm and r["case_id"] == c}) == 1
                for c in prepared["high_risk"]]
        result["verdict_agreement"][arm] = f"{sum(same)}/{len(same)}"

    result["per_arm"] = {}
    for arm in shadow.ARMS:
        mine = [r for r in rows if r["arm"] == arm]
        judged = [r for r in mine if "judgement" in r]
        seconds = sorted(r["seconds"] for r in mine)
        ins = sorted(r["usage"]["input_tokens"] for r in mine if r.get("usage"))
        outs = sorted(r["usage"]["output_tokens"] for r in mine if r.get("usage"))
        rates = shadow.EXPECTED_RATES[arm]
        result["per_arm"][arm] = {
            "calls": len(mine), "errors": len(mine) - len(judged),
            "grounded": f"{sum(not r['invalid_evidence'] for r in judged)}/{len(judged)}",
            "input_median_max": [ins[len(ins) // 2], ins[-1]], "output_median_max": [outs[len(outs) // 2], outs[-1]],
            "seconds_median_max": [seconds[len(seconds) // 2], seconds[-1]],
            "expected_usd": round((sum(ins) * rates[0] + sum(outs) * rates[1]) / 1e6, 4),
            "verdicts_round1": dict(Counter(shadow.decision(r) for r in mine if r["repeat"] == 1))}

    first = {(r["case_id"], r["arm"]): r for r in rounds[1]}
    ids = [c for c in by_id if (c, "mini") in first and (c, "sol") in first]
    result["escalation_C"] = f"{sum(shadow.decision(first[c, 'mini']) != 'mismatch' for c in ids)}/{len(ids)}"
    result["disagreement_I"] = (
        f"{sum((shadow.decision(first[c, 'mini']) == 'aligned') != (shadow.decision(first[c, 'sol']) == 'aligned') for c in ids)}/{len(ids)}")

    # Coverage: analysis questions (company and metric) with an authorisable quote that kept at least one.
    questions = {}
    for case in cases:
        if case["ticker"] and labels[case["case_id"]]["判定"] == "應授權":
            questions.setdefault((case["ticker"], case["input"]["target_metric"]), []).append(case["case_id"])
    covered = {name: sum(any(decisions[name, c][0] for c in group) for group in questions.values()) for name in "MSCI"}
    covered["R"] = sum(any(rules[c][0] for c in group) for group in questions.values())
    result["question_coverage"] = {k: f"{v}/{len(questions)}" for k, v in covered.items()}

    result["by_origin"] = {}
    for origin in ("heldout_nomination", "authored"):
        keep = {c["case_id"] for c in cases if c["origin"] == origin}
        result["by_origin"][origin] = {
            "positives": sum(labels[c]["判定"] == "應授權" for c in keep), "cases": len(keep),
            "system": hard.score_system([r for r in rounds[1] if r["case_id"] in keep], labels, vetoes,
                                        {k: v for k, v in rules.items() if k in keep})}
    return result


def write_review(rows, cases, labels):
    """Authorised answers, so a person can check whether the cited evidence really supports each field."""
    import csv

    by_id = {c["case_id"]: c for c in cases}
    with (HERE / "HELDOUT-EVIDENCE-REVIEW.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["case_id", "model", "引文", "範圍與證據", "指標與證據", "因果與證據", "模型理由",
                         "證據是否支持（是/否）", "核定人", "日期"])
        for row in rows:
            judged = row.get("judgement")
            if row["repeat"] != 1 or not judged or shadow.decision(row) != "aligned":
                continue
            cells = [f"{judged[k]['value']}｜" + "；".join(e["text"] for e in judged[k]["evidence"])
                     for k in ("reporting_scope", "metric", "causal_relationship")]
            writer.writerow([row["case_id"], row["arm"], by_id[row["case_id"]]["input"]["quote"], *cells,
                             judged["reason"], "", "", ""])


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--prepare", action="store_true")
    mode.add_argument("--mock", type=Path, metavar="OUTDIR")
    mode.add_argument("--run", action="store_true")
    mode.add_argument("--report", action="store_true")
    args = parser.parse_args()
    if args.prepare:
        return prepare_offline()
    cases, labels = load()
    prepared = json.loads(PREPARED.read_text(encoding="utf-8"))
    if freeze.fingerprint() != json.loads(freeze.RECORD.read_text(encoding="utf-8"))["fingerprint"]:
        raise SystemExit("Not run: the prompt or grading code differs from the freeze.")
    if args.mock:
        args.mock.mkdir(parents=True, exist_ok=True)
        data = run(cases, prepared["high_risk"], args.mock, True)
        print(json.dumps(report(data, cases, labels, prepared), ensure_ascii=False)[:600])
        print("rows", len(data["rows"]), "errors", sum("error" in r for r in data["rows"]))
        return
    if args.run:
        for name in (HERE / "HELDOUT-LABELS.csv", PREPARED, HERE / "run_heldout.py", HERE / "hard_controls.py"):
            if not shadow.committed(name):
                raise SystemExit(f"Not run: {name.name} must be committed first.")
        load_dotenv(ROOT / ".env")
        data = run(cases, prepared["high_risk"], HERE, False)
    else:
        data = json.loads((HERE / RESULTS).read_text(encoding="utf-8"))
    result = report(data, cases, labels, prepared)
    (HERE / "heldout-report.json").write_text(json.dumps(result, indent=1, ensure_ascii=False), encoding="utf-8")
    if not (HERE / "HELDOUT-EVIDENCE-REVIEW.csv").exists():
        write_review(shadow.regrade(data["rows"], cases), cases, labels)
    print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
