import json,os,sys,time
from pathlib import Path
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from evaluator import evaluate
root=Path.home()/'Desktop/financial-analysis-agent'
casepath=root/'docs/S3-simplified-mvp/experiments/stage6c-claim-evaluator-integration'
load_dotenv(root/'.env')
model=ChatOpenAI(model=os.getenv('OPENAI_MODEL') or 'gpt-5.4-mini',reasoning_effort='none',max_tokens=2600,max_retries=0,timeout=60,use_responses_api=False)
for name in ['walmart_working_capital','starbucks_cash_flow','starbucks_policy']:
    old=json.loads((casepath/(name+'.json')).read_text(encoding='utf8'))
    start=time.perf_counter()
    try:
        new=evaluate(model,old['full_input'])
        result={'case':name,'A':old['A'],'B':new,'B_seconds':time.perf_counter()-start,'input':old['full_input'],'source':old['source']}
    except Exception as e:
        result={'case':name,'A':old['A'],'error':f'{type(e).__name__}: {e}','input':old['full_input'],'source':old['source']}
    Path(__file__).with_name(name+'.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str),encoding='utf8')
    print(name,json.dumps(result.get('B',{}).get('parsed'),ensure_ascii=True),flush=True)
