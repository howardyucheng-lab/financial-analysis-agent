"""Run the original Final Answer once on the saved synthetic BC-48 payload."""
import json,sqlite3,sys,time
from pathlib import Path
from unittest.mock import patch
import httpx
from dotenv import load_dotenv
from bc48_replay import m
root=Path.home()/'Desktop/financial-analysis-agent';sys.path.insert(0,str(root/'scripts'))
from s3_acceptance_budget import Ledger,gated_send

def main():
 load_dotenv(root/'.env');saved=json.loads(Path('bc48-check/live-mini.json').read_text(encoding='utf8'))
 payload=saved['instrumentation'].get('final_answer_payload_captured')
 if not payload:raise SystemExit('No captured Final Answer payload; no API call')
 ledger_path=Path('s3-formal-run/budget.sqlite')
 with sqlite3.connect(ledger_path) as db:
  total=db.execute('select coalesce(sum(coalesce(charged,reserved)),0) from calls').fetchone()[0]
  previous=db.execute("select coalesce(sum(coalesce(charged,reserved)),0) from calls where stage in ('bc48-mini-controlled','bc48-final-controlled')").fetchone()[0]
 ledger=Ledger(ledger_path,limit=min(1_000_000_000,total-previous+80_000_000))
 class Client(httpx.Client):
  def send(self,request,**kw):return gated_send(httpx.Client.send,ledger,'bc48-final-controlled',self,request,**kw)
 record={};start=time.perf_counter();output=Path('bc48-check/live-final.json')
 try:
  original=m.ChatOpenAI
  with Client(timeout=90,follow_redirects=False) as transport:
   with patch.object(m,'ChatOpenAI',lambda **kw:original(http_client=transport,**kw)):
    answer=m.invoke(m.MINI,'none',2600,m.EvidenceAnswer,m.FINAL,payload,record)
  parsed=m.EvidenceAnswer.model_validate(answer)
  metrics={x['metric_id']:x['evidence_ids'] for x in payload['financial_context']}
  for claim in parsed.claims:claim.evidence_ids=list(dict.fromkeys(x for i in claim.evidence_ids for x in metrics.get(i,[i])))
  m.check_citation_ids(parsed,payload['evidence'])
  result={'case_type':'synthetic passage; real original Final Answer call','record':record,'answer':parsed.model_dump(),'elapsed_seconds':time.perf_counter()-start}
 except BaseException as e:result={'case_type':'synthetic','error':type(e).__name__+': '+str(e),'record':record}
 output.write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str),encoding='utf8')
 print(json.dumps({'error':result.get('error'),'answer':result.get('answer'),'usage':record.get('usage')},ensure_ascii=False),flush=True)
if __name__=='__main__':main()
