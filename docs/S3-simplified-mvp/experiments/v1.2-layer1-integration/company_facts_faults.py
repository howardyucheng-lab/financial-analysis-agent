"""Acceptance A4, added after a leak was found: damaged filings when SEC Company Facts cannot check them.  python company_facts_faults.py
Company Facts is  present / missing (download failed) / without this filing (not published there yet) / without the statement's core lines.
Every structural fault of integration_faults.py is run three ways: engine alone, fallback without the Company Facts check (the first
version), fallback with it. A leak is a verified line whose amount the undamaged filing does not have."""
import collections, json, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from types import SimpleNamespace
import integration_faults as F, engine_baseline as EB, sr_common as C
FACTS = ("present", "missing", "without this filing", "without the core lines")


def facts_file(case, state):
    from s3_components.statement_reader import CORE
    data = json.loads((case[2] / f"{case[1]}.json").read_text(encoding="utf-8")); gaap = data["facts"]["us-gaap"]; accession = json.loads((case[2] / "settings.json").read_text(encoding="utf-8"))["accession"]
    if state == "missing": return None
    if state == "without this filing":
        for x in gaap.values():
            for u in x["units"]: x["units"][u] = [f for f in x["units"][u] if f.get("accn") != accession]
    if state == "without the core lines": [gaap.pop(n, None) for groups in CORE.values() for g in groups for n in g]
    return json.dumps(data)


def one(job):
    case, state = job; E = EB.offline_engine(); S = E.structured; from s3_components import statement_fallback as B
    html, r = F.source(case, "reduced"); s = json.loads((case[2] / "settings.json").read_text(encoding="utf-8")); facts = facts_file(case, state); real = B.confirmed; out = []
    def lines(page, arm):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / f"{case[1]}.html"; p.write_text(page, encoding="utf-8"); spec = tuple(s[k] for k in ("cik", "accession", "stem", "filed", "current", "prior")); used = {}
            if facts: p.with_suffix(".json").write_text(facts, encoding="utf-8")
            B.confirmed = real if arm == "checked" else lambda *_: True
            try:
                if arm == "engine": co = S.run_company(p.parent, case[1], spec)
                else:
                    with B.active(S, p, SimpleNamespace(**s)) as rec: co = S.run_company(p.parent, case[1], spec)
                    used = rec["used"]
            except ValueError as error: return set(), str(error)
            finally: B.confirmed = real
        return {(x["metric"], x["label"], e, v["usd"]) for x in co["rows"] if x["status"] == "Verified" for e, v in x["values"].items()}, sorted(used)
    truth = set().union(*(lines(html, a)[0] for a in ("engine", "unchecked", "checked")))
    base = json.loads((F.SR / "replay.json").read_text(encoding="utf-8"))[case[0]]; truth |= {(x["metric"], x["label"], e, v["usd"]) for x in base["hash_rows"] if x["status"] == "Verified" for e, v in x["values"].items()}
    kinds = [k for k in ("income", "balance", "flow") if k in lines(html, "unchecked")[1]]; res = [("undamaged", {a: (len(lines(html, a)[0]), lines(html, a)[1]) for a in ("engine", "unchecked", "checked")})]
    for kind, name, bad in F.mutations(html, r, kinds, False):
        if bad != html: res.append((f"{kind}: {name}", {a: (lambda x: (sorted(x[0] - truth), x[1]))(lines(bad, a)) for a in ("engine", "unchecked", "checked")}))
    return case[0], state, res


if __name__ == "__main__":
    cs = [c for c in C.cases() if c[0] in F.CASES]; out = {"undamaged": {}, "faults": {}, "leaks_with_the_check": []}
    with ProcessPoolExecutor(9) as ex:
        for cid, state, res in ex.map(one, [(c, f) for f in FACTS for c in cs]):
            out["undamaged"].setdefault(state, {})[cid] = {a: {"verified_lines": n, "fallback": u} for a, (n, u) in res[0][1].items()}
            t = out["faults"].setdefault(state, {"injected": 0, **{a: {"faults_with_wrong_lines": 0, "wrong_lines": 0} for a in ("engine", "unchecked", "checked")}})
            for name, arms in res[1:]:
                t["injected"] += 1
                for a, (wrong, used) in arms.items(): t[a]["faults_with_wrong_lines"] += bool(wrong); t[a]["wrong_lines"] += len(wrong)
                if arms["checked"][0]: out["leaks_with_the_check"].append([cid, state, name, {a: [len(w), u, w[:3]] for a, (w, u) in arms.items()}])
    (Path(__file__).parent / "company-facts-faults.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps(out["faults"], indent=1)); print("leaks with the check:", len(out["leaks_with_the_check"])); [print(x) for x in out["leaks_with_the_check"][:12]]; print(json.dumps(out["undamaged"]["present"]))
