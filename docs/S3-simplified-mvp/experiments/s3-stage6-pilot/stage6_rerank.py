import json,time,hashlib
from pathlib import Path
import torch
from transformers import AutoTokenizer,AutoModelForSequenceClassification
root=Path.home()/'Desktop/financial-analysis-agent';out=root/'docs/S3-simplified-mvp/experiments/s3-stage6-pilot'
d=json.loads((out/'prepared.json').read_text(encoding='utf8'))
rev='233902d25c440f23af6f7d6e94d2946bac0bee0a';snap=Path.home()/'.cache/huggingface/hub/models--cross-encoder--ms-marco-MiniLM-L-6-v2/snapshots'/rev
assert hashlib.sha256((snap/'model.safetensors').read_bytes()).hexdigest()=='821d1aa69520101d6e0737f78a042ae25b19e5cb9160701909d10434f4aeb0ae'
tokenizer=AutoTokenizer.from_pretrained(str(snap),local_files_only=True);model=AutoModelForSequenceClassification.from_pretrained(str(snap),local_files_only=True).eval()
for q,x in d['questions'].items():
 p=tokenizer([x['question']]*len(x['semantic_candidates']),[a['text'] for a in x['semantic_candidates']],padding=True,truncation=True,return_tensors='pt')
 start=time.perf_counter()
 with torch.inference_mode():s=model(**p).logits.reshape(-1).tolist()
 order=sorted(range(len(s)),key=lambda i:(-s[i],i))
 x['reranker_seconds']=time.perf_counter()-start
 x['semantic_reranked']=[{'id':x['semantic_candidates'][i]['id'],'cross_encoder_score':s[i],'original_cosine':x['semantic_candidates'][i]['cosine'],'original_rank':i+1} for i in order]
 # Preserve prototype candidates; no verified claim. Fill from reranked semantic pool.
 selected=list(dict.fromkeys(x['structured_candidates']))
 x['capacity_conflict']=len(selected)>15
 for row in x['semantic_reranked']:
  if len(selected)>=15:break
  if row['id'] not in selected:selected.append(row['id'])
 x['selected']=selected[:15]
(out/'reranked.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8')
print({q:{'structured':len(x['structured_candidates']),'selected':len(x['selected']),'latency':round(x['reranker_seconds'],3),'p0487':any(y.endswith('-p0487') for y in x['selected'])} for q,x in d['questions'].items()})
