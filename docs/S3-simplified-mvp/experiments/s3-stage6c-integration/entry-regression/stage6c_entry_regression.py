"""Opt-in S3 acceptance harness with frozen and live evaluation modes."""
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

root=Path(sys.argv[1]).resolve()
output=Path(sys.argv[2])
live="--live" in sys.argv[3:]
ex=root/"docs/S3-simplified-mvp/experiments"
stage=ex/"s3-stage6c-integration"
snap=ex/"s3-stage6b-cross-company"
sys.path[:0]=[str(root/"scripts"),str(stage),str(stage/"final")]

from stage6b_prototype import FILINGS, run_company, evaluate
from stage6c_adapter import adapt, merge, numeric_summary
from stage6c_final import qualified, titles, indexed_classification, settings, ChatOpenAI
from financial_analysis_agent.agent.experiments.s3_requirements import validate_and_register_requirements

def read(path):
    return json.loads(path.read_text(encoding="utf8"))

def main():
    bank=read(ex.parent/"question-bank-s3-draft.json")["questions"]
    prior=read(snap/"result.json")
    guard=read(ex/"s3-stage6a-protection/result.json")["questions"]
    source_review=read(stage/"final/source-review.json")["cases"]
    closeout=read(stage/"final/closeout.json")
    audit=read(stage/"final/claim-audit/result.json")["cases"]
    cases={}; guards=0
    with TemporaryDirectory() as tmp, ZipFile(snap/"source-cache.zip") as archive:
        for ticker in (["SBUX"] if live else FILINGS):
            for ext in ("html","json"):
                filename=f"{ticker}.{ext}"
                (Path(tmp)/filename).write_bytes(archive.read(filename))
            company=run_company(Path(tmp),ticker,FILINGS[ticker])
            assert company["rows"]==prior["companies"][ticker]["rows"]
            company["requirements"]=evaluate(company)
            rankings=read(stage/f"e2e/{ticker}-ranked.json")["questions"]
            for q,rank in rankings.items():
                if live and q!="Q_INV_001":
                    continue
                key=f"{ticker}-{q}-integration"
                saved=read(stage/"final"/f"{key}.json")
                rows,gaps=adapt(company,q)
                assert not gaps and company["requirements"][q]["R1"]["status"]=="Pass"
                merged=merge(rows,[r["id"] for r in rank["reranked"]])
                ids=merged["selected"]
                if ticker=="SBUX":
                    protected=guard[q]["human_verified_baseline_evidence"]
                    assert set(protected)<=set(ids)
                    guards+=len(protected)
                assert len(ids)==15 and not merged["overflow"]
                byid={r["id"]:r for r in rank["baseline"]+rank["reranked"]}
                for r in rows:
                    data=[f'{end}: {v["usd"]} USD; start={v["period_start"]}; {v["period_type"]}; citation={v["citation"]}' for end,v in r["values"].items()]
                    byid[r["evidence_id"]]={"id":r["evidence_id"],"source_url":r["source_url"],
                        "text":" | ".join([titles[r["statement"]],r["section"] or "",r["label"],*data])}
                evidence=[byid[eid] for eid in ids]
                derived=company["requirements"][q]["R1"]["derived_margin"]
                numeric=numeric_summary(rows,ids,[],derived)
                payload={"question":bank[q]["question"],"required_evidence":bank[q]["required_evidence"],
                         "passages":evidence,"verified_python_metrics":numeric["items"]}
                if ids!=saved["selected"] or payload!=saved["payload"]:
                    cases[key]={"status":"Needs fresh evaluation","selected":ids,"payload":payload}
                    continue
                diagnostics={}
                if live:
                    config={**settings,"model":saved["model"]}
                    _, raw=indexed_classification(ChatOpenAI(**config),payload,2600,diagnostics.update)
                else:
                    raw=saved["raw_evaluations"]
                reviewed, checks=qualified(payload["required_evidence"],raw,byid)
                registry=validate_and_register_requirements(payload["required_evidence"],reviewed,set(ids))
                assert not registry["validation_issues"]
                reference=closeout["after"] if key==closeout["updated_case"] else audit[key]
                assert numeric["items"]==reference["numeric_metrics"]
                refs=source_review[key]
                summary=numeric_summary(rows,ids,registry["unconfirmed"],derived)
                if refs["source_review_status"]!="supported":
                    summary["unresolved_items"].append("R2: available evidence does not fully establish the requested explanation.")
                    assert summary["unresolved_items"]
                if q=="Q_INV_001":
                    assert not registry["fully_answered"]
                claims=[] if live else [x for x in reference["claims"] if
                    x["status"] in {"supported_as_stated","supported_background_not_direct_answer","supported_subset_only"}]
                assert all(set(c["evidence_ids"])<=set(ids) for c in claims)
                cases[key]={"status":"Pass","summary":summary,"selected":ids,"registry":registry,
                            "compatibility":checks,"source_review":refs,"retained_claims":claims,
                            "diagnostics":diagnostics}
                print(key,"Pass",flush=True)
    assert len(cases)==(1 if live else 18)
    out={"mode":"live_requirement_evaluation" if live else "offline",
         "cases":cases,"guard_rows_retained":guards}
    output.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf8")
    assert all(r["status"]=="Pass" for r in cases.values())
    assert live or guards==15

if __name__=="__main__":
    main()
