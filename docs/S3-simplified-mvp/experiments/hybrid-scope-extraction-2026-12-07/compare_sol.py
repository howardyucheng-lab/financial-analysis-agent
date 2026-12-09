import json,sys,collections,sqlite3
from pathlib import Path
from pydantic import BaseModel,ValidationError
from typing import Literal
root=Path.home()/'Desktop/financial-analysis-agent'
sys.path.insert(0,str(root/'scripts'))
from s3_scope import normalize,authorization_role
class Scope(BaseModel):
 scope_name:str
 scope_type:Literal['consolidated','non_consolidated','not_financial_scope','unknown']
 included_entities:list[str]
 excluded_entities:list[str]
 source_quote:str
 source_location:str
 reasoning:str
class Result(BaseModel):
 definitions:list[Scope]
base=Path('scope-hybrid-experiment')
candidates=json.loads((base/'candidates.json').read_text(encoding='utf8'))
out={}
for company in ('CAT','AAPL','WMT'):
 out[company]={}
 for model,suffix in [('Mini','-response.json'),('Sol','-sol-response.json')]:
  file=base/(company+suffix)
  if not file.exists():out[company][model]={'error':'not executed'};continue
  raw=json.loads(file.read_text(encoding='utf8'))
  if 'error' in raw:out[company][model]=raw;continue
  try: entries=Result.model_validate(raw['choices'][0]['message']['parsed']).definitions
  except (ValidationError,KeyError,TypeError) as e:out[company][model]={'error':str(e)};continue
  source={r['location']:r for r in candidates[company]['candidates']}
  counts=collections.Counter(x.source_location for x in entries)
  invalid=[]; dictionary={}
  for x in entries:
   s=source.get(x.source_location)
   if not s or not x.source_quote or x.source_quote not in s['text'] or counts[x.source_location]!=1:
    invalid.append(x.source_location);continue
   if x.scope_type=='non_consolidated':dictionary[normalize(x.scope_name)]=x.source_quote
  missing=sorted(set(source)-set(counts))
  mpe=[x.model_dump() for x in entries if normalize(x.scope_name)=='machinery power energy']
  info={'returned':len(entries),'invalid':invalid,'missing':missing,'counts':dict(collections.Counter(x.scope_type for x in entries)),'mpe':mpe,'usage':raw.get('usage'),'elapsed_seconds':raw.get('elapsed_seconds'),'finish_reason':raw['choices'][0]['finish_reason'],'dictionary':dictionary}
  if company=='CAT':
   saved=json.loads(Path('s3-formal-run/bc44-scope-e2e/Q_OCF_001.json').read_text(encoding='utf8'))
   c=next(c for c in saved['candidates'] if c.get('id','').endswith('p0342'))
   info['authorization_replay']=authorization_role(c,{'quote':c['text'],'support':'supported'},'consolidated',dictionary)
   info['replay_section_path']=c.get('section_path')
  out[company][model]=info
db=sqlite3.connect('s3-formal-run/budget.sqlite')
out['sol_ledger']=db.execute("select status,usage,charged,reserved from calls where stage='hybrid-scope-sol-medium'").fetchall()
(base/'sol-ab-comparison.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
for c in ('CAT','AAPL','WMT'):
 for m,v in out[c].items():print(c,m,'returned',v.get('returned'),'invalid',len(v.get('invalid',[])),'missing',len(v.get('missing',[])),'mpe',collections.Counter(x['scope_type'] for x in v.get('mpe',[])),'auth',v.get('authorization_replay'),'error',v.get('error'))
