import json,time,hashlib,platform
from pathlib import Path
import torch,transformers
from transformers import AutoTokenizer,AutoModelForSequenceClassification
p=Path('stage5b-input.json');data=json.loads(p.read_text(encoding='utf8'))
rev='233902d25c440f23af6f7d6e94d2946bac0bee0a';snap=Path.home()/'.cache/huggingface/hub/models--cross-encoder--ms-marco-MiniLM-L-6-v2/snapshots'/rev
h=hashlib.sha256((snap/'model.safetensors').read_bytes()).hexdigest();assert h=='821d1aa69520101d6e0737f78a042ae25b19e5cb9160701909d10434f4aeb0ae'
tok=AutoTokenizer.from_pretrained(str(snap),local_files_only=True);mod=AutoModelForSequenceClassification.from_pretrained(str(snap),local_files_only=True).to('cpu').eval()
res={'cache_sha256':data['cache_sha256'],'embedding_model':data['embedding_model'],'cross_encoder_model':'cross-encoder/ms-marco-MiniLM-L-6-v2','revision':rev,'weights_sha256':h,'device':'cpu','versions':{'torch':torch.__version__,'transformers':transformers.__version__,'python':platform.python_version()},'api_usage':{'embedding_successful_calls':1,'tokens':data['usage']['total_tokens'],'additional_failed_save_call':1,'failed_save_call_tokens':'unknown','llm_calls':0},'questions':{}}
for q,c in data['questions'].items():
 candidates=c['candidates'];scores={'A':c['cosine']['original'],'C':c['cosine']['requirement']};times={}
 for key,query in [('B',c['original_query']),('D',c['requirement_query'])]:
  pairs=tok([query]*len(candidates),[x['text'] for x in candidates],padding=True,truncation=True,return_tensors='pt')
  t=time.perf_counter()
  with torch.inference_mode(): scores[key]=mod(**pairs).logits.reshape(-1).tolist()
  times[key]=time.perf_counter()-t
 groups={}
 for k in ['A','B','C','D']:
  order=sorted(range(len(candidates)),key=lambda i:(-scores[k][i],i))
  groups[k]=[{'rank':j+1,'evidence_id':candidates[i]['id'],'score':scores[k][i]} for j,i in enumerate(order)]
 res['questions'][q]={'original_query':c['original_query'],'requirement_query':c['requirement_query'],'candidate_source':c['candidate_source'],'candidate_count':len(candidates),'candidates':candidates,'groups':groups,'inference_seconds':times}
Path('stage5b-result.json').write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf8')
for q,c in res['questions'].items():
 print(q,'times',c['inference_seconds'])
 for suffix in ({'Q_OCF_001':['p0487'],'Q_REV_001':['p0407'],'Q_OPM_001':['p0399'],'Q_INV_001':['p0648','p0487']}[q]):
  print(suffix,{k:next((x['rank'] for x in v if x['evidence_id'].endswith('-'+suffix)),None) for k,v in c['groups'].items()})
