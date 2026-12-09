"""Isolated integration of saved indexed evaluator output with scope routing."""
import sys,re
from pathlib import Path
root=Path.home()/'Desktop/financial-analysis-agent'
sys.path.insert(0,str(root/'scripts'))
from s3_scope import normalize,authorization_role
from scope_on_demand_v2 import collect,resolve

def names_from_evaluator(parsed):
    # Existing evaluator schema has no dedicated scope_names; never invent one.
    values=parsed.get('scope_names',[])
    return [v for v in values if isinstance(v,str)] if isinstance(values,list) else []

def adapt(parsed,candidates,dictionary,index,accession,target='consolidated'):
    links=parsed.get('links',[]);paths=[];signals=[]
    for link in links:
        i=link.get('evidence_index')
        if type(i) is not int or not 1<=i<=len(candidates):continue
        c=candidates[i-1];path=c.get('section_path',[]);paths.append(path)
        # Scope-bearing names are detected only through existing known dictionary names.
        for title in path:
            if normalize(title) in dictionary:signals.append(title)
    detected=collect(paths,signals,names_from_evaluator(parsed))
    routing=resolve(detected,dictionary,index,accession)
    definitions={k:v['definition'] for k,v in dictionary.items() if v.get('definition') and v.get('status') in ('provisional','verified')}
    decisions=[]
    for link in links:
        i=link.get('evidence_index')
        if type(i) is not int or not 1<=i<=len(candidates):
            decisions.append({'role':None,'reason':'invalid_evidence_index'});continue
        c=candidates[i-1]; quote=link.get('source_quote','')
        if not quote or quote not in c.get('text',''):
            decisions.append({'id':c.get('id'),'role':None,'reason':'invalid_quote'});continue
        subset=next((normalize(x) for x in reversed(c.get('section_path',[])) if normalize(x) in dictionary),None)
        record=dictionary.get(subset) if subset else None
        if record and record.get('status') in ('conflicting','unknown'):
            decisions.append({'id':c.get('id'),'role':None,'reason':'scope_unresolved'});continue
        role,reason=authorization_role(c,{'quote':quote,'support':link.get('role')},target,definitions)
        # Provisional may restrict based on a source-backed deterministic exclusion,
        # but cannot independently authorize a same-scope claim.
        if record and record.get('status')=='provisional':
            definition=record.get('definition','')
            explicit_exclusion=bool(re.search(r'\bexcluding\b',definition,re.I)) and bool(record.get('sources'))
            if reason=='different_financial_scope' and not explicit_exclusion:
                role=None;reason='scope_unresolved_no_verified_exclusion'
            elif role and reason not in ('explicit_subset_contribution','regional_revenue_only'):
                role=None;reason='provisional_cannot_authorize'
        decisions.append({'id':c.get('id'),'role':role,'reason':reason})
    return {'scope_names':detected,'routing':routing,'authorization':decisions,
            'mini_scope_field_available':'scope_names' in parsed,
            'limitations':['scope_names extraction absent from saved evaluator schema' if 'scope_names' not in parsed else '',
                           'period and accounting checks must run in existing pipeline before this adapter',
                           'semantic retrieval fallback not executed']}
