"""Sort saved results into the four presentation categories.  python build_model.py  ->  report-model.json
Input: Layer 1 replay (engine-verified numbers), printed statement lines, saved question records. No network, no model call, no engine change.
Every item carries one category: fact / calculation / explanation / gap. Text written by a model is kept only under 'model_text'."""
import json, sys
from decimal import Decimal as D, ROUND_HALF_UP
from fractions import Fraction
from pathlib import Path
from statement_lines import HERE, EXP, ROOT, RUNS
import footing as F
sys.path[:0] = [str(EXP / "v1.2-statement-reader"), str(ROOT / "scripts")]
from combine import combine

L1 = EXP / "v1.2-statement-reader"
read = lambda p: json.loads(Path(p).read_text(encoding="utf-8")) if Path(p).is_file() else None
NAMES = {"revenue": "營收", "operating_income": "營業利益", "net_income": "歸屬母公司的淨利", "interest_expense": "利息費用", "operating_cash_flow": "營業現金流", "inventory": "期末存貨", "current_assets": "流動資產合計", "current_liabilities": "流動負債合計"}
STATEMENT = {**dict.fromkeys(("revenue", "operating_income", "net_income", "interest_expense"), "income"), "operating_cash_flow": "flow", **dict.fromkeys(("inventory", "current_assets", "current_liabilities"), "balance")}
QUESTIONS = {  # id: (title, metric names shown as facts, what the explanation has to be about)
    "Q_REV_001": ("營收的變動", ["revenue"], "營收"), "Q_OPI_001": ("營業利益的變動", ["operating_income"], "營業利益"),
    "Q_OPM_001": ("營業利益率的變動", ["revenue", "operating_income"], "營業利益率"), "Q_NET_001": ("淨利的變動", ["net_income"], "淨利"),
    "Q_OCF_001": ("營業現金流的變動", ["operating_cash_flow"], "營業現金流"), "Q_INV_001": ("期末存貨的變動", ["inventory"], "期末存貨"),
    "Q_INT_001": ("利息費用的變動", ["interest_expense"], "利息費用"), "Q_CA_001": ("流動資產的主要組成", ["current_assets"], None), "Q_CL_001": ("流動負債的主要組成", ["current_liabilities"], None)}
NUMBER_GAPS = {  # reason: (short label, what it means, what to do next)
    "pending_definition": ("定義待核可", "報表有這個數字，但科目名稱還沒有核可為本指標，所以不列為事實，也不用來計算。", "由專案開發者決定這個科目是否等同於{name}。"),
    "different_definition": ("定義不同", "報表列示的是相近但定義不同的項目，不能直接當成{name}。", "決定是否接受這個項目；若接受，須以原列名稱呈現。"),
    "line_not_identified": ("未辨識到符合定義的列", "在已辨識的合併報表上，沒有辨識到符合{name}定義的列。系統不用其他列自行推算。", "人工查看原表，確認公司是否用其他名稱列示。"),
    "conflict": ("兩種讀取結果不同", "兩種讀取方法得到不同的數字，兩個都列出，不選擇任何一個。", "人工核對原表。")}
PASSAGE_GAPS = {
    "scope": ("範圍尚未確認", "模型認為這段原文和本題有關，但系統無法確認它說明的是整家公司，還是某個部門或項目。", "查看原文前後文，確認說明範圍。"),
    "not_passed": ("相關但未通過檢查", "這段原文可能有關，但沒有通過後續檢查，不能當成{subject}變動的說明。", "查看原文，確認說明對象、期間和完整程度。"),
    "other_subject": ("說明對象不同", "模型判斷這段原文說明的不是本題指標。這個判斷未經驗證。", "只作為背景，不需優先處理。"),
    "period": ("只說明較早年度", "系統判定這段原文只涉及較早年度。", "不適用於本題期間。")}


def q2(x): return D(x.numerator) / D(x.denominator) if isinstance(x, Fraction) else D(x)
def rnd(x, n): return q2(x).quantize(D(1).scaleb(-n), ROUND_HALF_UP)
def num(x, n=0, plus=False): v = rnd(x, n); v = abs(v) if v == 0 else v; return (f"{v:+,}" if plus else f"{v:,}").replace("-", "−")
def pct(x, n=1, plus=False): return num(x * 100, n, plus) + "%"


class Company:
    def __init__(self, t, data):
        self.t, self.folder, self.case = t, RUNS[t], f"{t}-2025"
        self.replay, self.base, self.reader, self.lines = (data[k] for k in ("replay", "base", "reader", "lines"))
        self.structured = read(self.folder / "structured.json"); self.url = self.structured["filing"]["source_url"]
        self.earlier_only = {i for p in self.folder.glob("Q_*.json") for i in (read(p).get("prior_period_excluded_evidence") or [])}
        self.cur, self.prior = self.lines["ends"]; self.digits = 1 if any("." in x for r in self.lines["statements"]["income"] for x in r["printed"] if r["facts"] and r["facts"][0]["unit"] == "USD") else 0

    # ---- numbers
    def engine(self, src, metric, end):
        k = f"{metric}|{end}"; v = src["facts"].get(k); rows = [x for x in src["rows"].get(k, []) if x[3] == "Verified"]
        return D(v[0]) if v else D(rows[0][0]) if rows else None

    def value(self, metric, end):
        """(value, None) when it may be shown as a fact, otherwise (None, gap)."""
        v = self.engine(self.replay, metric, end); b = self.reader["values"].get(f"{metric}|{end}"); val, source, note = combine(v, b)
        name = NAMES[metric]; shown = []
        if source == "conflict_review": reason = "conflict"; shown = [["引擎", self.show(v), None], ["備援讀取器", self.show(D(b["value"])), self.link(b.get("anchor"))]]
        elif v is not None: return val, None
        elif b and b.get("value") is not None and (b["status"] == "verified" or b["reason"] == "concept_needs_approval"): reason = "pending_definition"; shown = [[b["label"], self.show(D(b["value"])), self.link(b["anchor"])]]
        elif b and b.get("near"): reason = "different_definition"; shown = [[x[1], x[2], self.link(self.anchor(STATEMENT[metric], x[1], end))] for x in b["near"][:1]]
        else: reason = "line_not_identified"
        label, what, todo = NUMBER_GAPS[reason]
        return None, {"category": "gap", "kind": "number", "reason": reason, "label": label, "metric": metric, "period": end, "text": what.format(name=name), "next": todo.format(name=name), "shown": shown}

    def show(self, v): return num(D(v) / 10**6, self.digits)
    def link(self, anchor): return f"{self.url}#{anchor}" if anchor else self.url
    def row(self, kind, metric, end): b = self.reader["values"].get(f"{metric}|{end}") or {}; return b.get("row")
    def anchor(self, kind, label, end): return next((f["anchor"] for r in self.lines["statements"].get(kind, []) if r["label"] == label for f in r["facts"] if f["end"] == end), None)

    def fact(self, metric, end, v):
        b = self.reader["values"].get(f"{metric}|{end}") or {}; new = self.engine(self.base, metric, end) is None
        return {"category": "fact", "metric": metric, "name": NAMES[metric], "printed_label": b.get("label"), "period": end, "value_usd": str(v), "display": self.show(v), "link": self.link(b.get("anchor")),
                "how": "備援讀取器找到表格，再由引擎驗證數字" if new else "引擎驗證", "newly_available": new}

    # ---- calculations
    def split(self, metric):
        """(node, signed lines) or (None, reason). Used only if the printed total equals the verified value in both years."""
        kind = STATEMENT[metric]; rows = self.lines["statements"].get(kind); target = self.row(kind, metric, self.cur)
        if not rows or target is None: return None, "target_not_found"
        node, why = F.income_tree(rows, target) if kind == "income" else F.flat_sum(rows, target)
        if node is None: return None, why
        if any(node.vec[i] * 10**6 != self.value(metric, e)[0] for i, e in enumerate((self.cur, self.prior))): return None, "total_differs_from_verified_value"
        self.coarse = why == "stops_at_a_subtotal"
        stop = tuple(x for x in (self.row("income", m, self.cur) for m in ("operating_income", "revenue") if m != metric) if x)
        ls = F.lines(node, stop) if kind == "income" else node.parts
        return (None, "line_differs_from_its_tag") if any(F.differs_from_tag(p, (self.cur, self.prior)) for _, p in ls) else (node, ls)

    def line_link(self, p, node):
        a = next((f["anchor"] for f in p.row["facts"] if f["end"] == self.cur), None); return self.link(a or next((f["anchor"] for f in node.row["facts"] if f["end"] == self.cur), None))


def decomposition(c, metric, mode):
    """mode amount: change in dollars; margin: change in the percentage of revenue; level: make-up of the balance."""
    node, ls = c.split(metric)
    if node is None: return None, ls
    out = []; rev = [c.value("revenue", e)[0] for e in (c.cur, c.prior)] if mode == "margin" else None; rev_row = c.row("income", "revenue", c.cur)
    for s, p in ls:
        a, b = p.vec[0], p.vec[1]
        if mode == "margin":
            if p.row["row"] == rev_row: continue
            x, y = Fraction(a * 10**6) / Fraction(rev[0]), Fraction(b * 10**6) / Fraction(rev[1]); effect = s * (x - y) * 100
        else: x, y, effect = a, b, s * (a - b)
        out.append({"label": p.row["label"], "sign": s, "current": str(a), "prior": str(b), "raw": effect, "x": x, "y": y, "link": c.line_link(p, node)})
    if mode == "margin": total = (Fraction(node.vec[0] * 10**6) / Fraction(rev[0]) - Fraction(node.vec[1] * 10**6) / Fraction(rev[1])) * 100
    elif mode == "level": total = node.vec[0]
    else: total = node.vec[0] - node.vec[1]
    check = sum(D(r["current"]) * r["sign"] for r in out) if mode == "level" else sum(r["raw"] for r in out)
    if check != total: return None, "contributions_do_not_add_up"
    out.sort(key=lambda r: -abs(D(r["current"]) if mode == "level" else r["raw"]))
    d = c.digits; res = []
    for r in out:
        res.append({"label": r["label"], "link": r["link"], "current": pct(r["x"], 2) if mode == "margin" else num(r["x"], d), "prior": pct(r["y"], 2) if mode == "margin" else num(r["y"], d),
                    "effect": pct(Fraction(D(r["current"])) / Fraction(total)) if mode == "level" else num(r["raw"], 2 if mode == "margin" else d, True), "raw_effect": str(r["raw"]), "raw_current": r["current"], "raw_prior": r["prior"], "sign": r["sign"]})
    keep = res if len(res) <= 8 else res[:6]; rest = res[len(keep):]
    rest_sum = sum((r["raw"] for r in out[len(keep):]), Fraction(0) if mode == "margin" else D(0))
    return {"category": "calculation", "kind": "decomposition", "mode": mode, "metric": metric, "lines": keep, "rest": rest, "rest_effect": num(rest_sum, 2 if mode == "margin" else d, True) if rest and mode != "level" else None,
            "total": num(total, 2 if mode == "margin" else d, mode != "level"), "raw_total": str(total), "total_row": node.row["row"], "stops_at_a_subtotal": c.coarse, "statement": STATEMENT[metric]}, None


SPLIT_REASONS = {"line_differs_from_its_tag": "有一列的印刷金額和標籤金額不同", "lines_do_not_add_up": "報表上沒有辨識到能完全加總的組成列", "several_splits_add_up": "有不只一種加總方式，無法確定組成", "target_not_found": "沒有辨識到合計列", "total_differs_from_verified_value": "合計列和已驗證的數字不同", "contributions_do_not_add_up": "各列貢獻的合計和總變動不同"}


def calculations(c, qid, vals):
    calc, gaps = [], []; d = c.digits
    def item(name, formula, cur, prior, change, inputs, **k): calc.append({"category": "calculation", "kind": "figure", "name": name, "formula": formula, "current": cur, "prior": prior, "change": change, "inputs": inputs, **k})
    def lack(name, missing): gaps.append({"category": "gap", "kind": "calculation", "reason": "missing_input", "label": "無法計算", "text": f"沒有計算{name}，因為缺少已驗證的{'、'.join(missing)}。", "next": "先處理缺少的數字。"})
    def both(m): return [c.value(m, e)[0] for e in (c.cur, c.prior)]
    def ratio(name, formula, a, b, fmt, diff, need_positive=True):
        x, y = both(a), both(b); miss = [NAMES[m] for m, v in ((a, x), (b, y)) if None in v]
        if miss: lack(name, miss); return None
        if need_positive and min(y) <= 0: gaps.append({"category": "gap", "kind": "calculation", "reason": "denominator_not_positive", "label": "無法計算", "text": f"沒有計算{name}，因為分母不是正數。", "next": "不適用。"}); return None
        r = [Fraction(p) / Fraction(q) for p, q in zip(x, y)]; item(name, formula, fmt(r[0]), fmt(r[1]), diff(r[0] - r[1]), [f"{m}|{e}" for m in (a, b) for e in (c.cur, c.prior)], raw_change=str(r[0] - r[1])); return r
    pp = lambda x: num(x * 100, 2, True) + " 個百分點"; times = lambda x: num(x, 2) + " 倍"; dt = lambda x: num(x, 2, True) + " 倍"
    metric = {"Q_OPM_001": None}.get(qid, QUESTIONS[qid][1][0])
    if metric and None not in (v := both(metric)):
        ch = v[0] - v[1]; g = pct(Fraction(ch) / Fraction(v[1]), 1, True) if v[1] > 0 else None
        item(f"{NAMES[metric]}變動", "本期 − 前期", c.show(v[0]), c.show(v[1]), num(ch / 10**6, d, True), [f"{metric}|{e}" for e in (c.cur, c.prior)], raw_change=str(ch), growth=g, unit="百萬美元")
    if qid == "Q_OPM_001": ratio("營業利益率", "營業利益 ÷ 營收", "operating_income", "revenue", lambda x: pct(x, 2), pp)
    if qid == "Q_NET_001": ratio("淨利率", "歸屬母公司的淨利 ÷ 營收", "net_income", "revenue", lambda x: pct(x, 2), pp)
    if qid == "Q_OCF_001": ratio("營業現金流對淨利的倍數", "營業現金流 ÷ 歸屬母公司的淨利", "operating_cash_flow", "net_income", times, dt)
    if qid == "Q_INT_001": ratio("利息保障倍數", "營業利益 ÷ 利息費用", "operating_income", "interest_expense", times, dt)
    if qid in ("Q_CA_001", "Q_CL_001"): ratio("流動比率", "流動資產 ÷ 流動負債", "current_assets", "current_liabilities", times, dt)
    if qid == "Q_INV_001":
        i, r = both("inventory"), both("revenue")
        if None in r + i: lack("存貨與營收的成長率差距", [NAMES[m] for m, v in (("inventory", i), ("revenue", r)) if None in v])
        elif i[1] > 0 and r[1] > 0:
            gi, gr = (Fraction(v[0] - v[1]) / Fraction(v[1]) for v in (i, r)); item("存貨與營收的成長率差距", "存貨成長率 − 營收成長率", pct(gi, 1, True) + "（存貨）", pct(gr, 1, True) + "（營收）", pp(gi - gr), [f"{m}|{e}" for m in ("inventory", "revenue") for e in (c.cur, c.prior)], raw_change=str(gi - gr), columns=["存貨成長率", "營收成長率", "差距"])
    plan = {"Q_REV_001": ("revenue", "amount"), "Q_OPI_001": ("operating_income", "amount"), "Q_OPM_001": ("operating_income", "margin"), "Q_NET_001": ("net_income", "amount"), "Q_OCF_001": ("operating_cash_flow", "amount"), "Q_CA_001": ("current_assets", "level"), "Q_CL_001": ("current_liabilities", "level")}.get(qid)
    if plan and None not in both(plan[0]) and (plan[1] != "margin" or None not in both("revenue")):
        dec, why = decomposition(c, *plan)
        if dec: calc.append(dec)
        else: gaps.append({"category": "gap", "kind": "calculation", "reason": why, "label": "沒有組成分解", "text": f"{SPLIT_REASONS[why]}，所以不顯示{NAMES[plan[0]]}的組成分解。", "next": "可人工查看附註中的明細。"})
    return calc, gaps


# ---- explanations: the saved authorization decisions are used as they are
def passages(c, qid, rec, near, on_page=()):
    subject = QUESTIONS[qid][2]; cand = rec.get("candidates") or []; by_id = {x["id"]: x for x in cand}; seen = {}
    at = lambda i: cand[i - 1]["id"] if type(i) is int and 0 < i <= len(cand) else None
    def put(i, **k):
        if i: seen.setdefault(i, {}).update({a: b for a, b in k.items() if a not in seen[i]} if i in seen else k)
    auth = {x["id"]: x for x in rec.get("scope_authorization") or []}; claims = {e for x in rec.get("claims") or [] for e in x.get("evidence_ids") or []}
    prior = set(rec.get("prior_period_excluded_evidence") or []); elsewhere = c.earlier_only - prior      # a passage about an earlier year stays one in every question
    for i, x in auth.items():
        if x["role"] is None or i in prior: put(i, kind="scope", quote=x["quote"])
        elif i in claims: put(i, kind="explanation", quote=x["quote"])
        else: put(i, kind="not_passed", quote=x["quote"])
    for i in prior: put(i, kind="period", quote=by_id.get(i, {}).get("text"))
    for x in ((rec.get("sol") or {}).get("parsed") or {}).get("claims") or []: put(at(x["index"]), kind="other_subject" if x["support"] == "none" else "not_passed", quote=x["quote"], basis=x["basis"])
    for x in ((rec.get("mini") or {}).get("parsed") or {}).get("links") or []:
        put(at(x["evidence_index"]), kind="background" if x["role"] == "context" else "other_subject" if x["source_basis"] in {"operating_cash_flow_movement", "inventory_policy"} and qid == "Q_INV_001" else "not_passed", quote=x["source_quote"], basis=x["source_basis"])
    for i, x in seen.items():
        if i in elsewhere and i not in auth: x["kind"] = "period"
    good, bad, background = [], [], 0
    for i, x in seen.items():
        src = by_id.get(i, {}); common = {"id": i, "quote": x["quote"], "section": " → ".join(src.get("section_path") or []), "link": src.get("source_url") or c.url, "verbatim": bool(x["quote"]) and x["quote"] in src.get("text", "")}
        if x["kind"] == "explanation" and common["verbatim"]:
            other = next((n for n in near if n.lower() in x["quote"].lower()), None)            # the filing's own line name decides what is being explained
            good.append({"category": "explanation", **common, "subject": other or subject, "subject_differs": bool(other), "periods": f"{c.cur[:4]} 年對 {c.prior[:4]} 年"})
        elif x["kind"] == "background": background += 1
        else:
            kind = "not_passed" if x["kind"] == "explanation" else x["kind"]; label, what, todo = PASSAGE_GAPS[kind]
            bad.append({"category": "gap", "kind": "passage", "reason": kind, "label": label, "text": what.format(subject=subject), "next": todo, **common, "model_subject": x.get("basis") if kind == "other_subject" and x.get("basis") != "unknown" else None,
                        "names_line": next((n for n in on_page if n.lower() in (x["quote"] or "")[:len(n) + 40].lower()), None) if kind in ("other_subject", "not_passed") else None})
    for g in bad:
        if g["names_line"]: g["next"] = f"查看原文，確認它是否說明「{g['names_line']}」這一列的變動。"
    order = list(PASSAGE_GAPS); bad.sort(key=lambda g: (g["reason"] != "scope", not g["names_line"], order.index(g["reason"]))); return good, bad, background


def question(c, qid, original):
    title, metrics, subject = QUESTIONS[qid]; rec = read(c.folder / f"{qid}.json"); facts, gaps, near = [], [], []
    for m in metrics:
        for e in (c.cur, c.prior):
            v, g = c.value(m, e)
            if g is None: facts.append(c.fact(m, e, v)); continue
            same = next((x for x in gaps if x["metric"] == m and x["reason"] == g["reason"]), None)
            if g["reason"] == "different_definition": near += [s[0] for s in g["shown"]]
            if same: same["shown"] += g["shown"]; same["periods"].append(e)
            else: gaps.append({**g, "periods": [e]})
    calc, more = calculations(c, qid, facts); gaps += more; on_page = [l["label"] for x in calc if x["kind"] == "decomposition" for l in x["lines"] + x["rest"]] + [f["printed_label"] for f in facts if qid == "Q_OPM_001"] + [s[0] for g in gaps if g.get("shown") for s in g["shown"]]
    good, bad, background = passages(c, qid, rec, near, sorted(set(filter(None, on_page)), key=len, reverse=True)) if rec and subject else ([], [], 0)
    r2 = next((r["llm_evaluation"]["status"] for r in ((rec or {}).get("registry") or {}).get("requirements", []) if r["requirement_id"] == "R2"), None)
    if subject is None: cause = "not_applicable"
    elif rec is None: cause = "not_examined"; gaps.append({"category": "gap", "kind": "cause", "reason": "not_examined", "label": "尚未查核", "text": "這一題沒有執行過原因查核，因此不知道財報是否有說明。", "next": "需要時另行執行。"})
    elif good: cause = "explained" if r2 == "supported" else "partly_explained"
    else:
        cause = "candidates_waiting" if any(b["reason"] == "scope" for b in bad) else "not_identified"
        gaps.append({"category": "gap", "kind": "cause", "reason": cause, "label": "未辨識到足夠的說明", "text": f"系統檢查了 {len(rec.get('candidates') or [])} 段候選段落，沒有一段可以當成{subject}變動的依據。這不代表財報沒有說明。", "next": "先看下方列出的段落。" if any(b["reason"] in ("scope", "not_passed") or b["names_line"] for b in bad) else "人工查看管理階層討論與分析（MD&A）的相關章節。"})
    if cause == "partly_explained": gaps.append({"category": "gap", "kind": "cause", "reason": "incomplete", "label": "說明不完整", "text": f"保存的查核結果把這題的說明標為不完整，所以不能當成{subject}變動的全部原因。", "next": "人工確認是否還有其他原因。"})
    gaps += bad; rank = {"number": 0, "cause": 1, "passage": 2, "calculation": 3}; gaps.sort(key=lambda g: rank[g["kind"]]); want = 2 * len(metrics); numbers = "verified" if len(facts) == want else "partly" if facts else "review" if any(g["kind"] == "number" and g["shown"] for g in gaps) else "unavailable"
    model_text = [["模型", x["reason"]] for x in [((rec or {}).get("sol") or {}).get("parsed") or {}] if x.get("reason")] + [["模型改寫的說明", x["claim"]] for x in (rec or {}).get("claims") or []] + [["模型提出的後續問題", x] for x in (rec or {}).get("open_questions") or []]
    return {"id": qid, "title": title, "numbers": numbers, "cause": cause, "facts": facts, "calculations": calc, "explanations": good, "gaps": gaps, "summary": summary(c, facts, calc, good, gaps, cause),
            "record": {"current_report_status": original.get(qid, {}).get("display_status"), "current_report_facts": len(original.get(qid, {}).get("verified_findings") or []), "current_report_explanations": len(original.get(qid, {}).get("authorized_explanations") or []), "candidates": len((rec or {}).get("candidates") or []), "background_passages": background,
                       "requirements": [[r["requirement_id"], r["llm_evaluation"]["status"]] for r in ((rec or {}).get("registry") or {}).get("requirements", [])], "model_text": model_text}}


def summary(c, facts, calc, good, gaps, cause):
    """Assembled from the items above, so it can say nothing they do not say."""
    out = []; unit = "百萬美元"
    for m in dict.fromkeys(f["metric"] for f in facts):
        v = {f["period"]: f["display"] for f in facts if f["metric"] == m}
        if len(v) == 2: out.append(["fact", f"{NAMES[m]} {v[c.cur]} {unit}，前期 {v[c.prior]} {unit}。"])
    for x in calc:
        if x["kind"] == "figure" and x is calc[0]: out.append(["calculation", f"{x['name']}：{x['change']} {unit}{'（' + x['growth'] + '）' if x['growth'] else ''}。" if x.get("unit") else f"{x['name']}：{x['prior']} → {x['current']}，{x['change']}。"])
        if x["kind"] == "decomposition" and x["mode"] != "level" and x["statement"] != "flow":   # indirect-method adjustments are easily misread as cash sources
            u = " 個百分點" if x["mode"] == "margin" else f" {unit}"; up = [l for l in x["lines"] if D(l["raw_effect"].split("/")[0]) > 0][:1]; down = [l for l in x["lines"] if D(l["raw_effect"].split("/")[0]) < 0][:1]
            out.append(["calculation", "算術上的" + "；".join(f"{w}：{l[0]['label']}（{l[0]['effect']}{u}）" for w, l in (("最大正貢獻", up), ("最大負貢獻", down)) if l) + "。"])
        if x["kind"] == "decomposition" and x["mode"] == "level": out.append(["calculation", "占比最高的是 " + "、".join(f"{l['label']}（{l['effect']}）" for l in x["lines"][:2]) + "。"])
    for g in good: out.append(["explanation", f"有 1 段管理階層說明，說明對象是 {g['subject']}。"])
    n = [g for g in gaps if g["kind"] == "number"]
    if n: out.append(["gap", "；".join(dict.fromkeys(f"{NAMES[g['metric']]}：{g['label']}" for g in n)) + "。"])
    wait = sum(g["kind"] == "passage" and g["reason"] == "scope" for g in gaps)
    text = {"not_examined": "原因尚未查核。", "not_identified": "原因：未辨識到足夠的說明。", "candidates_waiting": f"原因：未辨識到足夠的說明；有 {wait} 段候選原文等待確認範圍。", "partly_explained": "原因的說明不完整。"}.get(cause)
    return out + ([["gap", text]] if text else [])


def load():
    d = {k: read(L1 / f) for k, f in (("replay", "replay.json"), ("base", "engine-baseline.json"), ("reader", "reader-b.json"))}; lines = read(HERE / "statement-lines.json")
    return {t: {**{k: v[f"{t}-2025"] for k, v in d.items()}, "lines": lines[t]} for t in RUNS}


def build(data=None):
    from s3_report_composer import compose_run
    data = data or load(); out = {}
    for t in RUNS:
        c = Company(t, data[t]); original = {q["question_id"]: q for q in compose_run(c.folder)["questions"]}; saved = {p.stem for p in c.folder.glob("Q_*.json")}
        ids = [q for q in QUESTIONS if q in saved] + ([q for q in QUESTIONS if q not in saved and QUESTIONS[q][2]] if t == "SHW" else [])
        out[t] = {"ticker": t, "filing": c.structured["filing"], "current": c.cur, "prior": c.prior, "tables_from_fallback": [k for k in c.replay["fallback_used"]], "questions": [question(c, q, original) for q in ids]}
    return out


if __name__ == "__main__":
    M = build(); json.dump(M, open(HERE / "report-model.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for t, r in M.items():
        print(f"\n######## {t}")
        for q in r["questions"]:
            print(f"\n{q['id']} {q['title']} | {q['numbers']} / {q['cause']} | old: {q['record']['current_report_status']}"); [print("   ", k, x) for k, x in q["summary"]]
            [print("      calc", x["name"], x["current"], x["prior"], x["change"]) for x in q["calculations"] if x["kind"] == "figure"]
            [print("      gap", g["label"], "|", g["text"][:70], "|", g.get("shown") and [s[:2] for s in g["shown"]] or "", (g.get("quote") or "")[:60]) for g in q["gaps"]]
