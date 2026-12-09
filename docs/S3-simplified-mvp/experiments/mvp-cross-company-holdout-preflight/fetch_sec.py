"""One-time source acquisition for subsequent offline validation; no model calls."""
import hashlib,json,os,time
from pathlib import Path
from urllib.request import Request,urlopen
from dotenv import load_dotenv
root=Path.home()/'Desktop/financial-analysis-agent';load_dotenv(root/'.env')
agent=os.getenv('SEC_USER_AGENT') or os.getenv('EDGAR_USER_AGENT')
if not agent:raise SystemExit('SEC user agent not configured; no download attempted')
out=Path('mvp-holdout-prep/sources');out.mkdir(parents=True,exist_ok=True)
items={
 'PEP.html':'https://www.sec.gov/Archives/edgar/data/77476/000007747626000007/pep-20251227.htm',
 'PEP.json':'https://data.sec.gov/api/xbrl/companyfacts/CIK0000077476.json',
 'JNJ.html':'https://www.sec.gov/Archives/edgar/data/200406/000020040626000016/jnj-20251228.htm',
 'JNJ.json':'https://data.sec.gov/api/xbrl/companyfacts/CIK0000200406.json'}
records={}
for name,url in items.items():
 path=out/name
 if path.exists():raise SystemExit('Refusing to overwrite '+name)
 with urlopen(Request(url,headers={'User-Agent':agent,'Accept-Encoding':'identity'}),timeout=45) as response:data=response.read()
 path.write_bytes(data);records[name]={'url':url,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()};print(name,len(data),flush=True);time.sleep(.3)
(out/'manifest.json').write_text(json.dumps(records,indent=2),encoding='utf8')
