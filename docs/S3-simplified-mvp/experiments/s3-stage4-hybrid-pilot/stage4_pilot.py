import json, hashlib, time, re, os
from pathlib import Path
import numpy as np
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from openai import OpenAI
from financial_analysis_agent.agent.evidence import rank_passages, deduplicate_ranked

root=Path.cwd(); ex=root/'docs/S3-simplified-mvp/experiments'
dest=ex/'s3-stage4-hybrid-pilot';dest.mkdir(exist_ok=True)
qb=json.loads((root/'docs/S3-simplified-mvp/question-bank-s3-draft.json').read_text(encoding='utf8'))['questions']
stage=json.loads((ex/'s3-retrieval-comparison-11q-2026-12-02/retrieval-comparison.json').read_text(encoding='utf8'))
cache=root/'notebooks/agent_development/sbux_2025_embeddings.npz'
sha=hashlib.sha256(cache.read_bytes()).hexdigest()
assert sha==stage['scope']['cache_sha256']
with np.load(cache,allow_pickle=False) as z:
 rows=json.loads(z['passages'].item()); vectors=z['vectors']; model=z['model'].item()
assert len(rows)==1185 and all(p.get('ticker')=='SBUX' and p.get('accession')=='0000829224-25-000114' and p.get('filing_date')=='2025-11-14' for p in rows)
by={p['id']:p for p in rows}
html=(Path.home()/'Downloads/sbux-20250928.html').read_text(encoding='utf8');soup=BeautifulSoup(html,'html.parser')
contexts={}
for c in soup.find_all('xbrli:context'):
 if not c.find(['xbrldi:explicitmember','xbrldi:typedmember']):
  end=c.find('xbrli:instant') or c.find('xbrli:enddate')
  start=c.find('xbrli:startdate')
  if c.get('id') and end:contexts[c['id']]={'end':end.get_text(strip=True),'start':start.get_text(strip=True) if start else None}
table_lookup={}
for idx,t in enumerate(soup.find_all('table'),1):
 tableid='0000829224-25-000114-t%04d'%idx
 for ri,tr in enumerate(t.find_all('tr'),1):
  eid=tableid+'-r%03d'%ri
  if eid not in by:continue
  cells=tr.find_all(['td','th'],recursive=False)
  label=' '.join(cells[0].stripped_strings) if cells else ''
  facts=[{'concept':x.get('name'),'context':contexts.get(x.get('contextref')),'unitref':x.get('unitref'),'scale':x.get('scale')} for x in tr.find_all('ix:nonfraction')]
  table_lookup[eid]={'label':label,'facts':facts,'table_index':idx,'row_index':ri}
# Infer section boundaries from actual source table headings and subtotal rows.
sections={}
for idx,t in enumerate(soup.find_all('table'),1):
 state=None
 for ri,tr in enumerate(t.find_all('tr'),1):
  cells=tr.find_all(['td','th'],recursive=False)
  label=' '.join(cells[0].stripped_strings).strip() if cells else ''
  key=label.lower().rstrip(':')
  if key in ('current assets','current liabilities'):
   state=key.replace(' ','_')
  eid='0000829224-25-000114-t%04d-r%03d'%(idx,ri)
  if eid in by and state:sections[eid]=state
  if key in ('total current assets','total current liabilities'):state=None
# Question and requirement routing is determined by description and topic, not answer IDs.
routes={
 'Q_OCF_001':{'R1':'structured_cash_flow','R2':'semantic_explanation'},
 'Q_CA_001':{'R1':'structured_current_assets','R2':'metadata_balance_sheet'},
 'Q_CL_001':{'R1':'structured_current_liabilities','R2':'metadata_balance_sheet'}}
semantic_query=qb['Q_OCF_001']['required_evidence'][1]['description']
load_dotenv(root/'.env',override=False);client=OpenAI(timeout=60,max_retries=0)
t=time.perf_counter();emb=client.embeddings.create(model=model,input=semantic_query);lat=time.perf_counter()-t
qvec=np.array(emb.data[0].embedding)
paragraph_indices=[i for i,p in enumerate(rows) if not p.get('table_id')]
paragraphs=[rows[i] for i in paragraph_indices]
ranked=deduplicate_ranked(rank_passages(paragraphs,vectors[paragraph_indices],qvec,top_k=len(paragraphs)),top_k=len(paragraphs))
semantic=[{'evidence_id':x['passage']['id'],'route':'semantic_explanation','target_requirement':'R2','score':float(x['score']),'content':x['passage']['text'],'source_url':x['passage']['source_url'],'filing_date':x['passage']['filing_date'],'limit':'semantic similarity is not evidence support'} for x in ranked[:15]]
# Structured rows are discovered from statement/section and XBRL concepts.
structured={}
for q in routes:
 candidates=[]
 for eid,raw in table_lookup.items():
  p=by[eid]; facts=raw['facts']; concepts={f['concept'] for f in facts}
  validperiods={f['context']['end'] for f in facts if f['context']}
  if not {'2025-09-28','2024-09-29'}<=validperiods:continue
  if q=='Q_OCF_001':
   matches='us-gaap:NetCashProvidedByUsedInOperatingActivities' in concepts and p.get('table_title')=='CONSOLIDATED STATEMENTS OF CASH FLOWS'
  else:
   matches=p.get('table_title')=='CONSOLIDATED BALANCE SHEETS' and sections.get(eid)==('current_assets' if q=='Q_CA_001' else 'current_liabilities')
  if not matches:continue
  candidates.append({'evidence_id':eid,'route':'structured','target_requirement':'R1','content':p['text'],'row_label':raw['label'],'source_section':sections.get(eid),'concepts':sorted(x for x in concepts if x),'periods':sorted(validperiods),'facts':facts,'unit':p.get('unit'),'source_url':p['source_url'],'match_basis':'original HTML row and iXBRL contexts; section bounded by original subtotal' if q!='Q_OCF_001' else 'iXBRL concept and consolidated cash flow statement','limitation':'row-level matching is candidate generation; financial support requires independent review'})
 structured[q]=candidates
out={'cache_sha256':sha,'embedding_model':model,'semantic_query':semantic_query,'embedding_calls':1,'embedding_usage':emb.usage.model_dump(),'embedding_seconds':round(lat,3),'routing':routes,'structured':structured,'semantic':semantic,'questions':{},'limitations':['raw HTML section boundary rule relies on explicit current subtotal and is not validated across other filings','flow period start not preserved in cached row; use original iXBRL context','semantic table footnote fallback is not implemented in this preliminary run']}
for q in routes:
 a=stage['questions'][q]['strategies']['A']; a_ids=[x['evidence_id'] for x in a]
 selected=[]; trace={}
 def add(eid,route,req):
  if eid not in trace:trace[eid]={'evidence_id':eid,'routes':[],'target_requirements':[]};selected.append(eid)
  if route not in trace[eid]['routes']:trace[eid]['routes'].append(route)
  if req not in trace[eid]['target_requirements']:trace[eid]['target_requirements'].append(req)
 for c in structured[q]:add(c['evidence_id'],'structured','R1')
 if q=='Q_OCF_001':
  for c in semantic[:5]:add(c['evidence_id'],'semantic_explanation','R2')
 else:
  for c in structured[q]:add(c['evidence_id'],'metadata_balance_sheet','R2')
 pre=len(selected)
 for eid in a_ids:
  if len(selected)>=15:break
  add(eid,'global_fill','unassigned')
 out['questions'][q]={'a15':a_ids,'structured_count':len(structured[q]),'reserved_before_limit':pre,'capacity_conflict':pre>15,'hybrid15':[trace[eid] for eid in selected[:15]],'excluded_due_to_capacity':[trace[eid] for eid in selected[15:]],'added_vs_A':[eid for eid in selected[:15] if eid not in a_ids],'lost_vs_A':[eid for eid in a_ids if eid not in selected[:15]]}
(dest/'result.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'embedding_usage':out['embedding_usage'],'questions':out['questions'],'semantic_top':[(x['evidence_id'],x['score']) for x in semantic[:5]]},ensure_ascii=True))
