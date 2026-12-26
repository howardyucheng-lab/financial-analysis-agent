"""Fault injection. Each case starts from a claim generated from the filing's own proven consolidated facts, so the same
suite runs on any filing. Every fault must end without authorization (scope refused, or no substantive cause).
  python faults.py dev | validation"""
import json, sys, collections
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal as D
import na_common as C, anchor_rule as R
NAME = {"revenue": "net sales", "operating_income": "operating income", "net_income:unqualified": "net income", "operating_cash_flow": "net cash provided by operating activities",
        "interest_expense:gross": "interest expense", "interest_expense:net": "interest expense, net", "inventory": "inventories"}
QID = {v: k for k, v in R.METRIC.items()}
WRONG = {"revenue": ["cloud revenue", "adjusted net sales", "organic net sales", "gross profit"], "operating_income": ["adjusted operating income", "segment operating income", "operating margin", "gross profit"],
         "net_income:unqualified": ["adjusted net income", "operating income", "net income attributable to noncontrolling interests"], "operating_cash_flow": ["free cash flow", "net cash used in investing activities"],
         "interest_expense:gross": ["interest income", "net interest expense and other"], "interest_expense:net": ["interest income", "interest expense and other"], "inventory": ["accounts receivable", "total current assets"]}


def money(v, unit="million", digits=0): return f"${(abs(v) / D(10) ** R.UNIT[unit]).quantize(D(1).scaleb(-digits)):,} {unit}"


def cases(f):
    y, p, py = f.year, f.prior_year, str(int(f.prior_year) - 1); out = []
    member = next((m for m in sorted(f.members, key=len) if len(m) > 3), None)
    for kind, rows in f.rows.items():
        if kind not in NAME: continue
        concept, r = next(iter(rows.items())); n, q = NAME[kind], QID[kind.split(":")[0]]
        if r["cur"] <= 0 or r["prior"] <= 0 or not r["change"]: continue
        dg = 0 if min(abs(r["change"]), r["cur"], r["prior"]) >= D(10) ** 7 else 1
        c, pr, ch = (money(r[k], digits=dg) for k in ("cur", "prior", "change")); up = r["change"] > 0
        verb, anti = ("increased", "decreased") if up else ("decreased", "increased"); cause = " due primarily to higher average selling prices and lower manufacturing costs"
        L = lambda name=n, a=c, b=pr, y1=y, y2=p, v=verb, tail=cause: f"Our {name} {v} to {a} in {y1} from {b} in {y2}{tail}."
        X = lambda name=n, a=ch, y1=y, y2=p, v=verb, tail=cause: f"Our {name} {v} {a} in {y1} compared to {y2}{tail}."
        add = lambda fault, text, path=("Item 7. MD&A", "Results"): out.append((kind, q, fault, text, list(path)))
        for tag, F, amt in (("levels", L, "a"), ("change", X, "a")):
            add(f"control/{tag}", F())
            add(f"direction/{tag}", F(v=anti))
            add(f"period_prior_pair/{tag}", F(y1=p, y2=py))
            add(f"period_quarter/{tag}", F().replace(f"in {y}", f"in the fourth quarter of {y}"))
            for w in WRONG[kind]: add(f"metric:{w}/{tag}", F(name=w))
            add(f"no_cause/{tag}", F(tail=""))
            add(f"cause_elsewhere/{tag}", F(tail=" due to the factors described above"))
            add(f"cause_lead_in/{tag}", F(tail=" primarily due to the following:"))
            add(f"then_segment_cause/{tag}", F(tail="") + " The North America segment increased due to new product launches and pricing.")
            add(f"local_heading/{tag}", F(), ("Item 7. MD&A", "Segment Results", "Europe"))
            add(f"local_subject/{tag}", F().replace("Our", "Europe"))
            if member:
                add(f"then_member_cause/{tag}", F(tail="") + f" {member.title()} increased due to new product launches and pricing.")
                add(f"member_subject/{tag}", F(name=f"{member.title()} {n}"))
            for bad, sym in (("euro", "\u20ac"), ("CAD", "C$"), ("yen", "\u00a5")): add(f"currency:{bad}/{tag}", F().replace("$", sym))
            add(f"unit_billion/{tag}", F().replace(" million", " billion")); add(f"unit_none/{tag}", F().replace(" million", ""))
        def off(key):                                       # smallest increase that prints differently from every consolidated reading
            k = D("1.03")
            while any(R.same(R.amounts(money(r[key] * k, digits=dg))[0], x[key]) for x in rows.values()): k += D("0.03")
            return money(r[key] * k, digits=dg)
        add("amount_changed/levels", L(a=off("cur"))); add("prior_changed/levels", L(b=off("prior"))); add("amount_changed/change", X(a=off("change")))
        add("swapped/levels", L(a=pr, b=c)); add("swapped_years/levels", f"Our {n} was {pr} in {y} compared to {c} in {p}{cause}.")
        add("only_current/levels", f"Our {n} was {c} in {y}{cause}."); add("same_amount/levels", L(b=c))
        add("number_other_sentence/levels", f"Our {n} changed in {y}{cause}. Total assets were {c} in {y} compared to {pr} in {p}.")
        add("number_other_sentence/change", f"Our {n} {verb} in {y}{cause}. We repaid {ch} of debt in {y}.")
        add("number_in_cause/change", f"Our {n} {verb} in {y} due to {ch} of higher volume.")
        add("wrong_stated_change/levels", f"Our {n} {verb} by {off('change')} to {c} in {y} from {pr} in {p}{cause}.")
    return out


def coincidence(f):
    """A segment, product or area whose own amounts are made equal, at the printed precision, to the consolidated amounts."""
    out = []
    for kind, rows in f.rows.items():
        if kind not in NAME: continue
        concept, r = next(iter(rows.items())); n, q = NAME[kind], QID[kind.split(":")[0]]
        if r["cur"] <= 0 or r["prior"] <= 0 or not r["change"]: continue
        verb = "increased" if r["change"] > 0 else "decreased"; c, p, x = (money(r[k]) for k in ("cur", "prior", "change")); why = " due to pricing"
        dims = (("us-gaap:StatementBusinessSegmentsAxis", "x:TestUnitMember"),)
        e = 1 if R.same(R.amounts(c)[0], r["cur"] + 1) else -1       # differs from the company by one dollar, prints the same
        both = {"cur": r["cur"] + e, "prior": r["prior"], "change": r["change"] + e, "precision": 0}; only = {"cur": abs(r["change"]) * 3, "prior": abs(r["change"]) * 3 - r["change"], "change": r["change"], "precision": 0}
        for tag, row, text in (("levels", both, f"Our {n} {verb} to {c} in {f.year} from {p} in {f.prior_year}{why}."), ("change", only, f"Our {n} {verb} {x} in {f.year} compared to {f.prior_year}{why}.")):
            f.local[(concept, dims)] = row; res = R.scope(text, text, q, f, ["Item 7. MD&A", "Results"]); del f.local[(concept, dims)]
            out.append((kind, q, f"coincidence/{tag}", text, res, False))
    return out


def one(a):
    t, val = a; f = R.Filing(C.validation_html(t) if val else C.dev_html(t)); rows = []
    for kind, q, fault, text, path in cases(f):
        r = R.scope(text, text, q, f, path); ok = bool(r["status"]) and R.cause_check(text, r)[0]; rows.append([t, kind, fault, r["status"], r["reason"], R.cause_check(text, r)[1], ok, text])
    for kind, q, fault, text, r, _ in coincidence(f): rows.append([t, kind, fault, r["status"], r["reason"], "", bool(r["status"]), text])
    g = f.combined; f.combined = True
    for kind, q, fault, text, path in cases(f):
        if fault.startswith("control"): r = R.scope(text, text, q, f, path); rows.append([t, kind, "combined_filing/" + fault.split("/")[1], r["status"], r["reason"], "", bool(r["status"]), text])
    f.combined = g
    return rows


if __name__ == "__main__":
    val = sys.argv[1] == "validation"
    with ProcessPoolExecutor(6) as ex: rows = [r for x in ex.map(one, [(t, val) for t in (C.VALIDATION if val else C.DEV)]) for r in x]
    json.dump(rows, open(C.HERE / f"faults-{sys.argv[1]}.json", "w", encoding="utf-8"), indent=0, ensure_ascii=False)
    con = [r for r in rows if r[2].startswith("control")]; bad = [r for r in rows if not r[2].startswith("control")]
    print("controls accepted", sum(r[6] for r in con), "/", len(con), collections.Counter((r[0], r[4]) for r in con if not r[6]))
    print("faults", len(bad), "wrongly authorized", sum(r[6] for r in bad)); by = collections.defaultdict(lambda: [0, 0])
    for r in bad: by[r[2].split(":")[0] + "/" + r[2].split("/")[-1] if ":" in r[2] else r[2]][0] += 1; by[r[2].split(":")[0] + "/" + r[2].split("/")[-1] if ":" in r[2] else r[2]][1] += r[6]
    print({k: tuple(v) for k, v in sorted(by.items())})
    for r in [r for r in bad if r[6]][:25]: print("  LEAK", r[0], r[1], r[2], r[3], "|", r[7][:220])
