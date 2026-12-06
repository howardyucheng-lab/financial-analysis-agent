import json,sys
from pathlib import Path
from zipfile import ZipFile
from dataclasses import asdict
from tempfile import TemporaryDirectory
from concurrent.futures import ThreadPoolExecutor
import httpx
root=Path.home()/"Desktop/financial-analysis-agent"
sys.path.append(str(root/"scripts"))
import run_s3_mvp as app
from s3_debt import structured_financing,calculate
from s3_reconciliation import validate_facts
from financial_analysis_agent.ingestion import FinancialFact
from s3_acceptance_budget import Ledger,BudgetStop,gated_send
from contextlib import closing

def apple():
    archive=root/"docs/S3-simplified-mvp/experiments/s3-stage6b-cross-company/source-cache.zip"
    with ZipFile(archive) as z:
        html=z.read("AAPL.html"); payload=json.loads(z.read("AAPL.json"))
    cik,acc,stem,filed,end,prior=app.structured.FILINGS["AAPL"]
    url=f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-','')}/{stem}.htm"
    filing={"source_url":url,"accession":acc,"filing_date":filed}
    facts=[]
    for name,concept in (("current_long_term_debt","LongTermDebtCurrent"),("noncurrent_long_term_debt","LongTermDebtNoncurrent")):
        for d in (prior,end):
            entry,=[x for x in payload["facts"]["us-gaap"][concept]["units"]["USD"] if x["accn"]==acc and x["end"]==d and "start" not in x]
            facts.append(FinancialFact("Apple","AAPL",str(cik),int(d[:4]),None,d,name,concept,entry["val"],"USD",acc,filed,url))
    verified,issues=validate_facts(html,cik,facts,app.structured,url)
    assert len(verified)==4 and not issues,issues
    flows=structured_financing(html,{"filing":filing,"cik":cik},payload,end,app.structured)
    assert [x["value"] for x in flows]==[4481000000,10932000000],flows
    assert flows[0]["source_url"].endswith("#f-337") and flows[1]["source_url"].endswith("#f-340")
    changed=json.loads(json.dumps(payload))
    entries=changed["facts"]["us-gaap"]["RepaymentsOfLongTermDebt"]["units"]["USD"]
    for entry in entries:
        if entry["accn"]==acc and entry["end"]==end:
            entry["val"]+=1
    assert not structured_financing(html,{"filing":filing,"cik":cik},changed,end,app.structured)
    result=calculate(list(map(asdict,verified)),[prior,end],flows)
    assert result["reconciliation"]["status"]=="partial"
    assert result["reconciliation"]["residual_usd"]=="467000000"
    print("Apple original XBRL R3: +467M, partial")

def budget():
    with TemporaryDirectory() as td:
        p=Path(td)/"gate.sqlite"; ledger=Ledger(p,10_000_000)
        responses=[{"usage":{"prompt_tokens":10,"completion_tokens":2}},{}]; sent=[]
        def fake(client,req,**kw):
            sent.append(1)
            return httpx.Response(200,json=responses.pop(0),request=req)
        def req(model="gpt-5.4-mini-2026-03-17",path="chat/completions"):
            return httpx.Request("POST","https://api.openai.com/v1/"+path,
                json={"model":model,"max_tokens":4,"messages":[]} if path.startswith("chat") else {"model":model,"input":["a"]})
        gated_send(fake, ledger,"mock",None,req())
        gated_send(fake, ledger,"retry",None,req())
        reserved=ledger.reserve("in_flight","gpt-6.2-sol",6_000_000)
        try: gated_send(fake,Ledger(p,10_000_000),"over",None,req("gpt-6.2-sol"))
        except BudgetStop:pass
        else:raise AssertionError("Over-budget dispatch")
        assert len(sent)==2
        ledger.settle(reserved,"gpt-6.2-sol",{"prompt_tokens":2,"completion_tokens":3})
        responses.append({"usage":{"prompt_tokens":3,"total_tokens":3}})
        gated_send(fake,ledger,"embedding",None,req("text-embedding-3-small","embeddings"))
        import sqlite3
        with closing(sqlite3.connect(p)) as db:
            rows=db.execute("select stage,status,charged from calls order by id").fetchall()
        assert rows==[("mock","settled",16500),("retry","unknown_usage",None),("in_flight","settled",40000),("embedding","settled",60)],rows
    print("Mock API budget: settlement, in-flight rejection, unknown usage, retry and embedding passed")
if __name__=="__main__":
    apple()
    budget()
