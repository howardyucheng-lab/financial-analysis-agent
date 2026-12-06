"""Verified two-period R1 metrics for six existing questions."""
from decimal import Decimal
from financial_analysis_agent.tools.metrics import calculate_net_margin

INPUTS={
    "Q_NET_001":("net_income",),
    "Q_OPI_001":("operating_income",),
    "Q_NPM_001":("net_income","revenue"),
    "Q_AR_001":("accounts_receivable",),
    "Q_CA_002":("current_assets",),
    "Q_CL_002":("current_liabilities",),
    "Q_INT_001":("interest_expense",),
}
LABELS={"net_income":"Net income attributable to parent","operating_income":"Operating income",
        "revenue":"Revenue","accounts_receivable":"Accounts receivable, net",
        "current_assets":"Total current assets","current_liabilities":"Total current liabilities",
        "interest_expense":"Interest expense"}

def build(qid,facts,dates):
    selected={}
    for name in INPUTS[qid]:
        for end in dates:
            matching=[f for f in facts if f["name"]==name and f["period_end"]==end and f["unit"]=="USD"]
            if len(matching)!=1:
                return {"status":"data_unavailable","reason":f"Verified {name} for {end} is missing or ambiguous.","metrics":[],"evidence":[]}
            f=matching[0]
            if name in ("net_income","operating_income","revenue") and not f["period_start"]:
                return {"status":"data_unavailable","reason":f"Annual period start missing for {name}.","metrics":[],"evidence":[]}
            if name in ("accounts_receivable","current_assets","current_liabilities") and f["period_start"] is not None:
                return {"status":"data_unavailable","reason":f"Expected an instant balance for {name}.","metrics":[],"evidence":[]}
            if not f["source_url"].startswith("https://www.sec.gov/Archives/") or "#" not in f["source_url"]:
                return {"status":"data_unavailable","reason":f"Original statement citation missing for {name}.","metrics":[],"evidence":[]}
            selected[(name,end)]=f
    for end in dates:
        if qid=="Q_NPM_001" and selected[("net_income",end)]["period_start"]!=selected[("revenue",end)]["period_start"]:
            return {"status":"data_unavailable","reason":"Net income and revenue periods differ.","metrics":[],"evidence":[]}
    if any(selected[(name,dates[0])]["period_start"] is not None and
           selected[(name,dates[0])]["period_end"] >= selected[(name,dates[1])]["period_start"] for name in INPUTS[qid]):
        return {"status":"data_unavailable","reason":"Annual flow periods overlap.","metrics":[],"evidence":[]}
    evidence=[];metrics=[]
    for (name,end),f in selected.items():
        eid=f["source_url"].rsplit("#",1)[1]
        eid=f["accession"]+"-"+eid
        evidence.append({"id":eid,"source_url":f["source_url"],
                         "text":f"{LABELS[name]} | {end}: {f['value']} USD"})
        metrics.append({"kind":"financial_metric","metric_id":eid,"label":LABELS[name],"value":str(f["value"]),
                        "unit":"USD","period":end,"period_start":f["period_start"],
                        "accounting_basis":"consolidated statement; net income attributable to parent" if name=="net_income" else "consolidated statement",
                        "evidence_ids":[eid],"source_urls":[f["source_url"]]})
    all_ids=[r["id"] for r in evidence]
    all_urls=[r["source_url"] for r in evidence]
    def derived(label,value,unit):
        metrics.append({"kind":"financial_metric","metric_id":qid+":"+label.lower().replace(" ","_"),
                        "label":label,"value":str(value),"unit":unit,"period":list(dates),
                        "evidence_ids":all_ids,"source_urls":all_urls})
    if qid=="Q_NPM_001":
        margins=[]
        for end in dates:
            net=Decimal(str(selected[("net_income",end)]["value"]))
            revenue=Decimal(str(selected[("revenue",end)]["value"]))
            margin=calculate_net_margin(net,revenue)
            if margin is None:
                return {"status":"data_unavailable","reason":"Revenue is zero; net margin cannot be calculated.","metrics":[],"evidence":[]}
            margins.append(margin)
            metrics.append({"kind":"financial_metric","metric_id":qid+":margin:"+end,"label":"Net margin attributable to parent",
                            "value":str(margin*100),"unit":"%","period":end,
                            "evidence_ids":all_ids,"source_urls":all_urls})
        derived("Net margin change",(margins[1]-margins[0])*100,"percentage points")
    else:
        name=INPUTS[qid][0]
        prior=Decimal(str(selected[(name,dates[0])]["value"]))
        current=Decimal(str(selected[(name,dates[1])]["value"]))
        derived(LABELS[name]+" change",current-prior,"USD")
        if prior==0:
            return {"status":"data_unavailable","reason":"Prior-period value is zero; percentage change is unavailable.","metrics":metrics,"evidence":evidence}
        derived(LABELS[name]+" change rate",(current-prior)/prior*100,"%")
    return {"status":"verified","reason":"Original consolidated statement values and two-period inputs verified.","metrics":metrics,"evidence":evidence}
