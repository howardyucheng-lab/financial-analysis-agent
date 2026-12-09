"""Frozen-input Sol B-arm runner; requires explicit approval hash and budget gate."""
import argparse,hashlib,json,sys,time
from pathlib import Path
from typing import Literal
from pydantic import BaseModel
from dotenv import load_dotenv
from openai import OpenAI
import httpx
from round_budget import round_ledger
root=Path.home()/'Desktop/financial-analysis-agent';sys.path.insert(0,str(root/'scripts'))
from s3_acceptance_budget import gated_send,BudgetStop

class ScopeItem(BaseModel):
 candidate_id:str
 scope_alignment:Literal['aligned','partial','mismatch','unknown']
 source_quote:str
 reasoning:str
 support_limitation:str
class ScopeResult(BaseModel):
 items:list[ScopeItem]

PROMPT=('Review only the financial reporting scope of each proposed evidence passage against the question. '
 'Use the supplied passage, section path and context, not external knowledge. Return one item per candidate_id. '
 'Use aligned for matching scope, partial for an explicit narrower contribution, mismatch for a conflicting scope, '
 'and unknown when the supplied information cannot establish scope. Do not convert accounting-basis or period problems '
 'into scope mismatch. Never treat scope alignment as proof the evidence fully answers the question. '
 'Quote verbatim from the candidate passage and preserve limitations.')

def checked(result,candidates):
 byid={c['candidate_id']:c for c in candidates};seen=set();out=[]
 for row in result:
  cid=row['candidate_id'];source=byid.get(cid)
  valid=bool(source and cid not in seen and row['source_quote'] and row['source_quote'] in source['text'] and source.get('source_url'))
  seen.add(cid);out.append({'candidate_id':cid,'evidence_id':source['evidence_id'] if source else None,'source_url':source.get('source_url') if source else None,'valid_quote_and_source':valid,'result':row,'status':'unverified_semantics' if valid else 'unknown_invalid_source'})
 return {'items':out,'missing_candidate_ids':sorted(set(byid)-seen)}

def main():
 p=argparse.ArgumentParser();p.add_argument('--approved-input-sha256',required=True);p.add_argument('--output',type=Path,required=True);args=p.parse_args()
 base=Path(__file__).parent;f=base/'scope-review-frozen-inputs-v2.json';data=f.read_bytes()
 actual=hashlib.sha256(data).hexdigest()
 if args.approved_input_sha256!=actual:raise SystemExit('Approval hash mismatch; no API call.')
 cases=json.loads(data);load_dotenv(root/'.env')
 ledger,info=round_ledger(Path.home()/'Documents/ChatGPT/職業規劃/s3-formal-run/budget.sqlite')
 args.output.mkdir(parents=True,exist_ok=False)
 (args.output/'budget-start.json').write_text(json.dumps(info,indent=2),encoding='utf8')
 class Client(httpx.Client):
  def send(self,request,**kw):return gated_send(httpx.Client.send,ledger,'limited-scope-review',self,request,**kw)
 client=OpenAI(http_client=Client(timeout=100),max_retries=0)
 for case in cases:
  target=args.output/(case['case_id']+'.json'); start=time.perf_counter()
  payload={k:case[k] for k in ('question','target_scope','comparison_period','context','candidates')}
  record={'input':payload,'input_sha256':actual,'model':'gpt-6.2-sol','effort':'medium','prompt':PROMPT}
  try:
   r=client.beta.chat.completions.parse(model='gpt-6.2-sol',reasoning_effort='medium',max_completion_tokens=1200,
      response_format=ScopeResult,messages=[{'role':'system','content':PROMPT},{'role':'user','content':json.dumps(payload,ensure_ascii=False)}])
   record['raw']=r.model_dump(mode='json');record['checked']=checked([x.model_dump() for x in r.choices[0].message.parsed.items],case['candidates'])
  except BaseException as e:
   record['error']={'type':type(e).__name__,'message':str(e)}
  record['elapsed_seconds']=time.perf_counter()-start
  target.write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf8')
  if 'error' in record:print(case['case_id'],'stopped',record['error']);break
  print(case['case_id'],'complete',flush=True)
if __name__=='__main__':main()
