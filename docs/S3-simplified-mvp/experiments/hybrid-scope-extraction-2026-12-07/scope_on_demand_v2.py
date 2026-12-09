"""Isolated source-index and on-demand scope resolution prototype; no network."""
import json,re,sys,hashlib
from pathlib import Path
root=Path.home()/'Desktop/financial-analysis-agent'
sys.path.insert(0,str(root/'scripts'))
from s3_scope import normalize,filing_scope_definitions

def source_index(rows, accession):
 result=[];seen=set()
 for r in rows:
  for source in r.get('sources',[]):
   if source.get('accession')!=accession:continue
   key=(accession,source['location'],r['text'])
   if key in seen:continue
   seen.add(key)
   result.append({'accession':accession,'location':source['location'],'concept':source.get('concept'),'text':r['text'],'kind':r.get('kind','paragraph'),'table':r.get('table'),'previous_text':r.get('previous_text'),'next_text':r.get('next_text'),'source_method':source.get('method')})
 return result

def preload(html,index,accession):
 result={}
 # The existing function is a deterministic extraction rule, not an independent semantic verifier.
 for name,text in filing_scope_definitions(html).items():
  sources=[i for i in index if normalize(text) in normalize(i['text']) and i['accession']==accession]
  result[name]={'scope_name':name,'definition':text,'status':'provisional','origin':'existing_deterministic_rule',
                'sources':sources,'limitation':'existing rule extracts a definition; independent scope verification remains required'}
  if not sources:result[name]['status']='unknown';result[name]['limitation']='source location not matched'
 return result

def collect(section_paths,signal_names,mini_names):
 names={}
 for origin,items in [('section_path',[x for p in section_paths for x in p]),('risk_signal',signal_names),('mini',mini_names)]:
  for name in items:
   key=normalize(name)
   if key:names.setdefault(key,{'name':name,'origins':[]})['origins'].append(origin)
 return list(names.values())

def resolve(names,dictionary,index,accession):
 out=[];batch=[]
 for item in names:
  name=item['name'];key=normalize(name);known=dictionary.get(key)
  if known and known['status'] in ('verified','provisional') and known.get('sources'):
   out.append({'name':name,'status':known['status'],'action':'skip_llm_existing_deterministic','sources':known['sources'],'limitation':known.get('limitation','scope requires independent review')});continue
  if known and known['status']=='conflicting':
   out.append({'name':name,'status':'conflicting','action':'human_review','gap':'conflicting scope definitions'});continue
  found=[]
  for row in index:
   # Whole-term name matching only; it is discovery, not a semantic equivalence decision.
   if row['kind']!='table' and row['accession']==accession and re.search(r'(?<!\w)'+re.escape(key)+r'(?!\w)',normalize(row['text'])):
    # Never send whole neighboring events or tables without a bounded, validated context selector.
    found.append({k:row[k] for k in ('accession','location','concept','text','source_method')})
  if not found:
   out.append({'name':name,'status':'unknown','action':'gap','gap':'no matching source; semantic retrieval not executed'});continue
  batch.append({'scope_name':name,'candidates':found[:3],'remaining_candidate_count':max(0,len(found)-3),'status':'unknown'})
  out.append({'name':name,'status':'unknown','action':'batch_llm','limitation':'candidate match alone does not establish a definition'})
 return {'decisions':out,'batch':batch}

def validate_response(entry,index,accession):
    """Validate provenance only; never promote model output to independently verified."""
    required={'scope_name','scope_type','included_entities','excluded_entities','source_quote','source_location','reasoning'}
    if set(entry)!=required or entry.get('scope_type') not in {'consolidated','non_consolidated','not_financial_scope','unknown'}:
        return {'status':'unknown','reason':'invalid_schema'}
    if not all(isinstance(entry[x],str) for x in ('scope_name','scope_type','source_quote','source_location','reasoning')) or not all(isinstance(entry[x],list) and all(isinstance(v,str) for v in entry[x]) for x in ('included_entities','excluded_entities')):
        return {'status':'unknown','reason':'invalid_types'}
    matches=[r for r in index if r['accession']==accession and r['location']==entry['source_location']]
    if not entry['source_quote'] or not any(entry['source_quote'] in r['text'] for r in matches):
        return {'status':'unknown','reason':'quote_or_source_mismatch'}
    if entry['scope_type']=='unknown':return {'status':'unknown','reason':'model_uncertain'}
    return {'status':'provisional','reason':'provenance_checked_semantics_unverified','entry':entry}

def authorize(record):
 if not record or record.get('status')!='verified':return {'authorized':False,'gap':'scope not independently verified'}
 return {'authorized':True}
