"""Replay MDLZ CA/CL with saved retrieval candidates at the Graph boundary."""

import json
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scripts"))

import run_s3_mvp as engine
from s3_report_composer import compose_question
from s3_workflow.question import build_question_graph


def read(path):
    return json.loads(path.read_bytes())


def main():
    source = HERE.parent / "mdlz-holdout-e2e/live-01"
    args = SimpleNamespace(**read(source / "settings.json"))
    keys = ("cik", "accession", "stem", "filed", "current", "prior")
    company = engine.structured.run_company(source, "MDLZ", tuple(getattr(args, key) for key in keys))
    company["requirements"] = engine.structured.evaluate(company)
    prior = read(source / "structured.json")["requirements"]
    changed = {qid for qid in prior if prior[qid] != company["requirements"][qid]}
    assert changed == {"Q_CA_001", "Q_CL_001"}, changed
    bank = read(HERE.parents[1] / "question-bank-s3-draft.json")
    questions = bank["questions"]
    output = {}
    for qid, expected_rows in (("Q_CA_001", 6), ("Q_CL_001", 7)):
        saved = read(source / f"{qid}.json")
        record = {"question_id": qid, "question": questions[qid]["question"]}
        context = engine.question_context(qid, questions[qid], company, [], [], None, args, record)

        def replay_retrieval(ctx):
            ctx.candidates = saved["candidates"]
            ctx.rec.update(candidates=ctx.candidates, structured_rows=ctx.rows)

        with patch.object(engine, "question_retrieval", replay_retrieval):
            state = build_question_graph().invoke({"execution": context, "trace": ()})
        assert state["trace"] == (
            "r1", "retrieval", "review_setup", "r2_registry", "registry_finalize",
            "final_answer_gate", "question_result",
        )
        assert len(record["evidence"]) == expected_rows
        anchors = {row["evidence_id"]: row["values"][args.current]["citation"] for row in context.rows}
        assert all("#" in anchors[item["id"]] and item["source_url"] for item in record["evidence"])
        assert not record["information_gaps"] and not record["claims"]
        output[qid] = {"trace": state["trace"], "registry": record["registry"],
                       "evidence": record["evidence"], "original_row_anchors": anchors,
                       "composer": compose_question(qid, record, {})}
    print(json.dumps(output, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
