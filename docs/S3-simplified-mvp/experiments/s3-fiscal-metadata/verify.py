import json,os,sys,time
from pathlib import Path
from urllib.request import Request,urlopen
from dotenv import load_dotenv
from fiscal_metadata import cover, resolve, select_prior
root=Path.home()/"Desktop/financial-analysis-agent"
load_dotenv(root/".env")
agent=os.getenv("SEC_USER_AGENT") or os.getenv("EDGAR_USER_AGENT")
assert agent
def get(url):
    with urlopen(Request(url,headers={"User-Agent":agent}),timeout=50) as r:return r.read()
companies={"NVDA":(1045810,"2025-01-26","2024-01-28"),"MSFT":(789019,"2025-06-30","2024-06-30"),"WMT":(104169,"2025-01-31","2024-01-31"),"TGT":(27419,"2026-01-31","2025-02-01")}
out={}
for name,(cik,end,prior) in companies.items():
    subs=json.loads(get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json"))
    target,= [x for x in select_prior(subs,end,"2026-12-05") if x["form"]=="10-K"][:1]
    prev,= [x for x in select_prior(subs,prior,target["filingDate"]) if x["form"]=="10-K"][:1]
    def fetch(x):
        url=f"https://www.sec.gov/Archives/edgar/data/{cik}/{x['accessionNumber'].replace('-','')}/{x['primaryDocument']}"
        html=get(url); return cover(html,url)
    a,b=fetch(target),fetch(prev)
    resolved=resolve(a,b,end,prior)
    assert resolved["target"]["status"]==resolved["prior"]["status"]=="verified"
    if name=="TGT": assert a["fiscal_year"]!=int(end[:4])
    try:resolve(a,b,end,prior,a["fiscal_year"]+1)
    except ValueError:pass
    else:raise AssertionError("conflict not detected")
    fallback=resolve(a,None,end,prior,None,b["fiscal_year"])
    assert fallback["prior"]["status"]=="unverified"
    out[name]=resolved
    print(name,a["fiscal_year"],end,b["fiscal_year"],prior,flush=True)
    time.sleep(.2)
Path(__file__).with_name("verification.json").write_text(json.dumps(out,indent=2),encoding="utf8")
