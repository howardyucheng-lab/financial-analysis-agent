"""Rules of the design, checked on the sample, then deliberately broken inputs.  python checks.py  ->  checks.json"""
import copy, json, re, sys
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal as D
from fractions import Fraction
import build_model as B
from statement_lines import HERE, EXP, RUNS
CAUSAL = re.compile("因為|由於|導致|造成|驅動|歸因|受惠|拖累|使得|來自|源自")
ABSOLUTE = re.compile("(?<!不代表)(?:財報|公司|管理階層)(?:並)?(?:沒有|未)(?:說明|揭露|提供|解釋)")
norm = lambda s: re.sub(r"\W+", "", s).lower()


def printed_again(t):
    """Second reading of the printed tables by the separate text-only routine of Layer 1."""
    import final_checks as FC
    html = (RUNS[t] / f"{t}.html").read_text(encoding="utf-8-sig"); L = json.loads((HERE / "statement-lines.json").read_text(encoding="utf-8"))[t]["tables"]
    return t, {k: [(l, [str(x) for x in n]) for l, n in FC.text_rows(html, v[0])] for k, v in L.items() if len(v) == 1}


def faults(t):
    """Change one printed amount by one unit, in either year, on every line. A split must then not appear with the wrong amount."""
    data = B.load()[t]; n = {"changed_lines": 0, "shown_with_wrong_amount": 0, "refused": 0, "not_part_of_the_split": 0, "coarser_and_labelled": 0, "coarser_without_label": 0, "swapped_lines": 0, "swap_shown": 0}; bad = []
    for metric in ("revenue", "operating_income", "net_income", "operating_cash_flow", "current_assets", "current_liabilities"):
        kind = B.STATEMENT[metric]; mode = "level" if kind == "balance" else "amount"; c = B.Company(t, data)
        if None in [c.value(metric, e)[0] for e in (c.cur, c.prior)] or B.decomposition(c, metric, mode)[0] is None: continue
        base = B.decomposition(c, metric, mode)[0]; last = base["total_row"]; right = {(x["label"], x["printed"][0], x["printed"][1]) for x in data["lines"]["statements"][kind] if len(x["printed"]) > 1}
        for i, row in enumerate(data["lines"]["statements"][kind]):
            if row["row"] > last or not row["printed"] or not row["facts"] and row["row"] < 4: continue
            for y in (0, 1):
                if len(row["printed"]) < 2: continue
                d = {**data, "lines": copy.deepcopy(data["lines"])}; r = d["lines"]["statements"][kind][i]; r["printed"][y] = str(D(r["printed"][y]) + 1); n["changed_lines"] += 1
                got = B.decomposition(B.Company(t, d), metric, mode)[0]
                if got is None: n["refused"] += 1
                elif {k: got[k] for k in ("lines", "rest", "raw_total")} == {k: base[k] for k in ("lines", "rest", "raw_total")}: n["not_part_of_the_split"] += 1
                elif all((l["label"], l["raw_current"], l["raw_prior"]) in right for l in got["lines"] + got["rest"]): n["coarser_and_labelled" if got["stops_at_a_subtotal"] else "coarser_without_label"] += 1; bad += [] if got["stops_at_a_subtotal"] else [[t, metric, row["label"], y, "no label"]]
                else: n["shown_with_wrong_amount"] += 1; bad.append([t, metric, row["label"], y])
        shown = {l["label"] for l in base["lines"] + base["rest"]}; rows = [i for i, x in enumerate(data["lines"]["statements"][kind]) if x["label"] in shown and x["facts"]]
        for i, j in zip(rows, rows[1:]):                                                            # two amounts exchanged: the sum may still hold, only the tags can tell
            d = {**data, "lines": copy.deepcopy(data["lines"])}; s = d["lines"]["statements"][kind]
            if s[i]["printed"] == s[j]["printed"]: continue
            s[i]["printed"], s[j]["printed"] = s[j]["printed"], s[i]["printed"]; n["swapped_lines"] += 1; got = B.decomposition(B.Company(t, d), metric, mode)[0]
            if got and not all((l["label"], l["raw_current"], l["raw_prior"]) in right for l in got["lines"] + got["rest"]): n["swap_shown"] += 1; bad.append([t, metric, s[i]["label"], s[j]["label"], "swap"])
    return n, bad


def main():
    M = B.build(); out, fail = {}, []; ok = lambda name, bad, count: (out.update({name: {"checked": count, "failed": len(bad)}}), fail.extend([name, b] for b in bad[:20]))
    Q = [(t, r, q) for t, r in M.items() for q in r["questions"]]; data = B.load()
    with ProcessPoolExecutor(8) as ex: again = ex.map(printed_again, RUNS); broken = ex.map(faults, RUNS); again, broken = dict(again), list(broken)
    items = [(t, q, x) for t, r, q in Q for k in ("facts", "calculations", "explanations", "gaps") for x in q[k]]
    where = {"fact": "facts", "calculation": "calculations", "explanation": "explanations", "gap": "gaps"}
    ok("each item has one category and sits in its block", [(t, q["id"]) for t, r, q in Q for c, k in where.items() for x in q[k] if x["category"] != c], len(items))
    ok("no passage appears in two blocks", [(t, q["id"]) for t, r, q in Q if {x["id"] for x in q["explanations"]} & {x["id"] for x in q["gaps"] if x["kind"] == "passage"}], len(Q))
    F = [(t, r, x) for t, r, q in Q for x in q["facts"]]; bad = []
    for t, r, x in F:
        cf = json.loads((RUNS[t] / f"{t}.json").read_text(encoding="utf-8")) if t not in main.cache else main.cache[t]; main.cache[t] = cf; con = data[t]["reader"]["values"][f"{x['metric']}|{x['period']}"]["concept"].split(":")[1]
        v = {D(str(y["val"])) for y in cf["facts"]["us-gaap"][con]["units"]["USD"] if y.get("accn") == r["filing"]["accession"] and y["end"] == x["period"] and (y.get("start") is None or 350 <= int(y["end"][:4]) * 0 + (D(1) and __import__("datetime").date.fromisoformat(y["end"]) - __import__("datetime").date.fromisoformat(y["start"])).days <= 380)}
        if v != {D(x["value_usd"])}: bad.append((t, x["metric"], x["period"], x["value_usd"], [str(z) for z in v]))
    ok("facts equal SEC Company Facts of the same filing", bad, len(F))
    bad, n = [], 0
    for t, r, q in Q:
        for x in (x for x in q["calculations"] if x["kind"] == "decomposition"):
            rows = again[t][x["statement"]]; ls = x["lines"] + x["rest"]
            for l in ls:
                n += 1; hit = [v for k, v in rows if norm(k) == norm(l["label"]) or norm(l["label"]).endswith(norm(k)) and norm(k)] or [v for k, v in rows if D(v[0]) == D(l["raw_current"])]
                if not any(D(v[0]) == D(l["raw_current"]) and D(v[1]) == D(l["raw_prior"]) for v in hit if len(v) > 1): bad.append((t, q["id"], l["label"]))
            s = sum(D(l["raw_current"]) * l["sign"] for l in ls) if x["mode"] == "level" else sum(Fraction(l["raw_effect"]) for l in ls)
            if s != Fraction(x["raw_total"]): bad.append((t, q["id"], "sum"))
    ok("split lines equal a second reading of the page and add up", bad, n)
    seen = {(t, f"{x['metric']}|{x['period']}") for t, r, x in F}; allowed = {(t, f"{m}|{e}") for t in RUNS for c in [B.Company(t, data[t])] for m in B.NAMES for e in (c.cur, c.prior) if c.value(m, e)[0] is not None}
    C = [(t, q, x) for t, r, q in Q for x in q["calculations"] if x["kind"] == "figure"]; ok("calculations use verified values only", [(t, q["id"], x["name"]) for t, q, x in C if any((t, i) not in allowed for i in x["inputs"])], len(C)); ok("facts are engine-verified", [s for s in seen if s not in allowed], len(seen))
    E = [(t, q, x) for t, r, q in Q for x in q["explanations"]]; bad = []
    for t, q, x in E:
        rec = B.read(RUNS[t] / f"{q['id']}.json"); a = [z for z in rec["scope_authorization"] if z["id"] == x["id"] and z["role"]]
        if not a or x["quote"] not in next(z["text"] for z in rec["candidates"] if z["id"] == x["id"]) or x["id"] in (rec.get("prior_period_excluded_evidence") or []): bad.append((t, q["id"], x["id"]))
    ok("explanations are authorized and quoted word for word", bad, len(E))
    bad = []; n = 0
    for t, r, q in Q:
        rec = B.read(RUNS[t] / f"{q['id']}.json") or {}
        if not B.QUESTIONS[q["id"]][2]: continue
        cand = rec.get("candidates") or []; ids = {x["id"] for x in rec.get("scope_authorization") or []} | set(rec.get("prior_period_excluded_evidence") or []) | {cand[x["index"] - 1]["id"] for x in ((rec.get("sol") or {}).get("parsed") or {}).get("claims") or []} | {cand[x["evidence_index"] - 1]["id"] for x in ((rec.get("mini") or {}).get("parsed") or {}).get("links") or [] if x["role"] != "context"}
        n += len(ids); have = {x["id"] for x in q["explanations"]} | {x["id"] for x in q["gaps"] if x["kind"] == "passage"}; bad += [(t, q["id"], i) for i in ids - have]
    ok("no nominated or rejected passage is dropped", bad, n)
    old = {(t, q["id"]): q["record"] for t, r, q in Q}; from_old = [(t, q) for t, r, q in Q if q["record"]["current_report_status"]]
    ok("no explanation gained or lost against the current report", [(t, q["id"]) for t, q in from_old if bool(q["record"]["current_report_explanations"]) != bool(q["explanations"])], len(from_old))
    say = [(t, q["id"], k, re.sub(r"[A-Za-z(（][\w ,'’()&—\-]*", "", v)) for t, r, q in Q for k, v in q["summary"]] + [(t, q["id"], "calculation", x["name"] + x["formula"]) for t, q, x in C]
    ok("calculation wording has no causal words", [s for s in say if s[2] == "calculation" and CAUSAL.search(s[3])], len([s for s in say if s[2] == "calculation"]))
    html = re.sub(r"<(blockquote|ul class='soft' lang='en')[^>]*>.*?</(blockquote|ul)>", "", (HERE / "sample-report.html").read_text(encoding="utf-8"), flags=re.S); ok("page never claims the filing has no explanation", ABSOLUTE.findall(html), 1)
    model = [v for t, r, q in Q for _, v in q["record"]["model_text"]]; main_text = json.dumps([[q["summary"], q["facts"], q["calculations"], q["explanations"], q["gaps"]] for t, r, q in Q], ensure_ascii=False); ok("model-written sentences stay in the technical record", [m[:80] for m in model if json.dumps(m, ensure_ascii=False)[1:-1] in main_text], len(model))
    # ---- broken inputs
    tot = {k: sum(b[0][k] for b in broken) for k in broken[0][0]}; out["fault: one printed amount changed"] = tot; fail += [["fault: printed amount", x] for b in broken for x in b[1]]
    n = leak = 0
    for t in RUNS:
        for key in data[t]["replay"]["facts"]:
            m, e = key.split("|")
            if m not in B.NAMES: continue
            d = copy.deepcopy(data[t]); v = str(D(d["replay"]["facts"][key][0]) * 10); d["replay"]["facts"][key][0] = v; d["replay"]["rows"].pop(key, None); c = B.Company(t, d); val, g = c.value(m, e); n += 1
            dec = B.decomposition(c, m, "level" if B.STATEMENT[m] == "balance" else "amount")[0] if m in ("revenue", "operating_income", "net_income", "operating_cash_flow", "current_assets", "current_liabilities") else None
            leak += val is not None or g["reason"] != "conflict" or len(g["shown"]) != 2 or dec is not None
    out["fault: the two readings differ"] = {"tried": n, "failed": leak}; n = leak = 0; keep = B.read
    for t, q, x in E:
        for name in ("rejected", "earlier_year", "not_cited", "quote_changed"):
            rec = copy.deepcopy(keep(RUNS[t] / f"{q['id']}.json"))
            if name == "rejected": [z.update(role=None, reason="unconfirmed_financial_scope") for z in rec["scope_authorization"]]
            if name == "earlier_year": rec["prior_period_excluded_evidence"] = [x["id"]]
            if name == "not_cited": rec["claims"] = []
            if name == "quote_changed": [z.update(quote=z["quote"].replace("increase", "decrease").replace("decreased", "increased")) for z in rec["scope_authorization"]]
            good, bad, _ = B.passages(B.Company(t, data[t]), q["id"], rec, []); n += 1; leak += bool(good) or not any(b["id"] == x["id"] for b in bad)
    out["fault: explanation no longer allowed"] = {"tried": n, "failed": leak}
    count = lambda f: sum(1 for t, r, q in Q if f(q)); s = [q for t, q in from_old]
    out["result"] = {"questions": len(Q), "with_saved_answers": len(s), "current_report_showing_a_verified_number": sum(q["record"]["current_report_facts"] > 0 for q in s), "sample_showing_a_verified_number": sum(bool(q["facts"]) for q in s), "sample_showing_a_calculation": sum(bool(q["calculations"]) for q in s), "sample_with_a_split": sum(any(x["kind"] == "decomposition" for x in q["calculations"]) for q in s), "explanations": sum(len(q["explanations"]) for q in s), "by_cause": {k: sum(q["cause"] == k for q in s) for k in dict.fromkeys(q["cause"] for q in s)}, "by_number": {k: sum(q["numbers"] == k for q in s) for k in dict.fromkeys(q["numbers"] for q in s)}}
    json.dump({"checks": out, "failures": fail}, open(HERE / "checks.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(json.dumps(out, ensure_ascii=False, indent=1)); print("FAIL", json.dumps(fail, ensure_ascii=False)[:3000])


main.cache = {}
if __name__ == "__main__": main()
