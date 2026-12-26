"""P1 alone (and P2 alone) with the engine's unchanged authorization rule: replay, whole-MD&A injection, identity, paths.
Reuses the frozen parser-investigation tools; only the settings table differs. No API call.
  python p1_only.py replay | inject | equal"""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent
PI = HERE.parent / "v1.2-parser-investigation"
sys.path.insert(0, str(PI))
import common as C
import replay_settings as RS
RS.SETTINGS = {"S0": ((0, 0, 0), False), "S1": ((1, 0, 0), False), "S2": ((0, 1, 0), False), "S3": ((1, 0, 0), True)}
NAME = {"S0": "S0", "S1": "P1", "S2": "P2", "S3": "P1+A1"}   # replay_settings needs these four keys
ALL = [t for g in C.GROUPS.values() for t in g]


def folder(j): return RS.folder(j)
def inject(t): return RS.inject((t, True))


def equal(t):
    import candidate as K
    raw = C.html(t, True); a = K.G["paragraphs"](raw, C.FILING); b = K.paths(raw, C.FILING, True, False, False)
    m = lambda d: bool(d["section_path"]) and d["section_path"][0].startswith("Item 7. MD")
    return t, {"same": [(x["id"], x["text"]) for x in a] == [(x["id"], x["text"]) for x in b], "changed": sum(x["section_path"] != y["section_path"] for x, y in zip(a, b)),
               "changed_item7": sum(x["section_path"] != y["section_path"] for x, y in zip(a, b) if m(x) or m(y)), "item7": sum(map(m, b))}


if __name__ == "__main__":
    what = sys.argv[1]
    with ProcessPoolExecutor(6) as ex:
        if what == "replay":
            out = [r for x in ex.map(folder, RS.tasks()) for r in x]
            print(len(out), "reproduced", sum(r["S0"] == r["saved"] for r in out))
            for s in ("S1", "S2", "S3"):
                diff = {}
                for r in out:
                    for x, y in zip(r["S0"], r[s]):
                        if x != y: diff.setdefault((r["ticker"], r["qid"], x[0][-5:], str(x[1]), str(y[1]), y[2]), []).append(r["source"])
                print(NAME[s], "basis diff", sum(r[s + "_basis"] != r["S0_basis"] for r in out), "expansion diff", sum(r.get(s + "_expansion", r["S0_expansion"]) != r["S0_expansion"] for r in out))
                for k, v in sorted(diff.items()): print("  ", *k, len(v))
        else:
            out = dict(ex.map(inject, ALL)) if what == "inject" else dict(ex.map(equal, ALL))
            for t, r in out.items(): print(t, r if what == "equal" else {NAME[s]: n for s, n in r["authorized"].items()})
    (HERE / f"p1-{what}.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
