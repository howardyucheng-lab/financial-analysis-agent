import json
from pathlib import Path
from scope_evaluator_adapter import adapt
base=Path('scope-hybrid-experiment')
data=json.loads(Path('s3-formal-run/bc44-scope-e2e/Q_OCF_001.json').read_text(encoding='utf8'))
d=json.loads((base/'scope-preload-cat.json').read_text(encoding='utf8'))
index=json.loads((base/'scope-source-index-cat.json').read_text(encoding='utf8'))
out=adapt(data['mini']['parsed'],data['candidates'],d,index,'0000018230-26-000008')
(base/'scope-evaluator-replay.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
print('mini_scope_field_available:',out['mini_scope_field_available'])
print('authorization:',out['authorization'])
print('routing:',[(v['name'],v['action']) for v in out['routing']['decisions']])
