import json,sys,time
from pathlib import Path
from typing import Literal
import httpx
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel
from scope_flow_v3 import validate
root=Path.home()/'Desktop/financial-analysis-agent';sys.path.insert(0,str(root/'scripts'))
from s3_acceptance_budget import Ledger,gated_send
base=Path('scope-hybrid-experiment');load_dotenv(root/'.env');ledger=Ledger('s3-formal-run/budget.sqlite')
class Client(httpx.Client):
 def send(self,request,**kw):return gated_send(httpx.Client.send,ledger,'scope-candidate-id-live',self,request,**kw)
class Row(BaseModel):
 scope_name:str
 scope_type:Literal['consolidated','non_consolidated','not_financial_scope','unknown']
 included_entities:list[str]
 excluded_entities:list[str]
 source_quote:str
 candidate_id:str
 reasoning:str
class Result(BaseModel):definitions:list[Row]
flow=json.loads((base/'scope-flow-v3-replay.json').read_text(encoding='utf8'))['batch']
req=[r for r in flow['requests'] if r['scope_name']=='Financial Products']
ids={i for r in req for i in r['candidate_ids']};pool=[r for r in flow['candidate_map'] if r['candidate_id'] in ids]
payload={'requests':req,'candidates':[{'candidate_id':r['candidate_id'],'text':r['text']} for r in pool]}
(base/'candidate-id-live-input.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf8')
client=OpenAI(http_client=Client(timeout=90),max_retries=0);start=time.perf_counter();out=base/'candidate-id-live-response.json'
try:
 r=client.beta.chat.completions.parse(model='gpt-6.2-sol',reasoning_effort='medium',max_completion_tokens=1500,response_format=Result,
  messages=[{'role':'system','content':'Use only supplied candidates. Return exact candidate_id, verbatim source_quote, and unknown when unclear. Never infer scope from external knowledge.'},{'role':'user','content':json.dumps(payload,ensure_ascii=False)}])
 raw=r.model_dump(mode='json');raw['elapsed_seconds']=time.perf_counter()-start;out.write_text(json.dumps(raw,ensure_ascii=False,indent=2),encoding='utf8')
 validation=[validate(x.model_dump(),pool,'0000018230-26-000008') for x in r.choices[0].message.parsed.definitions]
 (base/'candidate-id-live-validation.json').write_text(json.dumps(validation,ensure_ascii=False,indent=2),encoding='utf8')
 print('usage',r.usage,'finish',r.choices[0].finish_reason,'validation',json.dumps(validation,ensure_ascii=False)[:1400])
except BaseException as e:
 if not out.exists():out.write_text(json.dumps({'error':type(e).__name__,'message':str(e)}),encoding='utf8')
 print('error',type(e).__name__,str(e))
