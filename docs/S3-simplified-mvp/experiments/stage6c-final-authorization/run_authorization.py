import sys,json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
here=Path(__file__).resolve().parent
repo=Path.home()/"Desktop/financial-analysis-agent"
exp=repo/"docs/S3-simplified-mvp/experiments"
base=exp/"stage6c-e2e-regression"
sys.path.insert(0,str(base))
import run_regression as old
read,save=old.read,old.save
audit=read(exp/"stage6c-guard-coverage-audit/audit.json")["cases"]

def prepare(name,record,ref):
    d=read(base/"raw"/(name+".json"))
    reg=audit[name]["registry"]
    d["registry"]=reg
    inputs=d["final_inputs"]
    inputs["question_sufficiency"]=reg
    auth={}
    byid={s["id"]:s for s in inputs["evidence"]}
    for row in reg["requirements"]:
        rid=row["requirement_id"]
        ev=row["llm_evaluation"]
        scope=row["description"]
        limits=("Verified amounts, periods and accounting scope only." if rid=="R1" else
                "Only the stated subsection and period; no consolidated inference." if ev["status"]=="partial" else
                "Only the source-reviewed relationship or statement/date context.")
        auth[rid]={"status":ev["status"],"scope":scope,"limitations":limits,"evidence_ids":ev["evidence_ids"],
                   "review_origin":"offline source review or verified filing rows"}
    ids={eid for a in auth.values() for eid in a["evidence_ids"]}
    inputs["evidence"]=[{**src,"authorized_for":[rid for rid,a in auth.items() if eid in a["evidence_ids"]]}
                        for eid,src in byid.items() if eid in ids]
    inputs["evidence_authorization"]=auth
    assert all(set(m["evidence_ids"])<=set(auth["R1"]["evidence_ids"]) for m in inputs["financial_context"])
    clean={k:d[k] for k in ("case","final_model","selected","registry","final_inputs","system_prompt")}
    return clean

def main():
    old.here=here
    old.prepare=prepare
    old.main()

if __name__=="__main__":
    main()
