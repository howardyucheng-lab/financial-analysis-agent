import json
from pathlib import Path
h=Path(__file__).resolve().parent
e=Path.home()/"Desktop/financial-analysis-agent/docs/S3-simplified-mvp/experiments"
read=lambda p:json.loads(p.read_text(encoding="utf8"))
names=("NVDA-Q_REV_001","MSFT-OPM-income-only","AAPL-Q_REV_001","SBUX-Q_INV_001","SBUX-Q_OCF_001")
out={}
for name in names:
    saved=read(e/"s3-prompt-regression/raw"/(name+".json"))
    before=read(e/"s3-prompt-regression/comparison.json")[name]["before"]
    sources=saved["payload"]["passages"]
    output={}
    for arm in ("B","C"):
        r=read(h/"raw"/(name+"--"+arm+".json"))
        parsed=r["parsed"]
        req,=[x for x in parsed["requirement_evaluations"] if x["requirement_id"]=="R2"]
        links=[x for x in parsed["links"] if x["requirement_id"]=="R2" and x["evidence_index"] in req["evidence_indices"] and x["role"] in ("direct","partial")]
        target=("net_sales" if "REV" in name else "operating_margin" if "OPM" in name else "ending_inventory" if "INV" in name else "operating_cash_flow_movement")
        known={"ending_inventory","operating_cash_flow_movement","inventory_policy","net_sales","operating_income","operating_margin","cost_of_revenue"}
        if arm=="B":route=any(x["source_basis"] in known and x["source_basis"]!=target or x["source_basis"]=="unknown" for x in links)
        else:route=any(x["relationship"] in ("not_aligned","unknown") for x in links)
        authorized=[]
        for x in links:
            i=x["evidence_index"]
            assert 1<=i<=len(sources)
            text=sources[i-1]["text"]
            if parsed["passages"][f"p{i}"]["relevance"]=="highly_relevant" and x["source_quote"] and x["source_quote"] in text:
                authorized.append(i)
        usage=r["usage"];i=usage["input_tokens"];o=usage["output_tokens"]
        output[arm]={"status":req["status"],"requirement":req,"links":links,"route":route,"authorized_indices":authorized,
                     "usage":usage,"cost_usd":(i*.75+o*4.5)/1e6,"seconds":r["seconds"]}
    out[name]={"A":before,**output}
(h/"comparison.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf8")
for n,d in out.items():print(n,[(x,d[x]["status"],d[x].get("route"),d[x].get("authorized_indices")) for x in ("A","B","C")])
