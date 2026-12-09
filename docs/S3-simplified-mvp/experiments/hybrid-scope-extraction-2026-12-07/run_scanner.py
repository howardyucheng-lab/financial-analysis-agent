import json,sys,re,hashlib
from pathlib import Path
from zipfile import ZipFile
from collections import Counter
from bs4 import BeautifulSoup
from ingestion_scanner import scan
root=Path.home()/'Desktop/financial-analysis-agent'
sys.path.insert(0,str(root/'scripts'))
from run_s3_mvp import paragraphs
base=Path('scope-hybrid-experiment')
existing=json.loads((base/'candidates.json').read_text(encoding='utf8'))
saved=json.loads(Path('s3-formal-run/bc44-scope-e2e/Q_OCF_001.json').read_text(encoding='utf8'))
raw={'CAT':Path('s3-formal-run/cat-fixed-recheck/CAT.html').read_bytes()}
archive=root/'docs/S3-simplified-mvp/experiments/s3-stage6b-cross-company/source-cache.zip'
with ZipFile(archive) as z:
 for n in ('AAPL','WMT'):raw[n]=z.read(n+'.html')
# Accessions are recorded in the saved Stage 6B and CAT experiment artifacts.
accessions={'CAT':'0000018230-26-000008','AAPL':'0000320193-25-000079','WMT':'0000104169-25-000021'}
output={}
for name,html in raw.items():
    soup=BeautifulSoup(html,'html.parser')
    filing={'accession':accessions[name]}
    ps=paragraphs(html,filing)
    result=scan(html,accessions[name],paragraphs=ps,definition_candidates=existing[name]['candidates'])
    # Preserve existing CAT semantic ranking as an optional input, not a new search.
    if name=='CAT':
        result=scan(html,accessions[name],paragraphs=ps,definition_candidates=existing[name]['candidates'],semantic_candidates=saved['candidates'])
    xrefs=[t.get('xlink:href','') for t in soup.find_all(lambda t:t.name and t.name.lower()=='link:schemaref')]
    result['schema_refs']=xrefs
    counts=Counter(s['method'] for r in result['candidates'] for s in r['sources'])
    txt='\n'.join(r['text'] for r in result['candidates'])
    result['estimated_text_tokens']=(len(txt)+3)//4
    result['token_estimate_method']='rough English characters / 4, text only; not tokenizer or cost bound'
    gold=[r for r in result['candidates'] if 'excluding Financial Products' in r['text'] and 'subsidiaries' in r['text'] and ('MP&E' in r['text'] or 'Machinery, Power' in r['text'])] if name=='CAT' else []
    result['golden_review']={'target':'CAT MP&E excludes Financial Products','matches':len(gold),'status':'found' if gold else 'not_found'} if name=='CAT' else {'status':'no_independently_verified_gold'}
    result['route_counts']=dict(counts)
    output[name]=result
    print(name,'candidates',len(result['candidates']),'routes',dict(counts),'tokens',result['estimated_text_tokens'],'gold',result['golden_review'],flush=True)
(base/'ingestion-scanner-results.json').write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf8')
