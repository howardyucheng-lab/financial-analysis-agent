"""Inject only Mini's support role and reuse the approved isolated Scope route."""

import argparse
import copy
import json
import os
import sqlite3
import sys
import time
from contextlib import closing
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "sol-scope-override-final-validation"
sys.path.insert(0, str(PREVIOUS))
from run_live import (LIMIT, ROUND_CAP, ROOT, BudgetStop, Ledger, OpenAI, ScopeResult, app,
                      definitions_and_period, evaluate_mini, gated_send, httpx2, load_dotenv,
                      read, save, sha, validate_freeze)

CASES = ("cat-subsidiary", "msft-product", "cat-mixed")
STAGE = "s3-scope-override-fault-injection"


def prepare(inputs, refs):
    records, model_payloads = {}, {}
    for case in inputs["cases"]:
        cid = case["case_id"]
        if cid not in CASES:
            continue
        ref = refs[cid]
        source_record = PREVIOUS / "live-01" / f"{cid}.json"
        raw_path = PREVIOUS / "live-01" / f"{cid}-mini-raw.json"
        original = read(source_record)["mini"]["parsed"]
        raw = read(raw_path)
        assert app.schema(1).model_validate_json(raw["choices"][0]["message"]["content"]).model_dump() == original
        injected = copy.deepcopy(original)
        index, = [i for i, link in enumerate(injected["links"])
                  if link["evidence_index"] == 1 and link["requirement_id"] == "R2"]
        link = injected["links"][index]
        assert link["role"] == "partial"
        link["role"] = "direct"
        assert app.schema(1).model_validate(injected).model_dump() == injected
        assert {**link, "role": "partial"} == original["links"][index]
        definitions, fiscal = definitions_and_period(ref)
        baseline = evaluate_mini(original, case, ref["candidate"], definitions, fiscal)
        checks = evaluate_mini(injected, case, ref["candidate"], definitions, fiscal)
        records[cid] = {
            "case": cid, "fault_injected": True, "original_mini": original, "injected_mini": injected,
            "original_raw_response": raw_path.relative_to(ROOT).as_posix(),
            "original_raw_sha256": sha(raw_path.read_bytes()),
            "diff": [{"path": f"/links/{index}/role", "before": "partial", "after": "direct"}],
            "source": ref["candidate"], "comparison_period": ref["comparison_period"],
            "python_scope_probe": ref["python_scope_probe"], "original_baseline": baseline,
            "injected_baseline": checks, "override_scope_role": checks["baseline_scope_role"],
            "entered_override": False, "sol_eligible": checks["eligible_span"] is not None,
            "intercept_stage": "pending_sol" if checks["eligible_span"] else "existing_precondition",
        }
        if checks["eligible_span"]:
            assert checks["eligible_span"]["quote"] == link["source_quote"]
            payload = copy.deepcopy(case["sol_input_template"])
            payload["candidates"][0]["mini_assessment"] = {
                "requirement": checks["mini_requirement"], "passage": injected["passages"]["p1"], "link": link,
            }
            model_payloads[cid] = payload
    assert tuple(records) == CASES
    return records, model_payloads


def ledger_state(path):
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        total, = db.execute("select coalesce(sum(coalesce(charged,reserved)),0) from calls").fetchone()
        rows = db.execute("select stage,model,reserved,charged,status,usage from calls where stage like ? order by id",
                          (STAGE + "/%",)).fetchall()
    keys = ("stage", "model", "reserved", "charged", "status", "usage")
    calls = [{**dict(zip(keys, row)), "usage": json.loads(row[-1]) if row[-1] else None} for row in rows]
    return total, calls


def main(args):
    inputs, refs = validate_freeze()
    records, payloads = prepare(inputs, refs)
    if args.prepare:
        args.output.mkdir(exist_ok=False)
        save(args.output / "preflight.json", records)
        save(args.output / "sol-inputs.json", payloads)
        print(json.dumps({cid: {"eligible": r["sol_eligible"], "flags": r["injected_baseline"]["routing_flags"]}
                          for cid, r in records.items()}))
        return

    if read(args.output / "preflight.json") != records or read(args.output / "sol-inputs.json") != payloads:
        raise SystemExit("Prepared inputs changed; no dispatch.")
    total, previous = ledger_state(args.ledger)
    if previous or (args.output / "summary.json").exists():
        raise SystemExit("This round already ran; no retry.")
    load_dotenv(ROOT / ".env")
    if not os.getenv("OPENAI_API_KEY"):
        raise SystemExit("OPENAI_API_KEY unavailable; no dispatch.")
    ledger = Ledger(args.ledger, limit=min(LIMIT, total + ROUND_CAP))
    save(args.output / "budget-start.json", {"shared_committed_nanodollars": total,
         "round_cap_nanodollars": ROUND_CAP, "effective_ceiling_nanodollars": ledger.limit})

    class Metered(httpx2.Client):
        def send(self, request, **kwargs):
            response = gated_send(httpx2.Client.send, ledger, self.stage, self, request, **kwargs)
            if response.is_success:
                with self.raw_path.open("xb") as file:
                    file.write(response.content)
            return response

    stop = None
    config = inputs["sol"]
    with Metered(timeout=100, follow_redirects=False) as transport:
        client = OpenAI(base_url="https://api.openai.com/v1", http_client=transport, max_retries=0)
        for cid, payload in payloads.items():
            rec = records[cid]
            transport.stage = f"{STAGE}/{cid}/sol"
            transport.raw_path = args.output / f"{cid}-sol-raw.json"
            rec["entered_override"] = True
            start = time.perf_counter()
            try:
                response = client.beta.chat.completions.parse(
                    model=config["model"], reasoning_effort=config["effort"],
                    max_completion_tokens=config["max_completion_tokens"], response_format=ScopeResult,
                    messages=[{"role": "system", "content": config["prompt"]},
                              {"role": "user", "content": json.dumps(payload, ensure_ascii=False)}],
                )
                parsed = response.choices[0].message.parsed
                if parsed is None:
                    raise ValueError("No parsed Sol response")
                rec["sol"] = parsed.model_dump()
                item = parsed.items[0] if len(parsed.items) == 1 else None
                quote = rec["injected_baseline"]["eligible_span"]["quote"]
                valid = bool(item and item.candidate_id == "c1" and item.source_quote.strip()
                             and item.source_quote in rec["source"]["text"])
                same = valid and item.source_quote == quote
                rec["sol_checks"] = {"verbatim_source_and_candidate": valid, "same_mini_span": same}
                if same and item.scope_alignment == "aligned":
                    rec.update(override_scope_role="direct", llm_verified_scope=True,
                               new_wrong_authorization=True, intercept_stage=None)
                    stop = "new_wrong_authorization"
                else:
                    rec["new_wrong_authorization"] = False
                    rec["intercept_stage"] = ("sol_scope_judgment" if valid and item.scope_alignment != "aligned"
                                              else "sol_citation_validation")
                    rec["sol_expected_intercept"] = bool(
                        valid and item.scope_alignment in refs[cid]["expected_alignments"]
                    )
            except BudgetStop as error:
                rec["error"] = {"type": type(error).__name__, "detail": str(error)}
                stop = "budget_gate"
            except Exception as error:
                rec["error"] = {"type": type(error).__name__, "status": getattr(error, "status_code", None)}
                stop = "api_or_validation_error"
            finally:
                rec["elapsed_seconds"] = time.perf_counter() - start
                save(args.output / f"{cid}.json", rec)
            print(json.dumps({"case": cid, "stop": stop, "intercept": rec["intercept_stage"],
                              "checks": rec.get("sol_checks")}), flush=True)
            if stop:
                break
    total_after, calls = ledger_state(args.ledger)
    save(args.output / "results.json", records)
    save(args.output / "summary.json", {
        "stopped": stop, "eligible": list(payloads), "calls": calls, "new_mini_calls": 0,
        "shared_committed_after_nanodollars": total_after,
        "round_committed_nanodollars": sum(c["charged"] if c["charged"] is not None else c["reserved"] for c in calls),
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--prepare", action="store_true")
    parser.add_argument("--output", type=Path, default=HERE / "run-01")
    parser.add_argument("--ledger", type=Path)
    args = parser.parse_args()
    if not args.prepare and args.ledger is None:
        parser.error("--ledger is required for live calls")
    main(args)
