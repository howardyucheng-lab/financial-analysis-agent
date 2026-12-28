"""What the labels of labels.json mean for the validation, without any model answer -> label-summary.json.   python label_summary.py"""
import collections, json
from pathlib import Path
from cases import CASES, DESIGN
HERE = Path(__file__).resolve().parent


def main():
    labels = json.loads((HERE / "labels.json").read_text(encoding="utf-8"))["labels"]; blocked = json.loads((HERE / "check.json").read_text(encoding="utf-8"))["refused_by_other_rules_even_if_the_measure_is_named_right"]
    known = {k: x for k, x in labels.items() if x["label"]}; good = [k for k, x in known.items() if x["label"] in "AB"]; count = lambda xs: dict(sorted(collections.Counter(xs).items()))
    texts = lambda xs: len({k.split("-")[0] + " " + k.split()[1] for k in xs}); lost = {k: blocked[k] for k in good if k in blocked}; per = {}
    for c in CASES:
        mine = {k: x for k, x in labels.items() if k.split()[0] == c}; ok = sorted(x["number"] for x in mine.values() if x["label"] and x["label"] in "AB")
        per[c] = {"authorize": ok, "refuse": sorted(x["number"] for x in mine.values() if x["label"] and x["label"] in "CD"), "open": sorted(x["number"] for x in mine.values() if not x["label"]), "expected": "answer" if ok else "no direct explanation" if any(x["label"] for x in mine.values()) else "open"}
    out = {"status": count(x["status"] for x in labels.values()), "labels": count(x["label"] or "open" for x in labels.values()), "kinds_of_C": count(x["kind"] for x in known.values() if x["label"] == "C"), "distinct_texts": {"all": texts(labels), "labelled": texts(known), "to_authorize": texts(good), "to_refuse": texts(k for k in known if k not in good)},
           "to_authorize": len(good), "to_refuse": len(known) - len(good), "by_group": {g: count(x["label"] for k, x in known.items() if (k.split("-")[0] in DESIGN) == (g == "design")) for g in ("design", "other")},
           "authorize_but_refused_by_another_rule": {f"{labels[k]['number']} {k}": v for k, v in lost.items()}, "best_possible_share": round(1 - len(lost) / len(good), 3), "questions_with_an_answer": sum(x["expected"] == "answer" for x in per.values()), "questions": per}
    (HERE / "label-summary.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"); print(json.dumps({k: v for k, v in out.items() if k != "questions"}, ensure_ascii=False, indent=1)); [print(c, v) for c, v in per.items()]


if __name__ == "__main__": main()
