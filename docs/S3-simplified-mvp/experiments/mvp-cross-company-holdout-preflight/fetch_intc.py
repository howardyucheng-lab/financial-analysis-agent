import json,os,sys,hashlib
from pathlib import Path
from urllib.request import Request,urlopen
from dotenv import load_dotenv
root=Path.home()/'Desktop/financial-analysis-agent';sys.path.insert(0,str(root/'scripts'));from fiscal_metadata import select_prior
load_dotenv(root/'.env');agent=os.getenv('SEC_USER_AGENT') or os.getenv('EDGAR_USER_AGENT')
if not agent:raise SystemExit('SEC user agent missing')
out=Path('mvp-holdout-prep/sources');cik=50863
urls={'INTC.html':'https://www.sec.gov/Archives/edgar/data/50863/000005086326000011/intc-20251227.htm',
      'INTC.json':'https://data.sec.gov/api/xbrl/companyfacts/CIK0000050863.json'}
records={}
for name,url in urls.items():
 with urlopen(Request(url,headers={'User-Agent':agent}),timeout=45) as f:data=f.read()
 p=out/name
 if p.exists():raise SystemExit('file exists')
 p.write_bytes(data);records[name]={'url':url,'sha256':hashlib.sha256(data).hexdigest()};print(name,len(data),flush=True)
with urlopen(Request('https://data.sec.gov/submissions/CIK0000050863.json',headers={'User-Agent':agent}),timeout=45) as f:sub=json.load(f)
c=select_prior(sub,'2024-12-28','2026-01-23')[0];url=f"https://www.sec.gov/Archives/edgar/data/{cik}/{c['accessionNumber'].replace('-','')}/{c['primaryDocument']}"
with urlopen(Request(url,headers={'User-Agent':agent}),timeout=45) as f:data=f.read()
(out/'INTC-prior.html').write_bytes(data);records['INTC-prior']={'filing':c,'url':url,'sha256':hashlib.sha256(data).hexdigest()}
(out/'intc-manifest.json').write_text(json.dumps(records,indent=2),encoding='utf8')
prior=json.loads((out/'prior-manifest.json').read_text(encoding='utf8'));prior['INTC']=records['INTC-prior'];(out/'prior-manifest.json').write_text(json.dumps(prior,indent=2),encoding='utf8')
print('prior',c,flush=True)
