import json,sys,time
from pathlib import Path
import httpx
from dotenv import load_dotenv
from openai import OpenAI
from scope_on_demand_v2 import validate_response
root=Path.home()/'Desktop/financial-analysis-agent';sys.path.insert(0,str(root/'scripts'))
from s3_acceptance_budget import Ledger,gated_send
base=Path('scope-hybrid-experiment');load_dotenv(root/'.env')
ledger=Ledger('s3-formal-run/budget.sqlite')
class Client(httpx.Client):
 def send(self,request,**kwargs):return gated_send(httpx.Client.send,ledger,'scope-on-demand-live',self,request,**kwargs)
client=OpenAI(http_client=Client(timeout=90),max_retries=0)
request=json.loads((base/'scope-demand-request.json').read_text(encoding='utf8'))
request['max_completion_tokens']=1500
start=time.perf_counter();output=base/'scope-demand-live-response.json'
try:
 result=client.chat.completions.create(**request)
 raw=result.model_dump(mode='json');raw['elapsed_seconds']=time.perf_counter()-start
 output.write_text(json.dumps(raw,ensure_ascii=False,indent=2),encoding='utf8')
 parsed=json.loads(result.choices[0].message.content)
 index=json.loads((base/'scope-source-index-cat.json').read_text(encoding='utf8'))
 validations=[validate_response(x,index,'0000018230-26-000008') for x in parsed['definitions']]
 (base/'scope-demand-live-validation.json').write_text(json.dumps(validations,ensure_ascii=False,indent=2),encoding='utf8')
 print('usage',result.usage,'finish',result.choices[0].finish_reason,'validation',json.dumps(validations,ensure_ascii=False)[:1500])
except BaseException as e:
 if not output.exists():output.write_text(json.dumps({'error':type(e).__name__,'message':str(e)}),encoding='utf8')
 print('error',type(e).__name__,str(e))
