"""One real Mini evaluator call on a synthetic BC-48 passage; Final Answer is intercepted."""
import json,sqlite3,sys,time
from pathlib import Path
from unittest.mock import patch
from dotenv import load_dotenv
import httpx
from bc48_replay import run,AMBIGUOUS,m
root=Path.home()/'Desktop/financial-analysis-agent';sys.path.insert(0,str(root/'scripts'))
from s3_acceptance_budget import Ledger,gated_send,BudgetStop

def main():
 load_dotenv(root/'.env')
 ledger_path=Path('s3-formal-run/budget.sqlite')
 with sqlite3.connect(ledger_path) as db: baseline=db.execute('select coalesce(sum(coalesce(charged,reserved)),0) from calls').fetchone()[0]
 ledger=Ledger(ledger_path,limit=min(1_000_000_000,baseline+80_000_000))
 class Client(httpx.Client):
  def send(self,request,**kw):return gated_send(httpx.Client.send,ledger,'bc48-mini-controlled',self,request,**kw)
 original_invoke=m.invoke;original_chat=m.ChatOpenAI;extra={};start=time.perf_counter()
 try:
  with Client(timeout=90,follow_redirects=False) as transport:
   def capture(model,effort,budget,output,prompt,payload,record):
    if output is m.EvidenceAnswer:
     extra['final_answer_payload_captured']=payload
     extra['final_answer_model_called']=False
     return {'claims':[],'open_questions':[]}
    return original_invoke(model,effort,budget,output,prompt,payload,record)
   with patch.object(m,'ChatOpenAI',lambda **kw:original_chat(http_client=transport,**kw)):
    rec=run(AMBIGUOUS,known_scope=False,invoke=capture)
  result={'case_type':'synthetic_passage; real Mini and existing router, synthetic Final Answer stub',
          'record':rec,'instrumentation':extra,'elapsed_seconds':time.perf_counter()-start}
 except BaseException as e:
  result={'case_type':'synthetic','error':type(e).__name__+': '+str(e),'elapsed_seconds':time.perf_counter()-start}
 Path('bc48-check/live-mini.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str),encoding='utf8')
 print('saved', 'error='+result['error'] if 'error' in result else 'scope='+str(rec.get('scope_authorization'))+' final_input='+str('final_input' in rec),flush=True)
if __name__=='__main__':main()
