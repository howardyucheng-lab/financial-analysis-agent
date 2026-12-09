import hashlib,json,sys,time
from concurrent.futures import ThreadPoolExecutor
from zipfile import ZipFile
from bs4 import BeautifulSoup
from frozen import h,e,read,save,flags,evaluate,objective
sys.path[:0]=[str(e/"stage6c-model-ab"),str(e/"stage6c-semantic-review")]
from run import PROMPT, load_dotenv, ChatOpenAI, unique_object
sys.path.insert(0,str(e/"stage6c-expanded-model-ab"))
from run_expanded import schema_for
from importlib.util import spec_from_file_location,module_from_spec
sp=spec_from_file_location("semantic",e/"stage6c-semantic-review/run.py")
sem=module_from_spec(sp);sp.loader.exec_module(sem);sem.h=h/"sol"
url="https://www.sec.gov/Archives/edgar/data/789019/000095017025100235/msft-20250630.htm"
def fixture():
    with ZipFile(e/"s3-stage6c-integration/e2e/holdout/source-cache.zip") as z:
        source=z.read("MSFT.html")
    soup=BeautifulSoup(source,"html.parser")
    texts=list(dict.fromkeys(" ".join(n.get_text().split()) for n in soup.find_all(["div","p"]) if not n.find(["div","p","table"])))
    prefixes=["Revenue increased $36.6 billion","Cash from operations increased $17.6 billion","Operating income increased $19.1 billion","Microsoft 365 Commercial products and cloud services revenue increased $10.8 billion","Cost of revenue increased $13.7 billion"]
    src=[]
    for prefix in prefixes:
        text,=(t for t in texts if t.startswith(prefix))
        src.append({"id":"MSFT-"+hashlib.sha256(text.encode()).hexdigest()[:12],"text":text,"source_url":url})
    inv="Identify management disclosure directly explaining the FY2025 change in total ending inventory, with matching period and accounting scope."
    rev="Identify management disclosures explaining the FY2025 consolidated revenue change, including the relevant drivers."
    ocf="Identify management explanation of FY2025 operating cash flow change, including stated drivers and offsets."
    opm="Identify management explanation of FY2025 consolidated operating margin drivers."
    cases={
       "MSFT-REV":(rev,[src[0],src[3]],"supported","The consolidated revenue paragraph names drivers across the three segments."),
       "MSFT-REV-segment-only":(rev,[src[3]],"partial","The product line provides a specific component, with no full consolidated bridge."),
       "MSFT-OCF":(ocf,[src[1],src[0]],"supported","The archived paragraph names current-year customer receipts and supplier, payroll and tax offsets."),
       "MSFT-INV-cashflow":(inv,[src[1],src[4]],"unresolved","OCF and costs do not explain the change in ending inventory."),
       "MSFT-OPM-income-only":(opm,[src[2],src[4]],"unresolved","Operating income dollars and cost of revenue are not an explanation of consolidated operating margin."),
    }
    return {n:{"req":q,"sources":s,"reference":r,"reason":why,"filing_hash":hashlib.sha256(source).hexdigest()} for n,(q,s,r,why) in cases.items()}
def mini(n,r):
    path=h/"mini"/(n+".json")
    if path.exists():return
    payload={"question":r["req"],"required_evidence":[{"requirement_id":"R2","description":r["req"]}],
       "passages":[{"index":i,"section":"","text":s["text"]} for i,s in enumerate(r["sources"],1)]}
    start=time.perf_counter()
    m=ChatOpenAI(model="gpt-5.4-mini-2026-03-17",reasoning_effort="none",max_tokens=2600,max_retries=0,timeout=90,use_responses_api=False)
    x=m.with_structured_output(schema_for(len(r["sources"])),method="json_schema",strict=True,include_raw=True).invoke([("system",PROMPT),("human",json.dumps(payload,ensure_ascii=False))])
    raw=x["raw"];save(path,{"prompt":PROMPT,"payload":payload,"raw":raw.content,"usage":raw.usage_metadata,"metadata":raw.response_metadata,"parsed":x["parsed"].model_dump() if x["parsed"] else None,"seconds":time.perf_counter()-start})
def main():
    assert hashlib.sha256((h/"frozen.py").read_bytes()).hexdigest().lower()==(h/"frozen.sha256").read_text().strip().lower()
    path=h/"fixtures.json"
    if not path.exists():save(path,fixture())
    cases=read(path)
    load_dotenv(h.home()/"Desktop/financial-analysis-agent/.env")
    for d in (h/"mini",sem.h/"raw"):d.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as p:list(p.map(lambda pair:mini(*pair),cases.items()))
    jobs=[]; rows=[]
    for n,r in cases.items():
        m=read(h/"mini"/(n+".json")); parsed=m["parsed"]
        assert parsed
        result,=parsed["requirement_evaluations"]
        links=parsed["links"]
        f=flags(r["req"],result,links)
        ms,ma=objective(result["status"],[{"index":l["evidence_index"],"quote":l["source_quote"],"support":l["role"]} for l in links if l["evidence_index"] in result["evidence_indices"]],r["sources"])
        jobs.append((n,r["req"],r["sources"],result))
        rows.append(dict(name=n,flags=f,mini=ms,mini_authorized=ma,reference=r["reference"],mini_seconds=m["seconds"]))
    save(h/"router-before-sol.json",rows)
    with ThreadPoolExecutor(max_workers=4) as p:list(p.map(sem.job,jobs))
    for row in rows:
        a=read(sem.h/"raw"/(row["name"]+".json")); u=a.get("usage") or {}
        result=a.get("parsed") or {"status":"unresolved","claims":[]}
        s,sa=objective(result["status"],result["claims"],a["sources"])
        cached=u.get("input_token_details",{}).get("cache_read",0)
        row.update(sol=s,sol_authorized=sa,usd=((u.get("input_tokens",0)-cached)*2+cached*.1+u.get("output_tokens",0)*10)/1e6,seconds=a["seconds"],error=a.get("error"))
    save(h/"out-of-sample.json",{"cases":rows,"strategies":evaluate(rows)})
    print(evaluate(rows))
if __name__=="__main__":main()
