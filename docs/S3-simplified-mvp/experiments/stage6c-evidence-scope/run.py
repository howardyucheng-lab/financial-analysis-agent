"""Isolated Apple REV replay with support scope from the saved Evaluator."""
from copy import deepcopy
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
repo = Path.home() / "Desktop/financial-analysis-agent"
exp = repo / "docs/S3-simplified-mvp/experiments"
sys.path.insert(0, str(exp / "stage6c-e2e-regression"))
import run_regression as runner

case = "AAPL-Q_REV_001"
before = runner.read(exp / "stage6c-mvp-integration/raw" / f"{case}.json")
evaluated = runner.read(exp / "stage6c-e2e-regression/raw" / f"{case}.json")
runner.here = here
runner.SYSTEM = before["system_prompt"]


def prepare(name, record, ref):
    original = before["final_inputs"]
    payload = deepcopy(original)
    auth = payload["evidence_authorization"]["R2"]
    raw = evaluated["raw_evaluator"]
    r2, = [r for r in raw["requirement_evaluations"] if r["requirement_id"] == "R2"]
    selected = set(auth["evidence_ids"])
    allowed = {}
    for link in raw["links"]:
        if link["requirement_id"] != "R2" or link["role"] not in {"partial", "direct"}:
            continue
        index = link["evidence_index"]
        source = evaluated["final_inputs"]["evidence"][index-1]
        eid = source["id"]
        if index not in r2["evidence_indices"] or eid not in selected:
            continue
        assessment = raw["passages"][f"p{index}"]
        if assessment["relevance"] != "highly_relevant":
            continue
        quote = link["source_quote"]
        assert quote and quote in source["text"]
        allowed[eid] = {"span":quote,"reason":assessment["reason"],"limitation":link["limitation"],
                        "passage_relevance":assessment["relevance"],"span_role":link["role"],
                        "requirement_support":r2["status"]}
    assert allowed and r2["status"] == auth["status"] == "partial"
    auth["evidence_ids"] = list(allowed)
    auth["authorized_spans"] = allowed
    auth["use"] = ("Summarize the saved assessment and its exact span only. A span-level role does not "
                   "upgrade requirement support. Preserve the stated regional limit in every claim; "
                   "do not infer reasons outside the permitted scope.")
    r1ids = set(payload["evidence_authorization"]["R1"]["evidence_ids"])
    payload["evidence"] = [
        source if source["id"] in r1ids else {**source, "text":allowed[source["id"]]["span"],
                                            "approved_scope":allowed[source["id"]]}
        for source in payload["evidence"] if source["id"] in r1ids or source["id"] in allowed
    ]
    reg = payload["question_sufficiency"]
    req, = [x for x in reg["requirements"] if x["requirement_id"] == "R2"]
    req["llm_evaluation"]["evidence_ids"] = list(allowed)
    assert reg["unconfirmed"] == before["registry"]["unconfirmed"]
    assert payload["financial_context"] == original["financial_context"]
    assert payload["comparison_period"] == original["comparison_period"]
    return {"case":name,"final_model":before["final_model"],"selected":[s["id"] for s in payload["evidence"]],
            "registry":reg,"final_inputs":payload,"system_prompt":runner.SYSTEM}


def main():
    runner.load_dotenv(repo / ".env")
    (here / "raw").mkdir(exist_ok=True)
    runner.prepare = prepare
    runner.run((case,None,None))
    after = runner.read(here / "raw" / f"{case}.json")
    assert after["status"] == "completed", after.get("error")
    final = after["final_answer"]
    assert final["information_gaps"] == before["final_answer"]["information_gaps"]
    assert after["assembled"]["items"] == before["assembled"]["items"]
    auth = after["final_inputs"]["evidence_authorization"]["R2"]
    eid, = auth["evidence_ids"]
    assert eid.endswith("-p0287")
    assert not any(s["id"].endswith("-p0203") for s in after["final_inputs"]["evidence"])
    supported = [c for c in final["claims"] if eid in c["evidence_ids"]]
    assert supported and all("Americas" in c["claim"] for c in supported)
    assert not any(i.endswith("-p0203") for c in final["claims"] for i in c["evidence_ids"])
    usage = after["final_usage"]
    cached = usage["input_token_details"].get("cache_read",0)
    cost = ((usage["input_tokens"]-cached)*.75+cached*.075+usage["output_tokens"]*4.5)/1e6
    result = {"before":before["final_answer"],"after":final,"authorization":auth,
              "verified_financial_metrics":after["assembled"]["items"],
              "before_usage":before["final_usage"],"after_usage":usage,
              "estimated_usd":cost,"seconds":after["final_seconds"]}
    runner.save(here / "comparison.json",result)
    print(result)

if __name__=="__main__":
    main()
