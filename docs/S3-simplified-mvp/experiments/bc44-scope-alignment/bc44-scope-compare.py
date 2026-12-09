import json,sqlite3
from pathlib import Path
p=Path("bc44-scope-control")
read=lambda p:json.loads(p.read_text(encoding="utf8"))
cases={"cat-A":read(Path("s3-formal-run/bc44-metadata-recheck.json"))}
cases.update({f.stem:read(f) for f in p.glob("*.json") if f.stem!="comparison"})
out={}
for name,d in cases.items():
    r=next(r for r in d["registry"]["requirements"] if r["requirement_id"]=="R2")
    out[name]={"r2":r["llm_evaluation"],"mini":d["mini"]["parsed"],"route":d["routing"],
               "exclusions":d.get("prior_period_excluded_evidence",[]),"claims":d["claims"],
               "usage":{k:d[k]["usage"] for k in ("mini","sol","final") if "usage" in d.get(k,{})}}
with sqlite3.connect("s3-formal-run/budget.sqlite") as db:
    cost=db.execute("select sum(coalesce(charged,reserved)) from calls where stage='bc44-scope-alignment'").fetchone()[0]
    total=db.execute("select sum(coalesce(charged,reserved)) from calls").fetchone()[0]
out["budget"]={"estimate_usd":cost/1e9,"remaining_usd":(1e9-total)/1e9}
(p/"comparison.json").write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
print(out["budget"])
