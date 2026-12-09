import json,collections
from pathlib import Path
p=Path('stage6c-e2e')
rows=[]
for f in sorted(p.glob('*-integration.json')):
 filename=f.name.removesuffix('-integration.json')
 b=p/(filename+'-baseline.json')
 if not b.exists():continue
 before=json.loads(b.read_text(encoding='utf8'));after=json.loads(f.read_text(encoding='utf8'))
 def summarize(d):
  reg=d.get('registry',{})
  return [x['llm_evaluation']['status'] for x in reg.get('requirements',[])]
 rows.append({'case':filename,'baseline':summarize(before),'integration':summarize(after),
              'r1_rows_before':len(before['r1_verified_rows_retained']),
              'r1_rows_after':len(after['r1_verified_rows_retained']),
              'r1_rows_missing_after':after['r1_verified_rows_missing'],
              'final_numeric_items':sum(x['kind']=='financial_metric' for x in after.get('final_answer',{}).get('items',[])),
              'r2_source_review':after.get('r2_source_review'),'error':after.get('error') or before.get('error')})
total=collections.Counter()
for f in p.glob('*.json'):
 if f.name.endswith(('-baseline.json','-integration.json')):
  d=json.loads(f.read_text(encoding='utf8'));total['attempts']+=1
  total.update({k:v for k,v in d.get('diagnostics',{}).get('usage',{}).items() if type(v) is int})
print('usage',dict(total))
for r in rows:print(r)
(p/'comparison.json').write_text(json.dumps({'cases':rows,'usage':dict(total)},indent=2),encoding='utf8')
