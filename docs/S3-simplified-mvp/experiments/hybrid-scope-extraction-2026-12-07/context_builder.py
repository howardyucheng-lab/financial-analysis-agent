"""Build reviewable model inputs from saved TextBlocks, without API calls."""
import json,re,hashlib
from collections import defaultdict

def numeric_only(text):
 s=text.strip().replace(',','')
 return bool(s and re.fullmatch(r'[($€£¥+\-–—\s]*\d+(?:\.\d+)?[%)]*',s) and not re.fullmatch(r'(?:19|20)\d\d',s))

def compact_table(table):
 result=[]; omitted=[]
 for i,row in enumerate((table or {}).get('rows',[])):
  resultrow=[]
  for j,cell in enumerate(row):
   val=cell['text']
   # Without validated headers a number may encode ownership or an entity boundary.
   # Preserve it until a human verifies that removing it cannot erase scope.
   resultrow.append({'text':val,'rowspan':cell['rowspan'],'colspan':cell['colspan']})
  result.append(resultrow)
 return result,omitted

def build(rows):
 groups={}; warnings=[]
 for r in rows:
  source=r['sources'][0]; key=(source['accession'],source['concept'],source['parent_textblock'])
  item=groups.setdefault(key,{'accession':key[0],'concept':key[1],'parent_textblock':key[2],'events':[]})
  event={'location':source['location'],'continuation_order':source['continuation_order'],'event_order':source['event_order'],'kind':r['kind']}
  if r['kind']=='table':
   cells,omitted=compact_table(r['table']);event.update(caption=r['table']['caption'],rows=cells,numeric_omissions=len(omitted),full_table_saved_locally=True)
   if omitted:warnings.append({'location':source['location'],'omitted_cells':omitted,'limitation':'numeric omission requires human review; full source retained'})
  else:event['text']=r['text']
  item['events'].append(event)
 for group in groups.values():
  group['events'].sort(key=lambda e:(e['continuation_order'],e['event_order']))
  # Every original event appears once per parent; duplicates across parent concepts remain traceable.
 return list(groups.values()),warnings

def assemble(blocks,format_rows):
 # Keep format candidates only when exact normalized content is not already in any block.
 seen={e.get('text','') for g in blocks for e in g['events']}
 extras=[]
 for r in format_rows:
  if r['text'] not in seen:
   extras.append({'text':r['text'],'sources':[s for s in r['sources'] if s['method']=='existing_definition_format']})
   seen.add(r['text'])
 return {'textblocks':blocks,'additional_definition_candidates':extras}
