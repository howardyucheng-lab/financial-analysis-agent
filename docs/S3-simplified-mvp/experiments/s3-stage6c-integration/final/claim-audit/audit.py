import json
from pathlib import Path

root=Path.home()/"Desktop/financial-analysis-agent/docs/S3-simplified-mvp/experiments/s3-stage6c-integration/final"
def read(p):
    return json.loads(p.read_text(encoding="utf8"))

# Codes group reviewers' findings for each saved claim, in saved claim order.
ok="supported_as_stated"
bg="supported_background_not_direct_answer"
frag="supported_subset_only"
scope="incorrect_accounting_scope"
cause="strategy_or_background_presented_as_realized_cause"
mixed="mixed_scope_needs_qualification"
J={
"AAPL": {
"CA": ([ok,frag],[ok]), "CL":([frag],[ok,ok]),
"INV":([bg],[ok]), "OCF":([ok],[ok]), "OPM":([],[ok]),
"REV":([bg,bg,bg],[ok,bg])},
"SBUX": {
"CA":([ok,scope],[ok,ok]), "CL":([scope,ok],[ok,ok]),
"INV":([],[]), "OCF":([ok],[ok]), "OPM":([ok],[ok]),
"REV":([ok,ok,ok],[ok,bg,bg])},
"WMT": {
"CA":([ok,frag,bg,bg],[ok,ok]), "CL":([ok,bg,frag,bg],[ok,ok]),
"INV":([frag,bg],[ok]), "OCF":([ok,ok],[ok]),
"OPM":([cause,ok,bg,bg],[ok,bg,bg,mixed]),
"REV":([ok,ok,ok,ok],[ok,ok,ok,ok])}}
# Baseline values must appear in the claims section, aligned to the question's scope.
# Approximate values are accepted at disclosed precision; surrounding gaps are not metric output.
baseline_r1={"AAPL":{"OCF"}, "SBUX":{"OCF","OPM"}, "WMT":{"OCF"}}
source=read(root/"source-review.json")["cases"]
assembly=read(root/"assembly/result.json")["cases"]
reasons={
 ok:"Citations support the values or narrative at the stated precision and scope.",
 bg:"Cited context is useful but does not itself establish the requested consolidated or period-specific explanation.",
 frag:"The claim is supportable, but covers only a subset of the required numeric items.",
 scope:"The 10-K balance sheet places the cited line items outside the current section.",
 cause:"Cited passages state management objectives, not the realized change driver claimed.",
 mixed:"The cited drivers refer to different gross margin or segment expense measures. The aggregate wording needs explicit scope qualifiers."}
cases={}
for ticker, topics in J.items():
    for topic, judgments in topics.items():
        q=f"Q_{topic}_001"
        key=f"{ticker}-{q}"
        for arm,codes in zip(("baseline","integration"),judgments,strict=True):
            name=f"{key}-{arm}"
            original=read(root/(name+".json"))
            answer=original["final_answer"]
            byid={row["id"]:row for row in original["payload"]["passages"]}
            r2=source[name]["source_review_status"]
            metrics=assembly[key]["verified_financial_metrics"] if arm=="integration" else []
            has_r1=bool(metrics) if arm=="integration" else topic in baseline_r1[ticker]
            claims=[]
            for i,(claim,code) in enumerate(zip(answer["claims"],codes,strict=True),1):
                citations=claim["evidence_ids"]
                assert citations and all(eid in byid for eid in citations)
                claims.append({**claim,"claim_number":i,"status":code,"reason":reasons[code],
                               "source_refs":[{"evidence_id":eid,"source_url":byid[eid].get("source_url"),
                                               "text_pointer":f"../{name}.json#/payload/passages/{list(byid).index(eid)}"} for eid in citations]})
            flagged=[x["claim_number"] for x in claims if x["status"] in {scope,cause,mixed}]
            gap_handled=r2=="supported" or bool(answer["open_questions"]) or (
                arm=="integration" and any(g["requirement_id"]=="R2" for g in assembly[key]["unconfirmed"]))
            numeric_gap=None if has_r1 else "The final claims omit some required comparative figures, components, or calculated period values, or use a mismatched scope."
            cases[name]={"case":key,"arm":arm,"r1_numeric_complete":has_r1,"r1_numeric_gap":numeric_gap,
                         "r2_source_status":r2,"r2_gap_disclosed":gap_handled,"claims":claims,
                         "claims_requiring_correction":flagged,"numeric_metrics":metrics,
                         "open_questions":answer["open_questions"],
                         "complete_answer_pass":has_r1 and r2=="supported" and not flagged,
                         "reliable_with_gaps_allowed":has_r1 and gap_handled and not flagged}
cases["WMT-Q_INV_001-baseline"]["review_correction"]="The actual A15 payload has only the current-period inventory value. Both dates are available in the original filing, but the model did not omit a prior value present in its own payload."
cases["SBUX-Q_INV_001-baseline"]["review_detail"]="Both balances appear in an open question but not as dedicated numeric claims. Under the answer presentation rubric, this is incomplete."
stats={}
for arm in ("baseline","integration"):
    group=[x for x in cases.values() if x["arm"]==arm]
    assert len(group)==18
    stats[arm]={field:sum(bool(x[field]) for x in group) for field in
                ("r1_numeric_complete","complete_answer_pass","reliable_with_gaps_allowed","claims_requiring_correction")}
    stats[arm]["claim_entries"]=sum(len(x["claims"]) for x in group)
out=root/"claim-audit"
out.mkdir(exist_ok=True)
(out/"result.json").write_text(json.dumps({"statistics":stats,"cases":cases},indent=2,ensure_ascii=False),encoding="utf8")
print(stats)
