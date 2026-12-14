"""Rule-level controls for cases without a replayable engine record: BC-75 (SHW) and BC-50 (CAT)."""
import json
from pathlib import Path
import replay as R

HERE = Path(__file__).resolve().parent
out = []
# BC-75: quote and path as used in the V1.1 review replay (v1.1-semantic-shadow dev-cases).
dev = json.loads((R.EXP / "v1.1-semantic-shadow/dev-cases.json").read_text(encoding="utf-8"))
case = next(c for c in dev if "Paint Stores Group increased" in c["input"]["quote"])
path = [s.strip() for s in case["input"]["heading"].split(">")]
src = {"id": case["passage_id"], "text": case["input"]["passage"], "section_path": path, "source_url": "x"}
span = {"quote": case["input"]["quote"], "support": "direct"}
html = (R.EXP / "final-e2e/live-SHW/SHW.html").read_text(encoding="utf-8-sig")
members = R.segment_members(html)
from types import SimpleNamespace
first = span["quote"].split(". ")[0] + "."
FM = {"prior": {"status": "verified", "fiscal_year": 2024, "period_end": "2024-12-31"},
      "target": {"status": "verified", "fiscal_year": 2025, "period_end": "2025-12-31"}}


def probe(quote, label):
    s = {**src, "text": src["text"]}
    base = R.ORIGINAL_ROLE(s, {"quote": quote, "support": "direct"}, "consolidated", {})
    row = {"case": "BC-75 SHW Paint Stores Group: " + label, "section_path": path, "quote": quote[:220], "current_rule": base,
           "ixbrl_segment_members": sorted(members)}
    if base[1] != "unconfirmed_financial_scope":
        row["candidate_rule"] = base
        row["note"] = "Decided by the existing rule; the candidate is not reached, so unchanged (not worse, not fixed)."
        return row
    # No saved Sol/Mini output exists for SHW. Adversarial assumption: both models wrongly agree on a consolidated basis.
    sol = {"target_basis": "consolidated_net_sales", "claims": []}
    ctx = SimpleNamespace(args=SimpleNamespace(fiscal_metadata=FM), candidates=[s],
                          rec={"sol": {"parsed": sol}, "mini": {"parsed": {"links": [
                              {"requirement_id": "R2", "evidence_index": 1, "role": "direct"}]}}})
    R.STATE.update(ctx=ctx, log=[], docs_by_id={s["id"]: s}, members=members)
    cand = R.candidate_role(s, {"index": 1, "quote": quote, "support": "direct", "basis": "consolidated_net_sales",
                                "period_matches": True}, "consolidated", {})
    row["candidate_rule_if_both_models_err"] = cand
    row["candidate_checks"] = R.STATE["log"][-1] if R.STATE["log"] else None
    row["note"] = ("No saved model output; this assumes both models misjudge the scope. The heading is not a segment "
                   "member, so only the semantic condition stands between this passage and authorization.")
    return row


out.append(probe(first, "first sentence (as documented in BC-75)"))
out.append(probe(span["quote"], "full passage"))
# BC-50: fault-injection record uses the Sol scope-override schema (scope_alignment), not the engine Review schema.
cat = json.loads((R.EXP / "sol-scope-override-fault-injection/run-01/cat-mixed.json").read_text(encoding="utf-8"))
q = cat["injected_mini"]["links"][0]["source_quote"]
src = {"id": "cat-p0322", "text": q, "section_path": ["Item 7. MD&A", "Liquidity and Capital Resources"], "source_url": "x"}
base = R.ORIGINAL_ROLE(src, {"quote": q, "support": "direct"}, "consolidated", {})
out.append({"case": "BC-50 CAT p0322 (fault injection)", "replayable_through_engine": False,
            "reason": "no saved engine record or filing HTML; Sol output uses the scope-override schema without basis/target_basis",
            "current_rule_on_quote_with_assumed_path": base,
            "note": "With an assumed MD&A cash-flow path the existing rule authorizes it as company_level_section; the candidate is not reached. Real path unknown (no saved record)."})
(HERE / "rule-level-controls.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
for o in out: print(json.dumps(o, ensure_ascii=False)[:600])
