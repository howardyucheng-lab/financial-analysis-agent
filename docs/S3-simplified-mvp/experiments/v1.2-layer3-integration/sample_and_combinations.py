"""B1 on the approved sample, and the four switch combinations of the plan (section 7).  python sample_and_combinations.py
The sample (v1.2-presentation-layer/report-model.json) was approved as a design. Here the production code answers the same questions,
with the Layer 1 fallback on, and every item is compared with it. Then the same 23 questions are counted with each switch off and on."""
import json, re, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal as D
from fractions import Fraction as Fr
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import replayed_runs as R
SAMPLE = json.loads((HERE.parent / "v1.2-presentation-layer/report-model.json").read_text(encoding="utf-8")); REASON = {"scope": "scope", "not_passed": "not_passed", "other_subject": "other_subject", "period": "period", "pending": "pending"}
RENAMED = {("other_subject", "no_reason"), ("not_passed", "basis"), ("not_passed", "basis_open"), ("not_passed", "measure"), ("not_passed", "measure_open")}


def one(job):
    t, mode, tmp = job; folder = R.rerun(t, "on", Path(tmp) / t) if mode == "on" else R.RUNS[t]; sys.path[:0] = [str(R.ROOT / "scripts"), str(R.ROOT / "src")]
    import s3_presentation as P
    from s3_report_composer import compose_run
    old = compose_run(folder); ids = [q["id"] for q in SAMPLE[t]["questions"]]; run = {q["question_id"] for q in old["questions"]}
    data = P.build(folder, R.with_all_questions(old, ids, {q["id"]: q["title"] for q in SAMPLE[t]["questions"]})); return t, mode, sorted(run), {q["question_id"]: q for q in data["questions"]}, data["tables_from_fallback"], {q["question_id"]: q for q in old["questions"]}


def compare(t, new):
    n = dict.fromkeys(("facts", "figures", "splits", "split_lines", "explanations", "passages_waiting", "statuses"), 0); bad, moved, renamed = [], [], []; num = lambda s: D(re.sub(r"[^\d.\-]", "", s.replace("−", "-"))) if s and re.search(r"\d", s) else None
    for q in SAMPLE[t]["questions"]:
        m = new[q["id"]]; have = {(f["metric"], f["period"], D(f["value"])) for f in m["facts"]}
        for f in q["facts"]: n["facts"] += 1; bad += [] if (f["metric"], f["period"], D(f["value_usd"])) in have else [[t, q["id"], "fact", f["metric"], f["period"]]]
        fig = [tuple(num(c[k]) for k in ("current", "prior", "change")) for c in m["calculations"] if c["kind"] == "figure"]; cuts = [c for c in m["calculations"] if c["kind"] == "split"]
        for c in q["calculations"]:
            if c["kind"] == "figure": n["figures"] += 1; bad += [] if tuple(num(c[k]) for k in ("current", "prior", "change")) in fig else [[t, q["id"], "figure", c["name"], c["current"], c["change"]]]; continue
            n["splits"] += 1; lines = {(x["row"] if "row" in x else x["label"].split()[0], D(x["raw_current"]), D(x["raw_prior"]), num(x["effect"])) for x in c["lines"] + c["rest"]}; n["split_lines"] += len(c["lines"] + c["rest"])
            mine = {(x["label"].split()[0], D(x["printed"][0]), D(x["printed"][1]), num(x["effect"])) for k in cuts for x in k["lines"] + k["rest"]}; lines = {(x["label"].split()[0], D(x["raw_current"]), D(x["raw_prior"]), num(x["effect"])) for x in c["lines"] + c["rest"]}
            if not lines <= mine or num(c["total"]) not in [num(k["amounts"][0] if k["mode"] == "level" else k["total"]) for k in cuts] or c["stops_at_a_subtotal"] not in [k["stops_at_a_subtotal"] for k in cuts]: bad.append([t, q["id"], "split", c["metric"], sorted(map(str, lines - mine))[:3]])
        new_place = {g["id"]: g for g in m["gaps"] if g["kind"] == "passage"}
        for x in q["explanations"]:
            n["explanations"] += 1
            if any(x["id"] == y["id"] and x["quote"] in y["quotes"] for y in m["explanations"]): continue
            g = new_place.get(x["id"])
            if g and g["used_by_run"] and x["quote"] in g["quotes"]: moved.append([t, q["id"], x["id"], g["reason"], q["cause"] + " -> " + m["cause"]])
            else: bad.append([t, q["id"], "explanation", x["id"]])
        if {y["id"] for y in m["explanations"]} - {x["id"] for x in q["explanations"]}: bad.append([t, q["id"], "new explanation"])
        mine = {g["id"]: g["reason"] for g in m["gaps"] if g["kind"] == "passage"}
        for g in (g for g in q["gaps"] if g["kind"] == "passage"): n["passages_waiting"] += 1; renamed += [[t, q["id"], g["id"], g["reason"], mine.get(g["id"])]] if (g["reason"], mine.get(g["id"])) in RENAMED else []; bad += [] if mine.get(g["id"]) == g["reason"] or (g["reason"], mine.get(g["id"])) in RENAMED else [[t, q["id"], "passage", g["id"], g["reason"], mine.get(g["id"])]]
        n["statuses"] += 2; bad += [[t, q["id"], k, q[k], m[k]] for k in ("numbers", "cause") if q[k] != m[k] and not (k == "cause" and any(x[1] == q["id"] for x in moved))]
    return n, bad, moved, renamed


def main():
    with tempfile.TemporaryDirectory() as tmp:
        with ProcessPoolExecutor(8) as ex: res = list(ex.map(one, [(t, m, tmp) for m in ("on", "off") for t in R.RUNS]))
    got = {(t, m): x for t, m, *x in res}; total, bad, moved, renamed = {}, [], [], []
    for t in SAMPLE:
        n, b, mv, rn = compare(t, got[t, "on"][1]); bad += b; moved += mv; renamed += rn
        for k, v in n.items(): total[k] = total.get(k, 0) + v
    table = {}
    for name, layer1, view in (("both off", "off", "classic"), ("only Layer 1", "on", "classic"), ("only Layer 3", "off", "four"), ("both on", "on", "four")):
        qs = [(got[t, layer1][1][q], got[t, layer1][3][q]) for t in SAMPLE for q in got[t, layer1][0]]
        table[name] = {"questions": len(qs), "with a verified number": sum(bool(q["facts"]) for q, _ in qs), "with a calculation shown as its own category": sum(bool(q["calculations"]) for q, _ in qs) if view == "four" else 0,
                       "of these, with a breakdown": sum(any(c["kind"] == "split" for c in q["calculations"]) for q, _ in qs) if view == "four" else 0, "with a supported management explanation": sum(bool(o["authorized_explanations"]) if view == "classic" else bool(q["explanations"]) for q, o in qs),
                       "with a passage waiting for a scope check": sum(any(g["reason"] == "scope" for g in q["gaps"]) and not q["explanations"] for q, _ in qs)}
    extra = [[t, q["id"], sorted({c["name"] for c in got[t, "on"][1][q["id"]]["calculations"]})] for t in SAMPLE for q in SAMPLE[t]["questions"] if not q["calculations"] and got[t, "on"][1][q["id"]]["calculations"]]
    out = {"sample_items_compared": total, "questions_with_a_calculation_the_sample_did_not_have": extra, "sample_differences": bad, "explanations_moved_after_the_B10_review": moved, "passages_with_a_more_exact_label": renamed, "tables_from_fallback": {t: got[t, "on"][2] for t in SAMPLE}, "combinations": table}
    (HERE / "sample-and-combinations.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n"); print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__": main()
