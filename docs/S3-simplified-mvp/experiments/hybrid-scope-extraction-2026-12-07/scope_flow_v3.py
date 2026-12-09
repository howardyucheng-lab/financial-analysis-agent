"""Experimental scope workflow. No financial, period, or retrieval-ranking mutation."""
import re,sys
from pathlib import Path
root=Path.home()/'Desktop/financial-analysis-agent';sys.path.insert(0,str(root/'scripts'))
from s3_scope import normalize, authorization_role

# Global document-structure labels, never a list of company names.
NON_SCOPE={'item 7 mda','item 7 md a','liquidity and capital resources','sources of funds',
           'financial statements','management discussion and analysis','results of operations',
           'notes to consolidated financial statements','overview','introduction',
           'consolidated operating profit','non gaap financial measures','form 10 k',
           'report of independent registered public accounting firm',
           'opinions on the financial statements and internal control over financial reporting'}
def keep_name(s):
 n=normalize(s)
 return bool(n and n not in NON_SCOPE and not re.match(r'^item \d+[a-z]?(?:\s|$)',n)
             and not re.fullmatch(r'\d{4} compared with \d{4}',n)
             and not re.fullmatch(r'[a-z] (?:lessor|lessee) arrangements',n)
             and not re.fullmatch(r'\d+ restructuring (?:income|costs)(?: (?:income|costs))*',n)
             and not n.startswith('for the fiscal year ended '))

def discover(candidates,mini,signal_names=()):
    found={}
    def add(name,origin):
      if keep_name(name):found.setdefault(normalize(name),{'name':name,'origins':[]})['origins'].append(origin)
    for s in signal_names:add(s,'risk_signal')
    for s in mini.get('scope_names',[]):
      if isinstance(s,str):add(s,'mini')
    for c in candidates:
      for name in c.get('section_path',[]):add(name,'section_path')
      # Detect stated exclusions independent of dictionary contents, preserve the quote as a risk cue.
      for m in re.finditer(r'\b(?:excluding|except for|excludes?)\s+([A-Z][A-Za-z& /-]{2,70}?)(?=[.,;()]|\s+(?:and|from|which|where)\b|$)',c.get('text','')):
       add(m.group(1).strip(),'text_exclusion')
    return list(found.values())

def build_batch(names,dictionary,index,accession,semantic_lookup=None):
    unresolved=[];decisions=[];pool=[];bykey={}
    for item in names:
      name=item['name'];key=normalize(name);record=dictionary.get(key)
      if record and record.get('status') in ('provisional','verified') and record.get('sources'):
       decisions.append({'name':name,'action':'known','status':record['status']});continue
      if record and record.get('status')=='conflicting':
       decisions.append({'name':name,'action':'review','status':'conflicting'});continue
      matches=[r for r in index if r.get('accession')==accession and r.get('kind')!='table' and re.search(r'(?<!\w)'+re.escape(key)+r'(?!\w)',normalize(r.get('text','')))]
      # A name occurrence is not automatically a usable definition; prefer sources
      # containing both a named term and an explicit definitional marker.
      direct=[r for r in matches if re.search(r'\b(?:define[ds]?|means|compris(?:e|es)|consists? of|including|excluding)\b|[—–]',r['text'],re.I)]
      if not direct and semantic_lookup is not None:direct=semantic_lookup(name)
      if not direct:
       decisions.append({'name':name,'action':'gap','status':'unknown','reason':'no_definition_candidate'});continue
      ids=[]
      for r in direct[:3]:
       k=(r['accession'],r['location'],r['text'])
       if k not in bykey:
        cid='c'+str(len(pool)+1);bykey[k]=cid
        pool.append({'candidate_id':cid,'text':r['text'],'accession':r['accession'],'location':r['location']})
       ids.append(bykey[k])
      unresolved.append({'scope_name':name,'candidate_ids':ids});decisions.append({'name':name,'action':'batch','status':'unknown'})
    return {'decisions':decisions,'requests':unresolved,'candidate_map':pool}

def validate(item,pool,accession):
 required={'scope_name','scope_type','included_entities','excluded_entities','source_quote','candidate_id','reasoning'}
 if set(item)!=required or item['scope_type'] not in {'consolidated','non_consolidated','not_financial_scope','unknown'}:
  return {'status':'unknown','reason':'invalid_schema'}
 if not all(isinstance(item.get(k),str) for k in ('scope_name','scope_type','source_quote','candidate_id','reasoning')) or not all(isinstance(item.get(k),list) and all(isinstance(x,str) for x in item[k]) for k in ('included_entities','excluded_entities')):
  return {'status':'unknown','reason':'invalid_types'}
 matching=[p for p in pool if p['candidate_id']==item['candidate_id'] and p['accession']==accession]
 if len(matching)!=1 or not item['source_quote'] or item['source_quote'] not in matching[0]['text']:
  return {'status':'unknown','reason':'citation_mismatch'}
 return {'status':'unknown' if item['scope_type']=='unknown' else 'provisional','source':matching[0],'entry':item,'reason':'semantics_not_independently_verified'}

def authorize(source,link,target,dictionary):
 definitions={k:v['definition'] for k,v in dictionary.items() if v.get('status') in ('verified','provisional') and v.get('definition')}
 subset=next((normalize(x) for x in reversed(source.get('section_path',[])) if normalize(x) in dictionary),None)
 record=dictionary.get(subset) if subset else None
 if record and record.get('status') in ('unknown','conflicting'):return None,'scope_unresolved'
 role,reason=authorization_role(source,{'quote':link['source_quote'],'support':link['role']},target,definitions)
 if record and record.get('status')=='provisional':
  if reason=='different_financial_scope' and (not record.get('sources') or not re.search(r'\bexcluding\b',record.get('definition',''),re.I)):
   return None,'scope_unresolved_no_verified_exclusion'
  if role and reason not in ('explicit_subset_contribution','regional_revenue_only'):
   return None,'provisional_cannot_authorize'
 return role,reason
