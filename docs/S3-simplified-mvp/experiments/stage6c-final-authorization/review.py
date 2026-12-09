import json,statistics
from pathlib import Path
here=Path(__file__).resolve().parent
base=Path.home()/"Desktop/financial-analysis-agent/docs/S3-simplified-mvp/experiments/stage6c-e2e-regression"
load=lambda p:json.loads(p.read_text(encoding="utf8"))
rows={}
def usage(d):
    u=d["final_usage"]; c=u["input_token_details"].get("cache_read",0)
    return {"input":u["input_tokens"],"output":u["output_tokens"],"cached":c,
            "usd":((u["input_tokens"]-c)*.75+c*.075+u["output_tokens"]*4.5)/1e6,
            "seconds":d["final_seconds"]}
for f in sorted((here/"raw").glob("*.json")):
    a,b=load(base/"raw"/f.name),load(f)
    assert b["status"]=="completed"
    actual=b["final_answer"]; auth=b["final_inputs"]["evidence_authorization"]
    allowed={eid for v in auth.values() for eid in v["evidence_ids"]}
    assert allowed=={e["id"] for e in b["final_inputs"]["evidence"]}
    assert all(set(c["evidence_ids"])<=allowed for c in actual["claims"])
    assert a["assembled"]["items"]==b["assembled"]["items"]
    assert b["registry"]["unconfirmed"]==actual["information_gaps"]
    assert all(g["reason"] in actual["open_questions"] for g in b["registry"]["unconfirmed"])
    rows[f.stem]={"before_r2":a["registry"]["requirements"][1]["llm_evaluation"]["status"],
                  "after_r2":auth["R2"]["status"],"before_claims":a["final_answer"]["claims"],
                  "after_claims":actual["claims"],"gaps":actual["information_gaps"],"model_open_questions":actual["open_questions"],
                  "metrics":len(b["assembled"]["items"]),"allowed_ids":auth,"before_usage":usage(a),"after_usage":usage(b)}
assert len(rows)==18
notes={
"AAPL-Q_OPM_001":"R1 table rows are still cited for the absence of a management explanation. The gap is correct; the citation role is not.",
"WMT-Q_OCF_001":"The additional FY2024 vs FY2023 claim is supported by the supplied paragraph but outside the requested current comparison.",
"WMT-Q_OPM_001":"No causal claim; the old strategy-as-cause error is absent. Exact R1 metrics and the R2 gap are retained.",
"SBUX-Q_OPM_001":"p0399 supports all four consolidated drivers. No conflicting Registry gap.",
"WMT-Q_REV_001":"p0410 supports consolidated net sales, FX and membership components. No conflicting Registry gap.",
}
for k,n in notes.items():rows[k]["provisional_review"]=n
for k in ("WMT-Q_OPM_001","AAPL-Q_INV_001","SBUX-Q_INV_001","WMT-Q_INV_001"):
    assert not rows[k]["after_claims"] and rows[k]["gaps"]
totals={a:{**{k:sum(r[a][k] for r in rows.values()) for k in ("input","output","cached","usd")},
           "median_seconds":statistics.median(r[a]["seconds"] for r in rows.values())} for a in ("before_usage","after_usage")}
totals.update(gaps=sum(len(r["gaps"]) for r in rows.values()),metrics=sum(r["metrics"] for r in rows.values()),
              claims=sum(len(r["after_claims"]) for r in rows.values()))
(here/"comparison.json").write_text(json.dumps({"totals":totals,"cases":rows},ensure_ascii=False,indent=2),encoding="utf8")
print(totals)
