"""The fallback rule: reader A (engine) stays primary; reader B only fills gaps; a disagreement is never resolved silently."""
from decimal import Decimal as D
def combine(a_value, b, engine_refused=False):
    """a_value: engine-verified USD value or None. b: one entry of reader B's values. -> (value or None, source, note)"""
    if engine_refused: return None, "filing_refused_by_engine", ""          # the fallback never overrides an identity refusal
    bv = D(b["value"]) if b and b.get("value") is not None else None; ok = bool(b) and b["status"] == "verified"
    if a_value is not None:
        a = D(str(a_value))
        if bv is not None and bv != a: return None, "conflict_review", f"engine {a} / fallback {bv} ({b['status']}: {b['reason']})"
        return a, "engine_confirmed_by_fallback" if ok else "engine_only", "" if ok else (b or {}).get("reason", "")
    if ok: return bv, "fallback_recovered", ""
    return None, "review_item" if b and (b["status"] == "review" or b.get("near")) else "unavailable", (b or {}).get("reason", "")
