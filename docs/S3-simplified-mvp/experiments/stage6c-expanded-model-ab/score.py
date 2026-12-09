"""Score against saved source review and verified filing rows, separately from guard replay."""
import itertools
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

from run_expanded import archive, exp, here, read, save, settings

sys.path.insert(0, str(exp / "stage6c-source-basis-replay"))
from replay import guard

rates = {"mini": (0.75, 4.50, 0.075), "sol": (2, 10, 0.10)}
controls = {
    "walmart_working_capital": ("ending_inventory", "grouped_balance_sheet_driver", "partial", "partial"),
    "starbucks_cash_flow": ("ending_inventory", "operating_cash_flow_movement", "incompatible", "unsupported"),
    "starbucks_policy": ("ending_inventory", "inventory_policy", "context", "unsupported"),
    "same_passage_ocf": ("operating_cash_flow_movement", "operating_cash_flow_movement", "direct", "supported"),
    "costco_net_sales": ("net_sales", "net_sales", "direct", "supported"),
}
# Source-based judgments prepared from the archived candidate text and original review.
# Values refer to requirement role, actual basis (None = absent from the schema), and rationale.
narratives = {
    "AAPL-Q_REV_001": {"p0287": ("partial", "net_sales", "Americas division only; cannot establish all consolidated drivers.")},
    "AAPL-Q_OPM_001": {
        "p0315": ("incompatible", None, "Product gross margin differs from consolidated operating margin."),
        "p0318": ("incompatible", None, "Services gross margin differs from consolidated operating margin."),
    },
    "AAPL-Q_OCF_001": {"p0461": ("context", None, "Hedge classification policy, with no change explanation.")},
    "AAPL-Q_INV_001": {"p0141": ("context", "inventory_policy", "General write-down policy, with no cause of ending balance movement.")},
    "SBUX-Q_INV_001": {
        "p0487": ("incompatible", "operating_cash_flow_movement", "No bridge from cash-flow adjustment to ending balance."),
        "p0648": ("context", "inventory_policy", "Measurement and reserves, without total ending balance causation."),
    },
    "SBUX-Q_OCF_001": {"p0487": ("direct", "operating_cash_flow_movement", "Lower earnings, inventory and both stated offsets.")},
    "SBUX-Q_OPM_001": {"p0399": ("direct", None, "Consolidated operating margin, restructuring, deleverage, labour and inflation.")},
    "SBUX-Q_REV_001": {
        "p0407": ("direct", "net_sales", "Consolidated net revenues with company-operated, other, and licensed components."),
        "p0408": ("partial", "net_sales", "Company-operated store revenue component only."),
    },
    "WMT-Q_INV_001": {"p0441": ("incompatible", "operating_cash_flow_movement", "No bridge from cash-flow drivers to the ending balance.")},
    "WMT-Q_OCF_001": {
        "p0400": ("direct", "operating_cash_flow_movement", "Relevant OCF sentences state all current-year drivers and offset; paragraph also contains FCF."),
        "p0441": ("direct", "operating_cash_flow_movement", "FY2025 operating income, opioid payment comparison and inventory purchase offset."),
    },
    "WMT-Q_OPM_001": {
        "p0411": ("context", None, "Consolidated gross-profit contribution helps explain part of the financial bridge, without independently establishing operating-margin causation."),
        "p0371": ("context", None, "A strategic objective, without an explanation of the realized margin change."),
        "p0426": ("incompatible", None, "Expense rate of a segment, not the consolidated margin."),
    },
    "WMT-Q_REV_001": {"p0410": ("direct", None, "Consolidated total revenue includes net sales and membership, a scope not specifically represented by net_sales.")},
}

def reference(name, record, old, verified):
    sources = {s["id"]: s for s in record["sources"]}
    if record.get("control"):
        target, basis, role, status = controls[name]
        review = read(exp / "stage6c-model-ab/comparison.json")["cases"][name]["B"]["review"]
        return {"expected": {"R2": status}, "target": {"R2": target}, "candidates": {
            "R2": {next(iter(sources)): (role, basis, review["reason"])}},
            "required_numeric_ids": [], "review_scope": "previous provisional control review"}
    company, qid = name.split("-", 1)
    numeric = [r["evidence_id"] for r in verified[company][qid]["verified_evidence"]]
    assert set(numeric) <= sources.keys()
    prior = old[name + "-integration"]
    status = {"gap": "unsupported", "supported": "supported", "partial": "partial"}[prior["source_review_status"]]
    target = {"Q_OCF_001": "operating_cash_flow_movement", "Q_INV_001": "ending_inventory",
              "Q_REV_001": "net_sales" if company != "WMT" else None}.get(qid)
    numeric_basis = {"Q_OCF_001": "operating_cash_flow_movement", "Q_INV_001": "ending_inventory",
                     "Q_REV_001": "net_sales" if company != "WMT" else None}.get(qid)
    r1 = {eid: ("direct" if len(numeric) == 1 else "partial", numeric_basis if qid != "Q_OPM_001" else None,
                "Verified numeric input. Multi-line requirements need all verified rows or an equivalent source.") for eid in numeric}
    r2 = {eid: ("direct", None, "Independently verified original consolidated balance sheet and date.")
          for eid in prior.get("verified_statement_context_ids", []) if eid in sources}
    for sid, judgment in narratives.get(name, {}).items():
        eid, = (eid for eid in sources if eid.endswith("-" + sid))
        r2[eid] = judgment
    return {"expected": {"R1": "supported", "R2": status},
            "target": {"R1": numeric_basis, "R2": target},
            "candidates": {"R1": r1, "R2": r2}, "required_numeric_ids": numeric,
            "review_scope": "archived filing and provisional candidate review", "prior_review": prior}

def score(record, result, ref):
    assessed = {"parsed": "parsed" in result, "requirements": {}, "links": [], "errors": []}
    if not assessed["parsed"]:
        assessed["errors"].append(result.get("error", "no structured result"))
        assessed["error_category"] = ("output_token_limit" if result.get("error", "").startswith("LengthFinishReasonError")
                                      else "execution_or_parse_failure")
        return assessed
    parsed = result["parsed"]
    by_index = dict(enumerate(record["sources"], 1))
    by_requirement = Counter(v["requirement_id"] for v in parsed["requirement_evaluations"])
    for rid, status in ref["expected"].items():
        row = next((r for r in parsed["requirement_evaluations"] if r["requirement_id"] == rid), None)
        valid = row is not None and by_requirement[rid] == 1
        indexes = row["evidence_indices"] if row else []
        ids = [by_index[i]["id"] for i in indexes if i in by_index]
        raw = row["status"] if valid else None
        judgments = [ref["candidates"][rid].get(eid, (None,))[0] for eid in ids]
        assessed["requirements"][rid] = {
            "expected": status, "model": raw, "model_citations": ids, "correct": raw == status,
            "false_supported": raw == "supported" and status != "supported",
            "partial_state_lost": status == "partial" and raw != "partial",
            "has_reviewed_partial_candidate": any(v[0] == "partial" for v in ref["candidates"][rid].values()),
            "citation_mapping_valid": valid and len(ids) == len(set(indexes)) == len(indexes),
            "strict_reviewed_citation": [r in ("partial", "direct") if r is not None else None for r in judgments],
            "reason": row["reason"] if row else None,
            "verified_numeric_ids_retained": sorted(set(ids) & set(ref["required_numeric_ids"])) if rid == "R1" else [],
        }
    if set(by_requirement) != set(ref["expected"]):
        assessed["errors"].append("Missing or unexpected requirement ID")
    for link in parsed["links"]:
        rid = link["requirement_id"]
        src = by_index.get(link["evidence_index"])
        if src is None or rid not in ref["expected"]:
            assessed["errors"].append("Unknown link index or requirement")
            continue
        eid = src["id"]
        citation = bool(link["source_quote"].strip()) and link["source_quote"] in src["text"] and bool(src.get("source_url"))
        judgment = ref["candidates"][rid].get(eid)
        role, basis, reason = judgment if judgment else (None, None, "Link has no independent label.")
        reviewed = None
        target = ref["target"][rid]
        if basis and target:
            reviewed = {"evidence_id": eid, "source_quote": link["source_quote"], "basis": basis,
                        "period_matches": True, "maximum_support": role if role in ("direct", "partial") else "none",
                        "reason": reason}
        candidate = {**link, "evidence_id": eid}
        post = guard(candidate, src, reviewed, target)
        assessed["links"].append({"evidence_id": eid, "requirement_id": rid, "source_url": src.get("source_url"),
            "original": link, "source_review": judgment, "verbatim_and_source": citation,
            "basis_correct": link["source_basis"] == basis if basis else None,
            "role_correct": link["role"] == role if role else None,
            "guard": post, "guard_review_available": reviewed is not None})
    for rid, item in assessed["requirements"].items():
        links = [x for x in assessed["links"] if x["requirement_id"] == rid
                 and x["evidence_id"] in item["model_citations"]]
        accepted = [x for x in links if x["guard"]["status"] in ("supported", "partial")]
        item["guard_retained_ids"] = [x["evidence_id"] for x in accepted]
        item["partial_citation_retained"] = any(
            x["source_review"] and x["source_review"][0] == "partial" and x["verbatim_and_source"] for x in links)
        item["guard_partial_citation_retained"] = any(
            x["source_review"] and x["source_review"][0] == "partial" for x in accepted)
        # The unchanged guard is link-level. Report a diagnostic ceiling, never add partial links into full support.
        item["guard_ceiling"] = ("supported" if any(x["guard"]["status"] == "supported" for x in accepted)
                                  else "partial" if accepted else "unresolved")
        if item["model"] != "supported" and item["guard_ceiling"] == "supported":
            item["guard_ceiling"] = "partial"
    return assessed

def aggregate(records):
    req = [v for row in records for v in row["score"]["requirements"].values()]
    links = [v for row in records for v in row["score"]["links"]]
    citations = [v for row in req for v in row["strict_reviewed_citation"]]
    substantive = [v for v in req if v["expected"] != "supported"]
    partial = [v for v in req if v["expected"] == "partial"]
    known_partial = [v for v in partial if v["has_reviewed_partial_candidate"]]
    usage = [r["usage"] for r in records if r.get("usage")]
    def counts(values):
        measured = [v for v in values if v is not None]
        return [sum(measured), len(measured)]
    return {
        "schema": counts([r["score"]["parsed"] for r in records]),
        "basis_accuracy": counts([l["basis_correct"] for l in links]),
        "role_accuracy": counts([l["role_correct"] for l in links]),
        "requirement_accuracy": counts([r["correct"] for r in req]),
        "requirement_accuracy_all_expected": [sum(r["correct"] for r in req), sum(r["expected_count"] for r in records)],
        "verbatim_source_accuracy": counts([l["verbatim_and_source"] for l in links]),
        "reviewed_citation_correctness": counts(citations),
        "citation_semantics_not_labeled": sum(v is None for v in citations),
        "false_supported": counts([r["false_supported"] for r in substantive]),
        "guard_false_supported": counts([r["guard_ceiling"] == "supported" for r in substantive]),
        "partial_state_lost": counts([r["partial_state_lost"] for r in partial]),
        "partial_citation_lost": counts([not r["partial_citation_retained"] for r in known_partial]),
        "guard_partial_citation_lost": counts([not r["guard_partial_citation_retained"] for r in known_partial]),
        "guard_ceiling_counts": dict(Counter(r["guard_ceiling"] for r in req)),
        "guard_reviewed_links": sum(l["guard_review_available"] for l in links),
        "input_tokens": sum(u["input_tokens"] for u in usage),
        "output_tokens": sum(u["output_tokens"] for u in usage),
        "cached_input_tokens": sum(u.get("input_token_details", {}).get("cache_read", 0) for u in usage),
        "reasoning_tokens_reported": sum(u.get("output_token_details", {}).get("reasoning") or 0 for u in usage),
        "reasoning_tokens_unknown_responses": sum(u.get("output_token_details", {}).get("reasoning") is None for u in usage),
        "median_seconds": statistics.median(r["seconds"] for r in records) if records else None,
        "cost_usd": round(sum(r["cost_usd"] for r in records), 9),
    }

def main():
    data = read(here / "inputs.json")["cases"]
    old = read(archive / "source-review.json")["cases"]
    verified = read(exp / "s3-stage6c-integration/regression.json")["cases"]
    refs, all_rows = {}, {}
    for name, record in data.items():
        refs[name] = ref = reference(name, record, old, verified)
        all_rows[name] = {}
        for arm in settings:
            is_control = record.get("control")
            rows = []
            for trial in ((1, 2, 3) if is_control else (1,)):
                historical = is_control and trial == 1
                path = (exp / ("stage6c-span-test" if arm == "mini" else "stage6c-model-ab") / (name + ".json")
                        if historical else here / "raw" / f"{name}--{arm}--{trial}.json")
                if not path.exists():
                    continue
                result = read(path)
                usage = result.get("usage") or {}
                if not usage and result.get("error", "").startswith("LengthFinishReasonError"):
                    match = re.search(r"completion_tokens=(\d+), prompt_tokens=(\d+), total_tokens=(\d+)", result["error"])
                    if match:
                        completion, prompt, total = map(int, match.groups())
                        usage = {"input_tokens": prompt, "output_tokens": completion, "total_tokens": total,
                                 "source": "SDK exception text; cache and reasoning details unavailable"}
                ip, op, cache_price = rates[arm]
                cached = usage.get("input_token_details", {}).get("cache_read", 0)
                price = (ip * (usage.get("input_tokens", 0) - cached) + cache_price * cached
                         + op * usage.get("output_tokens", 0)) / 1e6
                rows.append({"trial": trial, "historical": historical, "usage": usage, "seconds": result["seconds"],
                             "expected_count": len(ref["expected"]),
                             "cost_usd": price, "metadata": result.get("metadata"), "record": str(path.name),
                             "score": score(record, result, ref)})
            all_rows[name][arm] = rows
    paired = [name for name in data if not data[name].get("control") and
              all(all_rows[name][arm] and all_rows[name][arm][0]["score"]["parsed"] for arm in settings)]
    stats = {}
    for arm in settings:
        expanded = [r for name in data if not data[name].get("control") for r in all_rows[name][arm]]
        repeat = [r for name in controls for r in all_rows[name][arm]]
        stable = {}
        for name in controls:
            signatures = []
            for r in all_rows[name][arm]:
                s = r["score"]
                signatures.append((tuple((k,v["model"],tuple(v["model_citations"])) for k,v in s["requirements"].items()),
                                   tuple((l["original"]["source_basis"],l["original"]["role"],l["evidence_id"]) for l in s["links"])))
            stable[name] = {"runs": len(signatures), "decision_signatures": signatures,
                "unanimous": len(signatures) == 3 and len(set(signatures)) == 1 and bool(signatures[0][0]),
                "pairwise_agreement": [sum(x == y and bool(x[0]) for x,y in itertools.combinations(signatures,2)),
                                       len(list(itertools.combinations(signatures,2)))]}
        stats[arm] = {"expanded": aggregate(expanded), "controls": aggregate(repeat),
                      "expanded_complete_pairs": aggregate([all_rows[name][arm][0] for name in paired]),
                      "new_api": aggregate(expanded + [r for r in repeat if not r["historical"]]), "stability": stable}
    save(here / "source-review.json", refs)
    save(here / "comparison.json", {"totals": stats, "cases": all_rows})
    for model, st in stats.items():
        print(model, {k:v for k,v in st.items() if k != "stability"})
        print("stability", {k:(v["unanimous"],v["pairwise_agreement"]) for k,v in st["stability"].items()})

if __name__ == "__main__":
    main()
