import json,sys
from pathlib import Path
from dataclasses import asdict, replace
from types import SimpleNamespace
import numpy as np
root=Path.home()/"Desktop/financial-analysis-agent"
sys.path.append(str(root/"scripts"))
import run_s3_mvp as app
from s3_debt import DEBT_MAPPING,discover_labels,approved_labels,financing,calculate
from s3_concept_discovery import process,approve
from financial_analysis_agent.ingestion import FinancialFact
p=root/"docs/S3-simplified-mvp/experiments/s3-question-coverage-integration/live"
read=lambda f:json.loads(f.read_text(encoding="utf8"))
c=read(p/"structured.json"); html=(p/"KO.html").read_bytes()
keys=[(n,d) for n in DEBT_MAPPING for d in c["dates"]]
records,issues=discover_labels(html,c,keys,app.structured)
assert len(records)==4 and all(r["corroboration"] and r["checks"]["company_facts_amount"]=="unavailable" for r in records)
assert len(issues)==4 and issues==discover_labels(html,c,keys,app.structured)[1]
_,failure=discover_labels(html,c,[("inventory",c["dates"][0]),(keys[0][0],"2000-12-31")],app.structured)
assert [x["category"] for x in failure].count("candidate_not_found")==2
assert any(x["category"]=="label_aliases_not_configured" for x in failure)
original=records[0]
periods={d:{"status":"verified","fiscal_year":int(d[:4])} for d in c["dates"]}
assert not approved_labels(records,records,c,periods,[])
rejected=approve([dict(r) for r in records],original["candidate_id"],"Test","Fixture","rejected")
assert not approved_labels(records,rejected,c,periods,[])
reviews=[dict(x,status="approved",reviewer="TEST",review_reason="Simulation only",reviewed_at="2026-12-06",finance_lease_scope="excluded") for x in records]
assert len(approved_labels(records,reviews,c,periods,[]))==4
bad=[dict(r) for r in reviews];bad[0]["finance_lease_scope"]="included"
assert not approved_labels(records,bad,c,periods,[])
bad=[dict(r) for r in reviews];bad[0]["anchor"]+="x"
assert len(approved_labels(records,bad,c,periods,[]))==3
assert len(approved_labels(records,reviews+[reviews[0]],c,periods,[]))==3
facts=list(map(asdict,approved_labels(records,reviews,c,periods,[])))
flows=financing(html,2025,c["filing"]["source_url"])
assert [x["value"] for x in flows]==[673000000,835000000]
out=calculate(facts,c["dates"],flows)
assert [m["value"] for m in out["metrics"][:3]]==["43023000000","43941000000","918000000"]
assert out["reconciliation"]["residual_usd"]=="1080000000"
assert "reconciliation" not in calculate(facts,c["dates"],[])
assert calculate([],c["dates"],flows)["status"]=="data_unavailable"
screen=read(p/"screening.json")
f=next(FinancialFact(**x) for x in screen["selected_facts"] if x["name"]=="operating_income")
verified,_,_=process(html,c["cik"],[f],app.structured,c["filing"]["source_url"],{})
assert len(verified)==1
f=replace(f,concept="UnknownConcept")
valid,diag,found=process(html,c["cik"],[f],app.structured,c["filing"]["source_url"],{})
assert not valid and found and any(x["category"]=="concept_mismatch" for x in diag)
app.embed=lambda *a:np.array([[1.]])
app.rank_passages=lambda *a,**k:[({"id":"x","ticker":"KO","accession":"a","filing_date":"2026-02-20","text":"fixture","source_url":"https://www.sec.gov/"},1)]
app.invoke=lambda *a:{"requirement_evaluations":[{"requirement_id":"R2","status":"unsupported","evidence_indices":[],"reason":"Fixture has no narrative evidence."}],"links":[],"passages":{}}
bank=read(root/"docs/S3-simplified-mvp/question-bank-s3-draft.json")["questions"]
args=SimpleNamespace(prior=c["dates"][0],current=c["dates"][1],fiscal_metadata={"prior":periods[c["dates"][0]],"target":periods[c["dates"][1]]})
for accepted,wanted in ((facts,["supported","unsupported","partial"]),([],["unsupported"]*3)):
    q={}
    app.run_question("Q_DEBT_001",bank["Q_DEBT_001"],dict(c,validated_facts=accepted,debt_financing=flows),[{}],np.ones((1,1)),None,args,q)
    assert [r["llm_evaluation"]["status"] for r in q["registry"]["requirements"]]==wanted
    assert [r["requirement_id"] for r in q["registry"]["requirements"]]==["R1","R2","R3"]
app.dump(Path(__file__).with_name("pending_concept_mappings.json"),records)
app.dump(Path(__file__).with_name("offline-results.json"),{"diagnostics":issues,"simulated_approval":out,"cases":"All offline assertions passed"})
print("4 pending candidates; both discovery paths and debt Registry passed")
