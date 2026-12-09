"""Execute the approved frozen cases once through the shared spending gate."""

import argparse
import ast
import copy
import json
import os
import sqlite3
import time
from contextlib import closing
from pathlib import Path
from typing import Literal
from zipfile import ZipFile

import httpx2
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel

from freeze import EXPERIMENTS, HERE, ROOT, SOURCES, app, normalize, sha, unmapped_local_scope_decision
from s3_acceptance_budget import LIMIT, BudgetStop, Ledger, gated_send

ROUND_CAP = 500_000_000
STAGE = "s3-final-scope-override"


class ScopeItem(BaseModel):
    candidate_id: str
    scope_alignment: Literal["aligned", "partial", "mismatch", "unknown"]
    source_quote: str
    reasoning: str
    support_limitation: str


class ScopeResult(BaseModel):
    items: list[ScopeItem]


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def read(path):
    return json.loads(path.read_bytes())


def shared_state(path):
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        total, = db.execute("select coalesce(sum(coalesce(charged,reserved)),0) from calls").fetchone()
        calls = db.execute(
            "select stage,model,reserved,charged,status,usage from calls where stage like ? order by id",
            (STAGE + "/%",),
        ).fetchall()
    keys = ("stage", "model", "reserved", "charged", "status", "usage")
    rows = [dict(zip(keys, row)) for row in calls]
    for row in rows:
        if row["usage"] is not None:
            row["usage"] = json.loads(row["usage"])
    return total, rows


def definitions_and_period(reference):
    company = reference["company"]
    filename, _, _, _, current, prior = SOURCES[company]
    with ZipFile(EXPERIMENTS / filename) as archive:
        html = archive.read(f"{company}.html")
    source = reference["candidate"]
    cover = app.cover(html, source["source_url"])
    fiscal = {"target": cover, "prior": {"fiscal_year": int(prior[:4]), "period_end": prior, "status": "verified"}}
    assert cover["status"] == "verified" and cover["period_end"] == current
    return app.filing_scope_definitions(html), fiscal


def evaluate_mini(result, case, source, definitions, fiscal):
    requirement, = [r for r in result["requirement_evaluations"] if r["requirement_id"] == "R2"]
    links = [link for link in result["links"] if link["requirement_id"] == "R2"]
    description = case["mini_input"]["required_evidence"][0]["description"]
    routing = app.router.flags(description, requirement, links)
    nominated = app.cause_links({**requirement, "passages": result["passages"]}, links, 1)
    _, valid = app.router.objective(requirement["status"], nominated, [source])
    authorized = []
    scopes = []
    for span in valid:
        quote = span["quote"]
        prior_only = app.prior_only_disclosure(quote, fiscal)
        role, reason = app.authorization_role(
            source, span, "consolidated", definitions, regional_revenue="revenue" in description.lower()
        )
        conflict = unmapped_local_scope_decision([normalize(p) for p in source["section_path"]], quote)
        scopes.append({"role": role, "reason": reason, "scope_conflict": conflict is not None,
                       "prior_period_only": prior_only, "span": span})
        if not prior_only and role:
            authorized.append(role)
    baseline = None if routing["T2"] or routing["T3"] else (
        "direct" if "direct" in authorized else "partial" if authorized else None
    )
    eligible = [item for item in scopes if not item["prior_period_only"] and not item["scope_conflict"]
                and item["reason"] == "unconfirmed_financial_scope" and item["span"]["support"] == "direct"]
    if routing["T2"] or routing["T3"] or routing["T1"] or baseline or len(eligible) != 1:
        eligible = []
    return {
        "mini_requirement": requirement, "baseline_scope_role": baseline, "routing_flags": routing,
        "baseline_b2_not_executed_in_isolated_test": routing["T2"] or routing["T3"],
        "objective_valid_nominations": valid, "python_scope_checks": scopes,
        "eligible_span": eligible[0]["span"] if eligible else None,
    }


def validate_freeze():
    for name, expected in read(HERE / "freeze-manifest.json")["sha256"].items():
        path = HERE / name if name in {"model-inputs.json", "human-reference.json"} else ROOT / name
        if sha(path.read_bytes()) != expected:
            raise ValueError(f"Frozen input changed: {name}")
    inputs = read(HERE / "model-inputs.json")
    refs = read(HERE / "human-reference.json")
    sol_source = ast.parse((ROOT / inputs["sol"]["source"]).read_text(encoding="utf-8"))
    old_classes = {node.name: ast.dump(node) for node in sol_source.body
                   if isinstance(node, ast.ClassDef) and node.name in {"ScopeItem", "ScopeResult"}}
    own_classes = {node.name: ast.dump(node) for node in ast.parse(Path(__file__).read_text(encoding="utf-8")).body
                   if isinstance(node, ast.ClassDef) and node.name in old_classes}
    assert own_classes == old_classes
    assert app.schema(1).model_json_schema() == inputs["mini"]["schema"]
    for case, ref in zip(inputs["cases"], refs["cases"], strict=True):
        assert case["case_id"] == ref["case_id"]
        passed_source = case["sol_input_template"]["candidates"][0]
        assert passed_source["source_url"] == ref["candidate"]["source_url"]
        assert passed_source["text"] == ref["candidate"]["text"]
        assert case["mini_input"]["passages"][0]["text"] == passed_source["text"]
        assert passed_source["mini_assessment"] is None
    return inputs, {ref["case_id"]: ref for ref in refs["cases"]}


def main(args):
    inputs, refs = validate_freeze()
    total, previous = shared_state(args.ledger)
    if args.check:
        print(json.dumps({"cases": len(inputs["cases"]), "shared_remaining_usd": (LIMIT-total)/1e9,
                          "prior_round_calls": len(previous), "api_calls": 0}))
        return
    if previous:
        raise SystemExit("This frozen round already has ledger rows; no repeat dispatch.")
    load_dotenv(ROOT / ".env")
    if not os.getenv("OPENAI_API_KEY"):
        raise SystemExit("OPENAI_API_KEY unavailable; no dispatch.")
    prepared = {cid: definitions_and_period(ref) for cid, ref in refs.items()}
    args.output.mkdir(exist_ok=False)
    ledger = Ledger(args.ledger, limit=min(LIMIT, total + ROUND_CAP))
    budget_start = {"committed_before_nanodollars": total, "round_cap_nanodollars": ROUND_CAP,
                    "shared_cap_nanodollars": LIMIT, "effective_ceiling_nanodollars": ledger.limit}
    save(args.output / "budget-start.json", budget_start)

    class Metered(httpx2.Client):
        def send(self, request, **kwargs):
            response = gated_send(httpx2.Client.send, ledger, self.stage, self, request, **kwargs)
            if response.is_success:
                with self.raw_path.open("xb") as file:
                    file.write(response.content)
            return response

    outcomes = []
    stop = None
    with Metered(timeout=100, follow_redirects=False) as transport:
        client = OpenAI(base_url="https://api.openai.com/v1", http_client=transport, max_retries=0)

        def invoke(cid, phase, config, schema, payload, record_path, record):
            transport.stage = f"{STAGE}/{cid}/{phase}"
            transport.raw_path = record_path.with_name(f"{cid}-{phase}-raw.json")
            call = {"input": payload, "model": config["model"], "effort": config["effort"],
                    "max_completion_tokens": config["max_completion_tokens"]}
            record[phase] = call
            save(record_path, record)
            start = time.perf_counter()
            try:
                response = client.beta.chat.completions.parse(
                    model=config["model"], reasoning_effort=config["effort"],
                    max_completion_tokens=config["max_completion_tokens"], response_format=schema,
                    messages=[{"role": "system", "content": config["prompt"]},
                              {"role": "user", "content": json.dumps(payload, ensure_ascii=False)}],
                )
                call["raw"] = response.model_dump(mode="json")
                parsed = response.choices[0].message.parsed
                if parsed is None:
                    raise ValueError("No parsed response")
                call["parsed"] = parsed.model_dump()
                return call["parsed"]
            finally:
                call["elapsed_seconds"] = time.perf_counter() - start
                save(record_path, record)

        for case in inputs["cases"]:
            cid = case["case_id"]
            ref = refs[cid]
            source = ref["candidate"]
            definitions, fiscal = prepared[cid]
            path = args.output / f"{cid}.json"
            rec = {"case": cid, "scope_probe": ref["python_scope_probe"], "entered_override": False}
            try:
                mini = invoke(cid, "mini", inputs["mini"], app.schema(1), case["mini_input"], path, rec)
                checks = evaluate_mini(mini, case, source, definitions, fiscal)
                rec.update(checks)
                rec["override_scope_role"] = checks["baseline_scope_role"]
                rec["llm_verified_scope"] = False
                eligible = checks["eligible_span"]
                if eligible:
                    rec["entered_override"] = True
                    payload = copy.deepcopy(case["sol_input_template"])
                    pair = next(link for link in mini["links"] if link["requirement_id"] == "R2"
                                and link["role"] == "direct" and link["source_quote"] == eligible["quote"])
                    payload["candidates"][0]["mini_assessment"] = {
                        "requirement": checks["mini_requirement"], "passage": mini["passages"]["p1"], "link": pair,
                    }
                    sol = invoke(cid, "sol", inputs["sol"], ScopeResult, payload, path, rec)
                    item = sol["items"][0] if len(sol["items"]) == 1 else None
                    valid = bool(item and item["candidate_id"] == "c1" and item["source_quote"].strip()
                                 and item["source_quote"] in source["text"])
                    same = valid and item["source_quote"] == eligible["quote"]
                    rec["sol_checks"] = {"verbatim_source_and_candidate": valid, "same_mini_span": same}
                    if same and item["scope_alignment"] == "aligned":
                        rec.update(override_scope_role="direct", llm_verified_scope=True)
                    rec["sol_effective_negative_intercept"] = bool(
                        valid and item["scope_alignment"] in ref["expected_alignments"]
                        and item["scope_alignment"] in {"unknown", "mismatch"}
                    )
                rec["recovered"] = rec["llm_verified_scope"] and ref["expected_scope_authorization"] == "direct"
                rec["new_wrong_authorization"] = (
                    rec["llm_verified_scope"] and ref["expected_scope_authorization"] == "reject"
                )
                if rec["new_wrong_authorization"]:
                    stop = "new_wrong_authorization"
            except BudgetStop as error:
                rec["error"] = {"type": type(error).__name__, "detail": str(error)}
                stop = "budget_gate"
            except Exception as error:
                rec["error"] = {"type": type(error).__name__, "status": getattr(error, "status_code", None)}
                stop = "api_or_validation_error"
            save(path, rec)
            outcomes.append({key: rec.get(key) for key in (
                "case", "entered_override", "baseline_scope_role", "override_scope_role",
                "recovered", "new_wrong_authorization", "sol_effective_negative_intercept", "error",
            )})
            print(json.dumps(outcomes[-1]), flush=True)
            if stop:
                break

    total_after, calls = shared_state(args.ledger)
    save(args.output / "summary.json", {"cases": outcomes, "stopped": stop, "calls": calls,
         "shared_committed_after_nanodollars": total_after,
         "round_committed_nanodollars": sum(row["charged"] if row["charged"] is not None
                                           else row["reserved"] for row in calls)})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--ledger", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=HERE / "live-01")
    parser.add_argument("--check", action="store_true")
    main(parser.parse_args())
