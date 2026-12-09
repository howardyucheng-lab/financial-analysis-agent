import json,sys,time
from pathlib import Path
from typing import Literal
from concurrent.futures import ThreadPoolExecutor
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from pydantic import BaseModel,ConfigDict,StrictInt,create_model
h=Path(__file__).resolve().parent
root=Path.home()/"Desktop/financial-analysis-agent"
exp=root/"docs/S3-simplified-mvp/experiments"
sys.path.insert(0,str(root/"scripts"))
from run_s3_full_selected_batch import PassageReview,RequirementEvaluation
read=lambda p:json.loads(p.read_text(encoding="utf8"))
names=("NVDA-Q_REV_001","MSFT-OPM-income-only","AAPL-Q_REV_001","SBUX-Q_INV_001","SBUX-Q_OCF_001")
Basis=Literal["ending_inventory","grouped_balance_sheet_driver","operating_cash_flow_movement",
"inventory_policy","net_sales","operating_income","operating_margin","cost_of_revenue","unknown"]
class BLink(BaseModel):
    model_config=ConfigDict(extra="forbid")
    requirement_id:str
    evidence_index:StrictInt
    source_basis:Basis
    role:Literal["direct","partial","context","incompatible","unknown"]
    source_quote:str
    limitation:str
class CLink(BaseModel):
    model_config=ConfigDict(extra="forbid")
    requirement_id:str
    evidence_index:StrictInt
    source_subject:str
    relationship:Literal["aligned","partially_aligned","not_aligned","unknown"]
    role:Literal["direct","partial","context","incompatible","unknown"]
    source_quote:str
    limitation:str
def run(job):
    name,arm=job
    path=h/"raw"/(name+"--"+arm+".json")
    if path.exists():return
    old=read(exp/"s3-prompt-regression/raw"/(name+".json"))
    payload=old["payload"];n=len(payload["passages"])
    schema=create_model("IndexedReviews",__config__=ConfigDict(extra="forbid"),**{f"p{i}":(PassageReview,...) for i in range(1,n+1)})
    Link=BLink if arm=="B" else CLink
    result=create_model("BasisRecognition",__config__=ConfigDict(extra="forbid"),passages=(schema,...),requirement_evaluations=(list[RequirementEvaluation],...),links=(list[Link],...))
    prompt=old["prompt"]
    if arm=="B":
        prompt+="\nUse operating_income for operating income amount, operating_margin for the margin percentage, and cost_of_revenue for revenue cost. Choose unknown when no category matches."
    else:
        prompt+="\nReplace source_basis with source_subject, a short description of the actual account and its scope. relationship is aligned, partially_aligned, not_aligned or unknown, relative to the requirement. Preserve support role and quote."
    m=ChatOpenAI(model="gpt-5.4-mini-2026-03-17",reasoning_effort="none",max_tokens=2600,max_retries=0,timeout=90,use_responses_api=False)
    out={"payload":payload,"prompt":prompt};start=time.perf_counter()
    try:
        x=m.with_structured_output(result,method="json_schema",strict=True,include_raw=True).invoke([("system",prompt),("human",json.dumps(payload,ensure_ascii=False))])
        raw=x["raw"];out.update(raw=raw.content,usage=raw.usage_metadata,metadata=raw.response_metadata)
        if x["parsed"] is None:raise ValueError(str(x["parsing_error"]))
        out["parsed"]=x["parsed"].model_dump()
    except Exception as err:out["error"]=f"{type(err).__name__}: {err}"
    out["seconds"]=time.perf_counter()-start
    h.joinpath("raw").mkdir(exist_ok=True)
    path.write_text(json.dumps(out,indent=2,ensure_ascii=False,default=str),encoding="utf8")
    print(name,arm,out.get("error","complete"),flush=True)
def main():
    load_dotenv(root/".env")
    jobs=[(n,a) for n in names for a in ("B","C")]
    with ThreadPoolExecutor(max_workers=5) as pool:list(pool.map(run,jobs))
if __name__=="__main__":main()
