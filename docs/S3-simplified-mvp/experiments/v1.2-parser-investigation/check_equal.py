"""Hard condition 1: ids and texts identical for every setting; with all flags off the paths are identical too."""
import json, sys
from concurrent.futures import ProcessPoolExecutor
import common as C


def one(a):
    t, unseal = a
    import candidate as K
    raw = C.html(t, unseal); base = K.G["paragraphs"](raw, C.FILING)
    key = lambda ds: [(d["id"], d["text"]) for d in ds]
    r = {"n": len(base)}
    off = K.paths(raw, C.FILING); r["off_equal"] = key(off) == key(base) and [d["section_path"] for d in off] == [d["section_path"] for d in base]
    for name, f in {"S1": (1, 1, 0), "S2": (1, 1, 1)}.items():
        x = K.paths(raw, C.FILING, *f); r[name + "_text_equal"] = key(x) == key(base)
        r[name + "_paths_changed"] = sum(a["section_path"] != b["section_path"] for a, b in zip(x, base))
        r[name + "_item7"] = sum(d["section_path"][:1] == ["Item 7. MD&A"] for d in x)
    return t, r


if __name__ == "__main__":
    sealed = "--sealed" in sys.argv
    ts = [(t, sealed) for t in (C.GROUPS["sealed"] if sealed else [t for g in ("dev", "regression", "survey") for t in C.GROUPS[g]])]
    with ProcessPoolExecutor(6) as ex: res = dict(ex.map(one, ts))
    (C.HERE / f"check-equal{'-sealed' if sealed else ''}.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    for t, r in res.items(): print(t, r)
    print("ALL OK" if all(r["off_equal"] and r["S1_text_equal"] and r["S2_text_equal"] for r in res.values()) else "FAILED")
