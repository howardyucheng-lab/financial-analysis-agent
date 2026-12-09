import json,statistics
from pathlib import Path
h=Path(__file__).resolve().parent
old=Path.home()/"Desktop/financial-analysis-agent/docs/S3-simplified-mvp/experiments/s3-source-basis-comparison/comparison.json"
prior=json.loads(old.read_text(encoding="utf8"))
out={}
for n in prior:
    out[n]={"ABC":prior[n]}
    for arm in ("D1","D2"):
        f=h/"raw"/f"{n}--{arm}.json"
        d=json.loads(f.read_text(encoding="utf8"))
        if "parsed" not in d:out[n][arm]={"error":d.get("error")};continue
        p=d["parsed"]; r,=[q for q in p["requirement_evaluations"] if q["requirement_id"]=="R2"]
        links=[l for l in p["links"] if l["requirement_id"]=="R2"]
        eligible=[];errors=[];inconsistent=[]
        for l in links:
            i=l["evidence_index"]
            if not 1<=i<=len(d["payload"]["passages"]):errors.append("invalid_index");continue
            s=d["payload"]["passages"][i-1]["text"]
            if not l["source_quote"] or l["source_quote"] not in s:errors.append("invalid_quote")
            expected={"direct":"complete","partial":"partial","context":"not_answered","incompatible":"not_answered"}
            if l["role"] in expected and l["answer_relation"]!=expected[l["role"]]:inconsistent.append(i)
            if i in r["evidence_indices"] and l["role"] in ("direct","partial") and p["passages"][f"p{i}"]["relevance"]=="highly_relevant" and l["source_quote"] in s and l["source_quote"]:
                eligible.append(i)
        state=r["status"] if eligible or r["status"]=="unsupported" else "unresolved"
        # Experimental policy, no semantic guard: unresolved flags for missing/contradictory fields.
        route=bool(errors or inconsistent or any(l["answer_relation"]=="unknown" or l["role"]=="unknown" for l in links if l["evidence_index"] in r["evidence_indices"]))
        u=d["usage"];inp=u["input_tokens"];o=u["output_tokens"];cache=u.get("input_token_details",{}).get("cache_read",0)
        out[n][arm]={"status":state,"indices":eligible,"model_requirement":r,"links":links,"objective_errors":errors,"inconsistencies":inconsistent,"route":route,
                     "input_tokens":inp,"output_tokens":o,"cache":cache,"usd":((inp-cache)*.75+cache*.075+o*4.5)/1e6,"seconds":d["seconds"]}
(h/"comparison.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf8")
for arm in ("D1","D2"):
 arr=[r[arm] for r in out.values() if "usage" not in r[arm] and "error" not in r[arm]]
 print(arm,"tokens",sum(x["input_tokens"] for x in arr),sum(x["output_tokens"] for x in arr),"usd",sum(x["usd"] for x in arr),"seconds",statistics.median(x["seconds"] for x in arr))
 for n,r in out.items():print(n,r[arm]["status"],r[arm]["indices"],r[arm]["route"],r[arm]["inconsistencies"])
