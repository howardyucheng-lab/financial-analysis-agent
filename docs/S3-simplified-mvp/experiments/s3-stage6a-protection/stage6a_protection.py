import json,hashlib,re
from pathlib import Path
import numpy as np
from bs4 import BeautifulSoup
from financial_analysis_agent.ingestion.filing_tables import extract_financial_tables
root=Path.cwd();ex=root/'docs/S3-simplified-mvp/experiments';previous=ex/'s3-stage6-pilot';out=ex/'s3-stage6a-protection';out.mkdir(exist_ok=True)
d=json.loads((previous/'reranked.json').read_text(encoding='utf8'));cache=root/'notebooks/agent_development/sbux_2025_embeddings.npz';sha=hashlib.sha256(cache.read_bytes()).hexdigest();assert d['cache_sha256']==sha
with np.load(cache,allow_pickle=False) as z:rows=json.loads(z['passages'].item())
by={p['id']:p for p in rows}; html=(Path.home()/'Downloads/sbux-20250928.html').read_text(encoding='utf8')
filing={'ticker':'SBUX','filing_date':'2025-11-14','accession':'0000829224-25-000114','source_url':'https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm'}
extracted,pending=extract_financial_tables(html,filing);raw={x['id']:x for x in extracted}
# Review-based expected roles are semantic requirements; lists are existing reviewed baseline references.
prefix='0000829224-25-000114-'
guards={'Q_OCF_001':['t0026-r024'],'Q_REV_001':[],'Q_OPM_001':[],'Q_INV_001':['t0025-r008'],'Q_CA_001':[f't0025-r{i:03d}' for i in range(5,11)],'Q_CL_001':[f't0025-r{i:03d}' for i in [22,23,24,26,27,29,30]]}
result={'cache_sha256':sha,'root_cause':'Q_INV structured_candidates was empty; semantic_candidates were filtered to paragraphs. Baseline inventory table row was never passed to merger, so loss occurred in candidate generation before deduplication and truncation.','questions':{}}
for q,x in d['questions'].items():
 candidates=list(dict.fromkeys(x['structured_candidates']+[prefix+s for s in guards[q] if prefix+s in x['baseline']]))
 verified=[];details=[]
 for eid in candidates:
  p=by.get(eid);s=raw.get(eid);issues=[]
  if not p or not s:issues.append('source_row_missing')
  else:
   if any(p.get(k)!=filing.get(k) for k in ['ticker','accession','filing_date','source_url']):issues.append('filing_mismatch')
   if p.get('row_label')!=s.get('row_label') or p.get('period_values')!=s.get('period_values') or p.get('unit')!=s.get('unit'):issues.append('source_row_values_or_unit_mismatch')
   if not {'2025-09-28','2024-09-29'}.issubset(set(p.get('period_values',{}))):issues.append('required_period_end_missing')
   if p.get('unit')!='USD millions':issues.append('unit_unconfirmed')
   if q in ['Q_INV_001','Q_CA_001','Q_CL_001'] and p.get('table_title')!='CONSOLIDATED BALANCE SHEETS':issues.append('statement_scope_mismatch')
   if q=='Q_OCF_001' and p.get('table_title')!='CONSOLIDATED STATEMENTS OF CASH FLOWS':issues.append('statement_scope_mismatch')
   # Full context, section boundaries and scaling have not been independently revalidated.
   issues.append('context_and_original_section_independent_validation_pending')
  human=eid in [prefix+s for s in guards[q]] and eid in x['baseline']
  state='Human-verified Baseline Evidence' if human else 'Prototype Candidate'
  details.append({'evidence_id':eid,'state':state,'checks':{'company_filing':p is not None and all(p.get(k)==filing.get(k) for k in ['ticker','accession','filing_date','source_url']),'parser_row_values_unit_match':bool(p and s and all(p.get(k)==s.get(k) for k in ['row_label','period_values','unit'])),'python_verified':False},'issues':issues})
  if human:verified.append(eid)
 protected=list(dict.fromkeys(verified));overflow=protected[15:];sel=protected[:15]
 for row in x['semantic_reranked']:
  if len(sel)>=15:break
  if row['id'] not in sel:sel.append(row['id'])
 result['questions'][q]={'candidate_assessment':details,'python_verified_evidence':[],'human_verified_baseline_evidence':verified,'prototype_candidates':[t['evidence_id'] for t in details if t['state']=='Prototype Candidate'],'unverified_candidates':[t['evidence_id'] for t in details if not t['checks']['python_verified']],'selected':sel,'overflow':overflow,'unmet_requirement':'Human-verified numeric evidence exceeds Top 15' if overflow else None,'stage6_selected':x['selected'],'known_target_regression':{'retained':[eid for eid in verified if eid in sel],'lost':[eid for eid in verified if eid not in sel]},'missing_verified_track':'No Python-verified structured evidence passed independent period, amount, unit and section validation.'}
(out/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
for q,x in result['questions'].items():print(q,'human',len(x['human_verified_baseline_evidence']),'protected',len(x['known_target_regression']['retained']),'lost',len(x['known_target_regression']['lost']),'overflow',len(x['overflow']))
