"""Offline six-question R1 verification against archived Coca-Cola 10-K."""
import json,sys,runpy
from pathlib import Path
from dataclasses import asdict
from dataclasses import replace
from decimal import Decimal
from types import SimpleNamespace
import numpy as np
here=Path(__file__).resolve().parent
repo=Path.home()/"Desktop/financial-analysis-agent"
sys.path[:0]=[str(here),str(repo/"scripts")]
app=runpy.run_path(str(here/"run_s3_mvp.py"))
from s3_reconciliation import validate_facts
from s3_r1_mapping import INPUTS,build
from financial_analysis_agent.ingestion import FinancialFact
arch=repo/"docs/S3-simplified-mvp/experiments/s3-question-coverage-integration/live"
read=lambda p:json.loads(p.read_text(encoding="utf8"))
company=read(arch/"structured.json")
screen=read(arch/"screening.json")
facts=[FinancialFact(**x) for x in screen["selected_facts"]]
valid,rejected=validate_facts((arch/"KO.html").read_bytes(),21344,facts,app["structured"],company["filing"]["source_url"])
company["validated_facts"]=[asdict(f) for f in valid]
bank=read(here/"question-bank-s3-draft.json")["questions"]
args=SimpleNamespace(prior="2024-12-31",current="2025-12-31",fiscal_metadata=read(arch/"fiscal-metadata.json"))
def fake_embed(*args,**kwargs):return np.array([[1.]])
def fake_rank(*args,**kwargs):return [({"id":"fixture","ticker":"KO","accession":"x","text":"placeholder","source_url":"https://www.sec.gov/"},1)]
def fake_deduplicate(rows,top_k):return [{"passage":r[0],"score":r[1]} for r in rows]
def fake_invoke(model,effort,budget,schema,prompt,payload,record):
    return {"passages":{"p1":{"relevance":"irrelevant","reason":"test fixture","limitation":""}},
            "requirement_evaluations":[{"requirement_id":"R2","status":"unsupported","evidence_indices":[],"reason":"No evidence in offline fixture."}],
            "links":[]}
fn=app["run_question"]
fn.__globals__.update(embed=fake_embed,rank_passages=fake_rank,deduplicate_ranked=fake_deduplicate,invoke=fake_invoke)
expected={"Q_NET_001":("Net income attributable to parent change","2476000000"),
"Q_OPI_001":("Operating income change","3770000000"),
"Q_AR_001":("Accounts receivable, net change","-531000000"),
"Q_CA_002":("Total current assets change","5047000000"),
"Q_CL_002":("Total current liabilities change","-3968000000")}
results={}
for qid in (q for q in INPUTS if q != "Q_INT_001"):
    record={}
    fn(qid,bank[qid],company,[],np.array([]),None,args,record)
    assert record["registry"]["requirements"][0]["llm_evaluation"]["status"]=="supported"
    assert record["registry"]["requirements"][1]["llm_evaluation"]["status"]=="unsupported"
    assert record["information_gaps"] and all(m["source_urls"] for m in record["financial_metrics"])
    if qid in expected:
        name,value=expected[qid]
        item,=[m for m in record["financial_metrics"] if m["label"]==name]
        assert item["value"]==value,(qid,item)
    if qid=="Q_NPM_001":
        margins=[m for m in record["financial_metrics"] if m["label"]=="Net margin attributable to parent"]
        assert len(margins)==2
        calc=(Decimal("13107000000")/Decimal("47941000000")-Decimal("10631000000")/Decimal("47061000000"))*100
        change,=[m for m in record["financial_metrics"] if m["label"]=="Net margin change"]
        assert Decimal(change["value"])==calc
    results[qid]={"registry":record["registry"],"metrics":record["financial_metrics"],"evidence":record["evidence"]}
# Missing input must never be supported.
missing=build("Q_NPM_001",[asdict(f) for f in valid if f.name!="revenue"],["2024-12-31","2025-12-31"])
assert missing["status"]=="data_unavailable"
results["missing_input_test"]=missing
(here/"offline-results.json").write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding="utf8")
print("Six questions, independent totals and missing-input checks passed; matched",len(valid),"facts")

# Q_INT_001 consumes the two already-approved, source-bound Concept candidates.
from s3_concept_discovery import approved_missing_facts,process as discover
from financial_analysis_agent.tools.signal_details import screen_with_details
mapping_path=arch.parent.parent/"s3-concept-discovery/pending_concept_mappings.json"
approved=read(mapping_path)
annual=read(arch/"KO.json")
period_map={"2024-12-31":{"fiscal_year":2024},"2025-12-31":{"fiscal_year":2025}}
extras,approval_issues=approved_missing_facts(approved,[],annual,"KO",21344,
    company["filing"]["accession"],"2026-02-20",period_map,company["filing"]["source_url"])
assert len(extras)==2 and not approval_issues
verified_interest,discovery_issues,preserved=discover((arch/"KO.html").read_bytes(),21344,
    extras,app["structured"],company["filing"]["source_url"],annual,approved)
assert len(verified_interest)==2 and not discovery_issues
interest_facts=[asdict(f) for f in verified_interest]
r1=build("Q_INT_001",interest_facts,["2024-12-31","2025-12-31"])
assert r1["status"]=="verified",r1
assert [x["value"] for x in r1["metrics"] if x["label"]=="Interest expense"]==["1656000000","1654000000"]
assert next(x["value"] for x in r1["metrics"] if x["label"]=="Interest expense change")=="-2000000"
rate=Decimal(next(x["value"] for x in r1["metrics"] if x["label"]=="Interest expense change rate"))
assert abs(rate-Decimal("-0.1207729468599033816425120773"))<Decimal("1e-24")
base_facts=[f for f in valid if f.name!="interest_expense"]
normalized_interest=[replace(f,cik=base_facts[0].cik) for f in verified_interest]
signals=screen_with_details(normalized_interest+base_facts,"KO",2024,2025)
signal_status={x["name"]:x["status"] for x in signals["signals"]}
assert signal_status["low_interest_coverage"]=="not_triggered"
assert signal_status["interest_coverage_deterioration"]=="not_triggered"
print("Q_INT_001 approved candidates verified: -2,000,000 USD; -0.12077%; both interest signals not_triggered")
