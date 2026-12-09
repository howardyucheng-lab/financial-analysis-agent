import json,os,sys,hashlib
from pathlib import Path
import numpy as np
from bs4 import BeautifulSoup
from textwrap import wrap
from dotenv import load_dotenv
from openai import OpenAI
from financial_analysis_agent.agent.evidence import rank_passages,deduplicate_ranked
root=Path(sys.argv[1]); source=Path(sys.argv[2]); out=Path(sys.argv[3]); out.mkdir(exist_ok=True)
exp=root/'docs/S3-simplified-mvp/experiments'
base=json.loads((exp/'s3-stage6c-integration/regression.json').read_text(encoding='utf8'))['cases']
bank=json.loads((exp.parent/'question-bank-s3-draft.json').read_text(encoding='utf8'))['questions']
qids=list(base['SBUX'])
stage=exp/'s3-retrieval-comparison-11q-2026-12-02'
with np.load(stage/'query-embeddings.npz',allow_pickle=False) as z: queries={q:z[q] for q in qids if q in z.files}
with np.load(exp/'s3-stage5b-controlled/query-vectors.npz',allow_pickle=False) as z: queries['Q_OCF_001']=z['Q_OCF_001_original']
load_dotenv(root/'.env')
client=OpenAI(max_retries=0,timeout=45)
for ticker,cases in base.items():
 path=out/(ticker+'-retrieval.json')
 if path.exists():continue
 verified={r['evidence_id']:r for c in cases.values() for r in c['verified_evidence']}
 filing=next(iter(verified.values()))
 if ticker=='SBUX':
  with np.load(root/'notebooks/agent_development/sbux_2025_embeddings.npz',allow_pickle=False) as z:
   passages=json.loads(z['passages'].item()); vectors=z['vectors']
  calls=tokens=0
 else:
  passages=[]
  soup=BeautifulSoup((source/(ticker+'.html')).read_text(encoding='utf8'),'html.parser')
  blocks=[]
  for node in soup.find_all(['p','div']):
   if node.find_parent(['table','ix:header','ix:hidden','script','style']) or node.find(['p','div','table']):continue
   text=' '.join(node.get_text().split())
   if text:blocks.append(text)
  for n,text in enumerate(blocks,1):
   parts=wrap(text,width=1800,break_on_hyphens=False)
   for i,part in enumerate(parts,1):
    suffix=f'-part{i:02d}' if len(parts)>1 else ''
    passages.append({'id':f"{filing['accession']}-p{n:04d}{suffix}",'text':part})
  # Exact table rows available in the experiment snapshot are shared by both rankings.
  passages.extend({'id':eid,'table_id':eid.rsplit('-',1)[0],
                   'text':r['label']+' | '+ ' | '.join(f'{end}: {f["usd"]} USD' for end,f in r['values'].items())}
                  for eid,r in verified.items())
  for p in passages:
   p.update({k:filing[k] for k in ('ticker','accession','source_url','filing_date')})
  vec=[];calls=tokens=0
  for i in range(0,len(passages),128):
   resp=client.embeddings.create(model='text-embedding-3-small',input=[p['text'] for p in passages[i:i+128]])
   calls+=1;tokens+=resp.usage.total_tokens
   vec.extend(v.embedding for v in sorted(resp.data,key=lambda v:v.index))
  vectors=np.asarray(vec,dtype=np.float32)
  np.savez_compressed(out/(ticker+'-vectors.npz'),vectors=vectors,passages=json.dumps(passages),model='text-embedding-3-small')
 result={}
 for q in qids:
  ordered=deduplicate_ranked(rank_passages(passages,vectors,queries[q],top_k=len(passages)),top_k=len(passages))
  result[q]={'question':bank[q]['question'],'requirements':bank[q]['required_evidence'],
             'baseline':[r['passage'] for r in ordered[:15]],
             'semantic':[r['passage'] for r in ordered if not r['passage'].get('table_id')][:30]}
 path.write_text(json.dumps({'questions':result,'embedding_calls':calls,'embedding_tokens':tokens,
                             'passages':len(passages),'source_sha256':hashlib.sha256((source/(ticker+'.html')).read_bytes()).hexdigest()},indent=2),encoding='utf8')
 print(ticker,len(passages),calls,tokens,flush=True)
