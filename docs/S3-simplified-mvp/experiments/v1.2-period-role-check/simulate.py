"""BC-87: what the saved answers would authorize if the earlier-year rule were replaced.   python simulate.py  ->  simulate.json   (offline, no model call)
A: trust `period_matches` as it is today (no year check in Python).  B: Python rejects only an explicit conflict (the passage names the prior and an even
earlier year and not the target year); every other passage that the current rule excludes is not decided by Python but sent to the second review.
Only the saved questions with a passage that the current rule excludes can change, so only those are decided again."""
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from scan import EXP, HELD_OUT, HERE, kind, norm, read


def one(job):
    folder, questions = Path(job[0]), job[1]
    import run_s3_mvp as e, s3_authorization_recheck as again
    from s3_report_composer import compose_run
    report = compose_run(folder); filing = again._Filing(folder, report); original = e.prior_only_disclosure; rows = []
    rules = {"current": original, "A": lambda t, fm: False, "B": lambda t, fm: original(t, fm) and kind(t, fm["prior"]["fiscal_year"], fm["target"]["fiscal_year"]) == "names an even earlier year"}
    for q in report["questions"]:
        if q["question_id"] not in questions: continue
        rec = read(folder / f"{q['question_id']}.json"); got = {}
        for name, rule in rules.items():
            e.prior_only_disclosure = rule
            try: got[name] = {i[-5:]: x[0]["role"] for i, x in filing.decide(q, rec).items() if any(y["role"] for y in x)}
            except (KeyError, TypeError) as error: got[name] = f"cannot be decided again: {type(error).__name__}"
            finally: e.prior_only_disclosure = original
        text = {c["id"][-5:]: norm(c["text"])[:260] for c in rec["candidates"] if c.get("id")}; new = {n: sorted(set(got[n]) - set(got["current"])) if isinstance(got[n], dict) else got[n] for n in ("A", "B")}
        rows.append({"run": folder.relative_to(EXP).as_posix(), "question": q["question_id"], "reviewed_by_sol": bool((rec.get("sol") or {}).get("parsed")), "authorized_now": got["current"], "additional_with_A": new["A"], "additional_with_B": new["B"], "text": {i: text.get(i) for i in {*new["A"], *new["B"]} if i in text}})
    return rows


def main():
    import run_s3_mvp as e
    jobs = {}
    for p in sorted(EXP.glob("**/Q_*.json")):
        if any(h in p.as_posix().split("experiments/")[1] for h in HELD_OUT) or not (p.parent / "structured.json").is_file() or not list(p.parent.glob("*.html")): continue
        r = read(p); fm = r.get("fiscal_metadata"); quotes = [l.get("source_quote") or "" for l in ((r.get("mini") or {}).get("parsed") or {}).get("links") or []] + [c["quote"] for c in ((r.get("sol") or {}).get("parsed") or {}).get("claims") or []]
        if fm and any(e.prior_only_disclosure(q, fm) for q in quotes): jobs.setdefault(p.parent, []).append(p.stem)
    with ProcessPoolExecutor(6) as ex: rows = [r for x in ex.map(one, [(str(k), v) for k, v in jobs.items()]) for r in x]
    out = {"questions_decided_again": len(rows), "questions_with_an_additional_authorization": {n: sum(isinstance(r[f"additional_with_{n}"], list) and bool(r[f"additional_with_{n}"]) for r in rows) for n in ("A", "B")}, "rows": rows}
    (HERE / "simulate.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"); return out


if __name__ == "__main__":
    o = main(); print(o["questions_decided_again"], o["questions_with_an_additional_authorization"]); [print(r["run"][-34:], r["question"], "sol", r["reviewed_by_sol"], r["authorized_now"], "A+", r["additional_with_A"], "B+", r["additional_with_B"], r["text"]) for r in o["rows"]]
