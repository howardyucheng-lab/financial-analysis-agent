"""Offline ablation: discovery candidates, not scope or sufficiency decisions."""
import json,re
from collections import Counter
from pathlib import Path

POLICY=('organizationconsolidationandpresentationoffinancialstatementsdisclosure',
        'basisofpresentationandsignificantaccountingpolicies','consolidationpolicy')
SEGMENT=('segmentreportingdisclosure','segmentreportingpolicypolicy')
OTHER=('schedule','reconciliation','tabletextblock')

def group(concept):
    s=(concept or '').split(':')[-1].lower()
    if any(x in s for x in OTHER):return 'table_or_reconciliation'
    if any(x in s for x in SEGMENT):return 'segment_disclosure'
    if any(x in s for x in POLICY):return 'consolidation_policy'
    return 'unclassified'

def routes(row):return {s['method'] for s in row['sources']}
def has_group(row,name):
    return any(s['method']=='ixbrl_textblock' and group(s.get('concept'))==name for s in row['sources'])
def target_hint(row,target):
    paths=' '.join(' '.join(s.get('section_path') or []) for s in row['sources']).lower()
    if target=='consolidation_policy':return bool(re.search(r'consolidat|basis of presentation|accounting polic',paths))
    return bool(re.search(r'segment',paths))

def strategies(rows):
    a=list(rows);b=[r for r in rows if 'ixbrl_textblock' in routes(r)]
    available={t:any(has_group(r,t) for r in rows) for t in ('consolidation_policy','segment_disclosure')}
    selected=[]; table_review=[]; reasons={}
    for i,r in enumerate(rows):
        groups={group(s.get('concept')) for s in r['sources'] if s['method']=='ixbrl_textblock'}
        why=[]
        for t in available:
            if t in groups:why.append('metadata_'+t)
            elif not available[t] and target_hint(r,t) and ('section_path' in routes(r) or 'filing_summary' in routes(r)):
                why.append('fallback_'+t)
        # Keep the existing structural definition stream as an independent discovery
        # goal: known narrower scopes can occur outside either TextBlock.
        if 'existing_definition_format' in routes(r):why.append('special_definition_safety_net')
        # Unclassified iXBRL is not silently deemed irrelevant.
        if 'unclassified' in groups:why.append('unclassified_metadata_review')
        if 'table_or_reconciliation' in groups and not why:
            table_review.append(r)
        if why:selected.append(r);reasons[str(i)]=why
    return {'A':a,'B':b,'C':selected,'table_review':table_review,'target_metadata_present':available,'selection_reasons':reasons}

def approx(rows):return (sum(len(r['text']) for r in rows)+max(len(rows)-1,0)+3)//4
def main():
    base=Path('scope-hybrid-experiment')
    original=json.loads((base/'ingestion-scanner-results.json').read_text(encoding='utf8'))
    output={}
    for company,data in original.items():
        rows=data['candidates'];result=strategies(rows)
        unique=Counter(next(iter(x)) for row in rows if len(x:=routes(row))==1)
        per={}
        for method in ('A','B','C','table_review'):
            items=result[method]
            # The only established golden evidence is the CAT MP&E definition.
            gold=[r for r in items if 'excluding Financial Products' in r['text'] and 'subsidiaries' in r['text'] and ('MP&E' in r['text'] or 'Machinery, Power' in r['text'])] if company=='CAT' else []
            per[method]={'count':len(items),'estimated_text_tokens':approx(items),'cat_mpe_occurrences':len(gold) if company=='CAT' else None,'candidates':items}
        output[company]={'exclusive_source_counts':dict(unique),'route_counts':data['route_counts'],'target_metadata_present':result['target_metadata_present'],'selection_reasons':result['selection_reasons'],'strategies':per,'diagnostics':data['diagnostics']}
        print(company,'exclusive',dict(unique),'targets',result['target_metadata_present'])
        for m,p in per.items():print(m,p['count'],p['estimated_text_tokens'],'mpe',p['cat_mpe_occurrences'])
    (base/'candidate-reduction-results.json').write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':main()
