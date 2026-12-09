import json,os,sys,time
from pathlib import Path
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
root=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=True)
ex=root/'docs/S3-simplified-mvp/experiments'
sys.path.insert(0,str(root/'scripts'))
from run_s3_full_selected_batch import indexed_classification
from financial_analysis_agent.agent.experiments.s3_requirements import validate_and_register_requirements
bank=json.loads((ex.parent/'question-bank-s3-draft.json').read_text(encoding='utf8'))['questions']
labels=json.loads((ex/'r2-ranking-second-review/result.json').read_text(encoding='utf8'))['cases']
load_dotenv(root/'.env')
model=ChatOpenAI(model=os.getenv('OPENAI_MODEL') or 'gpt-5.4-mini',reasoning_effort='none',max_tokens=2600,max_retries=0,timeout=60,use_responses_api=False)
cases=[('SBUX','OCF'),('SBUX','REV'),('SBUX','OPM'),('WMT','OCF'),('WMT','REV')]
for ticker,topic in cases:
 q='Q_'+topic+'_001'; data=json.loads((ex/'s3-stage6c-integration/e2e'/(ticker+'-ranked.json')).read_text(encoding='utf8'))['questions'][q]
 assert len(data['semantic'])==len(data['reranked'])==30
 assert {x['id'] for x in data['semantic']}=={x['id'] for x in data['reranked']}
 for arm,rank in [('embedding','semantic'),('cross_encoder','reranked')]:
  path=out/(ticker+'-'+topic+'-'+arm+'.json')
  if path.exists():continue
  rows=data[rank][:15];payload={'question':bank[q]['question'],'required_evidence':bank[q]['required_evidence'],'passages':[{'id':x['id'],'text':x['text']} for x in rows]}
  diagnostic={};start=time.perf_counter()
  try:
   _,evaluations=indexed_classification(model,payload,2600,diagnostic.update)
   reg=validate_and_register_requirements(payload['required_evidence'],evaluations,{x['id'] for x in rows})
   mapped={x['id']:x['reviewed_label'] for x in labels[ticker+'-'+topic]['records']}
   r2=next(x for x in evaluations if x['requirement_id']=='R2')
   result={'status':'completed','registry':reg,'r2':r2,'cited_provisional_labels':{i:mapped.get(i,'unknown') for i in r2['evidence_ids']},
           'selected_ids':[x['id'] for x in rows],'diagnostics':diagnostic,'seconds':time.perf_counter()-start}
  except Exception as e:
   result={'status':'error','error':str(e),'diagnostics':diagnostic,'seconds':time.perf_counter()-start}
  path.write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str),encoding='utf8')
  print(ticker,topic,arm,result['status'],flush=True)
