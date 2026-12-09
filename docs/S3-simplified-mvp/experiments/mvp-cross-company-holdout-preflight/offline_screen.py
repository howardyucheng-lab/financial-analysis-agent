"""Run the existing S3 data and signal path against locally saved SEC inputs."""
import json,sys,traceback
from pathlib import Path
from dataclasses import asdict,replace
root=Path.home()/'Desktop/financial-analysis-agent';sys.path.insert(0,str(root/'scripts'))
import run_s3_mvp as m
from fiscal_metadata import cover,resolve
from s3_concept_discovery import process,approved_missing_facts
from s3_debt import discover_labels,approved_labels
from financial_analysis_agent.ingestion.sec import SecCompanyFactsClient
from financial_analysis_agent.tools.signal_details import screen_with_details
from financial_analysis_agent.agent.experiments.s3_question_selection import build_s3_question_selection
folder=Path('mvp-holdout-prep/sources');out=Path('mvp-holdout-prep/results');out.mkdir(exist_ok=True)
prior=json.loads((folder/'prior-manifest.json').read_text(encoding='utf8'))
specs={'PEP':(77476,'0000077476-26-000007','pep-20251227','2026-02-03','2025-12-27','2024-12-28'),
       'JNJ':(200406,'0000200406-26-000016','jnj-20251228','2026-02-11','2025-12-28','2024-12-29'),
       'INTC':(50863,'0000050863-26-000011','intc-20251227','2026-01-23','2025-12-27','2024-12-28')}
bank=json.loads((root/'docs/S3-simplified-mvp/question-bank-s3-draft.json').read_text(encoding='utf8'))
for ticker,spec in specs.items():
 if len(sys.argv)>1 and ticker not in sys.argv[1:]:continue
 target=out/(ticker+'-offline.json')
 try:
  cik,accession,stem,filed,current,prev=spec
  company=m.structured.run_company(folder,ticker,spec)
  company['requirements']=m.structured.evaluate(company)
  html=(folder/(ticker+'.html')).read_bytes();old=(folder/(ticker+'-prior.html')).read_bytes()
  fiscal=resolve(cover(html,company['filing']['source_url']),cover(old,prior[ticker]['url']),current,prev,None,None)
  periods={prev:fiscal['prior'],current:fiscal['target']}
  if any(x['status']!='verified' for x in periods.values()):raise ValueError('Fiscal year metadata unresolved')
  facts_data=json.loads((folder/(ticker+'.json')).read_text(encoding='utf8'))
  listings={'0':{'ticker':ticker,'cik_str':cik,'title':facts_data.get('entityName',ticker)}}
  client=SecCompanyFactsClient(user_agent='offline',fetch_json=lambda url,ua:listings if 'company_tickers' in url else facts_data)
  imported=client.annual_facts_partial(ticker,(int(prev[:4]),int(current[:4])),filed_on_or_before=filed)
  selected=[];excluded=[]
  for fact in imported.facts:
   if fact.period_end not in periods or fact.accession!=accession:excluded.append(asdict(fact));continue
   selected.append(replace(fact,fiscal_year=periods[fact.period_end]['fiscal_year']))
  missing_keys=[(x.name,end) for x in imported.missing for end in periods if end.startswith(str(x.fiscal_year))]
  labels,label_issues=discover_labels(html,company,missing_keys,m.structured)
  extra,approved_issues=approved_missing_facts([],selected,facts_data,ticker,cik,accession,filed,periods,company['filing']['source_url']);selected.extend(extra)
  selected,mismatches,discovered=process(html,cik,selected,m.structured,company['filing']['source_url'],facts_data,[])
  selected.extend(approved_labels(labels,[],company,periods,label_issues))
  screen=screen_with_details(selected,ticker,periods[prev]['fiscal_year'],periods[current]['fiscal_year'])
  selection=build_s3_question_selection(screen,bank)
  result={'status':'completed','ticker':ticker,'filing':company['filing'],'fiscal_metadata':fiscal,'company_requirements':company['requirements'],
          'structured_rows':company['rows'],'selected_facts':[asdict(x) for x in selected],'excluded_facts':excluded,
          'screening':screen,'selection':selection,'diagnostics':mismatches+label_issues+approved_issues,
          'discovered_pending':discovered+labels,'missing':[asdict(x) for x in imported.missing],
          'limitations':'No approval records were supplied. Original-statement source checks performed by existing functions; not independent human audit.'}
  target.write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str),encoding='utf8')
  print(ticker,'completed','facts',len(selected),'questions',len(selection['questions']),flush=True)
 except Exception as e:
  target.write_text(json.dumps({'status':'error','error':type(e).__name__+': '+str(e),'traceback':traceback.format_exc()},indent=2),encoding='utf8');print(ticker,'ERROR',type(e).__name__,str(e),flush=True)
