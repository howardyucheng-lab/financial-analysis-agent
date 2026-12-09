import json,collections,sys
from pathlib import Path
base=Path('mvp-holdout-prep');result={}
for company in ('CAT','PEP','JNJ','INTC'):
 path=Path('s3-formal-run/cat-holdout-recheck/screening.json') if company=='CAT' else base/'results'/(company+'-offline.json')
 d=json.loads(path.read_text(encoding='utf8')); signals=d['screening']['signals']; metrics=collections.defaultdict(set)
 for s in signals:
  if s['status']=='unavailable':
   for x in s.get('missing',[]):
    if isinstance(x,str) and ':' in x:metrics[x.split(':',1)[1]].add(s['name'])
 issues=collections.defaultdict(set)
 for x in d.get('diagnostics',d.get('original_mismatches',[])):issues[x.get('name','unknown')].add(x.get('category','unknown'))
 result[company]={'status_counts':dict(collections.Counter(s['status'] for s in signals)),
                  'missing_by_metric':{k:sorted(v) for k,v in metrics.items()},
                  'diagnostic_categories':{k:sorted(v) for k,v in issues.items()},'source_file':str(path)}
cat=Path('s3-formal-run/bc44-scope-e2e');case=json.loads((cat/'Q_OCF_001.json').read_text(encoding='utf8'));report=(cat/'report.md').read_text(encoding='utf8')
result['cat_rejected_candidate']=[{'id':r['id'],'reason':r['reason'],'quote_saved':bool(r.get('quote')),'section_saved':bool(r.get('section_path')),
 'source_saved':bool(r.get('source_url')),'shown_in_markdown_report':r['id'] in report,'role':r['role']} for r in case['scope_authorization'] if r['role'] is None]
result['human_review_warning']='Stored JSON retention does not establish visibility in the user-facing report.'
root=Path.home()/'Desktop/financial-analysis-agent';sys.path.insert(0,str(root/'scripts'))
from s3_scope import authorization_role
demo_source={'section_path':['Regional Segment']}
demo_span={'quote':'Regional Segment revenue increased due to pricing. Consolidated revenue also increased.','support':'direct'}
role,reason=authorization_role(demo_source,demo_span,'consolidated',{})
result['scope_synthetic_counterexample']={'source':demo_source,'span':demo_span,'actual_role':role,'reason':reason,
 'limitation':'synthetic input; demonstrates deterministic risk, not a real filing failure; original Mini support is assumed'}
(base/'acceptance-diagnosis.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
for k in ('CAT','PEP','JNJ','INTC'):print(k,result[k]['status_counts'],list(result[k]['missing_by_metric']))
print('cat rejected',result['cat_rejected_candidate'])
