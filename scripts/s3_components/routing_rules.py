# Derived verbatim from docs/S3-simplified-mvp/experiments/stage6c-router-holdout/frozen.py by
# experiments/s3-components-refactor/derive.py. Dropped: __main__, e, prior.
import json,statistics
from pathlib import Path
h=Path(__file__).parent
rules={"A0":(),"A1":("T1",),"A2":("T2",),"A3":("T3",),"B1":("T1","T3"),"B2":("T2","T3"),"C0":("all",)}
conflicts={
 "inventory": {"inventory_policy","operating_cash_flow_movement"},
 "sales": {"ending_inventory","inventory_policy","operating_cash_flow_movement"},
 "margin": {"ending_inventory","inventory_policy","operating_cash_flow_movement","net_sales"},
 "cashflow": {"ending_inventory","inventory_policy","net_sales"},
}
def flags(req,mini,links):
    q=req.lower()
    target=("inventory" if "inventory" in q and any(x in q for x in ("ending","period-end")) else
            "margin" if "operating margin" in q or "operating profit margin" in q else
            "cashflow" if "operating cash flow" in q else
            "sales" if any(x in q for x in ("revenue","net sales")) else None)
    bases={l["source_basis"] for l in links if l["evidence_index"] in mini["evidence_indices"] and l["role"] in {"partial","direct"}}
    supports=mini["status"] in {"partial","supported"}
    t1=supports and target=="inventory" and bool(bases) and bases<=conflicts["inventory"]
    # Known conflicts only: generic policy/adjacent measures do not answer the target by themselves.
    return {"T1":t1,"T2":supports and bool(bases & conflicts.get(target,set())), "T3":supports and "unknown" in bases}
def norm(s):return "unresolved" if s in {"unsupported","not_evaluated",None} else s
def evaluate(rows):
    output={}
    for name,rule in rules.items():
        selected=[r for r in rows if rule==("all",) or any(r["flags"][i] for i in rule)]
        errors=sum(r["mini"]!=r["reference"] for r in rows)
        caught=sum(r["mini"]!=r["reference"] for r in selected)
        final=[(r["sol"] if r in selected else r["mini"],r["reference"]) for r in rows]
        output[name]={"recall":[caught,errors],"precision":[caught,len(selected)],"rate":[len(selected),len(rows)],
          "accuracy":[sum(a==b for a,b in final),len(rows)],
          "false_acceptance":[sum(a=="supported" and b!="supported" for a,b in final),sum(b!="supported" for _,b in final)],
          "increment_usd":sum(r["usd"] for r in selected),
          "mean_added_seconds":sum(r["seconds"] for r in selected)/len(rows)}
    return output
def read(p):return json.loads(p.read_text(encoding="utf8"))
def save(p,d):p.write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding="utf8")
def objective(status,links,sources):
    status=norm(status)
    valid=[l for l in links if type(l["index"]) is int and 1<=l["index"]<=len(sources)
           and l["quote"].strip() and l["quote"] in sources[l["index"]-1]["text"]
           and sources[l["index"]-1].get("source_url")]
    # Verify provenance only. Retain accepted exact spans for downstream authorization.
    authorized=[l for l in valid if l["support"] in {"direct","partial"}] if status!="unresolved" else []
    return (status if authorized or status=="unresolved" else "unresolved"),authorized
