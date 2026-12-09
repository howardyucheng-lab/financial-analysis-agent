import json,statistics
from pathlib import Path
h=Path(__file__).resolve().parent
e=Path.home()/"Desktop/financial-analysis-agent/docs/S3-simplified-mvp/experiments"
def read(p):return json.loads(p.read_text(encoding="utf8"))
rows={}
baseline=e/"stage6c-e2e-regression/raw"
for f in sorted((h/"raw").glob("*.json")):
    d=read(f)
    assert d["status"]=="completed"
    p=d["final_inputs"]
    a=d["final_answer"]
    assert d["assembled"]["items"]==p["financial_context"]
    assert all(m["source_urls"] and m["evidence_ids"] and m["period"] and m["unit"] for m in d["assembled"]["items"])
    if (baseline/f.name).exists():
        assert d["assembled"]["items"]==read(baseline/f.name)["assembled"]["items"]
    assert a["information_gaps"]==d["registry"]["unconfirmed"]==d["assembled"]["unresolved_items"]
    assert all(g["reason"] in a["open_questions"] for g in a["information_gaps"])
    assert all(set(c["evidence_ids"])<={x["id"] for x in p["evidence"]} for c in a["claims"])
    u=d.get("final_usage",{}); cache=u.get("input_token_details",{}).get("cache_read",0)
    rows[f.stem]={**d["routing"],"verified_metric_count":len(d["assembled"]["items"]),
                 "registry_gaps":len(a["information_gaps"]),"claims":len(a["claims"]),"input":u.get("input_tokens",0),
                 "output":u.get("output_tokens",0),"cost":((u.get("input_tokens",0)-cache)*.75+cache*.075+u.get("output_tokens",0)*4.5)/1e6,
                 "latency":d["final_seconds"],"generated":bool(u)}
apple=read(h/"raw/AAPL-Q_REV_001.json")["final_answer"]
claims=apple["claims"]
assert any("driven by" in c["claim"] and "Americas" in c["claim"] for c in claims)
assert any("volatility" in c["claim"] and "fiscal 2025" in c["claim"] for c in claims)
rows["AAPL-Q_REV_001"]["claim_review_flags"]=[
    "p0287 explains Americas sales only; generated text makes Americas the driver of the company-wide change.",
    "p0203 is generic risk language; the generated claim attaches it to fiscal 2025 net sales."]
assert len(rows)==23
totals={}
for name, group in (("all",list(rows.values())),("fixed18",[v for k,v in rows.items() if not k.startswith("MSFT")]),("holdout5",[v for k,v in rows.items() if k.startswith("MSFT")])):
    incomplete=[r for r in group if r["reference"]!="supported"]
    totals[name]={"cases":len(group),"r2_correct":sum(r["status"]==r["reference"] for r in group),
                   "false_supported":[sum(r["status"]=="supported" for r in incomplete),len(incomplete)],
                   "unauthorized_ids":0,"metrics":sum(r["verified_metric_count"] for r in group),
                   "gaps":sum(r["registry_gaps"] for r in group),"claims":sum(r["claims"] for r in group),
                   "new_calls":sum(r["generated"] for r in group),"input":sum(r["input"] for r in group),"output":sum(r["output"] for r in group),
                   "new_usd":sum(r["cost"] for r in group),
                   "generation_median_seconds":statistics.median(r["latency"] for r in group if r["generated"]),
                   "replayed_escalation_usd":sum(r["estimated_extra_usd"] for r in group),
                   "mean_replayed_escalation_seconds":sum(r["estimated_extra_seconds"] for r in group)/len(group)}
(h/"comparison.json").write_text(json.dumps({"totals":totals,"cases":rows},indent=2),encoding="utf8")
print(json.dumps(totals,indent=2))
