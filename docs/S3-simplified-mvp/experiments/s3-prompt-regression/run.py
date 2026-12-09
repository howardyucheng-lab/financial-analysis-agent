"""Isolated S3 prompt regression against archived model outputs."""
import json,sys,time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
here=Path(__file__).resolve().parent
root=Path.home()/"Desktop/financial-analysis-agent"
exp=root/"docs/S3-simplified-mvp/experiments"
sys.path[:0]=[str(exp/"stage6c-model-ab"),str(exp/"stage6c-router-holdout"),str(exp/"stage6c-expanded-model-ab")]
from run import PROMPT, PassageReview, RequirementEvaluation, Link, create_model, ConfigDict
from frozen import flags,objective
from score import read as readpath
read=lambda p:json.loads(p.read_text(encoding="utf8"))
def save(p,o):p.write_text(json.dumps(o,indent=2,ensure_ascii=False,default=str),encoding="utf8")
extra=read(exp/"s3-evaluator-consistency/raw/nvda.json")["prompt"][len(PROMPT):]
def get_cases():
    archive=read(exp/"stage6c-expanded-model-ab/inputs.json")["cases"]
    rows={}
    for name,d in archive.items():
        if d.get("control") or "_CA_" in name or "_CL_" in name:continue
        old=read(exp/"stage6c-expanded-model-ab/raw"/(name+"--mini--1.json"))
        rows[name]={"payload":d["payload"],"sources":d["sources"],"before":old["parsed"],"usage_before":old.get("usage")}
    fixtures=read(exp/"stage6c-router-holdout/fixtures.json")
    for name,d in fixtures.items():
        old=read(exp/"stage6c-router-holdout/mini"/(name+".json"))
        rows[name]={"payload":old["payload"],"sources":d["sources"],"before":old["parsed"],"usage_before":old.get("usage")}
    for f in sorted((exp/"stage6c-mvp-live/nvda-live").glob("Q_*.json")):
        d=read(f)
        rows["NVDA-"+f.stem]={"payload":d["mini_input"],"sources":d["candidates"],"before":d["mini"]["parsed"],"usage_before":d["mini"].get("usage")}
    assert len(rows)==21
    return rows
def run(job):
    name,d=job
    out=here/"raw"/(name+".json")
    if out.exists():return
    n=len(d["sources"])
    reviews=create_model("IndexedReviews",__config__=ConfigDict(extra="forbid"),**{f"p{i}":(PassageReview,...) for i in range(1,n+1)})
    schema=create_model("BasisRecognition",__config__=ConfigDict(extra="forbid"),passages=(reviews,...),requirement_evaluations=(list[RequirementEvaluation],...),links=(list[Link],...))
    model=ChatOpenAI(model="gpt-5.4-mini-2026-03-17",reasoning_effort="none",max_tokens=2600,max_retries=0,timeout=90,use_responses_api=False)
    r={"payload":d["payload"],"prompt":PROMPT+extra};start=time.perf_counter()
    try:
        x=model.with_structured_output(schema,method="json_schema",strict=True,include_raw=True).invoke([("system",PROMPT+extra),("human",json.dumps(d["payload"],ensure_ascii=False))])
        a=x["raw"];r.update(raw=a.content,usage=a.usage_metadata,metadata=a.response_metadata)
        if x["parsed"] is None:raise ValueError(str(x["parsing_error"]))
        r["parsed"]=x["parsed"].model_dump()
    except Exception as exc:r["error"]=f"{type(exc).__name__}: {exc}"
    r["seconds"]=time.perf_counter()-start;save(out,r);print(name,r.get("error","complete"),flush=True)
def eval(parsed,d):
    row,=[x for x in parsed["requirement_evaluations"] if x["requirement_id"]=="R2"]
    links=[l for l in parsed["links"] if l["requirement_id"]=="R2"]
    req=next(x["description"] for x in d["payload"]["required_evidence"] if x["requirement_id"]=="R2")
    route=flags(req,row,links)
    accepted=[]
    for l in links:
        i=l["evidence_index"]
        if 1<=i<=len(d["sources"]) and i in row["evidence_indices"] and l["role"] in ("partial","direct") and parsed["passages"][f"p{i}"]["relevance"]=="highly_relevant":
            accepted.append({"index":i,"quote":l["source_quote"],"support":l["role"]})
    status,links=objective(row["status"],accepted,d["sources"])
    return {"status":status,"flags":route,"ids":[d["sources"][l["index"]-1]["id"] for l in links],"reason":row["reason"]}
def main():
    rows=get_cases()
    if "--prepare" in sys.argv:print("cases",len(rows));return
    load_dotenv(root/".env");(here/"raw").mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=5) as pool:list(pool.map(run,rows.items()))
    output={}
    for name,d in rows.items():
        new=read(here/"raw"/(name+".json"))
        if "parsed" not in new:output[name]={"error":new.get("error")};continue
        output[name]={"before":eval(d["before"],d),"after":eval(new["parsed"],d),"usage":new["usage"],"seconds":new["seconds"]}
    save(here/"comparison.json",output)
    for k,v in output.items():
        print(k, v.get("error") or (v["before"]["status"],v["after"]["status"],v["before"]["flags"],v["after"]["flags"],v["before"]["ids"],v["after"]["ids"]),flush=True)
if __name__=="__main__":main()
