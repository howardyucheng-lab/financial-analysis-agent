import json,hashlib
from pathlib import Path
import numpy as np
from dotenv import load_dotenv
from openai import OpenAI
r=Path.cwd();exp=r/'docs/S3-simplified-mvp/experiments';bank=json.loads((r/'docs/S3-simplified-mvp/question-bank-s3-draft.json').read_text(encoding='utf8'))['questions']
d=json.loads((exp/'s3-retrieval-comparison-11q-2026-12-02/retrieval-comparison.json').read_text(encoding='utf8'))
ab=json.loads((exp/'s3-semantic-ablation-ocf/result.json').read_text(encoding='utf8'))
cache=r/'notebooks/agent_development/sbux_2025_embeddings.npz';sha=hashlib.sha256(cache.read_bytes()).hexdigest();assert sha==d['scope']['cache_sha256']==ab['cache_sha256']
with np.load(cache,allow_pickle=False) as z: ps=json.loads(z['passages'].item());vec=z['vectors'];model=z['model'].item()
saved=np.load(exp/'s3-retrieval-comparison-11q-2026-12-02/query-embeddings.npz',allow_pickle=False)
qs=['Q_OCF_001','Q_REV_001','Q_OPM_001','Q_INV_001']
texts=[bank['Q_OCF_001']['question']]+[next(x['description'] for x in bank[q]['required_evidence'] if x['requirement_id']=='R2') for q in qs]
load_dotenv(r/'.env',override=False);resp=OpenAI(timeout=60,max_retries=0).embeddings.create(model=model,input=texts)
arr=[np.asarray(x.embedding,dtype=np.float32) for x in sorted(resp.data,key=lambda a:a.index)]
qvectors={'Q_OCF_001':{'original':arr[0]}}
for q in qs[1:]:qvectors[q]={'original':saved[q]}
for q,v in zip(qs,arr[1:]):qvectors[q]['requirement']=v
lookup={p['id']:i for i,p in enumerate(ps)};out={'cache_sha256':sha,'embedding_model':model,'embedding_calls':1,'usage':resp.usage.model_dump(),'questions':{}}
for q in qs:
 ids=[x['evidence_id'] for x in ab['combined']] if q=='Q_OCF_001' else [x['evidence_id'] for x in d['questions'][q]['strategies']['A']]
 assert len(set(ids))==len(ids)
 indexes=[lookup[x] for x in ids]; matrix=np.asarray(vec[indexes],dtype=float);p=[ps[i] for i in indexes]
 cos={}
 for name,v in qvectors[q].items():
  v=np.asarray(v,dtype=float);scores=(matrix@v)/(np.linalg.norm(matrix,axis=1)*np.linalg.norm(v));cos[name]=[float(x) for x in scores]
 out['questions'][q]={'original_query':bank[q]['question'],'requirement_query':next(x['description'] for x in bank[q]['required_evidence'] if x['requirement_id']=='R2'),'candidate_source':'saved dual-query 14 paragraph pool' if q=='Q_OCF_001' else 'Stage 1 A15','candidates':p,'cosine':cos}
dest=Path.home()/'Documents/ChatGPT'/chr(0x8077).join([]) if False else Path.home()/'Documents/ChatGPT'/(''.join(map(chr,[0x8077,0x696d,0x898f,0x5283])))/'stage5b-input.json'
dest.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
np.savez_compressed(dest.with_name('stage5b-query-vectors.npz'),**{q+'_'+k:v for q,vs in qvectors.items() for k,v in vs.items()})
print(json.dumps({'calls':1,'usage':resp.usage.model_dump(),'model':model,'candidates':{q:len(out['questions'][q]['candidates']) for q in qs}},ensure_ascii=True))
