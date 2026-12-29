"""Upper bound for P4: what a perfect heading path would change. Paths come from the manual annotations.
  replay : CF, RTX, DVN question records with manual paths, engine rule and A1
  inject : every annotated passage (3 dev companies in full, 99 sealed samples) offered to the rule as direct"""
import json, sys, collections
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; PI = HERE.parent / "v1.2-parser-investigation"; sys.path.insert(0, str(PI))
import common as C, replay_settings as RS
M = json.loads((C.EXP / "v1.2-section-counterfactual/manual-paths.json").read_text(encoding="utf-8"))
SEALED = json.loads((PI / "sealed-paths.json").read_text(encoding="utf-8"))["paths"]
def truth(t):
    if t in M: return {k[-5:]: v["manual"] for k, v in M[t]["passages"].items() if v["status"] not in ("outside_item7", "ambiguous", "undetermined") and v["manual"]}
    return {k: v for k, v in SEALED[t].items() if v}
RS.SETTINGS = {"S0": ((0, 0, 0), False), "S1": ((9, 0, 0), False), "S2": ((9, 0, 1), False), "S3": ((9, 0, 0), True)}


def patch():
    import candidate as K
    if hasattr(K, "_real"): return K
    K._real = K.paths
    def paths(html, filing, p1=False, p2=False, p3=False):
        ds = K._real(html, filing, p1 == 1, p2, p3 if p1 != 9 else False)
        if p1 == 9:
            for d in ds:
                v = truth(K.CUR).get(d["id"][-5:])
                if v: d["section_path"] = d["scope_trail"] = v
        return ds
    K.paths = paths
    return K


def folder(job):
    K = patch(); K.CUR = Path(job[0]).name.split("-")[-1]
    return RS.folder(job)


def inject(t):
    K = patch(); K.CUR = t
    sys.path.insert(0, str(C.EXP / "v1.2-authorization-replay")); import replay as R
    from s3_scope import filing_scope_definitions, normalize
    from s3_accounting_basis import named_bases
    from s3_context_expansion import is_trigger, following
    html = C.html(t, True); T = truth(t); defs = filing_scope_definitions(html); names = K.scope_names(html, R.segment_members(html)); comb = K.several_registrants(html)
    a, b = K.paths(html, C.FILING), K.paths(html, C.FILING, 9); out = []
    for i, (x, y) in enumerate(zip(a, b)):
        k = x["id"][-5:]
        if k not in T: continue
        sp = {"quote": x["text"], "support": "direct"}
        o, r, a1 = (K.ORIGINAL_ROLE(x, sp, "consolidated", defs), K.ORIGINAL_ROLE(y, sp, "consolidated", defs),
                    K.candidate_role(y, sp, "consolidated", defs, names=names, target_year=2025 if t not in ("FFIV", "HRL", "TJX") else 2026, combined=comb))
        basis = lambda d: sorted(named_bases(d["section_path"][-1]) - {"unqualified"}) if d["section_path"] and named_bases(d["text"]) == {"unqualified"} else None
        exp = [[z["id"][-5:] for z, s in following(ds, i) if not s] for ds in (a, b)] if is_trigger(x) and t in M else None
        out.append({"t": t, "id": k, "wrong": [normalize(h) for h in x["section_path"]] != [normalize(h) for h in y["section_path"]], "engine": o, "true": r, "true_a1": a1,
                    "basis_changes": basis(x) != basis(y), "expansion_changes": bool(exp and exp[0] != exp[1]), "path": x["section_path"], "true_path": y["section_path"], "text": x["text"], "cause": bool(K.CAUSE.search(x["text"]))})
    return out


if __name__ == "__main__":
    jobs = [j for j in RS.tasks() if Path(j[0]).name in ("F-forced-CF", "F-forced-RTX", "F-forced-DVN", "A-forced-CF", "A-forced-RTX", "A-forced-DVN")]
    with ProcessPoolExecutor(6) as ex:
        f = ex.map(folder, jobs); g = ex.map(inject, list(M) + list(SEALED))
        rows = [r for x in f for r in x]; inj = [r for x in g for r in x]
    json.dump({"replay": rows, "inject": inj}, open(HERE / "oracle.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("records", len(rows), "S0 ok", sum(r["S0"] == r["saved"] for r in rows))
    for s, n in (("S1", "true path, engine rule"), ("S3", "true path + A1")):
        d = collections.Counter((r["ticker"], r["qid"], x[0][-5:], str(x[1]), str(y[1])) for r in rows for x, y in zip(r["S0"], r[s]) if x[1] != y[1])
        print(n, "authorized", sum(bool(x[1]) for r in rows for x in r["S0"]), "->", sum(bool(x[1]) for r in rows for x in r[s])); [print("  ", *k, v) for k, v in sorted(d.items())]
    for grp in ("CF", "RTX", "DVN", "sealed"):
        z = [r for r in inj if r["t"] == grp or (grp == "sealed" and r["t"] in SEALED)]; w = [r for r in z if r["wrong"]]
        k = lambda q: sum(map(q, w))
        print(grp, {"n": len(z), "wrong": len(w), "authorization differs": k(lambda r: bool(r["engine"][0]) != bool(r["true"][0])), "gain": k(lambda r: not r["engine"][0] and bool(r["true"][0])), "loss": k(lambda r: bool(r["engine"][0]) and not r["true"][0]),
              "gain causal": k(lambda r: r["cause"] and not r["engine"][0] and bool(r["true"][0])), "loss causal": k(lambda r: r["cause"] and bool(r["engine"][0]) and not r["true"][0]),
              "+A1 gain": k(lambda r: not r["engine"][0] and bool(r["true_a1"][0])), "+A1 loss": k(lambda r: bool(r["engine"][0]) and not r["true_a1"][0]), "basis": k(lambda r: r["basis_changes"]), "expansion": k(lambda r: r["expansion_changes"])})
