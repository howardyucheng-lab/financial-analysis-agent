"""Counts of the three-company test with two versions of the labels: locked before the run, and revised by the developer afterwards.
Reads saved files only; changes neither answers.json nor results.json. Writes results-revised.json."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
read = lambda n: json.loads((HERE / n).read_text(encoding="utf-8"))  # noqa: E731
RIGHT = {"A", "B"}


def right_passages(version):
    """{(ticker, question): passages that explain the change}. Version 1: answers.json. Version 2: with the latest value of each change."""
    out = {(t, q): set(v["right"]) for t, d in read("answers.json").items() for q, v in d["questions"].items()}
    if version == 2:
        for c in read("labels-after-run.json")["changes"]:
            (set.add if c["history"][-1]["value"] in RIGHT else set.discard)(out[c["ticker"], c["question"]], c["passage"])
    return out


def accepted_passages(source="results.json"):
    if source != "results.json":
        return {(t, q): set(v) for t, d in read(source).items() for q, v in d.items()}
    return {(t, q): set(v["right_and_accepted"]) | set(v["accepted_but_not_in_the_answers"]) for t, d in read(source)["companies"].items() for q, v in d["questions"].items()}


def count(right, accepted):
    share = lambda a, b: {"count": f"{a} of {b}", "percent": round(100 * a / b, 1) if b else None}  # noqa: E731
    assert right.keys() == accepted.keys()
    hits = {k: right[k] & accepted[k] for k in right}
    have, none = [k for k in right if right[k]], [k for k in right if not right[k]]
    names = lambda d: [f"{t} {q} {p}" for (t, q), ps in d.items() for p in sorted(ps)]  # noqa: E731
    return {"precision (accepted passages that are right)": share(sum(map(len, hits.values())), sum(map(len, accepted.values()))),
            "recall (right passages that were accepted)": share(sum(map(len, hits.values())), sum(map(len, right.values()))),
            "questions with a right explanation that were answered with one": share(sum(bool(hits[k]) for k in have), len(have)),
            "questions without one that were correctly left open": share(sum(not accepted[k] for k in none), len(none)),
            "wrongly accepted": names({k: accepted[k] - right[k] for k in right}), "missed": names({k: right[k] - accepted[k] for k in right})}


if __name__ == "__main__":
    out = {"locked before the run": count(right_passages(1), accepted_passages()), "revised by the developer after the run": count(right_passages(2), accepted_passages())}
    if (HERE / "accepted-after-bc94.json").exists():
        out["revised labels, saved answers decided again after the BC-94 fix (offline, no new run)"] = count(right_passages(2), accepted_passages("accepted-after-bc94.json"))
    (HERE / "results-revised.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))
