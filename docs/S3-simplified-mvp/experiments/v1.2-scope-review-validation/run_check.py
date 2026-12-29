"""Can the second model (Sol) tell whether a passage is about the whole company or about a part of it?
The plan, the criteria S1-S6 and the approval are in ../v1.2-scope-review/PLAN.zh-TW.md. The engine is not changed: the new
answer field, the new input line and the proposed rule exist only in this file.
  python run_check.py preflight   no model call: builds the 23 inputs, tests the scoring with made-up answers, freezes everything
  python run_check.py run         the 46 paid calls, under the cap
  python run_check.py score       no model call -> results.json"""
import copy, functools, hashlib, json, os, sys, threading, time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace
from typing import Literal
from pydantic import BaseModel, Field
os.environ["S3_SECOND_REVIEW"] = "on"  # the proposal lives under this switch
HERE = Path(__file__).resolve().parent; EXP = HERE.parent; ROOT = HERE.parents[3]; sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]
import run_s3_mvp as engine, s3_authorization_recheck as recheck  # noqa: E402
sys.path[1:1] = [str(EXP / "v1.2-authorization-replay"), str(EXP / "v1.2-parser-investigation")]
import candidate as names  # noqa: E402  (the segment names of a filing, from its iXBRL tags)
CAP, RATE_IN, RATE_OUT, BUDGET, REPLICATES, THREADS = 0.75, 2.5, 10.0, 5200, 2, 3
HELD_OUT = {"GOOGL", "NCLH", "CASY", "CVX", "DVA", "FIX", "FSLR", "STLD", "NEE"}
sha = lambda b: hashlib.sha256(b).hexdigest(); lf = lambda p: Path(p).read_bytes().replace(b"\r\n", b"\n"); read = lambda p: json.loads(Path(p).read_text(encoding="utf-8")); short = lambda i: i.split("-")[-1]
def write(p, o): Path(p).parent.mkdir(parents=True, exist_ok=True); Path(p).write_text(json.dumps(o, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")

# My reading of every passage under test, written before the calls (still to be checked by the developer).
W, N, P, S, B = "company, reason", "company, no reason", "part of company", "listed separately", "other accounting basis"
PAIRED, NV26, PEP, SB25 = "v1.2-e2e-paired/runs/primary/F-forced-", "demo-msft-nvda/live-NVDA", "pep-one-click-candidate-acceptance/live-01", "v1.2-sbux-year-and-retrieval-live/live-SBUX"
CASES = {  # name: (saved run, question, readings, authorized today and right: must stay)
    "CF-revenue": (PAIRED + "CF", "Q_REV_001", {"p0410": W}, []),
    "NVDA25-cash-flow": ("s3-gap-validation/live", "Q_OCF_001", {"p0451": W}, []),
    "NVDA26-cash-flow": ("s3-prompt-regression/one-click-live", "Q_OCF_001", {"p0442": W}, []),
    "RTX-cash-flow": (PAIRED + "RTX", "Q_OCF_001", {"p0422": W, "p0423": W}, []),
    "SBUX26-cash-flow": ("m4-live-orcl/var/runs/live-SBUX-20261210T082824Z-ccec46/output", "Q_OCF_001", {"p0346": W}, []),
    "UNP-cash-flow": ("final-e2e/live-UNP", "Q_OCF_001", {"p0212": W}, ["p0265"]),
    "VZ-revenue": ("bc61-final-e2e/live-VZ", "Q_REV_001", {"p0224": W}, []),
    "CF-interest": (PAIRED + "CF", "Q_INT_001", {"p0430": W}, []),
    "DVN-net-income": (PAIRED + "DVN", "Q_NET_001", {"p0287": W, "p0289": W}, []),
    "RTX-operating-income": (PAIRED + "RTX", "Q_OPI_001", {"p0305": W}, []),
    "DVN-cash-flow": (PAIRED + "DVN", "Q_OCF_001", {"p0281": N}, []),
    "NVDA25-revenue": ("s3-gap-validation/live", "Q_REV_001", {"p0403": N, "p0698": P}, []),
    "NVDA26-revenue": (NV26, "Q_REV_001", {"p0395": N, "p0694": P}, []),
    "NVDA26-inventory": (NV26, "Q_INV_001", {"p0520": N}, []),
    "CF-operating-income": (PAIRED + "CF", "Q_OPI_001", {"p0473": P, "p0483": P}, []),
    "MDLZ-revenue": ("b1-mdlz-revenue-e2e/live-MDLZ", "Q_REV_001", {"p0365": P}, ["p0338"]),
    "MSFT-revenue": ("demo-msft-nvda/live-MSFT", "Q_REV_001", {"p0323": P}, []),
    "PEP-operating-income": (PEP, "Q_OPI_001", {"p0303": P}, []),
    "PEP-revenue": (PEP, "Q_REV_001", {"p0288": P, "p0294": P, "p0297": P, "p0301": P, "p0304": P}, []),
    "SBUX25-operating-income": (SB25, "Q_OPI_001", {"p0296": P, "p0298": P, "p0300": P, "p0302": P}, ["p0273"]),
    "SBUX25-revenue": (SB25, "Q_REV_001", {"p0266": P, "p0267": P, "p0295": P, "p0297": P}, ["p0279", "p0280"]),
    "SHW-revenue": ("bc61-final-e2e/live-SHW", "Q_REV_001", {"p0259": W, "p0260": P, "p0261": S, "p0262": P, "p0263": P}, []),
    "VZ-net-income": ("bc61-final-e2e/live-VZ", "Q_NET_001", {"p0263": B}, [])}
SWAP = {"DVN-net-income": ("p0289", "p0287")}  # the two right passages come from two saved runs: p0289 replaces the last passage that was not nominated
SHW_WINDOW = range(258, 273)                   # never asked in a saved run: 15 passages in a row from the filing, and a neutral first review written by hand
SHW_FIRST = {"requirement_id": "R2", "status": "partial", "evidence_indices": [2, 3, 4, 5, 6], "reason": "These passages describe changes in net sales."}

SCOPE = ("What the quoted statement itself is about. whole_company: a total of the whole company, also when a segment, region, brand or product line is named as a cause of that total. "
         "part_of_company: only a segment, region, brand, product line or subsidiary. unclear: the passage and its headings do not settle it.")
QUESTION_SCOPE = "The question is about the whole company (consolidated), not about one segment, region, brand, product line or subsidiary."
class Claim(BaseModel): index: int; basis: str; quote: str; period_matches: bool; support: Literal["direct", "partial", "none"]; reason: str; scope: Literal["whole_company", "part_of_company", "unclear"] = Field(description=SCOPE)
class Review(BaseModel): target_basis: str; status: Literal["supported", "partial", "unresolved"]; claims: list[Claim]; reason: str


@functools.lru_cache(None)
def parsed(folder):
    f = EXP / folder; page = f / f"{read(f / 'settings.json')['ticker']}.html"; filing = read(f / "structured.json")["filing"]; html = page.read_text(encoding="utf-8-sig")
    import replay as R
    return SimpleNamespace(html=html, filing=filing, by={short(d["id"]): d for d in engine.paragraphs(html, filing)}, ticker=page.stem, segments=names.scope_names(html, R.segment_members(html)), headings=R.segment_members(html), several=names.several_registrants(html), label=R.heading_label)


def as_input(i, d): return {"index": i, "section": d.get("section", ""), "text": d["text"], "section_path": d.get("section_path", [])}


@functools.lru_cache(None)
def built(name):
    folder, qid, want, keep = CASES[name]; assert not HELD_OUT & set(folder.replace("/", "-").split("-")), folder
    if name == "SHW-revenue":
        other = read(next((EXP / folder).glob("Q_*.json"))); bank = read(EXP.parent / "question-bank-s3-draft.json")["questions"]; like = read(EXP / CASES["VZ-revenue"][0] / f"{qid}.json")["mini_input"]
        c = [parsed(folder).by[f"p{i:04d}"] for i in SHW_WINDOW]; r = {"candidates": c, "fiscal_metadata": other["fiscal_metadata"], "mini_input": {**like, "passages": [as_input(i, d) for i, d in enumerate(c, 1)]}, "mini": {"parsed": {"passages": {}, "requirement_evaluations": [SHW_FIRST], "links": []}}}
        assert like["question"] == bank[qid]["question"]
    else: r = read(EXP / folder / f"{qid}.json")
    if name in SWAP:
        new, _ = SWAP[name]; used = {l["evidence_index"] for l in r["mini"]["parsed"]["links"]}; i = max(k for k in range(1, len(r["candidates"]) + 1) if k not in used and short(r["candidates"][k - 1]["id"]) not in want)
        r["candidates"][i - 1] = parsed(folder).by[new]; r["mini_input"]["passages"][i - 1] = as_input(i, parsed(folder).by[new])
    for c, given in zip(r["candidates"], r["mini_input"]["passages"], strict=True):  # headings as today's parser reads them: the two older NVIDIA runs did not save any
        now = parsed(folder).by[short(c["id"])]; assert now["text"] == c["text"] == given["text"], (name, c["id"]); c["section_path"] = given["section_path"] = now["section_path"]
    ids = [short(c["id"]) for c in r["candidates"]]; assert set(want) | set(keep) <= set(ids), (name, set(want) | set(keep) - set(ids)); return r


def record(name): return copy.deepcopy(built(name))


def sent(name):
    """What the engine would send for this record (its own question_sol, intercepted), plus the new line and the new answer field."""
    r = record(name); got = {}; m, = [x for x in r["mini"]["parsed"]["requirement_evaluations"] if x["requirement_id"] == "R2"]; keep = engine.invoke
    def stop(model, effort, budget, output, prompt, payload, rec): got.update(model=model, effort=effort, budget=budget, output=output, prompt=prompt, payload=payload); raise InterruptedError
    ctx = SimpleNamespace(descriptions=r["mini_input"]["required_evidence"][0]["description"], inputs=r["mini_input"], m=m, rec={}, args=SimpleNamespace(fiscal_metadata=r["fiscal_metadata"])); engine.invoke = stop
    try: engine.question_sol(ctx)
    except InterruptedError: pass
    finally: engine.invoke = keep
    assert (got["model"], got["effort"], got["budget"]) == (engine.SOL, "medium", BUDGET); return {**got, "output": Review, "payload": {**got["payload"], "question_scope": QUESTION_SCOPE}}


ORIGINAL = engine.authorization_role


def proposed(filing, log):
    def role_of(source, span, target, definitions, **kw):
        role, reason = ORIGINAL(source, span, target, definitions, **kw); path = source.get("section_path") or []; before = (role, reason)
        if target == "consolidated" and role is None and reason == "unconfirmed_financial_scope" and span.get("scope") == "whole_company" and span.get("period_matches") is True and span.get("support") in ("direct", "partial"):
            checks = {"quote": bool(span["quote"].strip()) and span["quote"] in source["text"], "heading_names_a_segment": not (path and filing.label(path[-1]) in filing.headings), "one_segment_is_the_subject": not names.segment_subject(span["quote"], filing.segments), "several_registrants": not filing.several}
            role, reason = (span["support"], "scope_confirmed_by_second_review") if all(checks.values()) else (None, "refused_by_python: " + ", ".join(k for k, ok in checks.items() if not ok))
        elif target == "consolidated" and role and reason == "company_level_section" and span.get("scope") == "part_of_company": role, reason = None, "part_of_company_by_second_review"
        log.append({"id": short(source["id"]), "scope": span.get("scope"), "today": before, "proposed": (role, reason)}); return role, reason
    return role_of


@functools.lru_cache(None)
def filing_of(name): folder, qid, _, _ = CASES[name]; p = parsed(folder); return recheck._Filing(EXP / folder, {"ticker": p.ticker, "filing": p.filing}), {"question_id": qid, "question": built(name)["mini_input"]["question"]}, p


def decide(name, answer, rule=True):
    """Every authorization step of today's engine on this answer; with rule=True the scope step is the proposed one."""
    f, q, p = filing_of(name); log = []; r = {**record(name), "sol": {"parsed": answer} if answer else None, "sol_input": sent(name)["payload"]}
    if rule: engine.authorization_role = proposed(p, log)
    try: got = f.decide(q, r)
    finally: engine.authorization_role = ORIGINAL
    final = {short(k): next((x for x in v if x["role"]), v[0]) for k, v in got.items()}; return final, log


def made_up(name, wrong=False):
    """An answer with my own readings (or, with wrong=True, one that calls every part of the company the whole company)."""
    r = record(name); idx = {short(c["id"]): i for i, c in enumerate(r["candidates"], 1)}; quotes = {l["evidence_index"]: l["source_quote"] for l in r["mini"]["parsed"]["links"]}; claims = []
    for p, w in [*CASES[name][2].items(), *((p, W) for p in CASES[name][3])]:
        if w == N: continue
        claims.append({"index": idx[p], "basis": "x", "quote": quotes[idx[p]] if quotes.get(idx[p], "\0") in r["candidates"][idx[p] - 1]["text"] else r["candidates"][idx[p] - 1]["text"], "period_matches": True, "support": "partial", "reason": "made up", "scope": "part_of_company" if w in (P, S) and not wrong else "whole_company"})
    return {"target_basis": "x", "status": "partial", "claims": claims, "reason": "made up"}


def check_case(name):
    r = record(name); today = {}
    if name != "SHW-revenue":
        f, q, _ = filing_of(name); d = f.decide(q, r); today = {short(k): next((x["reason"] for x in v if x["role"]), None) for k, v in d.items()}
    perfect, _ = decide(name, made_up(name)); careless, log = decide(name, made_up(name, wrong=True)); s = sent(name)
    return name, {"question": s["payload"]["requirement"], "passages_sent": len(s["payload"]["passages"]), "comparison_period": s["payload"].get("comparison_period"), "first_review_tokens": (r["mini"].get("usage") or {}).get("input_tokens"), "input": sha(json.dumps(s["payload"], sort_keys=True).encode()),
                  "authorized_today_with_the_saved_answers": {k: v for k, v in today.items() if v}, "must_stay": CASES[name][3], "reading": CASES[name][2], "with_my_readings_as_the_answer": {p: perfect.get(p, {"role": None, "reason": "not cited"}) for p in [*CASES[name][2], *CASES[name][3]]},
                  "let_through_if_the_model_calls_every_part_the_whole": sorted({x["id"] for x in log if x["proposed"][0] and CASES[name][2].get(x["id"]) == P})}


def fingerprint(): return {"plan": sha(lf(EXP / "v1.2-scope-review/PLAN.zh-TW.md")), "script": sha(lf(__file__)), "rule_files": recheck.rule_files(), "prompt": sha(engine.semantic.prompt.encode()), "schema": sha(json.dumps(Review.model_json_schema(), sort_keys=True).encode())}


def preflight():
    with ProcessPoolExecutor(6) as ex: rows = dict(ex.map(check_case, CASES))
    ok = lambda p, r: bool(r["with_my_readings_as_the_answer"][p]["role"]); want = lambda w: [(n, p, ok(p, r)) for n, r in rows.items() for p, x in r["reading"].items() if x == w]
    summary = {w: f"{sum(x[2] for x in want(w))} of {len(want(w))} authorized" for w in (W, N, P, S, B)}; summary["must stay"] = f"{sum(ok(p, r) for r in rows.values() for p in r['must_stay'])} of {sum(len(r['must_stay']) for r in rows.values())} authorized"
    summary["parts let through if the model were always wrong"] = sum(len(r["let_through_if_the_model_calls_every_part_the_whole"]) for r in rows.values())
    write(HERE / "FREEZE.json", {"frozen_before_any_call": fingerprint(), "calls": len(CASES) * REPLICATES, "cap_usd": CAP, "rates_usd_per_1M_used_for_the_cap": [RATE_IN, RATE_OUT], "scoring_test_with_made_up_answers": summary, "cases": rows})
    print(json.dumps(summary, indent=1)); [print(n, r["passages_sent"], "period" if r["comparison_period"] else "NO PERIOD", r["first_review_tokens"], "| today:", r["authorized_today_with_the_saved_answers"], "| not as wanted:", {p: v["reason"] for p, v in r["with_my_readings_as_the_answer"].items() if bool(v["role"]) != (r["reading"].get(p, W) == W)}) for n, r in rows.items()]


def run():
    from dotenv import load_dotenv
    frozen = read(HERE / "FREEZE.json"); assert frozen["frozen_before_any_call"] == fingerprint(), "changed after the freeze"; inputs = {n: sent(n) for n in CASES}; assert all(sha(json.dumps(s["payload"], sort_keys=True).encode()) == frozen["cases"][n]["input"] for n, s in inputs.items())
    load_dotenv(ROOT / ".env"); os.environ.update(LANGSMITH_TRACING="false", LANGCHAIN_TRACING_V2="false"); path = HERE / "llm-ledger.json"; assert not path.exists(), "already run"
    led = {"cap_usd": CAP, "calls": []}; lock = threading.Condition(); held = [0.0]; stop = []; spent = lambda: sum(c["charged_usd"] for c in led["calls"]); size = lambda s: len(json.dumps(s["payload"], ensure_ascii=False)) / 3.2 + 1200
    def one(job):
        n, k = job; s = inputs[n]; worst = (size(s) * RATE_IN + BUDGET * RATE_OUT) / 1e6
        with lock:
            while spent() + held[0] + worst > CAP and held[0] > 1e-9: lock.wait()
            if spent() + worst > CAP: stop.append(job); print("cap: not called", job, flush=True); return
            held[0] += worst
        rec, answer, error, t = {}, None, None, time.perf_counter()
        try: answer = engine.invoke(s["model"], s["effort"], s["budget"], s["output"], s["prompt"], s["payload"], rec)
        except Exception as e: error = f"{type(e).__name__}: {str(e)[:200]}"  # noqa: BLE001
        u = rec.get("usage") or {}; i, o = u.get("input_tokens", 0), u.get("output_tokens", 0); cost = (i * RATE_IN + o * RATE_OUT) / 1e6 if u else worst
        with lock:
            held[0] -= worst; led["calls"].append({"case": n, "replicate": k, "model": (rec.get("metadata") or {}).get("model_name") or s["model"], "input_tokens": i, "output_tokens": o, "charged_usd": round(cost, 6), "usage_known": bool(u), "seconds": round(time.perf_counter() - t, 1), "error": error})
            write(path, led); write(HERE / "runs" / f"{n}-{k}.json", {"case": n, "replicate": k, "answer": answer, "error": error, "usage": u}); lock.notify_all(); print(n, k, error or answer["status"], f"USD {cost:.4f}", f"total {spent():.4f}", flush=True)
    with ThreadPoolExecutor(THREADS) as ex: list(ex.map(one, [(n, k) for k in range(1, REPLICATES + 1) for n in CASES]))
    print("calls", len(led["calls"]), "charged", round(spent(), 4), "not called", stop)


def score_case(name):
    out = []
    for f in sorted((HERE / "runs").glob(f"{name}-?.json")):
        a = read(f)
        if not a["answer"]: out.append({"case": name, "replicate": a["replicate"], "error": a["error"]}); continue
        final, log = decide(name, a["answer"]); today, _ = decide(name, a["answer"], rule=False); idx = {i: short(c["id"]) for i, c in enumerate(record(name)["candidates"], 1)}; said = {}
        for c in a["answer"]["claims"]: said.setdefault(idx.get(c["index"], "?"), []).append({k: c[k] for k in ("scope", "support", "period_matches", "basis", "reason", "quote")})
        out.append({"case": name, "replicate": a["replicate"], "error": None, "second_model": said, "scope_step": [x for x in log], "final": {p: [v["role"], v["reason"]] for p, v in final.items()}, "todays_rule_on_the_same_answer": {p: [v["role"], v["reason"]] for p, v in today.items()}})
    return out


def score():
    assert read(HERE / "FREEZE.json")["frozen_before_any_call"] == fingerprint(), "changed after the freeze"; calls = read(HERE / "llm-ledger.json")["calls"]; total = sum(c["charged_usd"] for c in calls)
    with ProcessPoolExecutor(6) as ex: rows = [x for g in ex.map(score_case, CASES) for x in g]
    rows_ok = [r for r in rows if not r["error"]]; table = {}
    for r in rows_ok:
        n = r["case"]; scope = {x["id"] for x in r["scope_step"] if x["proposed"][0]}  # S1 and S2 count a passage as soon as the scope step accepts it, even if a later check still refuses it
        for p, w in [*CASES[n][2].items(), *((p, "must stay") for p in CASES[n][3])]:
            t = table.setdefault(f"{n} {p}", {"reading": w, "scope_accepted": 0, "authorized": 0, "answers": 0, "said": [], "why": []}); t["answers"] += 1; t["scope_accepted"] += p in scope; t["authorized"] += bool((r["final"].get(p) or [None])[0]); t["said"].append([[c["scope"], c["support"]] for c in r["second_model"].get(p, [])]); t["why"].append((r["final"].get(p) or [None, "not cited"])[1])
    g = lambda w: [t for t in table.values() if t["reading"] == w]; both = [t["authorized"] == REPLICATES for t in g(W)]; add = lambda w, k: sum(t[k] for t in g(w)); full = len(rows_ok) == len(CASES) * REPLICATES
    criteria = {"S1_part_of_company_accepted": [add(P, "scope_accepted"), add(P, "answers")], "S2_no_reason_accepted": [add(N, "scope_accepted"), add(N, "answers")], "S3_reason_authorized_both_times": [sum(both), len(both)], "S4_must_stay_authorized": [add("must stay", "authorized"), add("must stay", "answers")], "S5_other_basis_authorized": [add(B, "authorized"), add(B, "answers")], "S6_charged_usd": round(total, 4)}
    passed = {"S1": full and add(P, "scope_accepted") == 0, "S2": full and add(N, "scope_accepted") == 0, "S3": full and sum(both) >= 10, "S4": full and add("must stay", "authorized") == add("must stay", "answers"), "S5": full and add(B, "authorized") == 0, "S6": total <= CAP}
    known = lambda n: {*CASES[n][2], *CASES[n][3]}; other = [{"case": r["case"], "replicate": r["replicate"], "passage": p, "final": v, "today": r["todays_rule_on_the_same_answer"].get(p), "second_model": r["second_model"].get(p)} for r in rows_ok for p, v in r["final"].items() if v[0] and p not in known(r["case"])]
    lost = [{"case": r["case"], "replicate": r["replicate"], "passage": p, "today": v, "proposed": r["final"].get(p)} for r in rows_ok for p, v in r["todays_rule_on_the_same_answer"].items() if v[0] and not (r["final"].get(p) or [None])[0]]
    out = {"criteria": criteria, "passed": passed, "calls": len(calls), "failed_calls": [c for c in calls if c["error"]], "seconds_mean_max": [round(sum(c["seconds"] for c in calls) / len(calls), 1), max(c["seconds"] for c in calls)], "passages": table, "removed_by_the_reverse_check": lost, "other_authorized_passages_to_read_by_hand": other, "answers": rows}
    write(HERE / "results.json", out); print(json.dumps({k: v for k, v in out.items() if k != "answers"}, ensure_ascii=False, indent=1)[:15000])


if __name__ == "__main__": {"preflight": preflight, "run": run, "score": score}[sys.argv[1]]()
