"""1 foot the printed income statements of CF, DVN, SHW from text only; 2 the combination rule with simulated disagreements;
3 values the engine verifies itself once the fallback supplies the table; 4 evidence behind the recovered values.  python final_checks.py"""
import collections, json, re
from decimal import Decimal as D
from bs4 import BeautifulSoup
import sr_common as C
from combine import combine
J = lambda n: json.loads((C.HERE / n).read_text(encoding="utf-8"))
def text_rows(html, table):
    out = []
    for tr in BeautifulSoup(html, "html.parser").find_all("table")[table - 1].find_all("tr"):
        c = [" ".join(x.get_text(" ").split()) for x in tr.find_all(["td", "th"])]; n = []
        for x in c[1:]:
            y = x.replace("$", "").replace(",", "").replace(" ", "")
            if re.fullmatch(r"\(?\d+(?:\.\d+)?\)?", y): n.append(D(y.strip("()")) * (-1 if y.startswith("(") else 1))
            elif y in {"—", "-"}: n.append(D(0))
        if c and n: out.append((c[0], n))
    return out
def main():
    B, R, A, T, P = J("reader-b.json"), J("comparison.json"), J("engine-baseline.json"), J("truth.json"), J("replay.json"); cs = {c[0]: c for c in C.cases()}; out = {}
    F = {"CF-2025": [("Net sales", "- Cost of sales", "= Gross margin"), ("Gross margin", "- Total other operating", "+ Equity in earnings", "= Operating earnings"), ("Operating earnings", "- Interest expense", "- Interest income", "- Loss on debt", "- Other non-operating", "= Earnings before income taxes"), ("Earnings before income taxes", "- Income tax", "= Net earnings"), ("Net earnings", "- Less: Net earnings attributable to noncontrolling", "= Net earnings attributable to common")],
         "DVN-2025": [("Oil, gas and NGL sales", "+ Oil, gas and NGL derivatives", "+ Marketing and midstream revenues", "= Total revenues"), ("Production expenses", "+ Exploration", "+ Marketing and midstream expenses", "+ Depreciation", "+ Asset impairments", "+ Asset dispositions", "+ General and", "+ Financing costs", "+ Other, net", "= Total expenses"), ("Total revenues", "- Total expenses", "= Earnings before"), ("Earnings before", "- Income tax", "= Net earnings"), ("Net earnings", "- Net earnings attributable to noncontrolling", "= Net earnings attributable to Devon")],
         "SHW-2025": [("Net sales", "- Cost of goods sold", "= Gross profit"), ("Gross profit", "- Selling, general", "- Other general", "- Impairment", "- Interest expense", "- Interest income", "- Other expense", "= Income before"), ("Income before", "- Income taxes", "= Net income")]}
    for c, eqs in F.items():
        rows = text_rows(C.case_html(cs[c]), B[c]["statements"]["income"]["tables"][0])
        def g(name, i):
            hit = [n for l, n in rows if l == name] or [n for l, n in rows if l.lower().startswith(name.lower())]; return hit[0][i] if hit else None
        for eq in eqs:
            for i in (0, 1):
                v = g(eq[0], i); parts = [(t[0], g(t[2:], i)) for t in eq[1:-1]]; right = g(eq[-1][2:], i)
                if v is None or right is None or any(p is None for _, p in parts): print("  FOOT not found", c, eq, i); continue
                s = v + sum(p if o == "+" else -p for o, p in parts); out.setdefault("footing", []).append([c, " ".join(eq), i, str(s), str(right), s == right]); print("  FOOT", c, ["current", "prior"][i], " ".join(eq)[:110], s, right, "OK" if s == right else "DIFF")
    both = [r for r in R if r["engine"] and r["fallback"]]; n = collections.Counter()
    for r in both:
        for f in (D(1000), D("0.001"), D(-1)):
            for st in ("verified", "review"):
                bad = str(D(r["fallback"]) * f)
                if D(bad) == D(r["engine"]): continue
                v, s, _ = combine(D(r["engine"]), {"value": bad, "status": st, "reason": "simulated"}); n["flagged, nothing selected" if v is None and s == "conflict_review" else "MISSED"] += 1
    print("SIMULATED DISAGREEMENTS", dict(n)); out["simulated_disagreements"] = dict(n)
    rec = [r for r in R if r["source"] == "fallback_recovered"]; live = [r for r in rec if A[r["case"]].get("company_facts")]
    print("RECOVERED with Company Facts", len(live), dict(collections.Counter(r["case"] for r in live)), "Company Facts:", dict(collections.Counter(r["company_facts"] for r in live)))
    ver = [(c, k, v) for c, r in B.items() if c != "TKO-2025" for k, v in r["values"].items() if v["status"] == "verified"]; own = sum(bool(v["metric_specific_reconciliation"]) for *_, v in ver); print("verified by B", len(ver), "with a reconciliation of that amount itself", own, "statement-level only", len(ver) - own, dict(collections.Counter(k.split("|")[0] for _, k, v in ver if not v["metric_specific_reconciliation"])))
    out.update(recovered_with_company_facts=len(live), verified_by_fallback=len(ver), own_reconciliation=own)
    gain = {}
    for c, p in P.items():
        a = A[c]
        if "error" in p: continue
        for src in ("rows", "facts"):
            for k, v in p[src].items():
                if k in a[src]: continue
                val = v[0][0] if src == "rows" else v[0]; b = B[c]["values"].get(k, {}).get("value"); had = k in a["rows"] or k in a["facts"]; m, e = k.split("|"); t = T.get(c, {}).get(m); i = 0 if e == max(a["dates"]) else 1
                gain.setdefault(c, {})[k] = [val, "same as fallback" if b is not None and D(b) == D(val) else "DIFFERENT", "truth ok" if t and D(t[i]) * 10**6 == D(val) else "TRUTH DIFFERS" if t else "", "already had it another way" if had else "new"]
    for c, g in gain.items(): print("REPLAY", c, len(g), dict(collections.Counter(tuple(v[1:]) for v in g.values())))
    out["replay_gain"] = gain; print("replay used the same tables as the final reader:", all(t[1] == B[c]["statements"][k]["tables"][0] for c, p in P.items() for k, t in p["fallback_used"].items()))
    miss = [r for r in live if r["metric"] + "|" + r["end"] not in gain.get(r["case"], {})]; print("recovered only when fallback values are used directly:", [(r["case"], r["metric"], r["end"]) for r in miss])
    out["value_fallback_only"] = [[r["case"], r["metric"], r["end"]] for r in miss]; json.dump(out, open(C.HERE / "final-checks.json", "w", encoding="utf-8"), indent=0, ensure_ascii=False)
if __name__ == "__main__": main()
