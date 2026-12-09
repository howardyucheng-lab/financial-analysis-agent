import json
from decimal import Decimal
from pathlib import Path

from prototype import FILINGS, evaluate, run_company

HERE=Path(__file__).resolve().parent
INPUTS=HERE/"inputs"
MSFT=(789019,"0000950170-25-100235","msft-20250630","2025-07-30","2025-06-30","2024-06-30")
output={}
for ticker, spec in {**FILINGS,"MSFT":MSFT}.items():
    output[ticker]={}
    for route, fallback in (("api",False),("fallback",True)):
        company=run_company(INPUTS,ticker,spec,force_fallback=fallback)
        assessments=evaluate(company)
        output[ticker][route]={"source_hashes":company["source_hashes"],"requirements":assessments}
        print(ticker,route,[r["R1"]["status"] for r in assessments.values()],flush=True)
        if ticker=="MSFT" and fallback:
            for q,r in assessments.items():print(q,r["R1"]["issues"])
        if ticker!="MSFT":
            assert all(r["R1"]["status"]=="Pass" for r in assessments.values())
        else:
            a=assessments["Q_CA_001"]["R1"]
            row=next(r for r in a["rows"] if r["label"].lower().startswith("accounts receivable"))
            assert row["status"]=="Verified"
            assert a["status"]=="Pass" and len(a["reconciliation"]["excluded_subtotals"])==1
            from copy import deepcopy
            from prototype import reconcile_current_components
            bad=deepcopy(a["rows"])
            total=bad[-1]
            end=company["dates"][-1]
            subtotal=next(x for x in bad if x["evidence_id"]==a["reconciliation"]["excluded_subtotals"][0]["subtotal"])
            subtotal["values"][end]["usd"]="1"
            check=reconcile_current_components(bad,total,end)
            assert not check["excluded_subtotals"]
            assert Decimal(check["component_sum_usd"])!=Decimal(check["reported_total_usd"])
            assert all(x["citation"].startswith(company["filing"]["source_url"]+"#") for x in row["values"].values())
            print(row["evidence_id"],row["values"],a["issues"],flush=True)
(HERE/"result.json").write_text(json.dumps(output,indent=2),encoding="utf8")
