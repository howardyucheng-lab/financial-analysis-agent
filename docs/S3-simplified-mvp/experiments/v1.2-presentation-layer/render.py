"""One self-contained page from report-model.json.  python render.py  ->  sample-report.html
Nothing is decided here: the page only shows what the model file says, one block per category."""
import json
from html import escape as e
from statement_lines import HERE
CAT = {"fact": ("1", "事實", "已驗證的財務事實"), "calculation": ("2", "計算", "計算得出的觀察"), "explanation": ("3", "說明", "有依據的管理階層說明"), "gap": ("4", "待確認", "證據缺口與待審項目")}
NUM = {"verified": "已驗證", "partly": "部分已驗證", "review": "待審", "unavailable": "未取得"}
CAUSE = {"explained": "有依據的說明", "partly_explained": "有依據，但不完整", "candidates_waiting": "有候選，範圍待確認", "not_identified": "未辨識到足夠的說明", "not_examined": "尚未查核", "not_applicable": "不需查核原因"}
OLD = {"Answered": "已回答", "Partially Answered": "部分回答", "Pending Financial Scope Verification": "財務範圍待確認", "Insufficient Evidence": "證據不足", "Partial Reconciliation": "勾稽未完成", "Undetermined": "未確認", None: "沒有執行"}
STM = {"income": "損益表", "balance": "資產負債表", "flow": "現金流量表"}
GOOD = {"verified", "explained", "not_applicable"}; MID = {"partly", "partly_explained", "candidates_waiting", "review"}
CSS = """
:root{--bg:#f7f7f5;--card:#fff;--ink:#1d2329;--soft:#5b6570;--line:#dfe2e5;--c1:#1f5f8b;--c2:#5b4a9c;--c3:#1f7a55;--c4:#a15c07;--t1:#eef5fa;--t2:#f3f1fa;--t3:#edf7f2;--t4:#fdf5e8}
@media(prefers-color-scheme:dark){:root{--bg:#15181b;--card:#1e2226;--ink:#e8eaec;--soft:#a3adb6;--line:#363c42;--c1:#8ec5ea;--c2:#b9aef0;--c3:#84d3ae;--c4:#eeb867;--t1:#1b2a35;--t2:#262338;--t3:#1a2f26;--t4:#342a19}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 "Segoe UI","Microsoft JhengHei",system-ui,sans-serif}
main{max-width:980px;margin:0 auto;padding:28px 20px 80px}h1{font-size:26px;line-height:1.3;margin:0 0 8px;text-wrap:balance}h2{font-size:20px;margin:32px 0 8px}h3{font-size:16px;margin:0 0 8px}
p{margin:0 0 10px;max-width:70ch}.soft{color:var(--soft);font-size:14px}.note{border:1px solid var(--line);background:var(--card);border-radius:8px;padding:14px 16px;margin:16px 0}
nav{display:flex;flex-wrap:wrap;gap:8px;margin:20px 0}nav button{font:inherit;color:var(--ink);background:var(--card);border:1px solid var(--line);border-radius:6px;padding:8px 18px;cursor:pointer}nav button[aria-selected=true]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
button:focus-visible,summary:focus-visible,a:focus-visible{outline:3px solid var(--c1);outline-offset:2px}
.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:14.5px;margin:4px 0 10px}th,td{text-align:left;padding:6px 10px 6px 0;border-bottom:1px solid var(--line);vertical-align:top}th{color:var(--soft);font-weight:600}td.n,th.n{text-align:right;padding-right:18px;font-variant-numeric:tabular-nums;white-space:nowrap}tr.sum td{font-weight:700;border-bottom:0}
a{color:var(--c1)}.q{background:var(--card);border:1px solid var(--line);border-radius:8px;margin:12px 0}.q>summary{padding:14px 16px;cursor:pointer;list-style-position:outside}.q>summary h2{display:inline;font-size:18px;margin:0}
.sum{margin:8px 0 0;padding:0;list-style:none}.sum li{margin:4px 0;display:flex;gap:10px;align-items:baseline}.tag{flex:none;width:4.2em;text-align:center;font-size:13px;font-weight:600;border-radius:4px;padding:0 4px}
.fact{--c:var(--c1);--t:var(--t1)}.calculation{--c:var(--c2);--t:var(--t2)}.explanation{--c:var(--c3);--t:var(--t3)}.gap{--c:var(--c4);--t:var(--t4)}.tag{color:var(--c);background:var(--t)}
.block{padding:14px 16px;border-top:1px solid var(--line)}.block h3{color:var(--c)}.block h3 b{display:inline-block;width:1.7em;height:1.7em;line-height:1.7em;text-align:center;border-radius:50%;background:var(--t);margin-right:8px}
.item{margin:0 0 14px}.item:last-child{margin-bottom:0}blockquote{margin:6px 0;padding:8px 12px;background:var(--t);border-radius:6px;font-size:15px}.st{font-weight:600}.st.mid{color:var(--c4)}.st.bad{color:var(--soft)}
details.more{margin-top:10px}details.more>summary{cursor:pointer;color:var(--soft);font-size:14px}[hidden]{display:none}
"""
UNIT = "百萬美元"
def a(url, text): return f'<a href="{e(url)}" target="_blank" rel="noopener">{e(text)}</a>'
def st(k, names): return f'<span class="st {"" if k in GOOD else "mid" if k in MID else "bad"}">{names[k]}</span>'
def table(head, rows, last=False): return '<div class="scroll"><table><tr>' + "".join(f'<th class="{"n" if n else ""}">{h}</th>' for h, n in head) + "</tr>" + "".join(f'<tr class="{"sum" if last and i == len(rows) - 1 else ""}">' + "".join(f'<td class="{"n" if head[j][1] else ""}">{c}</td>' for j, c in enumerate(r)) + "</tr>" for i, r in enumerate(rows)) + "</table></div>"


def facts(q, r):
    if not q["facts"]: return "<p>沒有可列入的數字。原因見第 4 區。</p>"
    rows = []
    for m in dict.fromkeys(f["metric"] for f in q["facts"]):
        v = {f["period"]: f for f in q["facts"] if f["metric"] == m}; f = next(iter(v.values())); cell = lambda p: a(v[p]["link"], v[p]["display"]) if p in v else "見第 4 區"
        rows.append([f"{f['name']}<br><span class='soft'>原列名：{e(f['printed_label'] or '')}</span>", cell(r["current"]), cell(r["prior"]), f["how"]])
    return table([(f"項目（{UNIT}）", 0), (r["current"][:4], 1), (r["prior"][:4], 1), ("驗證方式", 0)], rows) + '<p class="soft">點選數字可開啟原始報表的位置。</p>'


def calc(q, r):
    if not q["calculations"]: return "<p>沒有可計算的項目。原因見第 4 區。</p>"
    out = ""; fig = [x for x in q["calculations"] if x["kind"] == "figure"]
    if fig: out += table([("計算", 0), (r["current"][:4], 1), (r["prior"][:4], 1), ("差異", 1)], [[f"{x['name']}<br><span class='soft'>算式：{x['formula']}</span>", x["current"], x["prior"], x["change"] + (f"<br>（{x['growth']}）" if x.get("growth") else "")] for x in fig])
    for x in (x for x in q["calculations"] if x["kind"] == "decomposition"):
        level, margin = x["mode"] == "level", x["mode"] == "margin"; name = STM[x["statement"]]
        out += f"<p><strong>{'組成與占比' if level else '組成分解'}</strong>　" + ("各列合計等於報表印出的合計數。" if level else "正數在算術上增加本題指標，負數則減少。各列貢獻的合計等於總變動。") + "</p>"
        head = [(f"{name}的原列名" + ("（占營收）" if margin else f"（{UNIT}）"), 0), (r["current"][:4], 1), (r["prior"][:4], 1), ("占比" if level else "貢獻（百分點）" if margin else "貢獻", 1)]
        line = lambda l: [a(l["link"], l["label"]), l["current"], l["prior"], l["effect"]]
        rows = [line(l) for l in x["lines"]] + ([[f"其餘 {len(x['rest'])} 列合計", "", "", x["rest_effect"] or ""]] if x["rest"] else []) + [["合計", x["total"] if level else "", "", "100%" if level else x["total"]]]
        out += table(head, rows, True)
        if x["rest"]: out += f"<details class='more'><summary>展開其餘 {len(x['rest'])} 列</summary>" + table(head, [line(l) for l in x["rest"]]) + "</details>"
        if x["stops_at_a_subtotal"]: out += "<p><strong>只分解到小計。</strong>小計以上有些列無法完全加總，所以沒有展開。</p>"
        if x["statement"] == "flow": out += "<p class='soft'>現金流量表從淨利開始調整。調整項的貢獻不等於現金的實際來源。</p>"
    return out + '<p class="soft">這一區是系統的算術結果，不是公司說明的原因。各列分別四捨五入。</p>'


def quote(g): return f"<blockquote lang='en'>{e(g['quote'] or '')}</blockquote><p class='soft'>{a(g['link'], '原始申報')}　章節：{e(g['section'] or '未記錄')}" + ("" if g["verbatim"] else "　摘錄尚未逐字確認") + "</p>"


def explanations(q):
    if not q["explanations"]: return "<p>" + ("這一題是組成題，不需要原因說明。" if q["cause"] == "not_applicable" else "尚未查核原因。" if q["cause"] == "not_examined" else "沒有可列入的說明。原因見第 4 區。") + "</p>"
    return "".join(f"<div class='item'><p>管理階層的原文（{g['periods']}）。說明對象：<strong>{e(g['subject'])}</strong>" + ("。這和本題的指標定義不同，不能直接當成本題的完整答案。" if g["subject_differs"] else "") + f"</p>{quote(g)}</div>" for g in q["explanations"])


def gaps(q):
    if not q["gaps"]: return "<p>目前沒有待處理項目。</p>"
    def one(g):
        shown = "" if not g.get("shown") else table([("報表列示的項目", 0), (UNIT, 1), ("年度", 1)], [[e(n), a(u, v) if u else v, p[:4]] for (n, v, u), p in zip(g["shown"], g["periods"] if len(g["periods"]) == len(g["shown"]) else [g["period"]] * len(g["shown"]))])
        return f"<div class='item'><p><strong>{g['label']}</strong>　{e(g['text'])}</p>{shown}{quote(g) if g['kind'] == 'passage' else ''}" + (f"<p>原文開頭提到「{e(g['names_line'])}」。這是本題列出的報表項目，但不能直接當成本題指標。</p>" if g.get("names_line") else "") + (f"<p class='soft'>模型標示的對象：{e(g['model_subject'])}</p>" if g.get("model_subject") else "") + f"<p class='soft'>下一步：{e(g['next'])}</p></div>"
    low = [g for g in q["gaps"] if g["reason"] in ("other_subject", "period") and not g.get("names_line") or g["kind"] == "calculation" and g["reason"] != "missing_input"]; top = [g for g in q["gaps"] if g not in low]
    return "".join(map(one, top)) + (f"<details class='more'><summary>其他 {len(low)} 項（說明對象不同、較早年度或計算限制）</summary>{''.join(map(one, low))}</details>" if low else "")


def record(q):
    x = q["record"]; rows = "".join(f"<li>{e(k)}：{e(v)}</li>" for k, v in x["model_text"])
    return f"<div class='block'><details class='more' style='margin:0'><summary>技術紀錄</summary><p class='soft'>題目代號 {q['id']}。候選段落 {x['candidates']} 段，其中背景段落 {x['background_passages']} 段。查核需求：{', '.join(' '.join(r) for r in x['requirements']) or '沒有紀錄'}。</p>" + (f"<p class='soft'>以下是模型輸出，未經驗證，不屬於報告結論。</p><ul class='soft' lang='en'>{rows}</ul>" if rows else "") + "</details></div>"


def company(t, r, first):
    f = r["filing"]; rows = [[q["title"], st(q["numbers"], NUM), st(q["cause"], CAUSE), OLD[q["record"]["current_report_status"]]] for q in r["questions"]]
    out = f"<section id='{t}' role='tabpanel' {'' if first else 'hidden'}><h2>{t}　{r['current'][:4]} 年度與 {r['prior'][:4]} 年度比較</h2><p class='soft'>申報 {a(f['source_url'], f['accession'])}，申報日 {f['filing_date']}。備援讀取器找到的報表：{'、'.join(STM[k] for k in r['tables_from_fallback']) or '無'}。</p>" + table([("題目", 0), ("數字", 0), ("原因", 0), ("現行報告的狀態", 0)], rows)
    for i, q in enumerate(r["questions"]):
        out += f"<details class='q' {'open' if i == 0 else ''}><summary><h2>{q['title']}</h2><ul class='sum'>" + "".join(f"<li class='{k}'><span class='tag'>{CAT[k][1]}</span><span>{e(v)}</span></li>" for k, v in q["summary"]) + "</ul></summary>"
        for k, body in (("fact", facts(q, r)), ("calculation", calc(q, r)), ("explanation", explanations(q)), ("gap", gaps(q))): out += f"<div class='block {k}'><h3><b>{CAT[k][0]}</b>{CAT[k][2]}</h3>{body}</div>"
        out += record(q) + "</details>"
    return out + "</section>"


def page(M):
    legend = "".join(f"<li class='{k}'><span class='tag'>{v[1]}</span><span><strong>{v[2]}</strong>。{d}</span></li>" for (k, v), d in zip(CAT.items(), ("數字通過引擎驗證，並可連回原始報表。", "只用已驗證的數字和加總吻合的報表列計算，不推論原因。", "原文通過授權檢查，逐字引用，並寫明說明對象。", "其餘全部放在這裡，並寫明卡在哪裡、下一步是什麼。")))
    return f"""<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>第 3 層呈現方式：四家公司樣本</title><style>{CSS}</style></head><body><main>
<h1>第 3 層呈現方式：四家公司樣本</h1><p>每句話都先標明「怎麼知道的」，再顯示內容。</p><ul class="sum">{legend}</ul>
<div class="note"><p><strong>這是離線樣本，不是正式系統的輸出。</strong></p><p class="soft">數字假設已採用第 1 層的建議：備援讀取器只負責找表格，數字仍由引擎驗證。這項改動尚未接入正式系統。</p><p class="soft">原因的授權結果直接沿用已保存的紀錄，沒有重新呼叫模型，也沒有放寬規則。CF、DVN、RTX 的題目是先前驗證時指定執行的，不是系統自動觸發。SHW 只保存過兩題組成題，其餘題目只有數字。</p></div>
<nav role="tablist">{"".join(f'<button role="tab" aria-controls="{t}" aria-selected="{str(i == 0).lower()}">{t}</button>' for i, t in enumerate(M))}</nav>{"".join(company(t, r, i == 0) for i, (t, r) in enumerate(M.items()))}
</main><script>const b=[...document.querySelectorAll('nav button')];const go=t=>b.forEach(x=>{{const on=x.getAttribute('aria-controls')===t;x.setAttribute('aria-selected',on);document.getElementById(x.getAttribute('aria-controls')).hidden=!on}});b.forEach(x=>x.onclick=()=>go(x.getAttribute('aria-controls')));</script></body></html>"""


if __name__ == "__main__":
    M = json.loads((HERE / "report-model.json").read_text(encoding="utf-8")); (HERE / "sample-report.html").write_text(page(M), encoding="utf-8", newline="\n"); print((HERE / "sample-report.html").stat().st_size)
