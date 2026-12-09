import json, os, sys, time
from pathlib import Path
from typing import Literal
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel
import httpx

root=Path.home()/'Desktop/financial-analysis-agent'
sys.path.insert(0,str(root/'scripts'))
from s3_acceptance_budget import Ledger,gated_send

class Scope(BaseModel):
    scope_name: str
    scope_type: Literal['consolidated','non_consolidated','not_financial_scope','unknown']
    included_entities: list[str]
    excluded_entities: list[str]
    source_quote: str
    source_location: str
    reasoning: str
class Result(BaseModel):
    definitions: list[Scope]

class MeteredClient(httpx.Client):
    def send(self,request,**kwargs):
        return gated_send(httpx.Client.send,ledger,'hybrid-scope-sol-medium',self,request,**kwargs)

load_dotenv(root/'.env')
ledger=Ledger('s3-formal-run/budget.sqlite')
client=OpenAI(http_client=MeteredClient(timeout=180),max_retries=0)
data=json.loads(Path('scope-hybrid-experiment/candidates.json').read_text(encoding='utf8'))
prompt=('Examine each supplied candidate definition independently, returning exactly one record per candidate. '
 'Identify only financial reporting scope explicitly defined by the source, not the topic, transaction, or operating metric. '
 'Use only text supplied; never infer excluded or included entities. Unknown is allowed. '
 'Use exact source_location and a verbatim contiguous quote, including qualifications needed to verify the result. '
 'For non-financial definitions use not_financial_scope. Distinguish company-wide consolidated statements from components. '
 'Include a concise reason, and empty lists if entities are not expressly stated.')
for company in ('CAT','AAPL','WMT'):
    p=Path('scope-hybrid-experiment')/(company+'-sol-response.json')
    if p.exists():
        previous=json.loads(p.read_text(encoding='utf8'))
        if 'error' not in previous: continue
        p.rename(p.with_name(company+'-sol-connection-error.json'))
    rows=data[company]['candidates']
    start=time.perf_counter()
    try:
        result=client.beta.chat.completions.parse(model='gpt-6.2-sol',reasoning_effort='medium',max_completion_tokens=12000,
          messages=[{'role':'system','content':prompt},{'role':'user','content':json.dumps(rows,ensure_ascii=False)}],response_format=Result)
        raw=result.model_dump(mode='json')
        raw['elapsed_seconds']=time.perf_counter()-start
        p.write_text(json.dumps(raw,ensure_ascii=False,indent=2),encoding='utf8')
        print(company,'success',len(result.choices[0].message.parsed.definitions),'usage',result.usage,flush=True)
    except BaseException as e:
        p.write_text(json.dumps({'error':type(e).__name__,'message':str(e),'elapsed_seconds':time.perf_counter()-start},indent=2),encoding='utf8')
        print(company,'error',type(e).__name__,str(e),flush=True)
        if isinstance(e,KeyboardInterrupt) or type(e).__name__=='BudgetStop': break
