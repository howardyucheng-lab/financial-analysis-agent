"""Does the second model's existing field `basis` already tell a related measure or a segment from the asked measure? Older saved answers only
(before the field `scope` was tried). Offline.   python basis_check.py   -> basis-check.json"""
import collections, json
from pathlib import Path
HERE = Path(__file__).resolve().parent; EXP = HERE.parent; HELD_OUT = {"GOOGL", "NCLH", "CASY", "CVX", "DVA", "FIX", "FSLR", "STLD", "NEE"}
seen, rows = set(), []
for p in sorted(EXP.glob("**/Q_*.json")):
    parts = p.relative_to(EXP).as_posix()
    if HELD_OUT & set(parts.replace("/", "-").split("-")) or "semantic-shadow" in parts: continue
    try: r = json.loads(p.read_text(encoding="utf-8")); s = (r.get("sol") or {}).get("parsed")
    except (ValueError, AttributeError): continue
    if not s or not s.get("claims") or not isinstance(r.get("candidates"), list): continue
    key = json.dumps(s, sort_keys=True)
    if key in seen: continue
    seen.add(key); decided = {(x["id"], x["quote"]): x["role"] for x in r.get("scope_authorization") or []}
    for c in s["claims"]:
        if c["support"] == "none" or not 0 < c["index"] <= len(r["candidates"]): continue
        i = r["candidates"][c["index"] - 1]["id"]; rows.append({"question": p.stem, "passage": i, "asked": s["target_basis"], "passage_is_about": c["basis"], "same": c["basis"] == s["target_basis"], "accepted_in_that_run": bool(decided.get((i, c["quote"]))), "quote": c["quote"][:200]})
count = lambda same, ok: sum(r["same"] is same and r["accepted_in_that_run"] is ok for r in rows)
out = {"different_answers": len(seen), "supported_claims": len(rows), "same_and_accepted": count(True, True), "same_and_refused": count(True, False), "other_and_accepted": count(False, True), "other_and_refused": count(False, False),
       "other": [dict(zip(("question", "passage", "passage_is_about"), k), times=n) for k, n in sorted(collections.Counter((r["question"], r["passage"], r["passage_is_about"]) for r in rows if not r["same"]).items())]}
(HERE / "basis-check.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"); print({k: v for k, v in out.items() if k != "other"}); [print(x) for x in out["other"]]
