"""Replay saved proposals against the new section paths without model calls."""
import json,sys
from pathlib import Path
root=Path.home()/'Desktop/financial-analysis-agent';sys.path.insert(0,str(root/'scripts'))
import run_s3_mvp as m
specs=[('CAT','s3-formal-run/bc44-scope-e2e','Q_OCF_001'),
       ('PEP','mvp-holdout-prep/live-PEP','Q_REV_001'),
       ('PEP','mvp-holdout-prep/live-PEP-remaining','Q_OPI_001'),
       ('JNJ','mvp-holdout-prep/live-JNJ','Q_OCF_001')]
out=[];cache={}
for company,folder,q in specs:
 b=Path(folder);d=json.loads((b/(q+'.json')).read_text(encoding='utf8'));c=json.loads((b/'structured.json').read_text(encoding='utf8'))
 cachekey=(company,c['filing']['accession'])
 if cachekey not in cache:
  html=(b/(company+'.html')).read_text(encoding='utf-8-sig')
  cache[cachekey]={p['id']:p for p in m.paragraphs(html,c['filing'])}
 sources=cache[cachekey];definitions=c.get('financial_scope_definitions',{})
 links=d.get('sol',{}).get('parsed',{}).get('claims',[]) if d.get('sol',{}).get('parsed') else d.get('mini',{}).get('parsed',{}).get('links',[])
 for row in d.get('scope_authorization',[]):
  old=next((x for x in d['candidates'] if x['id']==row['id']),None);new=sources.get(row['id'])
  matched=next((x for x in links if (x.get('quote') or x.get('source_quote'))==row['quote']),None)
  if not old or not new or not matched:
   out.append({'case':company+'/'+q,'id':row['id'],'status':'not_observable'});continue
  support=matched.get('support',matched.get('role'))
  role,reason=m.authorization_role(new,{'quote':row['quote'],'support':support},d.get('target_financial_scope','consolidated'),definitions,regional_revenue=q=='Q_REV_001')
  out.append({'case':company+'/'+q,'id':row['id'],'old_path':old.get('section_path',[]),'new_path':new.get('section_path',[]),
              'old_role':row['role'],'new_role':role,'new_reason':reason,'text_unchanged':old['text']==new['text']})
Path('bc49-staging/authorization-replay.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
for r in out:print(r['case'],r['id'].split('-')[-1],r.get('old_role'),'=>',r.get('new_role'),r.get('new_reason',r.get('status')))
