import json,hashlib
from pathlib import Path
from prototype import run_company,evaluate,FILINGS
p=Path(__file__).resolve().parent
fixed=p.parent/'stage7-parser-statements'/'inputs'
spec=(909832,"0000909832-25-000101","cost-20250831","2025-10-08","2025-08-31","2024-09-01")
msft=(789019,"0000950170-25-100235","msft-20250630","2025-07-30","2025-06-30","2024-06-30")
out={"frozen_sha256":hashlib.sha256((p/'prototype.py').read_bytes()).hexdigest(),"companies":{}}
for ticker,info in {"COST":spec,**FILINGS,"MSFT":msft}.items():
    out["companies"][ticker]={}
    for name,skip in [("company_facts",False),("parser_only",True)]:
        company=run_company(p if ticker=="COST" else fixed,ticker,info,force_fallback=skip)
        company["requirements"]=evaluate(company)
        out["companies"][ticker][name]=company
        print(ticker,name,[(q,r["R1"]["status"],r["R1"]["issues"]) for q,r in company["requirements"].items()],flush=True)
        if ticker!="COST":
            assert all(r["R1"]["status"]=="Pass" for r in company["requirements"].values())
        (p/"result.json").write_text(json.dumps(out,indent=2),encoding="utf8")
