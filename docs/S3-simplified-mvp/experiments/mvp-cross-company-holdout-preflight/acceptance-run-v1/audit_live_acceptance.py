"""Read-only audit of saved E2E artifacts; never calls a model."""
import collections,json,sqlite3
from pathlib import Path
base=Path('mvp-holdout-prep');folders=['live-PEP','live-PEP-remaining','live-JNJ'];rows=[]
for folder in folders:
 for file in sorted((base/folder).glob('Q_*.json')):
  d=json.loads(file.read_text(encoding='utf8'));e={x['id'] for x in d.get('evidence',[])}
  claims=d.get('claims',[]);ids={x['id'] for x in d.get('candidates',[])}
  rows.append({'company':'JNJ' if 'JNJ' in folder else 'PEP','folder':folder,'question':file.stem,'status':d.get('status'),
   'requirements':[{'id':x['requirement_id'],'status':x['llm_evaluation']['status']} for x in d.get('registry',{}).get('requirements',[])],
   'information_gaps':d.get('information_gaps',[]),'claim_count':len(claims),
   'claim_citation_id_integrity':None if not claims else all(set(x['evidence_ids'])<=e for x in claims),
   'scope_authorization':d.get('scope_authorization',[]),'candidate_ids':sorted(ids),'metric_count':len(d.get('financial_metrics',[])),
   'routing':d.get('routing'),'retrieval_seconds':d.get('retrieval_seconds'),
   'timing_seconds':{x:d[x].get('seconds') for x in ('mini','sol','final') if x in d},
   'known_source_present':{'PEP_OPI_p0276':'0000077476-26-000007-live-p0276' in ids if folder=='live-PEP-remaining' and file.stem=='Q_OPI_001' else None,
                           'JNJ_REV_p0224':'0000200406-26-000016-live-p0224' in ids if folder=='live-JNJ' and file.stem=='Q_REV_001' else None},
   'final_answer_generation_observed':bool(d.get('final'))})
db=sqlite3.connect('s3-formal-run/budget.sqlite');calls=db.execute("select stage,model,status,charged,usage from calls where stage in ('holdout-PEP','holdout-JNJ')").fetchall()
totals=collections.defaultdict(lambda:{'calls':0,'input_tokens':0,'output_tokens':0,'ledger_usd':0.0,'standard_estimate_usd':0.0})
rates={'gpt-5.4-mini-2026-03-17':(.75,4.5,.075,.75),'gpt-6.2-sol':(2,10,.1,2.5),'text-embedding-3-small':(.02,0,.02,.02)}
for stage,model,status,charge,usage in calls:
 item=totals[model];item['calls']+=1;item['ledger_usd']+=(charge or 0)/1e9
 if usage:
  u=json.loads(usage);i=u.get('prompt_tokens',0);o=u.get('completion_tokens',0);dt=u.get('prompt_tokens_details') or {};cached=dt.get('cached_tokens',0) or 0;written=dt.get('cache_write_tokens',0) or 0
  a,b,c,w=rates[model];item['input_tokens']+=i;item['output_tokens']+=o;item['standard_estimate_usd']+=((i-cached-written)*a+o*b+cached*c+written*w)/1e6
result={'questions':rows,'requirements':dict(collections.Counter(x['status'] for r in rows for x in r['requirements'])),
 'ledger_by_model':dict(totals),'holdout_ledger_usd':sum(x['ledger_usd'] for x in totals.values()),
 'holdout_standard_estimate_usd':sum(x['standard_estimate_usd'] for x in totals.values()),
 'shared_committed_usd':db.execute('select sum(coalesce(charged,reserved))/1e9 from calls').fetchone()[0],
 'limitations':['No new human semantic review has been completed.','No semantic answer was generated; claim accuracy cannot be inferred.',
 'JNJ fixed questions were not selected by abnormal signals.','PEP interest signals were disabled only in the acceptance wrapper.']}
(base/'live-acceptance-audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print('questions',len(rows),'requirements',result['requirements'],'cost',result['holdout_ledger_usd'],'standard',result['holdout_standard_estimate_usd'])
