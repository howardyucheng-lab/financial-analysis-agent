"""Runs reader B on every filing (never sees reader A).  python run_reader.py"""
import json, sys
from concurrent.futures import ProcessPoolExecutor
import sr_common as C
def one(c):
    from statement_reader import read
    cid, t, folder = c
    facts = json.loads((folder / f"{t}.json").read_text(encoding="utf-8")) if folder else None; acc = json.loads((folder / "settings.json").read_text(encoding="utf-8"))["accession"] if folder else None
    return cid, read(C.case_html(c), facts, acc)
if __name__ == "__main__":
    cs = C.cases(); res = {}
    with ProcessPoolExecutor(10) as ex:
        for cid, r in ex.map(one, cs): res[cid] = r
    json.dump(res, open(C.HERE / "reader-b.json", "w", encoding="utf-8"), indent=0, ensure_ascii=False)
    for c, r in res.items():
        if r["refused"]: print(c, "REFUSED", r["refused"]); continue
        s = {}; [s.setdefault(v["status"], []).append(k.split("|")[0][:14] + k[-10:-6] + ":" + v["reason"][:60]) for k, v in r["values"].items() if v["status"] != "verified"]
        bad = [x["name"][:50] + x["end"][:4] + f" {x['left']} vs {x['right']}" for x in r["reconciliations"] if not x["pass"]]
        print(c, {k: v["status"] + str(v["tables"]) for k, v in r["statements"].items()}, "verified", sum(v["status"] == "verified" for v in r["values"].values()), "review", s.get("review", []), "REC-FAIL" if bad else "", bad)
