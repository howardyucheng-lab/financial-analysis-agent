import json,time,hashlib,platform
from pathlib import Path
import numpy as np
import torch,transformers
from transformers import AutoTokenizer,AutoModelForSequenceClassification
root=Path.home()/'Desktop/financial-analysis-agent';e=root/'docs/S3-simplified-mvp/experiments'
d=json.loads((e/'s3-retrieval-comparison-11q-2026-12-02/retrieval-comparison.json').read_text(encoding='utf8'))
bank=json.loads((root/'docs/S3-simplified-mvp/question-bank-s3-draft.json').read_text(encoding='utf8'))['questions']
with np.load(root/'notebooks/agent_development/sbux_2025_embeddings.npz',allow_pickle=False) as z:rows=json.loads(z['passages'].item())
by={p['id']:p for p in rows}
revision='233902d25c440f23af6f7d6e94d2946bac0bee0a';snap=Path.home()/'.cache/huggingface/hub/models--cross-encoder--ms-marco-MiniLM-L-6-v2/snapshots'/revision
tok=AutoTokenizer.from_pretrained(str(snap),local_files_only=True);model=AutoModelForSequenceClassification.from_pretrained(str(snap),local_files_only=True).to('cpu').eval()
res={'model':'cross-encoder/ms-marco-MiniLM-L-6-v2','revision':revision,'weights_sha256':hashlib.sha256((snap/'model.safetensors').read_bytes()).hexdigest(),'versions':{'torch':torch.__version__,'transformers':transformers.__version__,'python':platform.python_version()},'device':'cpu','candidate_basis':'A15 original question embedding; same candidates for reranking using R2 description. Query differs between retrieval and reranking.','cases':{}}
for q,target in [('Q_REV_001','p0407'),('Q_OPM_001','p0399'),('Q_INV_001',None)]:
 query=next(x['description'] for x in bank[q]['required_evidence'] if x['requirement_id']=='R2')
 candidates=d['questions'][q]['strategies']['A']
 pairs=tok([query]*len(candidates),[by[x['evidence_id']]['text'] for x in candidates],padding=True,truncation=True,return_tensors='pt')
 runs=[];times=[]
 for i in range(2):
  t=time.perf_counter()
  with torch.inference_mode():scores=model(**pairs).logits.reshape(-1).tolist()
  times.append(time.perf_counter()-t);runs.append(scores)
 order=sorted(range(len(scores)),key=lambda i:(-runs[0][i],i))
 ranked=[{'rank':j+1,'baseline_rank':i+1,'id':candidates[i]['evidence_id'],'score':runs[0][i],'type':candidates[i]['evidence_type'],'text':by[candidates[i]['evidence_id']]['text']} for j,i in enumerate(order)]
 known=next((x for x in ranked if target and x['id'].endswith('-'+target)),None)
 res['cases'][q]={'requirement_query':query,'representative_evidence':target,'known_evidence_rank_before':known['baseline_rank'] if known else None,'known_evidence_rank_after':known['rank'] if known else None,'inference_seconds':times,'max_score_difference':max(abs(a-b) for a,b in zip(*runs)),'ranking':ranked}
Path('stage5-expanded-result.json').write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({q:{k:v for k,v in c.items() if k!='ranking'} for q,c in res['cases'].items()}))
for q,c in res['cases'].items(): print(q,[(x['rank'],x['baseline_rank'],x['id'].split('-')[-1],round(x['score'],2)) for x in c['ranking']])
