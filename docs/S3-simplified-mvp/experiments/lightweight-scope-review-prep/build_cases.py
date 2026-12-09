"""Freeze existing evidence for human review; never call a model."""
import json,hashlib
from pathlib import Path
root=Path.home()/'Desktop/financial-analysis-agent'
base=root/'docs/S3-simplified-mvp/experiments'
out=Path('scope-review-prep');out.mkdir(exist_ok=True)
load=lambda p:json.loads(p.read_text(encoding='utf8'))
offline=load(base/'bc44-cat-scope-diagnosis/scope-offline.json')
apple=load(base/'stage6c-evidence-scope/comparison.json')['authorization']
msft=load(base/'stage6c-router-holdout/fixtures.json')
cases=[]
for key,caseid,expect in [('cat','CAT-OCF','p0342 mismatch; p0323 aligned'),('starbucks','SBUX-INV','cash-flow basis does not directly establish ending inventory'),('ko','KO-CA','FY2024-only evidence excluded for FY2025')]:
 v=offline[key];links=v['mini']['parsed']['links'];sources=[]
 for link in links:
  n=link['evidence_index']
  if type(n) is int and 1<=n<=len(v['candidates']):
   s=v['candidates'][n-1];sources.append({'evidence_id':s['id'],'text':s['text'],'section_path':s.get('section_path',[]),'source_url':s.get('source_url'),'mini_link':link})
 cases.append({'case_id':caseid,'question':v['mini_input']['question'],'target_scope':'consolidated','sources':sources,'proposed_expected':expect,'reference_status':'provisional_human_review_required','origin':str(base/'bc44-cat-scope-diagnosis/scope-offline.json'),'basis_period_controls':'preserve existing behavior'})
sp=next(iter(apple['authorized_spans'].items()))
cases.append({'case_id':'AAPL-REV-PARTIAL','question':apple['scope'],'target_scope':'consolidated','sources':[{'evidence_id':sp[0],'text':sp[1]['span'],'section_path':None,'source_url':'https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/aapl-20250927.htm','mini_link':sp[1]}],'proposed_expected':'partial: Americas only; no company-wide causal attribution','reference_status':'provisional_human_review_required','origin':str(base/'stage6c-evidence-scope/comparison.json'),'limitation':'saved authorized span, not complete original chunk; section_path not established'})
for key in ('MSFT-REV','MSFT-REV-segment-only'):
 v=msft[key]
 cases.append({'case_id':key,'question':v['req'],'target_scope':'consolidated','sources':[{'evidence_id':s['id'],'text':s['text'],'source_url':s['source_url'],'section_path':None} for s in v['sources']],'proposed_expected':v['reference'],'reference_status':'provisional_human_review_required','origin':str(base/'stage6c-router-holdout/fixtures.json'),'limitation':'used in earlier router experiments; not established independent Scope holdout; source context and section_path need verification'})
payload={'cases':cases,'sha256_sources':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [base/'bc44-cat-scope-diagnosis/scope-offline.json',base/'stage6c-evidence-scope/comparison.json',base/'stage6c-router-holdout/fixtures.json']}}
(out/'scope-review-cases.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf8')
for c in cases:print(c['case_id'],'candidates',len(c['sources']),'provisional expected',c['proposed_expected'])
