"""Approved fixed-question holdout runner with cached SEC inputs and bounded API."""
import argparse,hashlib,io,json,shutil,sys,traceback
from pathlib import Path
from unittest.mock import patch
import httpx
from holdout_budget import load_or_create_session,bounded_ledger
root=Path.home()/'Desktop/financial-analysis-agent';sys.path.insert(0,str(root/'scripts'))
import run_s3_mvp as mvp
from s3_acceptance_budget import gated_send,BudgetStop

SPECS={'PEP':{'cik':77476,'accession':'0000077476-26-000007','stem':'pep-20251227','filed':'2026-02-03','current':'2025-12-27','prior':'2024-12-28',
              'questions':['Q_REV_001','Q_OPI_001','Q_NET_001','Q_CA_001','Q_CL_001']},
       'JNJ':{'cik':200406,'accession':'0000200406-26-000016','stem':'jnj-20251228','filed':'2026-02-11','current':'2025-12-28','prior':'2024-12-29',
              'questions':['Q_REV_001','Q_OCF_001']}}

def screen_with_suspension(original,facts,ticker,prior,current):
    # Acceptance-only: no affected PEP interest amount enters signal computation.
    safe=[f for f in facts if not (ticker=='PEP' and f.name=='interest_expense')]
    return original(safe,ticker,prior,current)

def check_frozen_sources(company,base):
    records=json.loads((base/'sources/manifest.json').read_text(encoding='utf8'))
    old=json.loads((base/'sources/prior-manifest.json').read_text(encoding='utf8'))[company]
    for ext in ('html','json'):
        name=company+'.'+ext;data=(base/'sources'/name).read_bytes()
        if hashlib.sha256(data).hexdigest()!=records[name]['sha256']:raise ValueError('Current source hash mismatch: '+name)
    prior=(base/'sources'/(company+'-prior.html')).read_bytes()
    if hashlib.sha256(prior).hexdigest()!=old['sha256']:raise ValueError('Prior source hash mismatch')
    return records,old

def main():
    parser=argparse.ArgumentParser();parser.add_argument('company',choices=sorted(SPECS));parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--skip-completed-from',type=Path)
    args=parser.parse_args();base=Path('mvp-holdout-prep');spec=dict(SPECS[args.company])
    completed=[]
    if args.skip_completed_from:
        for qid in spec['questions']:
            p=args.skip_completed_from/(qid+'.json')
            if p.exists() and json.loads(p.read_text(encoding='utf8')).get('status')=='completed':completed.append(qid)
        spec['questions']=[q for q in spec['questions'] if q not in completed]
        if not spec['questions']:raise SystemExit('All selected questions already completed.')
    baseline=json.loads((base/'preflight-baseline.json').read_text(encoding='utf8'))
    for name,sha in baseline['code_sha256'].items():
        if hashlib.sha256((root/name).read_bytes()).hexdigest()!=sha:raise SystemExit('Frozen code changed: '+name)
    records,old=check_frozen_sources(args.company,base)
    ledger_path=Path('s3-formal-run/budget.sqlite');state=load_or_create_session(base/'acceptance-session.json',ledger_path)
    ledger=bounded_ledger(ledger_path,state)
    class MeteredClient(httpx.Client):
        def send(self,request,**kw):return gated_send(httpx.Client.send,ledger,'holdout-'+args.company,self,request,**kw)
    def local_fetch(parsed,out):
        for ext in ('html','json'):shutil.copyfile(base/'sources'/(args.company+'.'+ext),out/(args.company+'.'+ext))
        mvp.dump(out/'download.json',{'mode':'approved_cached_sec_input','sources':{k:v for k,v in records.items() if k.startswith(args.company+'.')}})
    def local_urlopen(request,timeout=40):
        url=request.full_url
        if 'data.sec.gov/submissions/' in url:
            f=old['filing']; recent={k:[f[k]] for k in ('form','reportDate','filingDate','accessionNumber','primaryDocument')}
            return io.BytesIO(json.dumps({'cik':spec['cik'],'filings':{'recent':recent}}).encode())
        if url==old['url']:return io.BytesIO((base/'sources'/(args.company+'-prior.html')).read_bytes())
        raise OSError('Unapproved SEC URL during cached acceptance')
    original_screen=mvp.screen_with_details; sdk=mvp.OpenAI; chat=mvp.ChatOpenAI
    argv=['run_s3_mvp.py','--ticker',args.company,'--cik',str(spec['cik']),'--accession',spec['accession'],
          '--stem',spec['stem'],'--filed',spec['filed'],'--current',spec['current'],'--prior',spec['prior'],
          '--output',str(args.output),'--questions',*spec['questions']]
    result={'company':args.company,'questions':spec['questions'],'source_mode':'frozen_cached_sec','selection_mode':'fixed_from_recorded_automatic' if args.company=='PEP' else 'fixed_control',
            'pep_interest_signal_suspension':args.company=='PEP','previously_completed':completed,'status':'starting'}
    try:
      with MeteredClient(timeout=90,follow_redirects=False) as transport:
       with patch.object(mvp,'fetch',local_fetch),patch.object(mvp,'urlopen',local_urlopen),patch.object(mvp,'OpenAI',lambda **kw:sdk(http_client=transport,**kw)),\
            patch.object(mvp,'ChatOpenAI',lambda **kw:chat(http_client=transport,**kw)),patch.object(mvp,'screen_with_details',lambda facts,t,p,c:screen_with_suspension(original_screen,facts,t,p,c)),patch.object(sys,'argv',argv):
        mvp.main()
      result['status']='completed'
    except BudgetStop as e:
      result.update(status='budget_stopped',reason=str(e))
    except BaseException as e:
      result.update(status='error',reason=type(e).__name__+': '+str(e),traceback=traceback.format_exc())
    finally:
      if args.output.exists():
       (args.output/'acceptance-suspension.json').write_text(json.dumps(result,indent=2),encoding='utf8')
       if not (args.output/'report.md').exists() and all((args.output/p).exists() for p in ('settings.json','structured.json','fiscal-metadata.json','selection.json')):
        try:mvp.generate_report(args.output)
        except Exception:pass
    print(json.dumps(result,ensure_ascii=False),flush=True)
    if result['status']!='completed':raise SystemExit(1)
if __name__=='__main__':main()
