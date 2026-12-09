"""Isolated Stage 6C integration with archived R1, evaluator and router inputs."""
import ast
import sys
from decimal import Decimal
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
h=Path(__file__).resolve().parent
repo=Path.home()/"Desktop/financial-analysis-agent"
e=repo/"docs/S3-simplified-mvp/experiments"
integration=e/"s3-stage6c-integration"
sys.path[:0]=[str(e/"stage6c-e2e-regression"),str(integration)]
import run_regression as runner
from stage6c_adapter import adapt, numeric_summary
read,save=runner.read,runner.save
replay=e/"stage6c-router-holdout"
refinement=e/"stage6c-final-output-refinement"
archive=e/"stage6c-e2e-regression/raw"
objective_audit=read(e/"stage6c-guard-coverage-audit/audit.json")["cases"]
fixtures=read(replay/"fixtures.json")
periods=read(integration/"e2e/holdout/result.json")["company_facts"]
scope_rules=next(n.value.value for n in ast.parse((refinement/"run.py").read_text(encoding="utf8")).body
                 if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=="rules" for x in n.targets))
runner.SYSTEM += scope_rules
runner.here=h
period_ids={"REV":"Q_REV_001","OCF":"Q_OCF_001","OPM":"Q_OPM_001","INV":"Q_INV_001"}

def prepare(name,record,ref):
    return record

runner.prepare=prepare

def build(row):
    name=row["name"]
    holdout=name in fixtures
    if holdout:
        f=fixtures[name]
        qid=period_ids[name.split("-")[1]]
        r1=periods["requirements"][qid]["R1"]
        assert r1["status"]=="Pass" and all(r["status"]=="Verified" for r in r1["rows"])
        verified, gaps=adapt(periods,qid)
        assert not gaps
        ids=[r["evidence_id"] for r in verified]
        derived=r1["derived_margin"]
        if qid=="Q_OPM_001" and not derived:
            canonical={r["metric"]:r["values"] for r in verified}
            prior,current=periods["dates"]
            derived={d:Decimal(canonical["operating_income"][d]["usd"])/Decimal(canonical["revenue"][d]["usd"]) for d in (prior,current)}
            derived["percentage_point_change"]=(derived[current]-derived[prior])*100
        metrics=numeric_summary(verified,ids,[],derived)["items"]
        source_r1=[{"id":r["evidence_id"],"source_url":r["source_url"],
                  "text":" | ".join([r["statement"],r["label"],*[f"{d}: {v['usd']} USD" for d,v in r["values"].items()]])} for r in verified]
        reqs=[{"requirement_id":"R1","description":"Verify the two reporting periods using authoritative financial statement rows."},
              {"requirement_id":"R2","description":f["req"]}]
        question=f["req"]
        candidate=f["sources"]
        dates=periods["dates"]
    else:
        old=read(archive/(name+".json"))
        oi=old["final_inputs"]
        metrics=oi["financial_context"]
        ids=old["registry"]["requirements"][0]["llm_evaluation"]["evidence_ids"]
        candidate=oi["evidence"]
        source_r1=[s for s in candidate if s["id"] in ids]
        reqs=[{"requirement_id":r["requirement_id"],"description":r["description"]} for r in old["registry"]["requirements"]]
        question=oi["question"]
        dates=sorted({*(p for m in metrics for p in (m["period"] if isinstance(m["period"],list) else [m["period"]]))})
    by_id={s["id"]:s for s in source_r1}
    for metric in metrics:
        assert set(metric["evidence_ids"])<=by_id.keys()
    escalated=row["flags"]["T2"] or row["flags"]["T3"]
    arm="sol" if escalated else "mini"
    status=row[arm]
    links=row.get(arm+"_authorized",[])
    r2_sources={}
    for link in links:
        src=candidate[link["index"]-1]
        assert link["quote"] in src["text"] and src["source_url"]
        r2_sources.setdefault(src["id"],[]).append({"span":link["quote"],"support":link["support"]})
        by_id.setdefault(src["id"],src)
    if row.get("objective"):
        r2_sources={i:[] for i in objective_audit[name]["after_r2"]["evidence_ids"]}
    assert set(r2_sources)<=by_id.keys()
    reg=runner.validate_and_register_requirements(reqs,[
        {"requirement_id":"R1","status":"supported","evidence_ids":ids,"reason":"Verified filing rows and Python metrics."},
        {"requirement_id":"R2","status":"unsupported" if status=="unresolved" else status,"evidence_ids":list(r2_sources),
         "reason":reqs[1]["description"] if status=="supported" else "R2 remains incomplete: "+reqs[1]["description"]}],set(by_id))
    assert not reg["validation_issues"]
    evidence=[{**s,"authorized_for":[r for r, eligible in (("R1",ids),("R2",r2_sources)) if i in eligible]}
              for i,s in by_id.items()]
    period={"target":{"period_end":dates[-1],"fiscal_year":int(dates[-1][:4])}}
    if len(dates)==2:
        period["prior"]={"period_end":dates[0],"fiscal_year":int(dates[0][:4])}
    payload={"question":question,"financial_context":metrics,"evidence":evidence,"question_sufficiency":reg,
             "evidence_authorization":{"R1":{"evidence_ids":ids},"R2":{"status":status,"evidence_ids":list(r2_sources),
             "scope":reqs[1]["description"],"authorized_spans":r2_sources}},
             "comparison_period":period}
    return {"case":name,"final_model":runner.MODEL,"selected":list(by_id),"registry":reg,"final_inputs":payload,
            "system_prompt":runner.SYSTEM,"routing":{"arm":"python" if row.get("objective") else arm,
            "status":status,"reference":row["reference"],"flags":row["flags"],
            "estimated_extra_usd":row.get("usd",0) if escalated else 0,"estimated_extra_seconds":row.get("seconds",0) if escalated else 0}}

def execute(job):
    name,record,_=job
    # When no semantic claims are authorized, assemble verified numbers and gaps without generation.
    if record["routing"]["status"]=="unresolved" or record["routing"]["arm"]=="python":
        path=h/"raw"/(name+".json")
        p=record["final_inputs"]
        gaps=record["registry"]["unconfirmed"]
        record.update(status="completed",generation="deterministic",final_seconds=0,
            assembled=runner.build_final_summary(p["financial_context"],[],
                       [{**s,"evidence_id":s["id"]} for s in p["evidence"]],gaps),
            final_answer={"claims":[],"information_gaps":gaps,"open_questions":[g["reason"] for g in gaps]})
        save(path,record)
    else:
        runner.run(job)

def main():
    rows=read(replay/"in-sample.json")["cases"]+read(replay/"out-of-sample.json")["cases"]
    rows += [{"name":n,"flags":{"T2":False,"T3":False},"mini":"supported","reference":"supported","objective":True}
             for n in objective_audit if "_CA_" in n or "_CL_" in n]
    jobs=[(r["name"],build(r),None) for r in rows]
    assert len(jobs)==23
    if "--prepare" in sys.argv:
        print("Prepared",len(jobs),"generation cases",sum(j[1]["routing"]["status"]!="unresolved" and j[1]["routing"]["arm"]!="python" for j in jobs))
        return
    runner.load_dotenv(repo/".env")
    (h/"raw").mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(execute,jobs))
if __name__=="__main__":main()
