"""No model call. The saved answers that were decided with 0a14500e (v1.2-measure-check) are decided again with the BC-94 correction, and every
difference is listed. Same programs, same inputs; the earlier results are only read.
  python regression.py answers | labels | luna   -> compared with v1.2-measure-check/<name>.json
  python regression.py runs                      -> the same, and the three runs of v1.2-three-company-test are added (accepted-after-bc94.json)
  python regression.py summary                   -> regression.json"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
sys.path.insert(0, str(EXP / "v1.2-measure-check"))
import decide_again as D  # noqa: E402

OUT = HERE / "decided-again"          # not committed: large and reproducible
NEW = "v1.2-three-company-test/runs/live-"


def differences(old, new, path=()):
    if isinstance(old, dict) and isinstance(new, dict):
        for k in sorted({*old, *new}, key=str):
            if k not in old or k not in new:
                yield {"where": [*path, k], "before": old.get(k, "(not there)"), "after": new.get(k, "(not there)")}
            else:
                yield from differences(old[k], new[k], (*path, k))
    elif old != new:
        yield {"where": list(path), "before": old, "after": new}


def compare(name):
    old, new = D.read(EXP / "v1.2-measure-check" / f"{name}.json"), D.read(OUT / f"{name}.json")
    added = sorted(k for k in new if k not in old) if name == "runs" else []
    return {"compared": len(old), "differences": list(differences(old, {k: v for k, v in new.items() if k not in added})), "added": added}


def summary():
    rows = {n: compare(n) for n in ("answers", "labels", "luna", "runs")}
    runs = D.read(OUT / "runs.json")
    names = D.read(EXP / "v1.2-three-company-test/results.json")["companies"]
    accepted = {t: {q: runs[NEW + t].get(q, {"accepted": {"new": []}})["accepted"]["new"] for q in d["questions"]} for t, d in names.items()}
    (EXP / "v1.2-three-company-test/accepted-after-bc94.json").write_text(json.dumps(accepted, indent=1) + "\n", encoding="utf-8", newline="\n")
    (HERE / "regression.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(rows, indent=1, ensure_ascii=False)[:3000])
    print(json.dumps(accepted))


if __name__ == "__main__":
    if sys.argv[1] == "summary":
        summary()
    else:
        OUT.mkdir(exist_ok=True)
        D.HERE = OUT
        getattr(D, sys.argv[1])()
