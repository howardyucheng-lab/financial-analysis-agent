import json,collections,sys
from pathlib import Path
p=Path('stage6c-final'); root=Path.home()/'Desktop/financial-analysis-agent'
exp=root/'docs/S3-simplified-mvp/experiments/s3-stage6c-integration'
read=lambda f:json.loads(f.read_text(encoding='utf8'))
reg=read(exp/'regression.json')
out={'status':'Partial','arms':{},'cases':{}}
for arm in ['baseline','integration']:
 counts=collections.Counter()
 for f in sorted(p.glob(f'*-{arm}.json')):
  d=read(f); ticker,q,_=f.stem.split('-'); key=ticker+'-'+q
  ctx=reg['cases'][ticker][q]
  counts['completed']+=d['status']=='completed'
  rr=d.get('registry',{}).get('requirements',[])
  raw={x['requirement_id']:x['status'] for x in d.get('raw_evaluations',[])}
  approved={r['requirement_id']:r['llm_evaluation']['status'] for r in rr}
  final=d.get('final_answer',{})
  counts['r1_supported']+=approved.get('R1')=='supported'
  counts['r2_model_supported']+=raw.get('R2')=='supported'
  counts['r2_after_scope_check_supported']+=approved.get('R2')=='supported'
  counts['final_with_gaps']+=bool(final.get('open_questions'))
  counts['final_claims']+=len(final.get('claims',[]))
  counts['blocked_claims']+=len(final.get('blocked_claims',[]))
  for usage in [d['evaluation_diagnostics'].get('usage') or {},d.get('final_usage') or {}]:
   counts['tokens']+=usage.get('total_tokens',0)
  if arm=='integration':
   assert set(r['evidence_id'] for r in ctx['verified_evidence'])<=set(d['selected'])
   assert d['payload']['verified_python_metrics']==ctx['numeric_summary_only']['items']
  out['cases'].setdefault(key,{})[arm]={'answer':f.name,'raw_evaluation':raw,'after_scope_check':approved,'final_claims':len(final.get('claims',[])),
        'final_answer_accuracy':'Not Verified','independent_r2_review':'Not Verified','gaps':final.get('open_questions',[])}
 out['arms'][arm]=dict(counts)
if len(out['cases'])==18:
 legacy=read(exp.parent/'s3-stage6a-protection/result.json')['questions']
 total=0
 for q,x in legacy.items():
  assert set(x['human_verified_baseline_evidence'])<=set(read(p/f'SBUX-{q}-integration.json')['selected'])
  total+=len(x['human_verified_baseline_evidence'])
 assert total==15
 assert len(read(exp.parent/'s3-stage6b-cross-company/result.json')['companies'])==3
 out['verified_numeric_regression']={'requirements':18,'guard_rows':15,'stage6b_period_values':63,'overflow_replay':reg['overflow_test']}
(p/'comparison.json').write_text(json.dumps(out,indent=2),encoding='utf8')
print(out['arms'])
for q,c in out['cases'].items():
 print(q,[(k,v['after_scope_check'],v['final_claims']) for k,v in c.items()])
