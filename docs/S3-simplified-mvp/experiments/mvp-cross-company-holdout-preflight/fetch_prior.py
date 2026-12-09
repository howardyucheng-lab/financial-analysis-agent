import json,os,sys,time,hashlib
from pathlib import Path
from urllib.request import Request,urlopen
from dotenv import load_dotenv
root=Path.home()/'Desktop/financial-analysis-agent';sys.path.insert(0,str(root/'scripts'))
from fiscal_metadata import select_prior
load_dotenv(root/'.env');agent=os.getenv('SEC_USER_AGENT') or os.getenv('EDGAR_USER_AGENT')
if not agent:raise SystemExit('SEC user agent missing')
out=Path('mvp-holdout-prep/sources'); records={}
for ticker,cik,prior,filed in [('PEP',77476,'2024-12-28','2026-02-03'),('JNJ',200406,'2024-12-29','2026-02-11')]:
 url=f'https://data.sec.gov/submissions/CIK{cik:010d}.json'
 with urlopen(Request(url,headers={'User-Agent':agent}),timeout=45) as f:sub=json.load(f)
 possible=select_prior(sub,prior,filed)
 if not possible:print(ticker,'prior not found');continue
 c=possible[0];url=f"https://www.sec.gov/Archives/edgar/data/{cik}/{c['accessionNumber'].replace('-','')}/{c['primaryDocument']}"
 with urlopen(Request(url,headers={'User-Agent':agent}),timeout=45) as f:data=f.read()
 path=out/f'{ticker}-prior.html'
 if path.exists():raise SystemExit('prior exists')
 path.write_bytes(data);records[ticker]={'filing':c,'url':url,'sha256':hashlib.sha256(data).hexdigest()};print(ticker,c,flush=True);time.sleep(.3)
(out/'prior-manifest.json').write_text(json.dumps(records,indent=2),encoding='utf8')
