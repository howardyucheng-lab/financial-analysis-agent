"""Offline KO validation for discovery and manual approval."""
import importlib.util,json,sys
from pathlib import Path
from dataclasses import replace
from unittest.mock import patch
root=Path.home()/"Desktop/financial-analysis-agent"
ex=root/"docs/S3-simplified-mvp/experiments"
sys.path[:0]=[str(root/"tests"),str(root/"scripts"),str(Path(__file__).resolve().parent)]
import test_ko_interest_statement_regression as fixture
from s3_concept_discovery import process,approve,approved_missing_facts

facts,html,filing,gaap=fixture.data.__wrapped__()
target=[f for f in facts if f.name in ("interest_expense","operating_income")]
data=json.loads((ex/"s3-question-coverage-integration/live/KO.json").read_text(encoding="utf8"))
structured=fixture.load_prototype()
good,diagnostics,pending=process(html,21344,target,structured,filing["source_url"],data)
assert len([f for f in good if f.name=="interest_expense"])==0
ko=[r for r in pending if r["candidate_concept"]=="us-gaap:InterestExpenseNonoperating"]
assert {r["period_end"]:r["value"] for r in ko}=={"2024-12-31":"1656000000","2025-12-31":"1654000000"}
assert all(r["status"]=="pending_approval" and r["anchor"].endswith(("#f-143","#f-144")) for r in ko)
assert all(r["checks"]["accounting_equivalence"]=="requires human review" for r in ko)
assert {r["category"] for r in diagnostics}=={"concept_mismatch"}
# A reviewer decision is a test fixture, not an actual approval.
approved=approve([dict(r) for r in pending],ko[0]["candidate_id"],"TEST REVIEWER","test fixture only","approved")
approved=approve(approved,ko[1]["candidate_id"],"TEST REVIEWER","test fixture only","approved")
good2,_,_=process(html,21344,target,structured,filing["source_url"],data,approved)
assert len([f for f in good2 if f.name=="interest_expense"])==2
from financial_analysis_agent.tools.signal_details import screen_with_details
report=screen_with_details(good2,"KO",2024,2025)
statuses={r["name"]:r["status"] for r in report["signals"]}
assert statuses["low_interest_coverage"]==statuses["interest_coverage_deterioration"]=="not_triggered"
periods={"2024-12-31":{"fiscal_year":2024},"2025-12-31":{"fiscal_year":2025}}
extra,issues=approved_missing_facts(approved,[],data,"KO",21344,filing["accession"],
                                  filing["filing_date"],periods,filing["source_url"])
assert not issues and len(extra)==2
assert all(f.concept=="us-gaap:InterestExpenseNonoperating" for f in extra)
conflicting=[dict(r) for r in approved]
duplicate=dict(conflicting[0])
duplicate["candidate_concept"]="us-gaap:SomeOtherConcept"
conflicting.append(duplicate)
extras,issues=approved_missing_facts(conflicting,[],data,"KO",21344,filing["accession"],
                                    filing["filing_date"],periods,filing["source_url"])
assert len(extras)==1 and issues[0]["category"]=="multiple_candidate_conflict"
rejected=approve([dict(r) for r in pending],ko[0]["candidate_id"],"TEST REVIEWER","test fixture only","rejected")
good3,_,_=process(html,21344,target,structured,filing["source_url"],data,rejected)
assert len([f for f in good3 if f.name=="interest_expense"])==0
# Same numeric match in another metric remains unapproved.
fake=replace(next(f for f in target if f.name=="interest_expense"),name="operating_income")
good4,_,_=process(html,21344,[fake],structured,filing["source_url"],data,approved)
assert not good4
# A changed value cannot use an approval bound to a different fact.
changed=replace(next(f for f in target if f.name=="interest_expense"),value=123)
good5,_,_=process(html,21344,[changed],structured,filing["source_url"],data,approved)
assert not good5
# Conflicting approved concepts with different amounts must stop, even if the
# first candidate passes verification.
conflict=[dict(r) for r in approved]
item=next(f for f in target if f.name=="interest_expense")
for record in conflict:
    if record["period_end"]==item.period_end:
        record["value"]=str(int(item.value)+1)
with patch("s3_reconciliation.validate_facts",side_effect=lambda html,cik,facts,structured,url: (facts,[])):
    good6,issues,_=process(html,21344,[item],structured,filing["source_url"],data,conflict)
assert not good6 and issues[0]["category"]=="multiple_candidate_conflict"
print("2 pending candidates; test-only approval, rejection, metric and value safeguards passed",flush=True)
