import hashlib,json,sqlite3,zipfile
from pathlib import Path
base=Path('mvp-holdout-prep');root=Path.home()/'Desktop/financial-analysis-agent'
files=['scripts/run_s3_mvp.py','scripts/run_s3_one_click.py','scripts/s3_scope.py','scripts/s3_acceptance_budget.py',
 'scripts/fiscal_metadata.py','scripts/s3_reconciliation.py','scripts/s3_concept_discovery.py',
 'scripts/s3_r1_mapping.py','scripts/s3_debt.py','scripts/s3_delivery_report.py','scripts/run_investigation.py',
 'src/financial_analysis_agent/ingestion/sec.py','src/financial_analysis_agent/tools/signal_details.py',
 'src/financial_analysis_agent/agent/experiments/s3_requirements.py',
 'src/financial_analysis_agent/agent/experiments/s3_summary.py',
 'docs/S3-simplified-mvp/question-bank-s3-draft.json',
 'docs/S3-simplified-mvp/experiments/stage7-costco-holdout/prototype.py',
 'docs/S3-simplified-mvp/experiments/stage6c-router-holdout/frozen.py',
 'docs/S3-simplified-mvp/experiments/stage6c-model-ab/run.py',
 'docs/S3-simplified-mvp/experiments/stage6c-semantic-review/run.py']
code={f:hashlib.sha256((root/f).read_bytes()).hexdigest() for f in files}
sources=base/'sources';zipname=base/'holdout-source-cache.zip'
if not zipname.exists():
 with zipfile.ZipFile(zipname,'w',compression=zipfile.ZIP_DEFLATED) as z:
  for co in ('PEP','JNJ'):
   for fn in (co+'.html',co+'.json',co+'-prior.html'):z.write(sources/fn,arcname=fn)
  for fn in ('manifest.json','prior-manifest.json'):z.write(sources/fn,arcname=fn)
else:
 with zipfile.ZipFile(zipname) as z:
  for co in ('PEP','JNJ'):
   for fn in (co+'.html',co+'.json',co+'-prior.html'):
    if z.read(fn)!=(sources/fn).read_bytes():raise SystemExit('Existing source cache differs; refusing overwrite')
db=sqlite3.connect('s3-formal-run/budget.sqlite');committed=db.execute('select sum(coalesce(charged,reserved))/1e9 from calls').fetchone()[0]
out={'status':'preflight_pending_human_approval','initial_holdouts':['PEP','JNJ'],
     'exploratory_candidate_not_holdout':'INTC; checked only after JNJ produced no selected questions',
     'shared_cap_usd':1.0,'shared_committed_or_reserved_usd':committed,'shared_remaining_usd':1.0-committed,
     'proposed_round_cap_usd':0.12,'minimum_shared_reserve_if_cap_used_usd':1.0-committed-0.12,
     'source_cache_sha256':hashlib.sha256(zipname.read_bytes()).hexdigest(),'code_sha256':code,'model_calls':0,
     'limits':['No independent human source review completed.','A matching source concept is not proof that its accounting scope is correct.',
               'Fixed questions for JNJ authorized by developer, paid execution still requires approval.',
               'Scope labels and evidence expectations are never passed to any model.']}
(base/'preflight-baseline.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
print('cache bytes',zipname.stat().st_size,'remaining USD',out['shared_remaining_usd'],'reserve',out['minimum_shared_reserve_if_cap_used_usd'])
