"""Opt-in S3 integration check using the sealed Starbucks filing and saved model outputs."""
import json
import sys
from dataclasses import fields
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

root = Path(sys.argv[1]).resolve()
output = Path(sys.argv[2])
experiments = root / "docs/S3-simplified-mvp/experiments"
stage = experiments / "s3-stage6c-integration"
snapshot = experiments / "s3-stage6b-cross-company"
sys.path[:0] = [str(root / "scripts"), str(stage), str(stage / "final")]

from run_s3_selected_batch import select_from_saved_facts, replay_selected_batch
from financial_analysis_agent.ingestion import FinancialFact
from financial_analysis_agent.agent.experiments.s3_requirements import validate_and_register_requirements
from stage6b_prototype import FILINGS, run_company, evaluate
from stage6c_adapter import adapt, merge, numeric_summary
from stage6c_final import qualified


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def run():
    qid = "Q_INV_001"
    bank = read(experiments.parent / "question-bank-s3-draft.json")
    source = read(experiments / "sbux-screen-selection-2026-12-01/s3_real_screening_trial_result.json")
    keys = [field.name for field in fields(FinancialFact)]
    selection = select_from_saved_facts([{k: row[k] for k in keys} for row in source["facts"]],
                                       bank, "SBUX", 2024, 2025)
    selected_question = next(q for q in selection["questions"] if q["question_id"] == qid)
    with TemporaryDirectory() as tmp, ZipFile(snapshot / "source-cache.zip") as archive:
        sources = Path(tmp)
        for filename in ("SBUX.html", "SBUX.json"):
            (sources / filename).write_bytes(archive.read(filename))
        company = run_company(sources, "SBUX", FILINGS["SBUX"])
    company["requirements"] = evaluate(company)
    rows, gaps = adapt(company, qid)
    ranked = read(stage / "e2e/SBUX-ranked.json")["questions"][qid]
    saved = read(stage / "final/SBUX-Q_INV_001-integration.json")
    requirements = bank["questions"][qid]["required_evidence"]
    assert ranked["requirements"] == requirements
    assert ranked["question"] == selected_question["question"] == saved["payload"]["question"]
    merged = merge(rows, [row["id"] for row in ranked["reranked"]])
    assert merged["selected"] == saved["selected"], "Saved evaluation requires identical candidates"
    assert len(merged["selected"]) == 15 and not merged["overflow"]
    passages = {r["id"]: r for r in saved["payload"]["passages"]}
    checks, compatibility = qualified(requirements, saved["raw_evaluations"], passages)
    registry = validate_and_register_requirements(requirements, checks, set(merged["selected"]))
    assert not registry["fully_answered"] and not registry["validation_issues"]
    r2 = next(r for r in registry["requirements"] if r["requirement_id"] == "R2")
    assert r2["llm_evaluation"]["status"] == "unsupported"
    assert any(eid.endswith("-p0487") and status == "incompatible_cash_flow_or_working_capital"
               for check in compatibility for eid, status in check["citations"].items())
    summary = numeric_summary(rows, merged["selected"], gaps + registry["unconfirmed"], {})
    metrics = summary["items"]
    expected = {"2024-09-29": Decimal("1777300000"), "2025-09-28": Decimal("2185600000")}
    assert {m["period"]: Decimal(m["value"]) for m in metrics if m["unit"] == "USD"} == expected
    assert next(Decimal(m["value"]).quantize(Decimal(".01")) for m in metrics if m["unit"] == "%") == Decimal("22.97")
    row, = rows
    assert row["evidence_id"].endswith("-t0025-r008")
    assert all(v["citation"].startswith(row["source_url"] + "#") for v in row["values"].values())
    for m in metrics:
        dates = m["period"] if isinstance(m["period"], list) else [m["period"]]
        assert m["evidence_ids"] == [row["evidence_id"]]
        assert set(m["source_urls"]) == {row["values"][date]["citation"] for date in dates}
    result = replay_selected_batch({**selection, "questions": [selected_question]}, [
        {**selected_question, "status": "completed_with_gap", "summary": summary,
         "registry": registry, "compatibility": compatibility, "merger": merged,
         "verified_evidence": rows, "source_hashes": company["source_hashes"]}])
    result["acceptance"] = "Pass: offline integration pilot"
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf8")
    print("PASS: selected by S3 screening; 15 candidates; verified balances, YoY, source anchors, and R2 gap")


if __name__ == "__main__":
    run()
