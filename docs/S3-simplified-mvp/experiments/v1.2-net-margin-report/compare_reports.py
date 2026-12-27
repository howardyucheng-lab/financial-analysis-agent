"""Step 1: the four-category reports of all saved runs, made with the code before and after the change.  No model call, no network, no saved run is changed.
  python compare_reports.py <folder with the code before>  ->  compare.json      (scripts/, src/ and app/ of commit 1f17136)
Expected: only the net margin question differs."""
import hashlib, json, os, subprocess, sys, tempfile  # noqa: E401
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent; EXP = HERE.parent; ROOT = HERE.parents[3]; QID = "Q_NPM_001"; HELD_OUT = {"GOOGL", "NCLH", "CASY", "CVX", "DVA", "FIX", "FSLR", "STLD", "NEE"}
sha = lambda x: hashlib.sha256(json.dumps(x, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]  # noqa: E731


def folders():
    first = json.loads((EXP / "v1.2-layer3-integration/before.json").read_text(encoding="utf-8"))["composer_output"]
    runs = [*first, "v1.2-sbux-second-review-live/live-SBUX", "v1.2-sbux-year-and-retrieval-live/live-SBUX"]; assert not any(HELD_OUT & set(r.replace("/", "-").split("-")) for r in runs)
    return [r for r in runs if list((EXP / r).glob("*.html"))]


def one(job):
    code, folder = job; sys.path[:0] = [str(Path(code) / x) for x in ("scripts", "src", "app")]
    import s3_presentation as P; from s3_ui import categories as cat; from types import SimpleNamespace; assert all(Path(m.__file__).is_relative_to(Path(code).resolve()) for m in (P, cat))
    d = EXP / folder; data = P.build(d, P.compose_run(d)); view = SimpleNamespace(presentation=data, links={}, link_for=lambda _: ""); out = {}
    for q in data["questions"]:
        out[q["question_id"]] = {"data": sha(q), "page": sha(cat.to_markdown(view, q)), "cause": q["cause"], "numbers": q["numbers"]}
        if q["question_id"] == QID: out[QID]["question"] = q
    return folder, out


def part(code, target):
    with ProcessPoolExecutor(4) as ex: Path(target).write_text(json.dumps(dict(ex.map(one, [(code, f) for f in folders()]))), encoding="utf-8")


def main(before):
    with tempfile.TemporaryDirectory() as tmp:
        jobs = {n: (Path(tmp) / f"{n}.json", code) for n, code in (("before", Path(before).resolve()), ("after", ROOT))}
        running = [subprocess.Popen([sys.executable, __file__, "--part", str(code), str(t)]) for t, code in jobs.values()]; assert not any(p.wait() for p in running)
        old, new = (json.loads(t.read_text(encoding="utf-8")) for t, _ in jobs.values())
    assert {r: sorted(q) for r, q in old.items()} == {r: sorted(q) for r, q in new.items()}; same, other, margin = 0, [], []
    for r in new:
        for qid, b in new[r].items():
            a = old[r][qid]; equal = (a["data"], a["page"]) == (b["data"], b["page"])
            if qid != QID: same += equal; other += [] if equal else [[r, qid]]; continue
            x, y = a["question"], b["question"]; effects = [c for c in y["calculations"] if c["kind"] == "effects"]; ratio = [c for c in y["calculations"] if c["kind"] == "figure" and c["name"] == "Net margin"]
            exact = [sum(Fraction(row[k]) for row in e["rows"]) == Fraction(ratio[0]["exact"]["percentage points"]) for e in effects for k in ("exact", "exact_other_order")]
            kept = {e["id"] for e in x["explanations"]} | {g["id"] for g in x["gaps"] if g["kind"] == "passage"} == {e["id"] for e in y["explanations"]} | {g["id"] for g in y["gaps"] if g["kind"] == "passage"}
            margin.append({"run": r, "reason_before": x["cause"], "reason_after": y["cause"], "net_margin_change": ratio[0]["change"] if ratio else None, "effects": {row["metric"]: [row["effect"], row["other_order"]] for e in effects for row in e["rows"]}, "adds_up_exactly_in_both_orders": all(exact) and len(exact) == 2 * len(ratio),
                           "no_longer_shown_as_an_explanation": [e["id"][-5:] for e in x["explanations"] if e["id"] not in {z["id"] for z in y["explanations"]}], "every_passage_still_listed": kept, "facts_and_other_calculations_unchanged": x["facts"] == y["facts"] and x["calculations"] == [c for c in y["calculations"] if c["kind"] != "effects"],
                           "related": {z["question_id"]: [z["state"], [e["id"][-5:] for e in z["explanations"]]] for z in y["related_explanations"]}, "related_equal_to_their_own_question": all(z["state"] != "explained" or new[r][z["question_id"]]["cause"] in ("explained", "partly_explained") for z in y["related_explanations"])})
    out = {"saved_runs": len(new), "other_questions": same + len(other), "other_questions_identical": same, "other_questions_different": other, "net_margin_questions": len(margin), "net_margin": margin}
    (HERE / "compare.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"); print(json.dumps({k: v for k, v in out.items() if k != "net_margin"})); [print(json.dumps(m, ensure_ascii=False)) for m in margin]


if __name__ == "__main__": part(*sys.argv[2:]) if sys.argv[1] == "--part" else main(sys.argv[1])
