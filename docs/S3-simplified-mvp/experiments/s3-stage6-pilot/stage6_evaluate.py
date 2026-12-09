import json,os,sys,time
from pathlib import Path
import numpy as np
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
root=Path.cwd();out=root/'docs/S3-simplified-mvp/experiments/s3-stage6-pilot'
sys.path.insert(0,str(root/'scripts'))
from run_s3_full_selected_batch import indexed_classification
from financial_analysis_agent.agent.experiments.s3_requirements import validate_and_register_requirements
d=json.loads((out/'reranked.json').read_text(encoding='utf8'))
with np.load(root/'notebooks/agent_development/sbux_2025_embeddings.npz',allow_pickle=False) as z: rows=json.loads(z['passages'].item())
by={p['id']:p for p in rows};load_dotenv(root/'.env',override=False)
model=ChatOpenAI(model=os.getenv('OPENAI_MODEL') or 'gpt-5.4-mini',reasoning_effort='none',max_tokens=2600,max_retries=0,timeout=60,use_responses_api=False)
results={}
for q,x in d['questions'].items():
 payload={'question':x['question'],'required_evidence':x['requirements'],'passages':[{'id':eid,'text':by[eid]['text']} for eid in x['selected']]}
 def save(obj): (out/(q+'-evaluation.json')).write_text(json.dumps(obj,ensure_ascii=False,indent=2,default=str),encoding='utf8')
 start=time.perf_counter()
 try:
  reviews,evaluations=indexed_classification(model,payload,2600,save)
  registry=validate_and_register_requirements(x['requirements'],evaluations,set(x['selected']))
  results[q]={'status':'completed','evaluations':evaluations,'registry':registry,'seconds':time.perf_counter()-start}
 except Exception as exc:
  results[q]={'status':'error','error':type(exc).__name__+': '+str(exc),'seconds':time.perf_counter()-start}
 (out/'evaluation-summary.json').write_text(json.dumps(results,ensure_ascii=False,indent=2,default=str),encoding='utf8')
 print(q,results[q]['status'],flush=True)
