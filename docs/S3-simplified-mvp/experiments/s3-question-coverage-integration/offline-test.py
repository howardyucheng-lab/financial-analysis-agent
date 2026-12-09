"""Offline regression against saved KO filings and mocked evaluator errors."""
import copy,json,runpy,sys
from pathlib import Path
from types import SimpleNamespace
import numpy as np
repo=Path.home()/"Desktop/financial-analysis-agent"
sys.path.insert(0,str(repo/"scripts"))
app=runpy.run_path("s3-coverage-integration.py")
from s3_reconciliation import reconciliation,validate_facts
from financial_analysis_agent.ingestion import FinancialFact
p=Path("s3-delivery-ko-verified")
company=json.loads((p/"structured.json").read_text(encoding="utf8"))
screen=json.loads((p/"screening.json").read_text(encoding="utf8"))
bank=json.loads((repo/"docs/S3-simplified-mvp/question-bank-s3-draft.json").read_text(encoding="utf8"))["questions"]
html=(p/"KO.html").read_bytes()
data=reconciliation(html,company["filing"],"2025-12-31",21344,app["structured"])
assert data["status"]=="verified" and len(data["rows"])==11 and data["sum_usd"]=="7408000000"
assert data["rows"][0]["concept"]=="us-gaap:ProfitLoss" and data["rows"][0]["value"]=="13137000000"
f=[FinancialFact(**x) for x in screen["selected_facts"]]
valid,rejected=validate_facts(html,21344,f,app["structured"])
assert len(valid)==16 and {x["name"] for x in rejected}=={"interest_expense"}
company["cash_flow_reconciliation"]=data
q=app["run_question"];rec={}
q("Q_OCF_003",bank["Q_OCF_003"],company,[],np.array([]),None,SimpleNamespace(),rec)
assert [x["requirement_id"] for x in rec["registry"]["requirements"]]==["R1","R2"]
assert rec["registry"]["fully_answered"] and not rec["information_gaps"] and not rec["claims"]
assert len(rec["financial_metrics"])==11
app["embed"]=lambda *a,**kw: np.array([[1.]])
app["rank_passages"]=lambda *a,**kw: [({"id":"x","ticker":"KO","accession":"a","text":"text","source_url":"https://example.org"},1)]
app["deduplicate_ranked"]=lambda x,top_k:[{"passage":y[0],"score":y[1]} for y in x]
def fail(*args,**kwargs):raise RuntimeError("simulated failure")
app["invoke"]=fail
q.__globals__.update({k:app[k] for k in ("embed","rank_passages","deduplicate_ranked","invoke")})
args=SimpleNamespace(fiscal_metadata={"target":{"status":"verified","fiscal_year":2025},"prior":{"status":"verified","fiscal_year":2024}},current="2025-12-31",prior="2024-12-31")
rec={}
q("Q_DEBT_001",bank["Q_DEBT_001"],company,[],np.array([]),None,args,rec)
assert [x["requirement_id"] for x in rec["registry"]["requirements"]]==["R1","R2","R3"]
categories={x["requirement_id"]:x["category"] for x in rec["information_gaps"]}
assert categories=={"R1":"not_implemented","R2":"evaluation_error","R3":"not_implemented"},categories
print("11 reconciliation rows, matched 16 facts, distinct R1/R2/R3 states: passed")
