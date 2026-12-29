"""Section-metadata counterfactual replay (no API calls; engine, parser, prompts and the frozen replay.py are unchanged).

Same procedure as v1.2-authorization-replay/replay.py (saved candidates and saved Mini/Sol outputs, engine stages
R1 -> authorization), with one difference: section_path of the saved candidates and of the parsed passages is
replaced by the frozen manual paths (manual-paths.json, sha in FREEZE.json).

Arms per record:
  O0  original paths, original authorization    (must reproduce the saved decisions: fidelity check)
  M0  manual paths,   original authorization    (primary comparison)
  M1  manual paths,   candidate authorization   (secondary, reported separately)

  python counterfactual.py
"""
import copy, glob, hashlib, json, sys
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
sys.path.insert(0, str(EXP / "v1.2-authorization-replay"))
import replay as R  # noqa: E402  (loads the frozen engine once)

G, STATE = R.G, R.STATE
FREEZE = json.loads((HERE / "FREEZE.json").read_text(encoding="utf-8"))
MANUAL_FILE = HERE / "manual-paths.json"
assert hashlib.sha256(MANUAL_FILE.read_bytes()).hexdigest() == FREEZE["files"]["manual-paths.json"], "manual paths changed"
MANUAL = json.loads(MANUAL_FILE.read_text(encoding="utf-8"))
PRIMARY = EXP / "v1.2-e2e-paired/runs/primary"


def run(record_path, candidate, override):
    run_dir = Path(record_path).parent
    saved = json.loads(Path(record_path).read_text(encoding="utf-8"))
    settings = json.loads((run_dir / "settings.json").read_text(encoding="utf-8"))
    if settings["ticker"] in R.HELD_OUT:
        raise SystemExit("held-out company")
    company = json.loads((run_dir / "structured.json").read_text(encoding="utf-8"))
    html_path = run_dir / f"{settings['ticker']}.html"
    html = html_path.read_text(encoding="utf-8-sig")
    docs = G["paragraphs"](html, company["filing"])
    candidates = copy.deepcopy(saved["candidates"])
    if override:
        for d in docs:
            if d["id"] in override:
                d["section_path"] = list(override[d["id"]]["manual"])
        for c in candidates:
            c["section_path"] = list(override[c["id"]]["manual"])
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
        ctx.candidates = candidates
        rec.update(candidates=candidates)

    STATE.update(log=[], docs_by_id={d["id"]: d for d in docs}, members=R.segment_members(html))
    G["invoke"], G["question_retrieval"] = invoke, retrieval
    G["authorization_role"] = R.candidate_role if candidate else R.ORIGINAL_ROLE
    try:
        ctx = G["question_context"](qid, R.BANK[qid], company, docs, None, None, args, rec)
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
        G["authorization_role"] = R.ORIGINAL_ROLE
    texts = lambda r: [p["text"] for p in ((r.get("mini_input") or {}).get("passages") or [])]
    return saved, rec, list(STATE["log"]), texts(saved) == texts(rec) if rec.get("mini_input") else None


def full(r):
    return [(a["id"], a.get("role"), a.get("reason"), a.get("section_path")) for a in r.get("scope_authorization") or []]


def main():
    rows = []
    for f in sorted(glob.glob(str(PRIMARY / "*-forced-*" / "Q_*.json"))):
        p = Path(f)
        t = p.parent.name.split("-forced-")[1]
        arm = p.parent.name.split("-")[0]
        override = MANUAL[t]["passages"]
        saved, o0, _, _ = run(p, False, None)
        fidelity = R.decisions(o0) == R.decisions(saved)
        _, m0, _, same_inputs0 = run(p, False, override)
        _, m1, log1, _ = run(p, True, override)
        b, c0, c1 = R.decisions(o0), R.decisions(m0), R.decisions(m1)
        rows.append({
            "record": p.relative_to(EXP).as_posix(), "ticker": t, "qid": p.stem, "retrieval": arm,
            "fidelity_O0": fidelity, "model_inputs_unchanged_by_paths": same_inputs0,
            "O0": full(o0), "M0": full(m0), "M1": full(m1),
            "changed_M0": [[x, y] for x, y in zip(b, c0) if x != y],
            "changed_M1_vs_M0": [[x, y] for x, y in zip(c0, c1) if x != y],
            "lost_existing_M0": [x for x, y in zip(b, c0) if x[1] and not y[1]],
            "candidate_log_M1": log1,
            "decision_count_equal": len(b) == len(c0) == len(c1),
        })
        print(f"{rows[-1]['record']:70s} O0={'ok' if fidelity else 'MISMATCH'} "
              f"M0 changed={len(rows[-1]['changed_M0'])} lost={len(rows[-1]['lost_existing_M0'])} "
              f"M1 extra={len(rows[-1]['changed_M1_vs_M0'])}", flush=True)
    (HERE / "counterfactual-results.json").write_text(json.dumps({"freeze": FREEZE["files"], "rows": rows}, indent=1,
                                                                 ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
