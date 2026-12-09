"""Replay the four BC-32 requests, with one optional live call per saved request."""
import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace
from time import perf_counter

from s3_indexed_runner import indexed_classification, ChatOpenAI, load_dotenv
from financial_analysis_agent.agent.experiments.s3_requirements import validate_and_register_requirements

root = Path.home() / "Desktop/financial-analysis-agent"
old = root / "s3-req-live-20261202"
questions = ("Q_CA_001", "Q_INT_001", "Q_OCF_001", "Q_REV_001")
out = Path("bc32-indexed-retest")


def read(qid):
    return json.loads((old / f"{qid}-classification.json").read_text(encoding="utf-8"))


class Stub:
    def __init__(self, wire):
        self.wire = wire

    def with_structured_output(self, schema, **kwargs):
        def invoke(messages):
            payload = json.loads(messages[1][1])
            assert all(set(p) == {"index", "text"} for p in payload["passages"])
            try:
                parsed = schema.model_validate_json(self.wire)
            except ValueError as error:
                return self.response(None, error)
            return self.response(parsed, None)
        return SimpleNamespace(invoke=invoke)

    def response(self, parsed, error):
        raw = SimpleNamespace(content=self.wire, usage_metadata={"output_tokens": 42},
                              response_metadata={"finish_reason": "stop"})
        return {"raw": raw, "parsed": parsed, "parsing_error": error}


for qid in questions:
    payload = read(qid)["payload"]
    original_ids = [row["id"] for row in payload["passages"]]
    passage = {"relevance": "context", "reason": "Fixture", "limitation": ""}
    indexed = {f"p{i}": passage for i in range(1, 16)}
    evaluation = {"requirement_id": "R1", "status": "partial", "reason": "Fixture",
                  "evidence_indices": [15]}
    valid = {"passages": indexed, "requirement_evaluations": [evaluation]}
    wire = json.dumps(valid)
    saved = []
    reviews, evaluations = indexed_classification(Stub(wire), payload, 1800, saved.append)
    assert [row["evidence_id"] for row in reviews] == original_ids
    assert evaluations[0]["evidence_ids"] == [original_ids[-1]]
    assert saved[0]["finish_reason"] == "stop" and saved[0]["usage"]["output_tokens"] == 42
    bad_wires = [
        json.dumps({**valid, "passages": {k: v for k, v in indexed.items() if k != "p15"}}),
        json.dumps({**valid, "passages": {**indexed, "p16": passage}}),
        wire.replace('"p2":', '"p1":'),
        wire.replace("[15]", "[16]"),
        wire.replace("[15]", "[15, 15]"),
        wire.replace("[15]", '["15"]'),
    ]
    for bad in bad_wires:
        rejected = []
        try:
            indexed_classification(Stub(bad), payload, 1800, rejected.append)
        except ValueError:
            assert rejected[0]["integrity_error"]
        else:
            raise AssertionError("Invalid response accepted")
print("Offline: four saved inputs, four successful mappings, 24 invalid responses rejected.")

if "--live" in sys.argv:
    out.mkdir(exist_ok=False)
    load_dotenv(root / ".env")
    model = ChatOpenAI(model=os.getenv("OPENAI_MODEL") or "gpt-5.4-mini",
                       reasoning_effort="none", max_tokens=1800, max_retries=0,
                       timeout=60, use_responses_api=False)
    for qid in questions:
        old_result = read(qid)
        payload = old_result["payload"]
        expected = {row["id"] for row in payload["passages"]}
        required = {row["requirement_id"] for row in payload["required_evidence"]}
        saved = []
        started = perf_counter()
        error = None
        try:
            reviews, evaluations = indexed_classification(model, payload, 1800, saved.append)
        except Exception as exc:
            error = str(exc)
            reviews, evaluations = [], []
        record = saved[0] if saved else {}
        old_ids = [row["evidence_id"] for row in old_result["parsed"]["passages"]]
        new_ids = [row["evidence_id"] for row in reviews]
        old_requirements = old_result["parsed"]["requirement_evaluations"]
        registry = validate_and_register_requirements(payload["required_evidence"], evaluations, expected)
        record.update({
            "error": error, "elapsed_seconds": round(perf_counter() - started, 3),
            "registry": registry,
            "before": {"covered": len(expected.intersection(old_ids)),
                       "id_integrity": len(old_ids) == len(set(old_ids)) and set(old_ids) <= expected,
                       "requirement_rows": len(required.intersection(r["requirement_id"] for r in old_requirements)),
                       "accepted_requirement_rows": 0, "usage": old_result["usage"]},
            "after": {"covered": len(expected.intersection(new_ids)),
                      "id_integrity": error is None,
                      "accepted_requirement_rows": sum(
                          r["python_validation"]["valid"]
                          and r["llm_evaluation"]["status"] != "not_evaluated"
                          for r in registry["requirements"])},
        })
        (out / f"{qid}.json").write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
        print(qid, record["before"], record["after"], record.get("usage"), error, flush=True)
