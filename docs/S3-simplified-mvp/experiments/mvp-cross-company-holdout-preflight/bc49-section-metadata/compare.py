import hashlib,importlib.util,json,sys
from pathlib import Path
from zipfile import ZipFile
root=Path.home()/'Desktop/financial-analysis-agent';sys.path.insert(0,str(root/'scripts'))
import run_s3_mvp as new
saved=root/'docs/S3-simplified-mvp/experiments/mvp-cross-company-holdout-preflight/bc49-section-metadata'
spec=importlib.util.spec_from_file_location('s3_before_bc49',saved/'run_s3_mvp-before-bc49.py')
old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
with ZipFile(saved/'CAT-source.zip') as z:raw={'CAT':z.read('CAT.html').decode('utf-8-sig')}
with ZipFile(root/'docs/S3-simplified-mvp/experiments/s3-stage6b-cross-company/source-cache.zip') as z:raw['AAPL']=z.read('AAPL.html').decode('utf-8-sig')
with ZipFile(root/'docs/S3-simplified-mvp/experiments/mvp-cross-company-holdout-preflight/holdout-source-cache.zip') as z:
 raw['JNJ']=z.read('JNJ.html').decode('utf-8-sig');raw['PEP']=z.read('PEP.html').decode('utf-8-sig')
out={}
for company,html in raw.items():
 before=old.paragraphs(html,{'accession':'sample'});after=new.paragraphs(html,{'accession':'sample'})
 def digest(rows):return hashlib.sha256(json.dumps([(x['id'],x['text']) for x in rows],ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
 targets={'PEP':['p0294','p0346'],'CAT':['p0342'],'JNJ':['p0224'],'AAPL':[]}[company]
 changes=[]
 for key in targets:
  a=next(x for x in before if x['id'].endswith(key));b=next(x for x in after if x['id'].endswith(key))
  changes.append({'id':key,'text':a['text'],'before':a['section_path'],'after':b['section_path']})
 if company=='AAPL':
  a=next(x for x in before if x['text'].startswith('Americas net sales increased during 2025'));b=next(x for x in after if x['id']==a['id'])
  changes.append({'id':a['id'],'text':a['text'],'before':a['section_path'],'after':b['section_path']})
 out[company]={'before_count':len(before),'after_count':len(after),'before_id_text_sha256':digest(before),'after_id_text_sha256':digest(after),'targets':changes,
               'changed_paths':sum(a['section_path']!=b['section_path'] for a,b in zip(before,after))}
 print(company,'id_text_equal',digest(before)==digest(after),'changed_paths',out[company]['changed_paths'],flush=True)
 for x in changes:print(x['id'],ascii(str(x['after'])),flush=True)
destination=Path(sys.argv[1]) if len(sys.argv)>1 else Path('bc49-comparison-replay.json')
if destination.exists():raise SystemExit('Output already exists; refusing overwrite')
destination.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
