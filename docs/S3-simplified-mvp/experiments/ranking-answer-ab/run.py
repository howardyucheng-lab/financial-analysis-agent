import json,os,sys,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from financial_analysis_agent.agent.evidence import EvidenceAnswer,check_citation_ids
from financial_analysis_agent.agent.experiments.s3_requirements import validate_and_register_requirements
root=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=True)
exp=root/'docs/S3-simplified-mvp/experiments';stage=exp/'s3-stage6c-integration'
sys.path.insert(0,str(root/'scripts'))
from run_s3_full_selected_batch import indexed_classification
from run_investigation import EVIDENCE_PROMPT
load_dotenv(root/'.env');modelname=os.getenv('OPENAI_MODEL') or 'gpt-5.4-mini'
reg=json.loads((stage/'regression.json').read_text(encoding='utf8'))['cases']
jobs=[]
for ticker,topic in [('SBUX','OCF'),('WMT','REV')]:
 qid=f'Q_{topic}_001';data=json.loads((stage/'e2e'/f'{ticker}-ranked.json').read_text(encoding='utf8'))['questions'][qid]
 ids=[x['id'] for x in data['semantic']]
 assert len(ids)==30 and len(set(ids))==30 and set(ids)=={x['id'] for x in data['reranked']}
 for arm in ['semantic','reranked']:
  for rep in [1,2]:jobs.append((ticker,qid,arm,rep,data))
def run(job):
 ticker,qid,arm,rep,data=job;name=f'{ticker}-{qid}-{arm}-{rep}.json';path=out/name
 if path.exists():return
 started=time.perf_counter();case=reg[ticker][qid];structured=case['verified_evidence']
 byid={x['id']:x for x in data['semantic']}
 selected=[];evidence=[]
 for row in structured:
  eid=row['evidence_id']
  if eid in selected:continue
  assert row['status']=='Verified'
  selected.append(eid)
  text=' | '.join([row['statement'],row['section'] or '',row['label']]+[f'{end}: {v["usd"]} USD; {v["period_type"]}; citation={v["citation"]}' for end,v in row['values'].items()])
  evidence.append({'id':eid,'text':text,'source_url':row['source_url']})
 for row in data[arm]:
  if len(selected)>=15:break
  if row['id'] in selected:continue
  selected.append(row['id']);evidence.append({'id':row['id'],'text':row['text'],'source_url':row['source_url']})
 assert len(selected)==15 and len(set(selected))==15
 metrics=case['numeric_summary_only']['items']
 payload={'question':data['question'],'required_evidence':data['requirements'],'passages':evidence,'verified_python_metrics':metrics}
 diagnostic={};result={'ticker':ticker,'question_id':qid,'arm':arm,'repeat':rep,'selected_ids':selected,'payload':payload}
 try:
  model=ChatOpenAI(model=modelname,reasoning_effort='none',max_tokens=2600,max_retries=0,timeout=75,use_responses_api=False)
  _,evaluations=indexed_classification(model,payload,2600,diagnostic.update)
  registry=validate_and_register_requirements(data['requirements'],evaluations,set(selected))
  result.update(evaluation=evaluations,registry=registry)
  final_payload={'question':data['question'],'evidence':evidence,'financial_context':metrics,'question_sufficiency':registry}
  response=model.with_structured_output(EvidenceAnswer,method='json_schema',strict=True,include_raw=True).invoke([('system',EVIDENCE_PROMPT+'\nPreserve the Python-verified metrics and all gaps. Cite only supplied passage IDs, never metric IDs.'),('human',json.dumps(final_payload,ensure_ascii=False))])
  result['final_usage']=response['raw'].usage_metadata
  result['raw_answer']=response['raw'].content
  if response['parsed'] is None:raise ValueError(str(response['parsing_error']))
  check_citation_ids(response['parsed'],evidence)
  result['answer']=response['parsed'].model_dump();result['status']='completed'
 except Exception as exc:result.update(status='error',error=f'{type(exc).__name__}: {exc}')
 result.update(evaluation_diagnostics=diagnostic,seconds=time.perf_counter()-started)
 path.write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str),encoding='utf8')
 print(name,result['status'],result.get('error',''),flush=True)
with ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(run,jobs))
