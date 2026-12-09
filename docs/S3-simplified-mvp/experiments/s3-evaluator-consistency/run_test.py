import json,runpy,sys,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

here=Path(__file__).resolve().parent
repo=Path.home()/"Desktop/financial-analysis-agent"
ex=repo/"docs/S3-simplified-mvp/experiments"
sys.path[:0]=[str(repo/"scripts"),str(ex/"stage6c-model-ab"),str(ex/"stage6c-router-holdout")]
from run import PROMPT, PassageReview, RequirementEvaluation, Link, create_model, ConfigDict
from frozen import flags, objective
read=lambda p:json.loads(p.read_text(encoding="utf8"))
def save(p,d):p.write_text(json.dumps(d,indent=2,ensure_ascii=False,default=str),encoding="utf8")
extra="""
Before assigning the structured fields, follow these checks:
1. Identify the actual financial account and accounting basis explained by the passage,
   using what the source says rather than the topic named by the question.
2. Decide whether the passage actually answers the requirement. A different financial
   account does not answer it. A passage about the same account but a narrower region
   or component may be partial if it directly supports that portion. General background
   alone is not partial support.
3. Ensure source_basis, role, reason and limitation agree. If the schema lacks a basis
   that accurately describes the passage, or the basis is uncertain, use unknown.
Never label a passage about a change in one measure as a cause of another merely because
both measures are mentioned. Give concise reasons grounded in the source.
"""
def cases():
    for n,file in (("nvda","stage6c-mvp-live/nvda-live/Q_REV_001.json"),
                   ("apple","stage6c-e2e-regression/raw/AAPL-Q_REV_001.json")):
        d=read(ex/file); raw=d["mini"]["parsed"] if n=="nvda" else d["raw_evaluator"]
        candidates=d["candidates"] if n=="nvda" else d["final_inputs"]["evidence"]
        payload=d["mini_input"] if n=="nvda" else read(ex/"stage6c-expanded-model-ab/inputs.json")["cases"]["AAPL-Q_REV_001"]["payload"]
        yield n,payload,candidates,raw
    for n in ("starbucks_cash_flow","same_passage_ocf"):
        d=read(ex/"stage6c-span-test"/(n+".json"))
        yield n,d["payload"],[d["source"]],d["parsed"]
def run(c):
    n,payload,sources,prior=c
    f=here/"raw"/(n+".json")
    if f.exists():return
    n_passages=len(payload["passages"])
    reviews=create_model("IndexedReviews",__config__=ConfigDict(extra="forbid"),**{f"p{i}":(PassageReview,...) for i in range(1,n_passages+1)})
    schema=create_model("BasisRecognition",__config__=ConfigDict(extra="forbid"),passages=(reviews,...),requirement_evaluations=(list[RequirementEvaluation],...),links=(list[Link],...))
    model=ChatOpenAI(model="gpt-5.4-mini-2026-03-17",reasoning_effort="none",max_tokens=2600,max_retries=0,timeout=90,use_responses_api=False)
    rec={"payload":payload,"sources":sources,"prompt":PROMPT+extra,"prior":prior}
    t=time.perf_counter()
    try:
        x=model.with_structured_output(schema,method="json_schema",strict=True,include_raw=True).invoke([("system",PROMPT+extra),("human",json.dumps(payload,ensure_ascii=False))])
        raw=x["raw"];rec.update(raw=raw.content,metadata=raw.response_metadata,usage=raw.usage_metadata)
        if x["parsed"] is None:raise ValueError(str(x["parsing_error"]))
        rec["parsed"]=x["parsed"].model_dump()
    except Exception as exc:rec["error"]=f"{type(exc).__name__}: {exc}"
    rec["seconds"]=time.perf_counter()-t
    save(f,rec);print(n,rec.get("error","complete"),flush=True)
def metrics(parsed,sources,req):
    r,= [r for r in parsed["requirement_evaluations"] if r["requirement_id"]=="R2"]
    links=[x for x in parsed["links"] if x["requirement_id"]=="R2"]
    routing=flags(req,r,links)
    support=[]
    for l in links:
        i=l["evidence_index"]
        if 1<=i<=len(sources) and i in r["evidence_indices"] and l["role"] in ("partial","direct") and parsed["passages"][f"p{i}"]["relevance"]=="highly_relevant":
            support.append({"index":i,"quote":l["source_quote"],"support":l["role"]})
    state,approved=objective(r["status"],support,sources)
    return {"status":r["status"],"reason":r["reason"],"router":routing,"authorization_status":state,
            "authorized_ids":[sources[x["index"]-1]["id"] for x in approved],"links":links}
def main():
    load_dotenv(repo/".env")
    (here/"raw").mkdir(exist_ok=True)
    rows=list(cases())
    with ThreadPoolExecutor(max_workers=4) as p:list(p.map(run,rows))
    out={}
    for name,payload,sources,prior in rows:
        d=read(here/"raw"/(name+".json"))
        if "parsed" not in d:
            out[name]={"error":d.get("error"),"usage":d.get("usage")};continue
        req=next(x["description"] for x in payload["required_evidence"] if x["requirement_id"]=="R2")
        out[name]={"before":metrics(prior,sources,req),"after":metrics(d["parsed"],sources,req),
                   "usage":d["usage"],"seconds":d["seconds"]}
        print(name,out[name]["after"]["status"],out[name]["after"]["router"],out[name]["after"]["authorized_ids"])
    save(here/"comparison.json",out)
if __name__=="__main__":main()
