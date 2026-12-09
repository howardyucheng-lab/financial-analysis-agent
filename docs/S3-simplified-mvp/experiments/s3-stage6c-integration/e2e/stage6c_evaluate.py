import json,os,sys,time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from financial_analysis_agent.agent.experiments.s3_requirements import validate_and_register_requirements
from financial_analysis_agent.agent.experiments.s3_summary import build_final_summary

root=Path(sys.argv[1]); p=Path(sys.argv[2]); exp=root/'docs/S3-simplified-mvp/experiments'
sys.path[:0]=[str(root/'scripts'),str(exp/'s3-stage6c-integration')]
from run_s3_full_selected_batch import indexed_classification
from stage6c_adapter import merge, numeric_summary

load_dotenv(root/'.env')
settings=dict(model=os.getenv('OPENAI_MODEL') or 'gpt-5.4-mini',reasoning_effort='none',
              max_tokens=2600,max_retries=0,timeout=60,use_responses_api=False)
data=json.loads((exp/'s3-stage6c-integration/regression.json').read_text(encoding='utf8'))['cases']
known={'Q_OCF_001':'p0487','Q_REV_001':'p0407','Q_OPM_001':'p0399'}
def evaluate(job):
 ticker,qid,route,c=job
 output=p/f'{ticker}-{qid}-{route}.json'
 if output.exists():return
 structured=data[ticker][qid]['verified_evidence']
 byid={r['id']:r for r in c['baseline']+c['reranked']}
 if route=='integration':
  for r in structured:
   byid[r['evidence_id']]={'id':r['evidence_id'],'source_url':r['source_url'],
     'text':f"{r['statement']} | {r['section'] or ''} | {r['label']} | "+
            ' | '.join(f"{end}: {v['usd']} USD" for end,v in r['values'].items())}
  selected=merge(structured,[r['id'] for r in c['reranked']])['selected']
 else:
  selected=[r['id'] for r in c['baseline']]
 payload={'question':c['question'],'required_evidence':c['requirements'],
          'passages':[{'id':eid,'text':byid[eid]['text']} for eid in selected]}
 diagnostics={}
 start=time.perf_counter()
 result={'selected':selected,'r1_verified_rows_retained':[r['evidence_id'] for r in structured if r['evidence_id'] in selected],
         'r1_verified_rows_missing':[r['evidence_id'] for r in structured if r['evidence_id'] not in selected]}
 try:
  _, evaluations=indexed_classification(ChatOpenAI(**settings),payload,2600,diagnostics.update)
  registry=validate_and_register_requirements(c['requirements'],evaluations,set(selected))
  r2=next(r for r in evaluations if r['requirement_id']=='R2')
  # Only prior source-reviewed Starbucks passages can authorize a management quotation.
  reviewed=[eid for eid in r2['evidence_ids'] if ticker=='SBUX' and qid in known and eid.endswith('-'+known[qid])]
  explanations=[{'evidence_id':eid,'source_url':byid[eid]['source_url'],'text':byid[eid]['text']}
                for eid in reviewed] if r2['status']=='supported' else []
  gaps=list(registry['unconfirmed'])
  if not explanations and qid not in {'Q_CA_001','Q_CL_001'}:
   gaps.append('Management explanation awaits independent citation review.')
  if qid in {'Q_CA_001','Q_CL_001'} and route=='baseline':
   gaps.append('Baseline reporting context awaits independent review.')
  if route=='integration':
   metrics=data[ticker][qid]['numeric_summary_only']['items']
   disclosures=[dict(byid[eid],evidence_id=eid) for eid in selected]
   result['final_answer']=build_final_summary(metrics,explanations,disclosures,gaps)
  result.update(registry=registry,r2_source_review='Prior-reviewed excerpt' if explanations else 'Unresolved',status='Partial')
 except Exception as exc:
  result.update(status='Failed',error=f'{type(exc).__name__}: {exc}')
 result.update(seconds=time.perf_counter()-start,diagnostics=diagnostics)
 output.write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str),encoding='utf8')
 print(ticker,qid,route,result['status'],flush=True)

jobs=[]
for f in sorted(p.glob('*-ranked.json')):
 ticker=f.name.split('-')[0]
 for q,c in json.loads(f.read_text(encoding='utf8'))['questions'].items():
  jobs.extend((ticker,q,a,c) for a in ['baseline','integration'])
with ThreadPoolExecutor(max_workers=4) as pool:
 list(pool.map(evaluate,jobs))
