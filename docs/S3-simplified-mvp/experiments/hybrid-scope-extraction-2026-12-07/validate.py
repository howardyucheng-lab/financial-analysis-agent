import json,sys,collections,sqlite3
from pathlib import Path
root=Path.home()/'Desktop/financial-analysis-agent'
sys.path.insert(0,str(root/'scripts'))
from s3_scope import normalize,authorization_role
from pydantic import BaseModel
from typing import Literal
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
source=json.loads((base/'candidates.json').read_text(encoding='utf8'))
summary={}
for company,inputs in source.items():
    raw=json.loads((base/(company+'-response.json')).read_text(encoding='utf8'))
    parsed=Result.model_validate(raw['choices'][0]['message']['parsed'])
    candidates={x['location']:x for x in inputs['candidates']}
    counts=collections.Counter(x.source_location for x in parsed.definitions)
    issues=[]; dictionary={}
    for d in parsed.definitions:
        row=candidates.get(d.source_location)
        if not row: issues.append({'location':d.source_location,'error':'unknown_location'});continue
        if not d.source_quote or d.source_quote not in row['text']:
            issues.append({'location':d.source_location,'error':'quote_not_found'});continue
        if counts[d.source_location]!=1:
            issues.append({'location':d.source_location,'error':'duplicate_location'});continue
        if d.scope_type in ('consolidated','non_consolidated'):
            dictionary.setdefault(normalize(d.scope_name),[]).append({**d.model_dump(),'validation':'quote_and_location_only; semantic_review_required'})
    missing=sorted(set(candidates)-set(counts))
    summary[company]={'candidate_count':len(candidates),'output_count':len(parsed.definitions),'missing_locations':missing,'invalid':issues,'scope_dictionary':dictionary,'usage':raw.get('usage'),'elapsed_seconds':raw.get('elapsed_seconds'),'baseline_definitions':inputs['current']}
    (base/(company+'-dictionary.json')).write_text(json.dumps(dictionary,ensure_ascii=False,indent=2),encoding='utf8')

# Deterministic replay from the actual saved CAT evidence, not model calls.
saved=json.loads(Path('s3-formal-run/bc44-scope-e2e/Q_OCF_001.json').read_text(encoding='utf8'))
candidate=next(c for c in saved['candidates'] if c.get('id','').endswith('p0342'))
if not candidate.get('section_path'):candidate['section_path']=['Item 7. MD&A','LIQUIDITY AND CAPITAL RESOURCES','Machinery, Power & Energy']
span={'quote':candidate['text'],'support':'supported'}
current=summary['CAT']['baseline_definitions']
# A downstream consumer using only model-labelled non-consolidated entries.
hybrid={k:v for k,v in summary['CAT']['scope_dictionary'].items() if any(a['scope_type']=='non_consolidated' for a in v)}
summary['authorization_replay']={'candidate_id':candidate.get('id'),'section_path':candidate['section_path'],'baseline':authorization_role(candidate,span,'consolidated',current),'hybrid_provisional':authorization_role(candidate,span,'consolidated',hybrid),'note':'Replay tests authorization with a provisional model dictionary, not an independent scope verification.'}
db=sqlite3.connect('s3-formal-run/budget.sqlite')
summary['metered_calls']=db.execute("select status,usage,charged from calls where stage='hybrid-scope-experiment'").fetchall()
(base/'validation.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8')
for c in ('CAT','AAPL','WMT'):
 s=summary[c];print(c,'candidates',s['candidate_count'],'outputs',s['output_count'],'issues',len(s['invalid']),'missing',len(s['missing_locations']),'scope names',list(s['scope_dictionary']))
print('authorization replay',summary['authorization_replay'])
