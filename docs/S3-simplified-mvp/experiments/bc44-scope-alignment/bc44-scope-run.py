import json,sys
from pathlib import Path
from types import SimpleNamespace
import httpx,numpy as np
root=Path.home()/"Desktop/financial-analysis-agent"
sys.path.insert(0,str(root/"scripts"))
import run_s3_mvp as app
from s3_acceptance_budget import Ledger,gated_send

read=lambda p:json.loads(p.read_text(encoding="utf8"))
work=Path("s3-formal-run").resolve()
cat=work/"cat-fixed-recheck"
ko=work/"ko-period-recheck"
ex=root/"docs/S3-simplified-mvp/experiments"
bank=read(ex.parent/"question-bank-s3-draft.json")["questions"]
outdir=Path("bc44-scope-control")
outdir.mkdir(exist_ok=True)
extra="Before assigning a supporting evidence role, determine whether the evidence's financial scope matches the investigation requirement, using both the original text and section_path. Evidence describing a narrower financial scope must not directly support a consolidated-level claim unless the source explicitly establishes that relationship."
original=app.span.PROMPT

def hold(folder,ticker,q):
    old=read(folder/(q+".json"))
    company=read(folder/"structured.json")
    docs={x["id"]:x for x in app.paragraphs((folder/(ticker+".html")).read_text(encoding="utf-8-sig"),company["filing"])}
    fixed=[docs[c["id"]] for c in old["candidates"]]
    assert [{k:v for k,v in x.items() if k!="section_path"} for x in fixed]==old["candidates"]
    return company,fixed,old["fiscal_metadata"]

def main():
    c,cat_rows,meta=hold(cat,"CAT","Q_OCF_001")
    k,ko_rows,km=hold(ko,"KO","Q_CA_002")
    baseline=read(work/"bc44-metadata-recheck.json")
    assert [r["id"] for r in cat_rows]==[r["id"] for r in baseline["candidates"]]
    mp=cat_rows[0]
    dept={"question":"What explains the change in operating cash flow of Machinery, Power & Energy?",
          "required_evidence":[bank["Q_OCF_001"]["required_evidence"][0],
          {"requirement_id":"R2","description":"Identify stated reasons for the Machinery, Power & Energy group operating cash flow change."}]}
    # Explicit connection is a fictional fixture, never used as a claim about CAT.
    linked={**mp,"id":"scope-fixture-linked","text":"In 2025, higher working capital in Division A reduced its operating cash flow. Management explicitly attributed part of the decline in consolidated operating cash flow to this Division A working-capital effect.",
            "section_path":["MD&A","Liquidity","Division A"]}
    sf=read(ex/"stage6c-span-test/starbucks_cash_flow.json")
    sbux={**sf["source"],"ticker":"SBUX","filing_date":"2025-11-14","accession":"0000829224-25-000114","section_path":[]}
    sbux["source_url"]=sf["source"]["source_url"]
    # This paired accounting-basis control exercises R2, with no invented Starbucks R1.
    empty={"requirements":{},"validated_facts":[]}
    cases=[
      ("cat", "Q_OCF_001",bank["Q_OCF_001"],c,cat_rows,meta,("B",)),
      ("department","Q_OCF_001",dept,c,cat_rows,meta,("A","B")),
      ("linked","Q_OCF_001",bank["Q_OCF_001"],c,[linked],meta,("A","B")),
      ("sbux-inv","Q_INV_001",bank["Q_INV_001"],empty,[sbux],meta,("A","B")),
      ("ko-period","Q_CA_002",bank["Q_CA_002"],k,ko_rows,km,("A","B")),
    ]
    ledger=Ledger(work/"budget.sqlite")
    class Meter(httpx.Client):
        def send(self,request,**kw):
            return gated_send(httpx.Client.send,ledger,"bc44-scope-alignment",self,request,**kw)
    app.load_dotenv(root/".env")
    chat=app.ChatOpenAI
    with Meter(timeout=90,follow_redirects=False) as client:
        app.ChatOpenAI=lambda **kw:chat(http_client=client,**kw)
        for name,qid,question,company,rows,period,arms in cases:
            args=SimpleNamespace(current=period["target"]["period_end"],prior=period["prior"]["period_end"],fiscal_metadata=period)
            app.embed=lambda *a:np.array([[1.]])
            app.rank_passages=lambda *a,**kw:[(x,1) for x in rows]
            for arm in arms:
                path=outdir/f"{name}-{arm}.json"
                if path.exists():continue
                app.span.PROMPT=original if arm=="A" else original+"\n\n"+extra
                d={}
                try:app.run_question(qid,question,company,rows,None,None,args,d)
                finally:app.dump(path,d)
                print(name,arm,[r["llm_evaluation"]["status"] for r in d["registry"]["requirements"]],
                      d["registry"]["requirements"][1]["llm_evaluation"]["evidence_ids"],flush=True)
    cat_b=read(outdir/"cat-B.json")
    assert cat_b["mini_input"]==baseline["mini_input"]
    for name in ("department","linked","sbux-inv","ko-period"):
        a,b=(read(outdir/f"{name}-{arm}.json") for arm in ("A","B"))
        assert a["mini_input"]==b["mini_input"]

if __name__=="__main__":main()
