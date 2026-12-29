"""Sealed path accuracy: annotated section paths (sealed-paths.json) against S0, S1 and S2. S3 has S2's paths.
Exact = every heading label equal after normalisation. Last = only the deepest heading equal."""
import json
from concurrent.futures import ProcessPoolExecutor
import common as C
FLAGS = {"S0": (0, 0, 0), "S1": (1, 1, 0), "S2": (1, 1, 1)}


def one(a):
    t, truth = a
    import candidate as K
    n = lambda p: [K.S.normalize(x) for x in p]
    raw = C.html(t, True); r = {"n": sum(v is not None for v in truth.values()), "ambiguous": sum(v is None for v in truth.values()), "miss": {}}
    for s, f in FLAGS.items():
        by = {d["id"][-5:]: d["section_path"] for d in K.paths(raw, C.FILING, *f)}
        got = {i: by[i] for i, v in truth.items() if v is not None}
        # Item 7 itself is written "Item 7. MD&A" in the annotation; an unrecognised Item 7 therefore counts as wrong.
        r[s] = sum(n(p) == n(truth[i]) for i, p in got.items()); r[s + "_last"] = sum(n(p[-1:]) == n(truth[i][-1:]) for i, p in got.items())
        r["miss"][s] = {i: p for i, p in got.items() if n(p) != n(truth[i])}
    return t, r


if __name__ == "__main__":
    truth = json.loads((C.HERE / "sealed-paths.json").read_text(encoding="utf-8"))["paths"]
    with ProcessPoolExecutor(6) as ex: res = dict(ex.map(one, truth.items()))
    (C.HERE / "scores-sealed.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    for t, r in res.items(): print(t, {k: v for k, v in r.items() if k != "miss"})
    print("total", {k: sum(r[k] for r in res.values()) for k in ("n", "ambiguous", "S0", "S1", "S2", "S0_last", "S1_last", "S2_last")})
