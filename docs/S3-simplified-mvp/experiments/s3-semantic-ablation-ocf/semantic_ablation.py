import json,hashlib
from pathlib import Path
import numpy as np
root=Path.cwd();ex=root/'docs/S3-simplified-mvp/experiments';cache=root/'notebooks/agent_development/sbux_2025_embeddings.npz'
stage=json.loads((ex/'s3-stage4-hybrid-pilot/result.json').read_text(encoding='utf8'))
rank=json.loads((ex/'bc33-current-ranking/full-ranking.json').read_text(encoding='utf8'))
with np.load(cache,allow_pickle=False) as z: rows=json.loads(z['passages'].item())
sha=hashlib.sha256(cache.read_bytes()).hexdigest();assert sha==stage['cache_sha256']
by={p['id']:p for p in rows}
original=[]
for x in rank:
 p=by[x['id']]
 if not p.get('table_id'):
  original.append({'rank':len(original)+1,'global_rank':x['rank'],'evidence_id':x['id'],'score':x['score'],'text':p['text'],'source_url':p['source_url']})
  if len(original)==10:break
requirement=[]
for i,x in enumerate(stage['semantic'][:10],1):
 requirement.append({'rank':i,'evidence_id':x['evidence_id'],'score':x['score'],'text':x['content'],'source_url':x['source_url']})
# RRF-like interleave by per-list ordinal, original first on ties; no score comparison.
combined=[];lookup={}
for i in range(10):
 for route,items in [('original_question',original),('requirement_r2',requirement)]:
  x=items[i];eid=x['evidence_id']
  if eid not in lookup:
   entry={'evidence_id':eid,'text':x['text'],'source_url':x['source_url'],'matches':[]};lookup[eid]=entry;combined.append(entry)
  lookup[eid]['matches'].append({'query':route,'rank':x['rank'],'score':x['score']})
structured=stage['structured']['Q_OCF_001']
assert len(structured)==1
hybrid=[{'final_rank':1,'evidence_id':structured[0]['evidence_id'],'route':'structured','text':structured[0]['content']}]
hybrid += [{'final_rank':i+2,'evidence_id':x['evidence_id'],'route':'semantic','text':x['text'],'matches':x['matches']} for i,x in enumerate(combined[:14])]
out={'cache_sha256':sha,'company':'SBUX','filing_date':'2025-11-14','accession':'0000829224-25-000114','embedding_model':stage['embedding_model'],'original_query':'How did management explain the change in operating cash flow during the period?','requirement_query':stage['semantic_query'],'method':'Original uses saved full ranking filtered to paragraphs; requirement uses saved paragraph ranking. Merge by alternating list positions, original first, deduplicate by Evidence ID; one structured candidate followed by first 14 combined. No reranking.','original_top10':original,'requirement_top10':requirement,'combined':combined,'hybrid15':hybrid,'new_embedding_calls':0,'new_llm_calls':0}
dest=ex/'s3-semantic-ablation-ocf';dest.mkdir(exist_ok=True)
(dest/'result.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
print('ORIGINAL',[(x['rank'],x['evidence_id'].split('-')[-1],round(x['score'],4)) for x in original])
print('REQUIREMENT',[(x['rank'],x['evidence_id'].split('-')[-1],round(x['score'],4)) for x in requirement])
print('COMBINED',len(combined),[x['evidence_id'].split('-')[-1] for x in combined])
print('HYBRID',[(x['final_rank'],x['evidence_id'].split('-')[-1]) for x in hybrid])
