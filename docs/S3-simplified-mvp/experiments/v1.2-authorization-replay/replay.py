"""Offline 2x2 authorization replay (A0/F0/A1/F1). No API calls; the frozen engine file is not modified.

For each saved question record, the engine's own stages run from R1 to authorization with:
  question_retrieval -> the saved candidates (retrieval is not redone)
  invoke             -> the saved Mini / Sol parsed outputs (any other call raises)
Baseline (x0) must reproduce the saved scope_authorization exactly (R0) before the candidate (x1) is evaluated.

  python replay.py
"""
import glob
import hashlib
import json
import re
import runpy
import sys
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
EXP = HERE.parent
HELD_OUT = {"GOOGL", "NCLH", "CASY", "CVX", "DVA", "FIX", "FSLR", "STLD", "NEE"}
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]
APP = runpy.run_path(str(ROOT / "scripts/run_s3_mvp.py"))
G = APP["main"].__globals__
ORIGINAL_ROLE = G["authorization_role"]
BANK = json.loads((EXP.parent / "question-bank-s3-draft.json").read_text(encoding="utf-8"))["questions"]
STATE = {}  # current ctx and decision log for the candidate wrapper
RANK = {"direct": 2, "partial": 1}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# ------------------------------------------------------------------ deterministic helpers
def norm(text):
    return " ".join(re.findall(r"\w+", text.casefold()))


def segment_members(html):
    """Reportable-segment members declared in the filing's own iXBRL contexts (structural, not keyword)."""
    q = set(re.findall(r'dimension="(?:us-gaap|srt):(?:StatementBusinessSegmentsAxis|SegmentReportingInformationBySegmentAxis)"\s*>\s*[\w-]+:(\w+?)Member', html))
    labels = set()
    for name in q:
        words = re.sub(r"(?<=[a-z])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])", " ", name).replace("And", "and")
        label = norm(words)
        if label in {"all other segments", "corporate non segment", "intersegment elimination"}:
            continue
        labels.add(label)
        labels.add(re.sub(r" segment$", "", label))
    return labels


def heading_label(h):
    return re.sub(r" (?:segment|segments)$", "", norm(h))


# ------------------------------------------------------------------ candidate authorization
def candidate_role(source, span, target, definitions, **kw):
    role, reason = ORIGINAL_ROLE(source, span, target, definitions, **kw)
    if reason != "unconfirmed_financial_scope" or target != "consolidated":
        return role, reason
    ctx, log = STATE["ctx"], STATE["log"]
    chk = hard_checks(ctx, source, span)
    sem = semantic_checks(ctx, source, span)
    ok = all(v is True for v in chk.values()) and sem["sol_confirms"] and sem["mini_nominates"]
    new_role = None
    if ok:
        new_role = min((sem["mini_role"], span["support"]), key=lambda r: RANK[r])
    log.append({"id": source["id"], "original_reason": reason, "hard_checks": chk, "semantic": sem,
                "decision": new_role, "quote": span["quote"], "section_path": source.get("section_path", [])})
    return (new_role, "semantic_consolidated_confirmed") if new_role else (role, reason)


def hard_checks(ctx, source, span):
    fm = ctx.args.fiscal_metadata
    doc = STATE["docs_by_id"].get(source["id"])
    path = source.get("section_path") or []
    year = str(fm["target"].get("fiscal_year"))
    return {
        "source_identity": bool(doc) and doc["text"] == source["text"] and bool(source.get("source_url")),
        "quote_verbatim": bool(span["quote"].strip()) and span["quote"] in source["text"],
        "target_period_named": fm["target"].get("status") == "verified" and (
            re.search(rf"\b{year}\b", span["quote"]) is not None or fm["target"]["period_end"] in span["quote"]),
        "not_prior_only": not G["prior_only_disclosure"](span["quote"], fm),
        "in_mdna": bool(path) and re.search(r"\bitem 7\b|\bmd a\b", norm(path[0])) is not None,
        "heading_not_segment_member": not (path and heading_label(path[-1]) in STATE["members"]),
    }


def semantic_checks(ctx, source, span):
    sol = ((ctx.rec.get("sol") or {}).get("parsed"))
    idx = next(i for i, c in enumerate(ctx.candidates, 1) if c["id"] == source["id"])
    mini = ((ctx.rec.get("mini") or {}).get("parsed") or {}).get("links", [])
    mini_roles = [l["role"] for l in mini if l.get("evidence_index") == idx and l.get("requirement_id") == "R2"
                  and l.get("role") in RANK]
    target_basis = (sol or {}).get("target_basis") or ""
    sol_confirms = bool(sol) and "basis" in span and span.get("support") in RANK and span.get("period_matches") is True \
        and span["basis"] == target_basis and target_basis.startswith("consolidated")
    return {"sol_ran": bool(sol), "sol_support": span.get("support") if sol else None, "sol_basis": span.get("basis"),
            "sol_target_basis": target_basis or None, "sol_period_matches": span.get("period_matches"),
            "sol_confirms": sol_confirms, "mini_nominates": bool(mini_roles),
            "mini_role": max(mini_roles, key=lambda r: RANK[r]) if mini_roles else None}


# ------------------------------------------------------------------ replay
def replay(record_path, candidate):
    run = Path(record_path).parent
    saved = json.loads(Path(record_path).read_text(encoding="utf-8"))
    settings = json.loads((run / "settings.json").read_text(encoding="utf-8"))
    company = json.loads((run / "structured.json").read_text(encoding="utf-8"))
    html_path = run / f"{settings['ticker']}.html"
    html = html_path.read_text(encoding="utf-8-sig")
    docs = G["paragraphs"](html, company["filing"])
    qid = Path(record_path).stem
    args = SimpleNamespace(**{k: settings.get(k) for k in ("ticker", "current", "prior")},
                           fiscal_metadata=saved["fiscal_metadata"])
    rec = {}
    calls = {"mini": (saved.get("mini") or {}).get("parsed"), "sol": (saved.get("sol") or {}).get("parsed")}

    def invoke(model, effort, budget, output, prompt, payload, record):
        key = "sol" if model == G["SOL"] else ("mini" if prompt == G["span"].PROMPT else "other")
        if key == "other" or calls.get(key) is None:
            raise RuntimeError(f"replay: no saved output for {key}")
        out, calls[key] = calls[key], None
        return out

    def retrieval(ctx):
        ctx.candidates = saved["candidates"]
        rec.update(candidates=saved["candidates"])

    STATE.update(log=[], docs_by_id={d["id"]: d for d in docs}, members=segment_members(html))
    G["invoke"], G["question_retrieval"] = invoke, retrieval
    G["authorization_role"] = candidate_role if candidate else ORIGINAL_ROLE
    try:
        ctx = G["question_context"](qid, BANK[qid], company, docs, None, None, args, rec)
        STATE["ctx"] = ctx
        G["question_r1"](ctx)
        retrieval(ctx)
        G["question_review_setup"](ctx)
        from s3_workflow.routing import review_route, needs_sol
        if review_route(ctx) == "mini":
            G["question_evaluation"](G["question_mini"], ctx)
            if needs_sol(ctx):
                G["question_evaluation"](G["question_sol"], ctx)
            if not ctx.failed_evaluation:
                G["question_evaluation"](G["question_authorization"], ctx)
    finally:
        G["authorization_role"] = ORIGINAL_ROLE
    return saved, rec, list(STATE["log"]), sha(html_path)


def decisions(r):
    return [(a["id"], a.get("role"), a.get("reason")) for a in r.get("scope_authorization") or []]


def records():
    out = []
    for f in sorted(glob.glob(str(EXP / "**" / "Q_*.json"), recursive=True)):
        p = Path(f)
        if "v1.2-authorization-replay" in p.parts or "v1.1-semantic-shadow" in p.parts:
            continue
        try:
            r = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(r, dict) or "candidates" not in r or not (r.get("mini") or {}).get("parsed"):
            continue
        out.append(p)
    return out


def main():
    rows, skipped = [], []
    for p in records():
        rel = p.relative_to(EXP).as_posix()
        settings = p.parent / "settings.json"
        if not settings.exists() or not (p.parent / "structured.json").exists():
            skipped.append({"record": rel, "reason": "run folder lacks settings.json or structured.json"})
            continue
        ticker = json.loads(settings.read_text(encoding="utf-8"))["ticker"]
        if ticker in HELD_OUT:
            raise SystemExit(f"held-out company found: {ticker}")
        if not (p.parent / f"{ticker}.html").exists():
            skipped.append({"record": rel, "reason": "saved filing HTML not present"})
            continue
        arm = "F" if "/F-forced-" in rel else "A"
        try:
            saved, base, _, html_sha = replay(p, candidate=False)
        except Exception as e:
            skipped.append({"record": rel, "reason": f"baseline replay error: {type(e).__name__}: {str(e)[:160]}"})
            continue
        same = decisions(base) == decisions(saved) and \
            base.get("prior_period_excluded_evidence") == saved.get("prior_period_excluded_evidence")
        row = {"record": rel, "ticker": ticker, "qid": p.stem, "retrieval": arm, "html_sha256": html_sha[:12],
               "R0_reproduced": same, "baseline": decisions(base)}
        if not same:
            row["saved"] = decisions(saved)
        else:
            _, cand, log, _ = replay(p, candidate=True)
            row["candidate"] = decisions(cand)
            row["candidate_log"] = log
            row["changed"] = [c for b, c in zip(decisions(base), decisions(cand)) if b != c]
            row["existing_unchanged"] = all(c == b for b, c in zip(decisions(base), decisions(cand)) if b[1])
            row["status_after"] = None
        rows.append(row)
        print(f"{rel:85s} R0={'ok' if same else 'MISMATCH'} changed={len(row.get('changed', []))}", flush=True)
    (HERE / "replay-results.json").write_text(json.dumps({"rows": rows, "skipped": skipped}, indent=1, ensure_ascii=False),
                                              encoding="utf-8")
    print(len(rows), "replayed;", sum(r["R0_reproduced"] for r in rows), "reproduced;", len(skipped), "skipped")


if __name__ == "__main__":
    main()
