"""Experimental full TextBlock traversal; no production chunk changes."""
import hashlib
from bs4 import BeautifulSoup
from ingestion_scanner import clean,local,concept_relevant

def scan_blocks(html,accession):
 soup=BeautifulSoup(html,'html.parser')
 nodes=soup.find_all(lambda n:n.name and n.name.lower() in ('ix:nonnumeric','ix:continuation'))
 ids={n.get('id'):n for n in nodes if n.get('id')}; rows=[]; errors=[]
 for index,root in enumerate(nodes):
  if local(root.name)!='nonnumeric' or not concept_relevant(root.get('name','')):continue
  concept=root.get('name',''); block_id=root.get('id') or f'ix:nonnumeric:{index}'
  chain=[root];nxt=root.get('continuedat');seen=set()
  while nxt:
   if nxt in seen or nxt not in ids or local(ids[nxt].name)!='continuation':
    errors.append({'block':block_id,'error':'invalid_continuation','id':nxt});break
   seen.add(nxt);node=ids[nxt];chain.append(node);nxt=node.get('continuedat')
  events=[]
  for chain_index,node in enumerate(chain):
   origin=node.get('id') or block_id
   for element in node.find_all(['p','div','table']):
    if element.name=='table':
     if element.find_parent('table'):continue
     table_rows=[]
     for tr in element.find_all('tr'):
      if tr.find_parent('table') is not element:continue
      cells=[{'text':clean(c.get_text(' ',strip=True)),'rowspan':c.get('rowspan','1'),'colspan':c.get('colspan','1')} for c in tr.find_all(['th','td'],recursive=False)]
      if cells:table_rows.append(cells)
     caption=clean(element.caption.get_text(' ',strip=True)) if element.caption else ''
     text=clean(' '.join(' | '.join(c['text'] for c in r) for r in table_rows))
     if text:events.append({'kind':'table','text':text,'caption':caption,'rows':table_rows,'chain_index':chain_index,'origin':origin})
    elif not element.find(['p','div','table']) and not element.find_parent('table'):
     text=clean(element.get_text(' ',strip=True))
     if text:events.append({'kind':'paragraph','text':text,'chain_index':chain_index,'origin':origin})
   if not node.find(['p','div','table']):
    text=clean(node.get_text(' ',strip=True))
    if text:events.append({'kind':'paragraph','text':text,'chain_index':chain_index,'origin':origin})
  for pos,event in enumerate(events):
   prev=events[pos-1]['text'] if pos else ''
   following=events[pos+1]['text'] if pos+1<len(events) else ''
   source={'accession':accession,'location':f"id:{event['origin']}/event:{pos}",'method':'ixbrl_textblock','concept':concept,'parent_textblock':block_id,'continuation_order':event['chain_index'],'event_order':pos}
   rows.append({'text':event['text'],'kind':event['kind'],'sources':[source],'section_path':[],'verification_status':'unverified','parent_concept':concept,'previous_text':prev,'next_text':following,'context_policy':'adjacent events; semantic completeness not verified','table':{'caption':event.get('caption',''),'rows':event.get('rows',[])} if event['kind']=='table' else None})
 return {'candidates':rows,'diagnostics':errors,'source_sha256':hashlib.sha256(html).hexdigest()}
