"""P2: batched six-dimension assessment on existing cases. A regression run, not independent validation.

  python run_p2.py --prepare      offline: fix the call plan and freeze code and payloads (once)
  python run_p2.py --mock OUTDIR  full run against a fake transport
  python run_p2.py --run          paid; refuses if anything frozen changed; never repeats a call
  python run_p2.py --report       offline: score saved answers
"""
import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OLD = HERE.parent / "v1.1-semantic-shadow"
sys.path[:0] = [str(HERE), str(OLD)]

import httpx  # noqa: E402
from dotenv import load_dotenv  # noqa: E402

import gate  # noqa: E402  (first: puts scripts/ and src/ on the path)
import assessment  # noqa: E402
import run_heldout as old  # noqa: E402
import run_shadow as shadow  # noqa: E402

FREEZE = HERE / "P2-FREEZE.json"
PLAN = HERE / "p2-plan.json"
RESULTS = "p2-results.json"
LIMIT = 1_500_000_000  # USD 1.50: approved cap for P2, raised from 1.00 before the first call
BATCH, SINGLES = 3, 12
DEV_FIXED = ["D14", "D20", "D27", "D30"]
CAUSES = gate.CAUSES


def labels():
    merged = {**shadow.load_labels(OLD / "DEV-LABELS.csv"), **shadow.load_labels(OLD / "HELDOUT-LABELS.csv")}
    return {k: v["判定"] == "應授權" for k, v in merged.items()}


def selected():
    """All 50 held-out cases and 10 development cases fixed by rule."""
    held = json.loads((OLD / "heldout-cases.json").read_text(encoding="utf-8"))
    dev = {c["case_id"]: c for c in json.loads((OLD / "dev-cases.json").read_text(encoding="utf-8"))}
    truth = labels()
    extra = [k for k in sorted(dev) if truth[k] and k not in DEV_FIXED][:6]
    return held + [dev[k] for k in DEV_FIXED + extra]


def case_facts(cases):
    """Fiscal years, income statement basis and definitions for each case, from the v1.1 helpers."""
    held = [c for c in cases if c["case_id"].startswith("H")]
    facts = old.facts_for(held)
    documents, cache = old.build.filings(), {}
    for case in cases:
        if case["case_id"].startswith("D"):
            facts[case["case_id"]] = old.hard.case_facts(case, documents, cache)
    return facts


def year(fiscal, key):
    entry = (fiscal or {}).get(key) or {}
    return entry.get("fiscal_year") if entry.get("status") == "verified" else None


def unit_of(cases, facts, mode):
    """One call: candidates of one question, their documents and the verified facts the gate compares with."""
    companies = {c["ticker"]: c for c in old.prepare.companies()}
    docs, candidates, definitions, members = [], [], {}, {}
    first = cases[0]
    company = companies.get(first.get("ticker")) if first["origin"] == "heldout_nomination" else None
    if company:
        docs = old.engine.paragraphs(old.prepare.read_html(company), old.prepare.filing_of(company))
    for case in cases:
        data, key = case["input"], case["case_id"]
        if company:
            passage = case["passage_id"]
            assert any(d["id"] == passage and d["text"] == data["passage"] for d in docs), key
        else:  # authored and development cases keep only the neighbours the earlier experiment saved
            path = [p for p in data["heading"].split(" > ") if p] + [key]
            after = data["next"] if isinstance(data["next"], list) else [data["next"]]
            texts = [*data["previous"][-assessment.BEFORE:], data["passage"], *[t for t in after if t]]
            start = len(docs)
            docs += [{"id": f"{key}-{i}", "text": t, "section_path": path} for i, t in enumerate(texts)]
            passage = docs[start + len(data["previous"][-assessment.BEFORE:])]["id"]
        candidates.append({"candidate_id": key, "passage_id": passage, "quote": data["quote"]})
        definitions.update(data["definitions"])
        for name in shadow.MEMBERS:
            members[name] = sorted(set(members.get(name, [])) | set(data.get(name) or []))
    fiscal = facts[first["case_id"]]["fiscal"]
    question = {"company": f"{company['name']} ({company['ticker']})" if company else
                "the registrant that filed these passages",
                "metric": first["input"]["target_metric"], "scope": first["input"]["target_scope"],
                "target_year": year(fiscal, "target"), "comparison_year": year(fiscal, "prior"),
                "definitions": definitions, **members}
    return {"unit_id": mode + ":" + "+".join(c["case_id"] for c in cases), "mode": mode,
            "payload": assessment.build_payload(question, candidates, docs),
            "facts": {"target_year": question["target_year"], "statement": facts[first["case_id"]]["basis"],
                      "definitions": definitions}}


def plan():
    cases = selected()
    facts = case_facts(cases)
    groups = {}
    for case in cases:  # only nominations from one filing and metric share a real question
        key = ((case["ticker"], case["input"]["target_metric"]) if case["origin"] == "heldout_nomination"
               else case["case_id"])
        groups.setdefault(key, []).append(case)
    batches = [group[i:i + BATCH] for group in groups.values() for i in range(0, len(group), BATCH)]
    shared = [c for batch in batches if len(batch) > 1 for c in batch]
    alone = sorted(shared, key=lambda c: old.build.rank("interference", c["case_id"]))[:SINGLES]
    units = [unit_of(b, facts, "batch") for b in batches]
    held = [u for u in units if u["unit_id"].startswith("batch:H")]
    rest = [u for u in units if u not in held]  # development cases run last: least needed if the cap stops the run
    return held + [unit_of([c], facts, "single") for c in alone] + rest


def fingerprint():
    files = {n: (HERE / n) for n in ("assessment.py", "gate.py", "run_p2.py", "p2-plan.json", "CRITERIA.zh-TW.md")}
    return {"model": gate.SOL, "effort": "medium", "max_output_tokens": gate.MAX_OUTPUT,
            "files": {n: hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest() for n, p in files.items()}}


def fake_transport():
    def answer(request):
        body = json.loads(request.content)
        data = json.loads(body["messages"][1]["content"])
        items = []
        for c in data["candidates"]:
            quote = [{"passage_id": c["passage_id"], "text": c["quote"]}]
            base = {"judgement": "aligned", "evidence": quote}
            items.append({"candidate_id": c["candidate_id"], "evidence_set": [c["passage_id"]],
                          "entity": {**base, "explained_entity": "x"},
                          "period": {**base, "reporting_year": None, "comparison_year": None, "event_years": []},
                          "scope": {**base, "value": "consolidated", "name": None},
                          "metric": {**base, "value": data["question"]["metric"]},
                          "basis": {**base, "value": "parent"},
                          "causal": {**base, "value": "stated_cause"}, "support": "direct", "reason": "fake"})
        return httpx.Response(200, json={
            "id": "x", "object": "chat.completion", "created": 0, "model": gate.SOL,
            "choices": [{"index": 0, "finish_reason": "stop", "message": {
                "role": "assistant", "content": json.dumps({"assessments": items})}}],
            "usage": {"prompt_tokens": 100, "completion_tokens": 50, "total_tokens": 150}})

    return httpx.MockTransport(answer)


def run(units, outdir, mock):
    from langchain_openai import ChatOpenAI

    out = outdir / RESULTS
    data = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {"fingerprint": fingerprint(), "rows": []}
    done = {r["unit_id"] for r in data["rows"]}
    ledger = gate.budget.Ledger(outdir / "budget-ledger.sqlite", limit=LIMIT)

    class MeteredClient(httpx.Client):
        def send(self, request, **kwargs):
            return gate.budget.gated_send(httpx.Client.send, ledger, "p2-judge", self, request, **kwargs)

    extra = {"transport": fake_transport()} if mock else {}
    with MeteredClient(timeout=120, follow_redirects=False, **extra) as client:
        for unit in units:
            if unit["unit_id"] in done:
                continue
            key = {"api_key": "mock"} if mock else {}
            chat = ChatOpenAI(model=gate.SOL, reasoning_effort="medium", max_tokens=gate.MAX_OUTPUT,
                              max_retries=0, timeout=120, use_responses_api=False, http_client=client, **key)
            row = {"unit_id": unit["unit_id"]}
            start = time.perf_counter()
            try:
                response = chat.with_structured_output(
                    assessment.Assessments, method="json_schema", strict=True, include_raw=True).invoke(
                    [("system", assessment.PROMPT),
                     ("human", json.dumps(unit["payload"], ensure_ascii=False))])
                row["usage"] = response["raw"].usage_metadata
                if response["parsed"] is None:
                    row["error"] = str(response["parsing_error"])[:300]
                else:
                    row["output"] = response["parsed"].model_dump()
            except gate.budget.BudgetStop as stop:
                print(f"Budget gate stopped the run: {stop}")
                break
            except Exception as error:  # recorded; the ledger keeps the reservation
                row["error"] = f"{type(error).__name__}: {str(error)[:300]}"
            row["seconds"] = round(time.perf_counter() - start, 2)
            data["rows"].append(row)
            out.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    return data


def model_view(answer):
    """The model's own verdict, before any Python check."""
    return (answer is not None and answer["causal"]["value"] in CAUSES and answer["support"] is not None and
            all(answer[n]["judgement"] == "aligned"
                for n in ("entity", "period", "scope", "metric", "basis", "causal")))


def matrix(decided, truth):
    cells = {k: [] for k in ("TP", "TN", "FP", "FN")}
    for case, value in sorted(decided.items()):
        cells[("T" if value == truth[case] else "F") + ("P" if value else "N")].append(case)
    return cells


def report(units, data):
    truth, rows = labels(), {r["unit_id"]: r for r in data["rows"]}
    result = {"batch": {}, "single": {}}
    for unit in units:
        row = rows.get(unit["unit_id"])
        output = (row or {}).get("output")
        decided = gate.authorise(unit["payload"], output, unit["facts"])
        answers = {a["candidate_id"]: a for a in (output or {}).get("assessments", [])}
        for case, value in decided.items():
            result[unit["mode"]][case] = {**value, "model": model_view(answers.get(case)),
                                          "expanded": len(answers.get(case, {}).get("evidence_set", [])) > 1}
    batch = result["batch"]
    summary = {}
    for name, prefix in (("heldout_50", "H"), ("development_10", "D")):
        ids = [k for k in batch if k.startswith(prefix)]
        summary[name] = {"system": matrix({k: batch[k]["authorised"] for k in ids}, truth),
                         "model": matrix({k: batch[k]["model"] for k in ids}, truth)}
    used = [r.get("usage") or {} for r in data["rows"]]
    rate_in, rate_out = 2, 10  # list price per million tokens, not checked against the pricing page
    return {"confusion": summary,
            "rejections": {k: v["reason"] for k, v in sorted(batch.items()) if not v["authorised"] and truth[k]},
            "false_authorisation": {k: v["expanded"] for k, v in batch.items() if v["authorised"] and not truth[k]},
            "authorised_with_expansion": sorted(k for k, v in batch.items() if v["authorised"] and v["expanded"]),
            "batch_single_flips": sorted(k for k, v in result["single"].items()
                                         if v["authorised"] != batch[k]["authorised"]),
            "batch_single_model_flips": sorted(k for k, v in result["single"].items()
                                               if v["model"] != batch[k]["model"]),
            "singles_compared": len(result["single"]),
            "calls": len(data["rows"]), "errors": sum("error" in r for r in data["rows"]),
            "tokens_in": sum(u.get("input_tokens", 0) for u in used),
            "tokens_out": sum(u.get("output_tokens", 0) for u in used),
            "list_price_usd": round(sum(u.get("input_tokens", 0) * rate_in + u.get("output_tokens", 0) * rate_out
                                        for u in used) / 1e6, 4),
            "seconds_median": sorted(r["seconds"] for r in data["rows"])[len(data["rows"]) // 2],
            "decisions": result}


def main(argv=None):
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--prepare", action="store_true")
    mode.add_argument("--mock", type=Path, metavar="OUTDIR")
    mode.add_argument("--run", action="store_true")
    mode.add_argument("--report", action="store_true")
    mode.add_argument("--freeze", action="store_true")
    args = parser.parse_args(argv)
    if args.prepare:
        if FREEZE.exists():
            raise SystemExit("P2-FREEZE.json exists; a freeze is not rewritten.")
        units = plan()
        PLAN.write_text(json.dumps(units, indent=1, ensure_ascii=False), encoding="utf-8")
        reserves = [gate.reserve(u["payload"]) / 1e9 for u in units]
        print(f"calls {len(units)}: batch {sum(u['mode'] == 'batch' for u in units)}, "
              f"single {sum(u['mode'] == 'single' for u in units)}; largest reservation {max(reserves):.3f}; "
              f"input bytes total {sum(len(json.dumps(u['payload'])) for u in units)}")
        return
    if args.freeze:
        if FREEZE.exists():
            raise SystemExit("P2-FREEZE.json exists; a freeze is not rewritten.")
        FREEZE.write_text(json.dumps(fingerprint(), indent=1), encoding="utf-8")
        return
    units = json.loads(PLAN.read_text(encoding="utf-8"))
    if args.run or args.mock:
        assert len({u["unit_id"] for u in units}) == len(units)
    if args.mock:
        args.mock.mkdir(parents=True, exist_ok=True)
        result = report(units, run(units, args.mock, True))
        print(json.dumps({k: result[k] for k in ("calls", "errors", "singles_compared")}))
        return
    if args.run:
        if json.loads(FREEZE.read_text(encoding="utf-8")) != fingerprint():
            raise SystemExit("Not run: something frozen has changed.")
        load_dotenv(ROOT / ".env")
        data = run(units, HERE, False)
    else:
        data = json.loads((HERE / RESULTS).read_text(encoding="utf-8"))
    result = report(units, data)
    (HERE / "p2-report.json").write_text(json.dumps(result, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "decisions"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
