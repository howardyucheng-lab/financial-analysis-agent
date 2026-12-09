import json
from pathlib import Path

from prototype import FILINGS, evaluate, run_company

HERE=Path(__file__).resolve().parent
INPUTS=HERE/"inputs"
MSFT=(789019,"0000950170-25-100235","msft-20250630","2025-07-30","2025-06-30","2024-06-30")
output={}
for ticker, spec in {**FILINGS,"MSFT":MSFT}.items():
    output[ticker]={}
    for route, fallback in (("api",False),("fallback",True)):
        if ticker=="MSFT" and fallback:
            continue
        company=run_company(INPUTS,ticker,spec,force_fallback=fallback)
        assessments=evaluate(company)
        output[ticker][route]={"source_hashes":company["source_hashes"],"requirements":assessments}
        print(ticker,route,[r["R1"]["status"] for r in assessments.values()],flush=True)
        if ticker!="MSFT":
            assert all(r["R1"]["status"]=="Pass" for r in assessments.values())
        else:
            a=assessments["Q_CA_001"]["R1"]
            row=next(r for r in a["rows"] if r["label"].lower().startswith("accounts receivable"))
            assert row["status"]=="Verified"
            assert all(x["citation"].startswith(company["filing"]["source_url"]+"#") for x in row["values"].values())
            print(row["evidence_id"],row["values"],a["issues"],flush=True)
(HERE/"result.json").write_text(json.dumps(output,indent=2),encoding="utf8")
