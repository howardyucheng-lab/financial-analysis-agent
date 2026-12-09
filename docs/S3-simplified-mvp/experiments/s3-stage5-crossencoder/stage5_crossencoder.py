import json,time,hashlib,platform
from pathlib import Path
import torch,transformers
from transformers import AutoTokenizer,AutoModelForSequenceClassification
root=Path.home()/'Desktop/financial-analysis-agent'; exp=root/'docs/S3-simplified-mvp/experiments'
ab=json.loads((exp/'s3-semantic-ablation-ocf/result.json').read_text(encoding='utf8'))
bc=json.loads((exp/'s3-retrieval-bc/result.json').read_text(encoding='utf8'))
r2=next(x for x in bc['questions']['Q_INT_001']['B']['queries'] if x['requirement_id']=='R2')
cases={'Q_OCF_001_R2':{'query':ab['requirement_query'],'candidates':[{'id':x['evidence_id'],'text':x['text']} for x in ab['combined']],'target':'0000829224-25-000114-p0487','baseline':'saved dual-query interleaving, not a single embedding ranking'},'Q_INT_001_R2':{'query':r2['query'],'candidates':[{'id':x['passage']['id'],'text':x['passage']['text'],'score':x['score']} for x in r2['top15']],'target':'0000829224-25-000114-p0424','baseline':'saved requirement-aligned embedding ranking'}}
revision='233902d25c440f23af6f7d6e94d2946bac0bee0a'
snapshot=Path.home()/'.cache/huggingface/hub/models--cross-encoder--ms-marco-MiniLM-L-6-v2/snapshots'/revision
files=sorted(p for p in snapshot.iterdir() if p.is_file())
hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
t=time.perf_counter();tok=AutoTokenizer.from_pretrained(str(snapshot),local_files_only=True);mod=AutoModelForSequenceClassification.from_pretrained(str(snapshot),local_files_only=True).to('cpu').eval();load=time.perf_counter()-t
out={'model':'cross-encoder/ms-marco-MiniLM-L-6-v2','revision':revision,'sha256':hashes,'versions':{'python':platform.python_version(),'torch':torch.__version__,'transformers':transformers.__version__},'device':'cpu','load_seconds':load,'cases':{}}
for q,c in cases.items():
 pairs=tok([c['query']]*len(c['candidates']),[x['text'] for x in c['candidates']],padding=True,truncation=True,return_tensors='pt')
 runs=[];times=[]
 for n in range(2):
  start=time.perf_counter()
  with torch.inference_mode(): vals=mod(**pairs).logits.reshape(-1).tolist()
  times.append(time.perf_counter()-start);runs.append(vals)
 order=sorted(range(len(vals)),key=lambda i:(-runs[0][i],i))
 rows=[{'rerank':j+1,'baseline_rank':i+1,'id':c['candidates'][i]['id'],'score':runs[0][i],'text':c['candidates'][i]['text']} for j,i in enumerate(order)]
 before=next((i+1 for i,x in enumerate(c['candidates']) if x['id']==c['target']),None)
 after=next((x['rerank'] for x in rows if x['id']==c['target']),None)
 out['cases'][q]={'query':c['query'],'baseline':c['baseline'],'candidate_count':len(rows),'target_id':c['target'],'target_before':before,'target_after':after,'target_known_evidence_recall_at_5_before':int(before is not None and before<=5),'target_known_evidence_recall_at_5_after':int(after is not None and after<=5),'target_known_evidence_recall_at_10_before':int(before is not None and before<=10),'target_known_evidence_recall_at_10_after':int(after is not None and after<=10),'inference_seconds':times,'max_score_difference':max(abs(a-b) for a,b in zip(*runs)),'ranking':rows,'note':'Other relevant evidence and precision/MRR are unknown without complete human judgments.'}
Path('stage5-crossencoder-result.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'revision':revision,'sha256':hashes,'load_seconds':load,'cases':{q:{k:v for k,v in x.items() if k!='ranking'} for q,x in out['cases'].items()}},ensure_ascii=True))
for q,x in out['cases'].items():print(q,[(r['rerank'],r['baseline_rank'],r['id'].split('-')[-1]) for r in x['ranking']])
