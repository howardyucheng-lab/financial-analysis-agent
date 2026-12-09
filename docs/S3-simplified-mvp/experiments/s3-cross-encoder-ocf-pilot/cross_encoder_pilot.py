import json,time,platform,hashlib
from pathlib import Path
import torch,transformers
from transformers import AutoTokenizer,AutoModelForSequenceClassification
src=Path.home()/'Desktop/financial-analysis-agent/docs/S3-simplified-mvp/experiments/s3-semantic-ablation-ocf/result.json'
d=json.loads(src.read_text(encoding='utf8')); c=d['combined']; q=d['requirement_query']
assert len(c)==14
name='cross-encoder/ms-marco-MiniLM-L-6-v2'
start=time.perf_counter()
tokenizer=AutoTokenizer.from_pretrained(name)
model=AutoModelForSequenceClassification.from_pretrained(name).to('cpu').eval()
load=time.perf_counter()-start
pairs=tokenizer([q]*len(c),[x['text'] for x in c],padding=True,truncation=True,return_tensors='pt')
times=[];runs=[]
for _ in range(2):
 t=time.perf_counter()
 with torch.inference_mode(): scores=model(**pairs).logits.reshape(-1).tolist()
 times.append(time.perf_counter()-t);runs.append(scores)
order=sorted(range(len(c)),key=lambda i:(-runs[0][i],i))
result={'model':name,'model_commit':getattr(model.config,'_commit_hash',None),'torch':torch.__version__,'transformers':transformers.__version__,'python':platform.python_version(),'device':'cpu','query':q,'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'load_seconds':load,'inference_seconds':times,'max_score_difference':max(abs(a-b) for a,b in zip(*runs)),'ranking':[{'rank':j+1,'previous_rank':i+1,'evidence_id':c[i]['evidence_id'],'score':runs[0][i],'text':c[i]['text']} for j,i in enumerate(order)]}
out=Path.cwd()/'cross-encoder-result.json';out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({k:v for k,v in result.items() if k!='ranking'},ensure_ascii=True));print([(x['rank'],x['previous_rank'],x['evidence_id'].split('-')[-1],round(x['score'],4)) for x in result['ranking']])
