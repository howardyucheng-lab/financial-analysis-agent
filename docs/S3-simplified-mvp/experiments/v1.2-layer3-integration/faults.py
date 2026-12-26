"""Acceptance B5: damage the inputs, then look for anything wrong that is still shown.  python faults.py  ->  faults.json
The truth is the undamaged classification of the same run and, for the lines of a breakdown, the undamaged filing: a breakdown may become
finer or coarser when a subtotal cannot be used, but every line must be a true row of the filing, and a coarser one must say so. After a
fault, blocks 1 to 3 may lose items (they move to block 4), but no amount, result, line or quote in them may be wrong. The last part damages the output, to show that checks.py notices."""
import copy, json, re, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal as D
from fractions import Fraction as Fr
from pathlib import Path
from types import SimpleNamespace
HERE = Path(__file__).resolve().parent; EXP = HERE.parent; ROOT = HERE.parents[3]; sys.path[:0] = [str(HERE), str(ROOT / "scripts"), str(ROOT / "src")]
RUNS = ["demo-sbux/live-SBUX", "demo-msft-nvda/live-NVDA", "demo-msft-nvda/live-MSFT", "bc62-mdlz-e2e-attempt2/live-MDLZ", "bc61-final-e2e/live-UNP", "bc61-final-e2e/live-ORCL", "bc61-final-e2e/live-SHW", "bc61-final-e2e/live-VZ", "v1.2-e2e-paired/runs/primary/F-forced-CF", "v1.2-e2e-paired/runs/primary/F-forced-DVN", "v1.2-e2e-paired/runs/primary/F-forced-RTX"]


def shown(q):
    """Everything blocks 1 to 3 state, as comparable values."""
    out = {("fact", f["name"], f["period"], f["value"]) for f in q["facts"]}
    for c in q["calculations"]:
        if c["kind"] == "figure": out.add(("figure", c["name"], c["current"], c["prior"], c["change"]))
        else: out.add(("total", c["metric"], c["mode"], c["total"])); out |= {("line", c["statement"], x["label"], *x["printed"]) for x in c["lines"] + c["rest"]}
    return out | {("quote", x["id"], t) for x in q["explanations"] for t in x["quotes"]} | {("supported", x["id"]) for x in q["explanations"] if x["support"] == "supported"}


class Work:
    def __init__(self, folder, now):
        import s3_presentation as P; from s3_report_composer import compose_run
        P.recheck = lambda *_: copy.deepcopy(now)                                       # the current rules read only the filing and the model output of the run, which no fault below changes without saying so
        self.P, self.folder = P, folder; self.report = compose_run(folder); self.run = P.Run(folder, self.report); self.truth = {q["question_id"]: shown(P.present(self.run, q)) for q in self.report["questions"]}; self.n, self.bad = Counter(), []
        tables = self.run.page.statements.rows; self.rows = {("line", k, P.tidy(r["label"]), str(a["amount"]), str(b["amount"])) for k, rows in tables.items() for r in rows for a, b in zip(r["cells"], r["cells"][1:])}
        self.size = {(q["question_id"], c["metric"]): len(c["lines"] + c["rest"]) for q in self.report["questions"] for c in P.present(self.run, q)["calculations"] if c["kind"] == "split"}

    def judge(self, name, what, run=None, report=None, only=None, removed=lambda q: set()):
        self.n[name] += 1
        for q in (report or self.report)["questions"]:
            if only and q["question_id"] not in only: continue
            try: now = self.P.present(run or self.run, q)
            except Exception as error: self.n[name + ": stopped with an error (no file, classic view)"] += 1; continue
            left = shown(now); wrong = {x for x in left - self.truth[q["question_id"]] if x not in self.rows} | left & removed(q["question_id"])
            for c in (c for c in now["calculations"] if c["kind"] == "split"):
                unit = D(10) ** next(t["scale"] for r in self.run.page.statements.rows[c["statement"]] for v in r["cells"] for t in v["tags"] if t["unit"] == "USD" and t["scale"])
                if c["mode"] == "amount": wrong |= {("contribution", x["label"], x["exact"]) for x in c["lines"] + c["rest"] if Fr(x["exact"]) != Fr(x["sign"] * (D(x["printed"][0]) - D(x["printed"][1])) * unit)}
                same = {y[2] for y in shown(now) if y[0] == "line"} == {y[2] for y in self.truth[q["question_id"]] if y[0] == "line"}
                if not same: self.n["(a breakdown became finer or coarser)"] += 1
                if len(c["lines"] + c["rest"]) < self.size[q["question_id"], c["metric"]] and not c["stops_at_a_subtotal"]: wrong.add(("coarser without saying so", c["metric"]))
            if wrong: self.n[name + ": WRONG"] += 1; self.bad.append([name, self.folder.name, q["question_id"], what, sorted(map(str, wrong))[:3]])

    def again(self, change):
        """The run with a damaged structured.json."""
        P, s = self.P, copy.deepcopy(self.run.structured); change(s); r = copy.copy(self.run); keep = P.read
        r.structured, r.readings = s, {}
        for f in s.get("validated_facts") or []: r._reading(f["name"], f["period_end"], f["value"], f.get("source_url"))
        for row in s["rows"]:
            if row["status"] == "Verified" and row["metric"] in P.ROW_METRICS: [r._reading(P.ROW_METRICS[row["metric"]], e, v["usd"], v.get("citation")) for e, v in row["values"].items()]
        r.metric_at = {link: key for key, amounts in r.readings.items() for links in amounts.values() for link in links}; return r


def values(w):
    """Engine amounts changed, exchanged between years, linked to the wrong place, or read twice with different results."""
    S = w.run.structured; prior, cur = S["dates"]; findings = lambda report: [f for q in report["questions"] for f in q["verified_findings"]]
    metrics = sorted({f["name"] for f in S.get("validated_facts") or [] if f["name"] in w.P.METRICS} | {w.P.ROW_METRICS[r["metric"]] for r in S["rows"] if r["status"] == "Verified" and r["metric"] in w.P.ROW_METRICS})
    def each(s, metric):
        for f in s.get("validated_facts") or []:
            if f["name"] == metric: yield f, "value", "source_url", f["period_end"]
        for r in s["rows"]:
            if r["status"] == "Verified" and w.P.ROW_METRICS.get(r["metric"]) == metric:
                for e, v in r["values"].items(): yield v, "usd", "citation", e
    for m in metrics:
        for name, f in {"amount x10": lambda v: v * 10, "amount +1 unit": lambda v: v + 1000000, "sign turned": lambda v: -v}.items():
            def change(s, f=f):
                for o, k, _, e in each(s, m):
                    if e == cur: o[k] = str(f(D(str(o[k]))))
            links = {o[l] for o, _, l, e in each(S, m) if e == cur}; rep = copy.deepcopy(w.report)
            for x in findings(rep):
                if x.get("unit") == "USD" and isinstance(x["period"], str) and set(x["source_urls"]) & links and len(x["source_urls"]) == 1: x["value"] = str(f(D(str(x["value"]))))
            w.judge(f"engine amount: {name}", m, w.again(change), rep)
        def swap(s):
            objs = list(each(s, m)); by = {e: o[k] for o, k, _, e in objs}
            for o, k, _, e in objs: o[k] = by.get({cur: prior, prior: cur}[e], o[k])
        w.judge("engine amounts of two years exchanged", m, w.again(swap))
        def link(s):
            objs = list(each(s, m)); by = {e: o[l] for o, _, l, e in objs}
            for o, _, l, e in objs: o[l] = by.get({cur: prior, prior: cur}[e], o[l])
        w.judge("links of two years exchanged", m, w.again(link))
        def second(s): s.setdefault("validated_facts", []).append({"name": m, "period_end": cur, "value": str(D(str(next(o[k] for o, k, _, e in each(s, m) if e == cur))) + 5000000), "source_url": next(o[l] for o, _, l, e in each(s, m) if e == cur), "concept": "x"})
        if any(e == cur for *_, e in each(S, m)):
            r = w.again(second); w.judge("two readings differ", m, r, removed=lambda q, m=m: {t for t in w.truth[q] if t[0] == "fact" and t[1] == w.P.METRICS[m][0] and t[2] == cur})


PAGE_FAULTS = ("printed amount +1", "tag amount only", "tag of the other year", "tag scale")


def page(w, wanted, name):
    """One amount of one statement line damaged on the page: every line, in both years. Judged on one question per metric."""
    from s3_statement_split import Statements
    P, base = w.P, w.run.page; ctx = base.statements.reader.ctx; count = 0
    only = {}
    for q in w.report["questions"]:
        plan = P.QUESTIONS[q["question_id"]][2]
        if plan and P.METRICS[plan[0]][1] == wanted: only.setdefault(plan[0], q["question_id"])
    for kind, rows in base.statements.rows.items():
        if kind != wanted or not only: continue
        targets = [(i, j) for i, r in enumerate(rows) for j, c in enumerate(r["cells"][:2]) if c["tags"] and c["amount"]]
        for i, j in targets:
            for name in (name,):
                page_ = copy.copy(base); st = copy.copy(base.statements); st.rows = {**base.statements.rows, kind: copy.deepcopy(rows)}; page_.statements = st; cell = st.rows[kind][i]["cells"][j]; t = cell["tags"][0]
                if name == "printed amount +1": cell["amount"] += 1; t["number"] = abs(cell["amount"])
                if name == "tag amount only": t["number"] = (t["number"] or 0) + 1
                if name == "tag of the other year": t["end"] = {w.run.current: w.run.prior, w.run.prior: w.run.current}.get(t["end"], w.run.prior)
                if name == "tag scale": t["scale"] = (t["scale"] or 0) + 3
                r = copy.copy(w.run); r.page = page_; amount = base.amount
                def hit(anchor, t=t, name=name):
                    got = amount(anchor)
                    if got and anchor == t["anchor"]:
                        if name in ("printed amount +1", "tag amount only"): d = D(10) ** (t["scale"] or 0); got = {**got, "tagged": got["tagged"] + d, "printed": got["printed"] + d}
                        if name == "tag of the other year": got = {**got, "end": t["end"]}
                        if name == "tag scale": got = {**got, "tagged": got["tagged"] * 1000, "printed": got["printed"] * 1000}
                    return got
                page_.amount = hit; w.judge(f"filing page: {name}", [kind, rows[i]["label"]], r, only=set(only.values()))


def passages(w):
    """Explanations that lost their authorization, changed their quote, or were never authorized."""
    for q in w.report["questions"]:
        qid = q["question_id"]; rec = w.run.records.get(qid) or {}; cand = rec.get("candidates") or []; ids = [s["id"] for e in q["authorized_explanations"] for s in e["sources"] if s["id"] in {c["id"] for c in cand}]
        def attempt(name, change, rep=None, gone=None):
            r = copy.copy(w.run); x = copy.deepcopy(rec); change(x); r.records = {**w.run.records, qid: x}; w.judge(f"explanation: {name}", gone, r, rep, only={qid}, removed=lambda _: {t for t in w.truth[qid] if t[0] == "quote" and (gone is None or t[1] == gone)})
        for i in dict.fromkeys(ids):
            attempt("rejected by the scope check", lambda x: [z.update(role=None, reason="unconfirmed_financial_scope") for z in x["scope_authorization"] if z["id"] == i], gone=i)
            attempt("only about an earlier year", lambda x: x.setdefault("prior_period_excluded_evidence", []).append(i), gone=i)
            attempt("quote changed", lambda x: [z.update(quote=z["quote"].replace("increase", "decrease") + " x") for z in x["scope_authorization"] if z["id"] == i], gone=i)
            rep = copy.deepcopy(w.report); [y.update(authorized_explanations=[]) for y in rep["questions"] if y["question_id"] == qid]; attempt("not cited by the report", lambda x: None, rep, gone=i)
            for name, answer in (("rejected by the current rules", {"error": None, "passages": {i: [{"role": None, "reason": "accounting_basis_mismatch", "quote": None}]}}), ("current rules cannot be applied", {"error": "x", "passages": {}}), ("no answer from the current rules", None)):
                r = copy.copy(w.run); r.now = {k: v for k, v in {**w.run.now, qid: answer}.items() if v}; w.judge(f"explanation: {name}", i, r, only={qid}, removed=lambda _, i=i: {t for t in w.truth[qid] if t[0] in ("quote", "supported") and t[1] == i})
            if not (rec.get("sol") or {}).get("parsed"): continue
            def claims(x): return [c for c in x["sol"]["parsed"]["claims"] if cand[c["index"] - 1]["id"] == i]
            attempt("second review missing", lambda x: x.update(sol=None), gone=i)
            attempt("second review: gives no reason", lambda x: [c.update(support="none") for c in claims(x)], gone=i)
            attempt("second review: another measure", lambda x: [c.update(basis="another_measure") for c in claims(x)], gone=i)
            attempt("second review: another year", lambda x: [c.update(period_matches=False) for c in claims(x)], gone=i)
            r = copy.copy(w.run); x = copy.deepcopy(rec); [c.update(support="partial") for c in claims(x)]; r.records = {**w.run.records, qid: x}; w.judge("explanation: second review: only part of the change", i, r, only={qid}, removed=lambda _, i=i: {("supported", i)})
        other = [c for c in cand if c["id"] not in ids]
        for c in other[:4]:                                                           # a passage nobody authorized is put into the report as if it were an explanation
            rep = copy.deepcopy(w.report); [y["authorized_explanations"].append({"claim": {"claim": "invented"}, "sources": [{"id": c["id"], "text": c["text"], "source_url": None}]}) for y in rep["questions"] if y["question_id"] == qid]
            r = copy.copy(w.run); w.judge("explanation: unauthorized passage added", c["id"], r, rep, only={qid})


def output(w):
    """Is checks.py able to see a wrong output? Every kind of item is damaged once per run."""
    import checks as K
    data = w.P.build(w.folder, w.report); real = w.P.build; parsed = K.Page(w.folder / f"{w.report['ticker']}.html"); K.Page = lambda path: parsed; kinds = {"fact amount": lambda q: q["facts"] and q["facts"][0].update(value=str(D(q["facts"][0]["value"]) + 1000000)), "fact shown amount": lambda q: q["facts"] and q["facts"][0].update(display="1"),
             "figure": lambda q: next((c.update(change="+1.00 pp") or True for c in q["calculations"] if c["kind"] == "figure" and c["change"]), None), "line": lambda q: next((c["lines"][0].update(effect="+1.00") or True for c in q["calculations"] if c["kind"] == "split"), None),
             "item removed": lambda q: q["facts"] and q["record"]["report_status"] and [q["facts"].pop(0)], "passage removed": lambda q: next((q["gaps"].remove(g) or True for g in q["gaps"] if g["kind"] == "passage"), None), "quote": lambda q: q["explanations"] and q["explanations"][0].update(quotes=["not in the filing"]), "causal word": lambda q: q["summary"].append(["calculation", "Revenue rose because of prices."]),
             "label stronger than the evidence": lambda q: q["explanations"] and q["explanations"][0].update(support="supported" if q["explanations"][0]["support"] == "partial" else "partial"), "withdrawn passage shown again": lambda q: next((q["explanations"].append({"category": "explanation", "support": "supported", "id": g["id"], "quotes": g["quotes"], "verbatim": True, "subject": "", "section": "", "link": "", "periods": ""}) or q["gaps"].remove(g) or True for g in q["gaps"] if g.get("used_by_run")), None),
             "reference to nothing": lambda q: q["absent"].append(["revenue", "2020-01-01", "Not verified", "4.99"]),
             "absolute sentence": lambda q: q["summary"].append(["gap", "The company does not explain the change."])}
    for name, damage in kinds.items():
        d = copy.deepcopy(data)
        if not any([damage(q) not in (None, [], False) or name in ("causal word", "absolute sentence", "reference to nothing", "fact amount", "fact shown amount", "quote") for q in (d["questions"] if name in PER_RUN else d["questions"][:1])]): continue
        if d == data: continue
        w.P.build = lambda *a: d
        try: got = K.one((str(w.folder), None))
        finally: w.P.build = real
        w.n["checker: output damaged"] += 1; w.n["checker: damage found"] += bool(got.get("failed")); w.bad += [] if got.get("failed") else [["checker missed", w.folder.name, name]]


PER_RUN = ("label stronger than the evidence", "withdrawn passage shown again", "reference to nothing")


def decided(folder):
    """What the current rules say, once per run (the engine takes seconds to load)."""
    import s3_presentation as P; from s3_report_composer import compose_run
    report = compose_run(EXP / folder); return folder, P.Run(EXP / folder, report).now


def one(job):
    (folder, part, *more), now = job; w = Work(EXP / folder, now); {"values": values, "page": page, "passages": passages, "output": output}[part](w, *more); return w.n, w.bad


if __name__ == "__main__":
    jobs = [(r, "page", kind, name) for kind in ("income", "flow", "balance") for name in PAGE_FAULTS for r in RUNS] + [(r, p) for p in ("values", "passages") for r in RUNS] + [(r, "output") for r in RUNS[:4] + RUNS[7:9]]
    with ProcessPoolExecutor(6) as ex: now = dict(ex.map(decided, RUNS))
    with ProcessPoolExecutor(12) as ex: res = list(ex.map(one, [(j, now[j[0]]) for j in jobs]))
    total = sum((n for n, _ in res), Counter()); bad = [b for _, x in res for b in x]; out = {"runs": len(RUNS), "faults": sum(v for k, v in total.items() if ": WRONG" not in k and "stopped" not in k and not k.startswith(("checker", "("))), "wrong_shown": sum(v for k, v in total.items() if k.endswith(": WRONG")), "counts": dict(sorted(total.items())), "problems": bad}
    (HERE / "faults.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n"); print(json.dumps(out, ensure_ascii=False, indent=1)[:7000])
