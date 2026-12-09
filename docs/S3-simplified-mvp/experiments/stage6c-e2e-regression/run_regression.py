"""Isolated fixed-evidence Stage 6C replay and fresh Final Answer generation."""
import ast
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from openai import LengthFinishReasonError
from financial_analysis_agent.agent.evidence import EvidenceAnswer, check_citation_ids
from financial_analysis_agent.agent.experiments.s3_requirements import validate_and_register_requirements
from financial_analysis_agent.agent.experiments.s3_summary import build_final_summary

here = Path(__file__).resolve().parent
repo = Path.home() / "Desktop/financial-analysis-agent"
exp = repo / "docs/S3-simplified-mvp/experiments"
prior = exp / "stage6c-expanded-model-ab"
sys.path[:0] = [str(prior), str(repo / "scripts")]
from score import read, save, score, rates
from run_investigation import EVIDENCE_PROMPT

# Read the existing Stage 6C generator's prompt suffix without running its batch entry point.
old_generator = exp / "s3-stage6c-integration/final/stage6c_final.py"
tree = ast.parse(old_generator.read_text(encoding="utf8"))
suffixes = [node.right.value for node in ast.walk(tree) if isinstance(node, ast.BinOp)
            and isinstance(node.left, ast.Name) and node.left.id == "EVIDENCE_PROMPT"
            and isinstance(node.right, ast.Constant)]
suffix, = suffixes
SYSTEM = EVIDENCE_PROMPT + suffix
MODEL = "gpt-5.4-mini-2026-03-17"


def prepare(name, record, ref):
    sources = record["sources"]
    ids = [src["id"] for src in sources]
    by_id = {src["id"]: src for src in sources}
    assert len(ids) == len(by_id) == 15
    payload = record["payload"]
    metrics = payload["verified_python_metrics"]
    archived = read(prior / "raw" / f"{name}--mini--1.json")
    checked = score(record, archived, ref)
    assert checked["parsed"] and not checked["errors"]
    original = checked["requirements"]
    assert all(r["citation_mapping_valid"] for r in original.values())
    r1 = ref["required_numeric_ids"]
    assert r1 and set(r1) <= by_id.keys()
    assert set(r1) == {eid for m in metrics for eid in m["evidence_ids"]}
    guard_links = [link for link in checked["links"] if link["requirement_id"] == "R2"]
    gate = original["R2"]
    support_ids = gate["guard_retained_ids"]
    # R1 is independently verified by the existing numeric assembly. R2 uses the existing
    # link-level Guard result, with unresolved mapped to the Registry's unsupported enum.
    r2_status = gate["guard_ceiling"]
    missing_reason = ("The archived source review and accounting guard did not confirm sufficient support for R2. "
                      + payload["required_evidence"][1]["description"])
    r2 = {"requirement_id": "R2", "status": "unsupported" if r2_status == "unresolved" else r2_status,
          "evidence_ids": support_ids,
          "reason": missing_reason if r2_status == "unresolved" else gate["reason"]}
    evaluations = [{"requirement_id": "R1", "status": "supported", "evidence_ids": r1,
                    "reason": "Verified Stage 6B filing rows and Python metrics."}, r2]
    registry = validate_and_register_requirements(payload["required_evidence"], evaluations, set(ids))
    assert not registry["validation_issues"]
    final_inputs = {"question": payload["question"], "evidence": sources, "financial_context": metrics,
                    "question_sufficiency": registry}
    return {"case": name, "final_model": MODEL, "selected": ids, "raw_evaluator": archived["parsed"],
            "evaluator_usage": archived["usage"], "evaluator_seconds": archived["seconds"],
            "checked_evaluator": checked, "guard_links": guard_links, "registry": registry,
            "final_inputs": final_inputs, "system_prompt": SYSTEM}


def run(job):
    name, record, ref = job
    path = here / "raw" / f"{name}.json"
    if path.exists():
        return
    result = prepare(name, record, ref)
    final_input = result["final_inputs"]
    metrics = final_input["financial_context"]
    sources = final_input["evidence"]
    gaps = result["registry"]["unconfirmed"]
    result["assembled"] = build_final_summary(metrics, [],
                                             [{**src, "evidence_id": src["id"]} for src in sources], gaps)
    result["final_answer"] = {"claims": [], "information_gaps": gaps,
                              "open_questions": [g["reason"] for g in gaps]}
    start = time.perf_counter()
    try:
        model = ChatOpenAI(model=MODEL, reasoning_effort="none", max_tokens=2600, max_retries=0,
                           timeout=60, use_responses_api=False)
        reply = model.with_structured_output(EvidenceAnswer, method="json_schema", strict=True, include_raw=True).invoke([
            ("system", SYSTEM), ("human", json.dumps(final_input, ensure_ascii=False))])
        raw = reply["raw"]
        result.update(final_raw=raw.content, final_usage=raw.usage_metadata, final_metadata=raw.response_metadata)
        answer = reply["parsed"]
        if answer is None:
            raise ValueError(str(reply["parsing_error"]))
        result["raw_final_answer"] = answer.model_dump()
        metric_sources = {m["metric_id"]: m["evidence_ids"] for m in metrics}
        for claim in answer.claims:
            claim.evidence_ids = list(dict.fromkeys(
                src for key in claim.evidence_ids for src in metric_sources.get(key, [key])))
        check_citation_ids(answer, sources)
        parsed = answer.model_dump()
        final_start = result["final_answer"]
        final_start["claims"] = parsed["claims"]
        final_start["open_questions"] = list(dict.fromkeys(parsed["open_questions"] + final_start["open_questions"]))
        result["status"] = "completed"
    except LengthFinishReasonError as exc:
        response = exc.completion
        u = response.usage
        result.update(status="error", error="LengthFinishReasonError",
                      final_raw=response.choices[0].message.content,
                      final_metadata={"id": response.id, "finish_reason": response.choices[0].finish_reason},
                      final_usage={"input_tokens": u.prompt_tokens, "output_tokens": u.completion_tokens,
                                   "total_tokens": u.total_tokens, "input_token_details": {
                                       "cache_read": getattr(u.prompt_tokens_details, "cached_tokens", None) or 0}})
    except Exception as exc:
        result.update(status="error", error=f"{type(exc).__name__}: {exc}")
    result["final_seconds"] = time.perf_counter() - start
    save(path, result)
    print(name, result["status"], result.get("error", ""), flush=True)


def main():
    rows = read(prior / "inputs.json")["cases"]
    references = read(prior / "source-review.json")
    jobs = [(name, record, references[name]) for name, record in rows.items() if not record.get("control")]
    assert len(jobs) == 18
    for job in jobs:
        prepare(*job)
    if "--prepare" in sys.argv:
        print("18 cases prepared")
        return
    load_dotenv(repo / ".env")
    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError("OpenAI credential unavailable")
    (here / "raw").mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=5) as pool:
        list(pool.map(run, jobs))


if __name__ == "__main__":
    main()
