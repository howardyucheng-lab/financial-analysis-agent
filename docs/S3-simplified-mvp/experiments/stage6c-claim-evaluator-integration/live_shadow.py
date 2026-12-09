import json, os, sys, time, re, ast
from pathlib import Path
import numpy as np
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from evaluator import evaluate
from claim_guard import validate_claim, aggregate
from financial_analysis_agent.agent.experiments.s3_requirements import validate_and_register_requirements

root=Path.home()/'Desktop/financial-analysis-agent'
ex=root/'docs/S3-simplified-mvp/experiments'
sys.path.insert(0,str(root/'scripts'))
from run_s3_full_selected_batch import indexed_classification
from financial_analysis_agent.agent.evidence import check_citation_ids

oldpath=ex/'s3-stage6c-integration/final/stage6c_final.py'
tree=ast.parse(oldpath.read_text(encoding='utf8'))
ns={'re':re};exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='compatibility'],type_ignores=[]),str(oldpath),'exec'),ns)
old=ns['compatibility']
def get(cache,suffix):
    with np.load(cache,allow_pickle=False) as z:rows=json.loads(z['passages'].item())
    return next(r for r in rows if r['id'].endswith('-'+suffix))
bank=json.loads((ex.parent/'question-bank-s3-draft.json').read_text(encoding='utf8'))['questions']['Q_INV_001']
s=ex/'s3-stage6c-integration'
nums=json.loads((s/'regression.json').read_text(encoding='utf8'))['cases']
cases=[('walmart_working_capital','WMT','2025-01-31',get(s/'e2e/WMT-vectors.npz','p0443'),False),
       ('starbucks_cash_flow','SBUX','2025-09-28',get(root/'notebooks/agent_development/sbux_2025_embeddings.npz','p0487'),False),
       ('starbucks_policy','SBUX','2025-09-28',get(root/'notebooks/agent_development/sbux_2025_embeddings.npz','p0648'),False),
       ('fictional_direct','DEMO','2025-12-31',{'id':'demo-1','ticker':'DEMO','text':'Ending inventory increased during 2025 because the company opened new stores.','source_url':'https://example.test/filing','locator':'simulated paragraph'},True)]
load_dotenv(root/'.env')
model=ChatOpenAI(model=os.getenv('OPENAI_MODEL') or 'gpt-5.4-mini',reasoning_effort='none',max_tokens=2600,max_retries=0,timeout=60,use_responses_api=False)
out=Path(__file__).parent
total=0
for name,ticker,period,row,fiction in cases:
    q=bank['question'];req=bank['required_evidence']
    metrics=[] if fiction else nums[ticker]['Q_INV_001']['numeric_summary_only']['items']
    payload={'question':q,'required_evidence':req,'passages':[{'id':row['id'],'text':row['text']}],
             'verified_python_metrics':metrics}
    record={'case':name,'fictional':fiction,'full_input':payload,'source':row}
    start=time.perf_counter();diagnostic={}
    try:
        _,a=indexed_classification(model,payload,2600,diagnostic.update)
        record['A']={'raw_evaluation':a,'diagnostic':diagnostic,
                     'keyword_guard_result':old(req[1]['description'],row['text'])}
    except Exception as err:
        record['A']={'error':f'{type(err).__name__}: {err}','diagnostic':diagnostic}
    record['A']['seconds']=time.perf_counter()-start
    record['A']['usage']=(diagnostic.get('usage') or {})
    try:
        start=time.perf_counter()
        b=evaluate(model,payload)
        record['B']={'response':b,'seconds':time.perf_counter()-start,'usage':b.get('usage') or {}}
        sources={row['id']:{'company':ticker,'filing_period':period,'source_url':row['source_url'],
                            'locator':row.get('locator') or 'saved passage','text':row['text']}}
        target={'company':ticker,'period':period,'target_account':'inventory','accounting_basis':'ending_balance'}
        validations=[validate_claim(x,sources,target) for x in b.get('claims',[])]
        record['B']['validations']=validations
        record['B']['aggregation']=aggregate(validations)
        if b.get('parsed'):
            evaluations=[]
            for item in b['parsed']['requirement_evaluations']:
                ids=[]
                for index in item['evidence_indices']:
                    if index<1 or index>len(payload['passages']):raise ValueError('invalid evidence index')
                    ids.append(payload['passages'][index-1]['id'])
                evaluations.append({**item,'evidence_ids':ids})
                evaluations[-1].pop('evidence_indices')
            # Keep model's original assessment separate from independent python constraints.
            record['B']['registry']=validate_and_register_requirements(req,evaluations,{row['id']},
                [{'requirement_id':'R2','status':record['B']['aggregation']['status'],
                  'reason':'Claim validation requires independent source and semantic review.'}])
    except Exception as err:
        record['B']={'error':f'{type(err).__name__}: {err}'}
    for arm in ['A','B']:total+=record[arm].get('usage',{}).get('total_tokens',0)
    (out/(name+'.json')).write_text(json.dumps(record,ensure_ascii=False,indent=2,default=str),encoding='utf8')
    print(name,json.dumps({'A':record['A'].get('keyword_guard_result'),'B':record['B'].get('aggregation'),
                          'Ausage':record['A'].get('usage'),'Busage':record['B'].get('usage'),
                          'error':record['B'].get('error')},ensure_ascii=True),flush=True)
print('TOTAL_TOKENS',total,flush=True)
