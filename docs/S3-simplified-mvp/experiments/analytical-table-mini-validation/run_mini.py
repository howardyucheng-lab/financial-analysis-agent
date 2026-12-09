"""One metered Mini evaluation of a frozen table candidate, with no downstream calls."""

import json
import os
import sqlite3
import sys
import time
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import httpx2
from dotenv import load_dotenv

HERE = Path(__file__).resolve().parent
EX = HERE.parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import run_s3_mvp as app
from s3_acceptance_budget import BudgetStop, Ledger, gated_send
import hashlib

PEP = EX / "pep-one-click-candidate-acceptance"
LEDGER = PEP / "e2e-budget.sqlite"
STAGE = "analytical-table-mini-validation"
CAP = 50_000_000


def read(path):
    return json.loads(path.read_bytes())


def save(name, value):
    with (HERE / name).open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def accounting():
    with closing(sqlite3.connect(LEDGER.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        total, = db.execute("select coalesce(sum(coalesce(charged,reserved)),0) from calls").fetchone()
        rows = db.execute("select reserved,charged,status,usage from calls where stage=?", (STAGE,)).fetchall()
    return total, [{"reserved": a, "charged": b, "status": c, "usage": json.loads(d) if d else None}
                   for a,b,c,d in rows]


def main():
    fingerprint = read(PEP / "fingerprint.json")
    assert all(hashlib.sha256((ROOT / f).read_bytes()).hexdigest() == h
               for f,h in fingerprint["runtime_sha256"].items())
    before, existing = accounting()
    if existing or (HERE / "result.json").exists():
        raise SystemExit("This single-call experiment already ran.")
    load_dotenv(ROOT / ".env")
    if not os.getenv("OPENAI_API_KEY"):
        raise SystemExit("OPENAI_API_KEY unavailable.")
    saved = read(PEP / "live-01/Q_REV_001.json")
    company = read(PEP / "live-01/structured.json")
    candidate, = read(EX / "analytical-table-bypass-poc/result.json")["cases"]["PEP/Q_REV_001"]["additional_candidates"]
    passages = saved["mini_input"]["passages"]
    assert len(passages) == 15 and candidate["text"] == candidate["source_text"]
    table = {"index": 16, "section": candidate["section_path"][-1], "section_path": candidate["section_path"],
             "text": candidate["source_text"]}
    payload = {**saved["mini_input"], "passages": passages + [table]}
    assert payload["passages"][:15] == passages
    save("input.json", {"model": app.MINI, "output_cap": 2600, "temperature_or_reasoning": "original none effort",
         "payload": payload, "official_fingerprint": fingerprint["runtime_tree_sha256"],
         "round_ceiling_nanodollars": CAP, "ledger_before_nanodollars": before})
    ledger = Ledger(LEDGER, limit=min(2_000_000_000, before+CAP))
    events = {}

    class Metered(httpx2.Client):
        def send(self, request, **kwargs):
            body = json.loads(request.read())
            if request.url.path != "/v1/chat/completions" or body["model"] != app.MINI or events:
                raise BudgetStop("One official Mini request only.")
            events["request_bytes"] = len(request.content)
            response = gated_send(httpx2.Client.send, ledger, STAGE, self, request, **kwargs)
            events["http_status"] = response.status_code
            if response.is_success:
                (HERE / "mini-raw.json").write_bytes(response.content)
            return response

    record = {}
    start = time.perf_counter()
    try:
        original = app.ChatOpenAI
        with Metered(timeout=100, follow_redirects=False) as transport, patch.object(
            app, "ChatOpenAI", lambda **kw: original(http_client=transport, base_url="https://api.openai.com/v1", **kw)
        ):
            parsed = app.invoke(app.MINI, "none", 2600, app.schema(16), app.span.PROMPT, payload, record)
        req, = [row for row in parsed["requirement_evaluations"] if row["requirement_id"] == "R2"]
        links = [x for x in parsed["links"] if x["requirement_id"] == "R2"]
        allowed = app.cause_links({**req, "passages": parsed["passages"]}, links, 16)
        _, objective = app.router.objective(req["status"], allowed, saved["candidates"] + [candidate])
        checks = []
        for span in objective:
            if span["index"] == 16:
                role, reason = app.authorization_role(candidate, span, "consolidated",
                    company["financial_scope_definitions"], regional_revenue=True)
                checks.append({"span": span, "role": role, "reason": reason})
        record.update(parsed=parsed, r2=req, table_assessment=parsed["passages"]["p16"],
                      table_links=[x for x in links if x["evidence_index"] == 16],
                      scope_checks=checks, route=app.router.flags(payload["required_evidence"][0]["description"], req, links))
    except (Exception, BudgetStop) as error:
        record["error"] = type(error).__name__
    after, calls = accounting()
    record.update(http=events, elapsed_seconds=time.perf_counter()-start, ledger_calls=calls,
                  ledger_after_nanodollars=after, new_sol_calls=0, new_final_calls=0)
    save("result.json", record)
    print(json.dumps({"error": record.get("error"), "calls": len(calls), "table_links": len(record.get("table_links", []))}))


if __name__ == "__main__":
    main()
