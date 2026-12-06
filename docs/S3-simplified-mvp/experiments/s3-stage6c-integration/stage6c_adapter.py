"""Stage 6C adapter and offline merger regression."""
import argparse
import json
import sys
from decimal import Decimal
from pathlib import Path

from financial_analysis_agent.agent.experiments.s3_summary import build_final_summary

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "s3-stage6b-cross-company"))
from stage6b_prototype import merge


def adapt(company, question_id):
    requirement = company["requirements"][question_id]["R1"]
    filing = company["filing"]
    evidence, gaps = [], list(requirement["issues"])
    for row in requirement["rows"]:
        if row["status"] != "Verified":
            gaps.append(row["reason"])
            continue
        if not row["evidence_id"].startswith(filing["accession"] + "-") or not row["values"]:
            raise ValueError("Verified row missing matching filing provenance")
        for end, fact in row["values"].items():
            if fact["period_end"] != end or fact["dimensions"] or (
                fact["citation"].split("#")[0] != filing["source_url"]
            ) or not fact["context_id"]:
                raise ValueError("Verified fact has inconsistent provenance")
        evidence.append({**filing, **row, "question_id": question_id, "requirement": "R1", "unit": "USD"})
    return evidence, list(dict.fromkeys(gaps))


def numeric_summary(rows, selected, gaps, derived):
    rows = [row for row in rows if row["evidence_id"] in selected]
    metrics = []
    for row in rows:
        eid = row["evidence_id"]
        for end, fact in row["values"].items():
            metrics.append({"metric_id": f"{eid}:{end}", "label": row["label"],
                            "value": fact["usd"], "period": end, "unit": "USD",
                            "period_start": fact["period_start"],
                            "accounting_basis": row["section"] or row["statement"],
                            "evidence_ids": [eid], "source_urls": [fact["citation"]]})
        if row["metric"] in {"ocf", "revenue", "inventory"} and len(row["values"]) == 2:
            prior, current = sorted(row["values"])
            a, b = (Decimal(row["values"][end]["usd"]) for end in (prior, current))
            if a > 0:
                metrics.append({"metric_id": f"{eid}:yoy", "label": row["label"] + " YoY",
                                "value": str((b-a)/a*100), "unit": "%", "period": [prior, current],
                                "evidence_ids": [eid],
                                "source_urls": [row["values"][end]["citation"] for end in (prior,current)]})
    if derived and {row["metric"] for row in rows} >= {"revenue", "operating_income"}:
        inputs = [row for row in rows if row["metric"] in {"revenue", "operating_income"}]
        for key, value in derived.items():
            is_change = key == "percentage_point_change"
            metrics.append({"metric_id": f"operating-margin:{key}", "label": "Operating margin change" if is_change else "Operating margin",
                            "value": value if is_change else str(Decimal(value)*100),
                            "unit": "percentage points" if is_change else "%",
                            "period": sorted(inputs[0]["values"]) if is_change else key,
                            "evidence_ids": [row["evidence_id"] for row in inputs],
                            "source_urls": [fact["citation"] for row in inputs for end, fact in row["values"].items()
                                            if is_change or end == key]})
    return build_final_summary(metrics, [], rows, gaps)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("experiments", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    def read(path):
        return json.loads((args.experiments / path).read_text(encoding="utf-8"))

    stage6b = read("s3-stage6b-cross-company/result.json")
    semantic = read("s3-stage6-pilot/reranked.json")["questions"]
    guards = read("s3-stage6a-protection/result.json")["questions"]
    result = {}
    retained = 0
    for ticker, company in stage6b["companies"].items():
        result[ticker] = {}
        for qid, requirements in company["requirements"].items():
            rows, gaps = adapt(company, qid)
            ranked = [row["id"] for row in semantic[qid]["semantic_reranked"]] if ticker == "SBUX" else []
            merged = merge(rows, ranked)
            assert not merged["overflow"]
            assert set(row["evidence_id"] for row in rows) <= set(merged["selected"])
            baseline = guards[qid]["human_verified_baseline_evidence"] if ticker == "SBUX" else []
            assert set(baseline) <= set(merged["selected"])
            retained += len(baseline)
            result[ticker][qid] = {
                "r1_status": requirements["R1"]["status"], "r2_status": "Not Tested",
                "verified_evidence": rows, "merger": merged,
                "numeric_summary_only": numeric_summary(rows, merged["selected"],
                    [*gaps, "R2 has not been evaluated in Stage 6C."], requirements["R1"]["derived_margin"]),
                "semantic_source": "Stage 6 replay" if ranked else None,
            }
    overflow = merge([{"status": "Verified", "evidence_id": str(i), "requirement": "R1"} for i in range(16)], [])
    assert overflow["overflow"] and overflow["error"] and overflow["unmet_requirements"] == ["R1"]
    try:
        merge([{"status": "Unresolved", "evidence_id": "test", "requirement": "R1"}], [])
    except ValueError:
        pass
    else:
        raise AssertionError("Unresolved evidence reached merger")
    assert retained == 15
    assert all(q["r1_status"] == "Pass" for items in result.values() for q in items.values())
    assert sum(len(row["values"]) for c in stage6b["companies"].values() for row in c["rows"]) == 63
    args.output.write_text(json.dumps({"cases": result, "overflow_test": overflow, "guards_retained": retained,
                                      "status": "Partial", "new_api_calls": 0}, indent=2), encoding="utf-8")
    print("18 numeric cases, 15 guard IDs retained, overflow and unresolved rejection passed")


if __name__ == "__main__":
    main()
