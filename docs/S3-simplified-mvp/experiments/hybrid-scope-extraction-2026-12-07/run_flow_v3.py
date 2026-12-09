import json,os
from pathlib import Path
from scope_flow_v3 import discover,build_batch,authorize
from scope_evaluator_v3 import schema,PROMPT

base=Path('scope-hybrid-experiment')
x=json.loads(Path('s3-formal-run/bc44-scope-e2e/Q_OCF_001.json').read_text(encoding='utf8'))
d=json.loads((base/'scope-preload-cat.json').read_text(encoding='utf8'))
idx=json.loads((base/'scope-source-index-cat.json').read_text(encoding='utf8'))
links=x['mini']['parsed']['links'];cand=x['candidates']
names=discover(cand,{'scope_names':[]})
batch=build_batch(names,d,idx,'0000018230-26-000008')
authorization=[]
for l in links:
 c=cand[l['evidence_index']-1]
 if l['source_quote'] not in c['text']:authorization.append({'id':c['id'],'role':None,'reason':'invalid_quote'});continue
 role,reason=authorize(c,l,'consolidated',d);authorization.append({'id':c['id'],'role':role,'reason':reason})
result={'names':names,'batch':batch,'authorization':authorization,'mini_schema_fields':list(schema(len(cand)).model_fields),'prompt':PROMPT,'basis_period':'existing controls are not rerun by this offline adapter; no production changes'}
(base/'scope-flow-v3-replay.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print('authorization',authorization)
print('names',[(n['name'],n['origins']) for n in names])
print('routing',[(x['name'],x['action']) for x in batch['decisions']])
