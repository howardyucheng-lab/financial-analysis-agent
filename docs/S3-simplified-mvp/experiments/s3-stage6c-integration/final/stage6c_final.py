import json, os, re, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from financial_analysis_agent.agent.evidence import EvidenceAnswer, check_citation_ids
from financial_analysis_agent.agent.experiments.s3_requirements import validate_and_register_requirements

root, dest = map(Path, sys.argv[1:3])
exp=root/'docs/S3-simplified-mvp/experiments/s3-stage6c-integration'
prior=exp/'e2e'
sys.path.insert(0,str(root/'scripts'))
from run_s3_full_selected_batch import indexed_classification
from run_investigation import EVIDENCE_PROMPT

def read(p):
    return json.loads(p.read_text(encoding="utf-8"))

def compatibility(requirement, passage):
    objective=requirement.lower()
    if not ("inventory" in objective and ("ending" in objective or "period-end" in objective)
            and "explain" in objective):
        return "not_applicable"
    text=passage.lower()
    if re.search(r"cash flows?|cash provided by operating|cash used in operating|working capital",text):
        return "incompatible_cash_flow_or_working_capital"
    if re.search(r"(ending|period.end|year.end|balance.sheet|inventor(?:y|ies) balances?).{0,65}inventor|inventor(?:y|ies) balances?",text) and re.search(r"due to|driven by|because|attribut",text):
        return "scope_candidate_requires_source_review"
    return "unresolved_no_explicit_balance_causation"

def qualified(requirements, evaluations, byid):
    rows=[]; checks=[]
    for ev in evaluations:
        rid=ev["requirement_id"]
        req=next(q["description"] for q in requirements if q["requirement_id"]==rid)
        statuses={eid:compatibility(req,byid[eid]["text"]) for eid in ev["evidence_ids"] if eid in byid}
        checks.append({"requirement_id":rid,"citations":statuses})
        ev=dict(ev)
        if rid=="R2" and any(x!="not_applicable" for x in statuses.values()):
            ev["status"]="partial" if any(x=="scope_candidate_requires_source_review" for x in statuses.values()) else "unsupported"
            ev["reason"]="Direct period-end balance causation not independently confirmed. Inspect the accounting compatibility results."
            ev["evidence_ids"]=[eid for eid,status in statuses.items() if status=="scope_candidate_requires_source_review"]
        rows.append(ev)
    return rows, checks

load_dotenv(root/'.env')
settings=dict(model=os.getenv("OPENAI_MODEL") or "gpt-5.4-mini",reasoning_effort="none",max_tokens=2600,max_retries=0,timeout=60,use_responses_api=False)
regression=read(exp/'regression.json')['cases']
titles={"balance":"Consolidated Balance Sheets","flow":"Consolidated Statements of Cash Flows","income":"Consolidated Income Statement"}

def run(job):
    ticker,q,arm,c=job
    name=f'{ticker}-{q}-{arm}.json'
    output=dest/name
    previous=read(output) if output.exists() else None
    if previous and previous["status"]=="completed":return
    start=time.perf_counter()
    old=read(prior/name)
    source=regression[ticker][q]
    structured=source["verified_evidence"]
    byid={r["id"]:r for r in c["baseline"]+c["reranked"]}
    metrics=source["numeric_summary_only"]["items"] if arm=="integration" else []
    if arm=="integration":
        for r in structured:
            data=[f'{end}: {v["usd"]} USD; start={v["period_start"]}; {v["period_type"]}; citation={v["citation"]}' for end,v in r["values"].items()]
            byid[r["evidence_id"]]={"id":r["evidence_id"],"source_url":r["source_url"],
               "text":" | ".join([titles[r["statement"]],r["section"] or "",r["label"],*data])}
    selected=old["selected"]
    evidence=[byid[eid] for eid in selected]
    reqs=c["requirements"]
    payload={"question":c["question"],"required_evidence":reqs,"passages":evidence}
    if metrics:payload["verified_python_metrics"]=metrics
    diag={}
    result={"selected":selected,"model":settings["model"],"payload":payload,"evaluation_diagnostics":diag}
    try:
        model=ChatOpenAI(**settings)
        if previous and "raw_evaluations" in previous:
            raw=previous["raw_evaluations"]
            diag.update(previous["evaluation_diagnostics"])
            result["previous_final_attempt"]={k:previous.get(k) for k in ("error","final_usage")}
        else:
            _, raw=indexed_classification(model,payload,2600,diag.update)
        evaluations,checks=qualified(reqs,raw,byid)
        registry=validate_and_register_requirements(reqs,evaluations,set(selected))
        result.update(raw_evaluations=raw,accounting_checks=checks,registry=registry)
        final_inputs={"question":c["question"],"evidence":evidence,"financial_context":metrics,
                     "question_sufficiency":registry}
        answer=model.with_structured_output(EvidenceAnswer,method="json_schema",strict=True,include_raw=True).invoke([
           ("system",EVIDENCE_PROMPT + "\nA financial context entry with a metric ID is a verified Python calculation. Respect Python accounting compatibility restrictions. Preserve all unresolved requirements."),
           ("human",json.dumps(final_inputs,ensure_ascii=False))])
        parsed=answer["parsed"]
        result["final_usage"]=answer["raw"].usage_metadata
        if not parsed:raise ValueError(str(answer["parsing_error"]))
        metric_sources={m["metric_id"]:m["evidence_ids"] for m in metrics}
        result["raw_final_answer"]=parsed.model_dump()
        for claim in parsed.claims:
            claim.evidence_ids=list(dict.fromkeys(src for eid in claim.evidence_ids for src in metric_sources.get(eid,[eid])))
        check_citation_ids(parsed,evidence)
        final=parsed.model_dump()
        result["generated_final_answer"]=final
        req2=next(r["description"] for r in reqs if r["requirement_id"]=="R2")
        drops=[]
        for claim in final["claims"]:
            is_inventory_cause=bool(re.search(r"due to|driven by|because|attribut|reflect|primar|cause|explain",claim["claim"],re.I))
            if is_inventory_cause and any(compatibility(req2,byid[eid]["text"])!="not_applicable" for eid in claim["evidence_ids"]):
                drops.append(claim)
        result["final_answer"]={"claims":[x for x in final["claims"] if x not in drops],
          "blocked_claims":drops,"open_questions":list(dict.fromkeys(final["open_questions"]+[g["reason"] for g in registry["unconfirmed"]])),
          "citation_review":"Pending independent verification"}
        result["status"]="completed"
    except Exception as ex:
        result.update(status="error",error=f"{type(ex).__name__}: {ex}")
    result["seconds"]=time.perf_counter()-start
    output.write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str),encoding="utf8")
    print(name,result["status"],result.get("error",""),flush=True)

if __name__=="__main__":
    dest.mkdir(exist_ok=True)
    jobs=[]
    for f in sorted(prior.glob("*-ranked.json")):
        ticker=f.name.split("-")[0]
        for q,c in read(f)["questions"].items():
            jobs.extend((ticker,q,arm,c) for arm in ["baseline","integration"])
    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(run,jobs))
