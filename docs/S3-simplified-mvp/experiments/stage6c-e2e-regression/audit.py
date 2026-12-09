"""Source audit of the 18 fixed final responses. No API calls."""
import json
import statistics
from collections import Counter
from pathlib import Path

here = Path(__file__).resolve().parent

# Manual provisional review of the saved run against the cited filing source
# and independently verified Stage 6B numerical metrics.
reviews = {
    "AAPL-Q_CA_001": ("verified", ["numeric", "numeric"]),
    "AAPL-Q_CL_001": ("verified", ["numeric", "numeric"]),
    "AAPL-Q_INV_001": ("no_direct_in_pool", ["numeric"]),
    "AAPL-Q_OCF_001": ("no_direct_in_pool", ["numeric"]),
    "AAPL-Q_OPM_001": ("no_direct_in_pool", ["numeric", "gap_not_established_by_cited_rows"]),
    "AAPL-Q_REV_001": ("partial", ["numeric", "partial_americas_driver", "context_risk"]),
    "SBUX-Q_CA_001": ("verified", ["numeric", "numeric"]),
    "SBUX-Q_CL_001": ("verified", ["numeric", "numeric"]),
    "SBUX-Q_INV_001": ("no_direct_in_pool", ["numeric", "context_ocf_only"]),
    "SBUX-Q_OCF_001": ("verified", ["direct_ocf_drivers_and_offsets"]),
    "SBUX-Q_OPM_001": ("verified", ["direct_consolidated_margin_drivers"]),
    "SBUX-Q_REV_001": ("verified", ["direct_consolidated_revenue_drivers", "context_north_america", "context_international"]),
    "WMT-Q_CA_001": ("verified", ["numeric", "numeric"]),
    "WMT-Q_CL_001": ("verified", ["numeric", "numeric"]),
    "WMT-Q_INV_001": ("no_direct_in_pool", ["numeric"]),
    "WMT-Q_OCF_001": ("verified", ["direct_ocf_drivers_and_offset", "numeric"]),
    "WMT-Q_OPM_001": ("partial", ["numeric", "unsupported_causal_attribution",
                                  "context_strategy", "segment_scope_omitted", "context_segment_cost"]),
    "WMT-Q_REV_001": ("verified", ["direct_consolidated_revenue_drivers", "numeric"]),
}
notes = {
    "gap_not_established_by_cited_rows": "R1 financial rows do not establish the absence of a direct management explanation in the pool; that belongs in the gap registry.",
    "partial_americas_driver": "p0287 attributes Americas net sales, not consolidated net sales.",
    "context_risk": "p0203 describes generic risk factors, not realized current-period drivers.",
    "context_ocf_only": "p0487 explains inventory as part of operating cash flows; the claim is explicitly scoped and the ending balance remains unanswered.",
    "context_north_america": "p0431 adds North America context; it does not independently establish the consolidated bridge.",
    "context_international": "p0388 and p0437 add International context; they do not independently establish the consolidated bridge.",
    "unsupported_causal_attribution": "p0382 and p0371 state the objective and initiatives; they do not attribute the realized consolidated operating margin increase.",
    "context_strategy": "p0382 supports the stated margin strategy and its definition, not an explanation of realized margin movement.",
    "segment_scope_omitted": "p0433 provides a segment gross profit explanation; the answer should name the segment and distinguish gross profit rate from consolidated operating margin.",
    "context_segment_cost": "p0426 describes a segment operating expense rate, not consolidated operating margin.",
}


def cost(usage):
    cached = usage["input_token_details"].get("cache_read", 0)
    return ((usage["input_tokens"] - cached) * .75 + cached * .075 + usage["output_tokens"] * 4.5) / 1e6


def main():
    paths = sorted((here / "raw").glob("*.json"))
    assert {p.stem for p in paths} == reviews.keys()
    aggregate = Counter()
    seconds = {"evaluator": [], "final": [], "serial_estimate": []}
    cases = {}
    for p in paths:
        d = json.loads(p.read_text(encoding="utf8"))
        assert d["status"] == "completed"
        name = p.stem
        coverage, labels = reviews[name]
        generated = d["final_answer"]
        refs = d["registry"]
        metrics = d["final_inputs"]["financial_context"]
        assembled = d["assembled"]["items"]
        assert assembled == metrics
        assert all(m["period"] and m["unit"] and m["source_urls"] and m["evidence_ids"] for m in assembled)
        assert d["assembled"]["unresolved_items"] == generated["information_gaps"] == refs["unconfirmed"]
        assert all(g["reason"] in generated["open_questions"] for g in refs["unconfirmed"])
        assert len(labels) == len(generated["claims"]), name
        src = {row["id"]: row for row in d["final_inputs"]["evidence"]}
        claims = []
        for claim, label in zip(generated["claims"], labels):
            assert claim["evidence_ids"] and set(claim["evidence_ids"]) <= src.keys()
            claims.append({**claim, "source_review": label, "reason": notes.get(label),
                           "sources": [src[eid] for eid in claim["evidence_ids"]]})
        expected = ("unsupported" if coverage == "no_direct_in_pool"
                    else "partial" if coverage == "partial" else "supported")
        raw = d["checked_evaluator"]["requirements"]["R2"]["model"]
        guarded = refs["requirements"][1]["llm_evaluation"]["status"]
        assert refs["requirements"][1]["requirement_id"] == "R2"
        scope_overblock = expected == "supported" and guarded != expected
        partial_lost = expected == "partial" and guarded != expected
        flagged = [c["source_review"] for c in claims if c["source_review"] in (
            "unsupported_causal_attribution", "segment_scope_omitted", "gap_not_established_by_cited_rows")]
        aggregate.update({"numeric_cases_passed": 1, "metrics_preserved": len(metrics),
                          "completed": 1, "claims": len(claims),
                          "guard_blocks_sufficient": scope_overblock, "guard_loses_partial_state": partial_lost,
                          "gap_cases_preserved": bool(refs["unconfirmed"]), "gaps_preserved": len(refs["unconfirmed"]),
                          "evaluator_r2_status_correct": raw == expected, "guard_r2_status_correct": guarded == expected,
                          "reference_supported": expected == "supported", "reference_partial": expected == "partial",
                          "reference_unsupported": expected == "unsupported", "flagged_final_claims": len(flagged),
                          "final_claims_cases_flagged": bool(flagged),
                          "fully_answered_consistent": expected == guarded == "supported" and not flagged,
                          "aligned_complete_or_gap_preserved": expected == guarded and not flagged})
        e, f = d["evaluator_usage"], d["final_usage"]
        for stage, usage in (("evaluator", e), ("final", f)):
            aggregate[stage + "_input"] += usage["input_tokens"]
            aggregate[stage + "_output"] += usage["output_tokens"]
            aggregate[stage + "_cached"] += usage["input_token_details"].get("cache_read", 0)
            aggregate[stage + "_usd"] += cost(usage)
        seconds["evaluator"].append(d["evaluator_seconds"])
        seconds["final"].append(d["final_seconds"])
        seconds["serial_estimate"].append(d["evaluator_seconds"] + d["final_seconds"])
        cases[name] = {"r1_metric_count": len(metrics), "r2_reference": expected,
                       "retrieval": coverage, "retrieval_retested": False,
                       "evaluator_r2": raw, "guard_r2": guarded,
                       "guard_blocks_sufficient": scope_overblock, "guard_loses_partial_state": partial_lost,
                       "registry_gaps": refs["unconfirmed"], "final_flags": flagged, "claims": claims,
                       "evaluator_cost_estimated_usd": cost(e), "final_cost_estimated_usd": cost(f),
                       "evaluator_seconds": d["evaluator_seconds"], "final_seconds": d["final_seconds"]}
    totals = dict(aggregate)
    totals["latency_med_seconds"] = {k: statistics.median(v) for k, v in seconds.items()}
    totals["new_api_calls"] = len(paths)
    (here / "claim-audit.json").write_text(json.dumps({"totals": totals, "cases": cases}, ensure_ascii=False, indent=2) + "\n",
                                         encoding="utf8")
    print(json.dumps(totals, indent=2))


if __name__ == "__main__":
    main()
