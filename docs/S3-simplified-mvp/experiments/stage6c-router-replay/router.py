import json,re,statistics
from pathlib import Path
h=Path(__file__).parent
e=Path.home()/"Desktop/financial-analysis-agent/docs/S3-simplified-mvp/experiments"
def read(p):return json.loads(p.read_text(encoding="utf8"))
def status(s):return "unresolved" if s=="unsupported" else s
def features(d):
    x=d["checked_evaluator"]["requirements"]["R2"]
    ids=set(x["model_citations"])
    links=[r for r in d["guard_links"] if r["evidence_id"] in ids]
    model=x["model"]
    roles={l["original"]["role"] for l in links}
    basis={l["original"]["source_basis"] for l in links}
    req=next(r["description"].lower() for r in d["registry"]["requirements"] if r["requirement_id"]=="R2")
    ending_inventory="inventory" in req and bool(re.search(r"ending|period.end",req))
    return {
        "structure":not x["citation_mapping_valid"] or ids!={l["evidence_id"] for l in links} or any(not l["verbatim_and_source"] for l in links),
        "unknown_basis":"unknown" in basis and model in {"supported","partial"},
        "status_citation":(model=="unsupported" and bool(ids)) or (model=="supported" and "direct" not in roles) or (model=="partial" and not roles & {"direct","partial"}),
        "ending_inventory_mismatch":ending_inventory and model in {"supported","partial"} and bool(basis)
                  and basis <= {"inventory_policy","operating_cash_flow_movement"},
    }
def main():
    sem=read(e/"stage6c-semantic-review/comparison.json")
    cases={}
    for name,r in sem.items():
        if "mini" not in r or name.startswith("control"):continue
        d=read(e/"stage6c-e2e-regression/raw"/(name+".json"))
        flags=features(d)
        historic=d["checked_evaluator"]["requirements"]["R2"]["expected"]
        cases[name]={"flags":flags,"mini":status(r["mini"]["model"]),"sol":r["sol"]["status"],"sol_guard":r["guard"],
                     "reference":r["offline_reference"],"historic_reference":status(historic),
                     "sol_usd":r["usd"],"sol_seconds":r["seconds"],"mini_seconds":d["evaluator_seconds"]}
    variants=[(),("structure",),("unknown_basis",),("status_citation",),("ending_inventory_mismatch",),
              ("ending_inventory_mismatch","unknown_basis"),("ending_inventory_mismatch","status_citation"),
              ("structure","unknown_basis","status_citation","ending_inventory_mismatch")]
    results={}
    for v in variants+[("all",)]:
        sel={n for n,r in cases.items() if v==("all",) or any(r["flags"][x] for x in v)}
        def metrics(ref):
            errors={n for n,r in cases.items() if r["mini"]!=r[ref]}
            return {"recall":[len(sel&errors),len(errors)],
                    "accuracy":[sum((r["sol"] if n in sel else r["mini"])==r[ref] for n,r in cases.items()),12],
                    "accuracy_with_sol_guard":[sum((r["sol_guard"] if n in sel else r["mini"])==r[ref] for n,r in cases.items()),12]}
        results["+".join(v) or "none"]={"selected":sorted(sel),"rate":[len(sel),12],"current":metrics("reference"),
            "historic":metrics("historic_reference"),"extra_usd":sum(cases[n]["sol_usd"] for n in sel),
            "mean_extra_seconds":sum(cases[n]["sol_seconds"] for n in sel)/12,
            "median_serial_seconds":statistics.median(r["mini_seconds"]+(r["sol_seconds"] if n in sel else 0) for n,r in cases.items())}
    (h/"comparison.json").write_text(json.dumps({"cases":cases,"strategies":results},indent=2),encoding="utf8")
    for n,r in results.items(): print(n,r)
if __name__=="__main__":main()
