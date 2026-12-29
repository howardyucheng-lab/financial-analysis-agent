"""Labels made by reading population-validation.json, before the rule was run on these filings. (index: scope, cause, note)"""
import hashlib, json
from pathlib import Path
H = Path(__file__).resolve().parent; P = json.loads((H / "population-validation.json").read_text(encoding="utf-8"))
C, L, O = "company", "local", "other"
S = {2: (C, "yes"), 3: (C, "yes", "net sales and total revenue both stated; cause is worldwide comparable sales"), 4: (C, "no", "only 'factors discussed above'"), 5: (L, "yes"), 6: (L, "no"), 7: (L, "yes", "section path is wrong (International under Walmart U.S.)"), 8: (L, "no"),
     9: (L, "yes"), 10: (L, "no"), 12: (C, "yes", "net sales, not total revenue (membership fees are separate)"), 13: (L, "yes", "component of revenue"), 14: (C, "no", "ambiguous: names a currency effect but does not explain the increase"), 15: (C, "yes", "net sales, not total revenue"),
     16: (C, "yes", "net sales, one factor only"), 17: (L, "yes", "component of revenue"), 20: (C, "no", "general description, no cause of the change"), 22: ("mixed", "no", "second sentence is by segment"), 25: (C, "yes"), 29: (C, "yes"), 31: (C, "yes"),
     32: (L, "no", "excludes Financial Products"), 33: (L, "yes"), 34: (C, "yes"), 35: (L, "yes", "Machinery, Power & Energy only"), 36: (L, "no", "Financial Products only"), 39: (L, "no"), 40: (L, "no", "also prior period"), 41: (L, "no"), 42: (L, "no", "also prior period"), 43: (L, "yes"),
     45: (L, "yes", "also prior period"), 47: (L, "yes"), 49: (L, "yes", "also prior period"), 51: (C, "yes"), 52: (C, "yes", "net income is discussed inside a cash-flow paragraph"), 56: (L, "yes"), 58: (C, "yes", "paragraph also covers interest income and debt")}
out = []
for i, x in enumerate(P):
    s = S.get(i, (O, "no")); out.append({"i": i, "t": x["t"], "id": x["id"], "q": x["q"], "scope": s[0], "cause": s[1], "note": s[2] if len(s) > 2 else ""})
raw = json.dumps(out, indent=0, ensure_ascii=False).encode("utf-8"); (H / "labels-validation.json").write_bytes(raw); (H / "LABELS.sha256").write_text(hashlib.sha256(raw).hexdigest() + "\n")
import collections; print(collections.Counter((r["scope"], r["cause"]) for r in out), (H / "LABELS.sha256").read_text())
