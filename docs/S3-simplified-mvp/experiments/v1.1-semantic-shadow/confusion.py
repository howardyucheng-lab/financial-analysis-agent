"""Confusion matrices from saved answers. Offline: no model call; writes CONFUSION-MATRICES.zh-TW.md.

Positive class: the evidence is authorised. Three layers are kept apart:
  raw      the model's own verdict == "aligned", no Python check at all
  grounded raw, and every quoted evidence text is literally in its named source
  system   grounded (combined into an architecture), and no deterministic hard constraint applies
"""
import json
from pathlib import Path

import run_shadow as shadow

HERE = Path(__file__).resolve().parent
SETS = {"保留組": ("heldout-cases.json", "HELDOUT-LABELS.csv", "heldout-results.json", 50),
        "開發組": ("dev-cases.json", "DEV-LABELS.csv", "dev-results-v1.json", 30)}
NAMES = {"R": "現行規則", "M": "Mini Only", "S": "Sol Only", "C": "Mini→Sol", "I": "獨立雙判"}


def matrix(decided, truth):
    cell = {"TP": [], "TN": [], "FP": [], "FN": []}
    for case_id, positive in truth.items():
        key = ("T" if decided[case_id] == positive else "F") + ("P" if decided[case_id] else "N")
        cell[key].append(case_id)
    return {k: sorted(v) for k, v in cell.items()}


def metrics(cell):
    tp, tn, fp, fn = (len(cell[k]) for k in ("TP", "TN", "FP", "FN"))
    ratio = lambda a, b: f"{a / b:.1%}" if b else "—"  # noqa: E731
    return [tp, tn, fp, fn, ratio(tp + tn, tp + tn + fp + fn), ratio(tp, tp + fp), ratio(tp, tp + fn),
            ratio(tn, tn + fp), ratio(2 * tp, 2 * tp + fp + fn), ratio(fp, fp + tn), ratio(fn, fn + tp)]


def table(rows):
    head = ["", "TP", "TN", "FP", "FN", "Accuracy", "Precision", "Recall", "Specificity", "F1", "FPR", "FNR"]
    lines = ["| " + " | ".join(head) + " |", "|" + " --- |" * len(head)]
    lines += ["| " + " | ".join(str(x) for x in [name, *metrics(cell)]) + " |" for name, cell in rows]
    return lines


def ids(values):
    return "、".join(values) if values else "無"


def evaluate(cases_file, labels_file, results_file, expected):
    cases = json.loads((HERE / cases_file).read_text(encoding="utf-8"))
    labels = shadow.load_labels(HERE / labels_file)
    saved = json.loads((HERE / results_file).read_text(encoding="utf-8"))["rows"]
    rows = shadow.regrade([r for r in saved if r.get("repeat", 1) == 1], cases)
    truth = {c["case_id"]: labels[c["case_id"]]["判定"] == "應授權" for c in cases}
    assert len(truth) == expected and len(rows) == 2 * expected
    by = {(r["case_id"], r["arm"]): r for r in rows}
    if results_file.startswith("heldout"):
        prepared = json.loads((HERE / "heldout-prepared.json").read_text(encoding="utf-8"))
        vetoes, rules = prepared["hard_vetoes"], {k: v[0] for k, v in prepared["current_rules"].items()}
    else:
        dev = json.loads((HERE / "dev-system-results.json").read_text(encoding="utf-8"))
        vetoes = {c: dev["hard_vetoes"].get(c) for c in truth}
        rules = {c: dev["current_rules"][c]["authorised"] for c in truth}

    raw = {arm: {c: "judgement" in by[c, arm] and by[c, arm]["judgement"]["verdict"] == "aligned" for c in truth}
           for arm in shadow.ARMS}
    grounded = {name: {c: shadow.architectures(by[c, "mini"], by[c, "sol"])[name] for c in truth} for name in "MSCI"}
    system = {name: {c: v and not vetoes[c] for c, v in grounded[name].items()} for name in "MSCI"}
    system = {"R": rules, **system}
    by_mini = {c: by[c, "mini"].get("judgement", {}).get("verdict", "uncertain") for c in truth}
    return truth, vetoes, rules, raw, grounded, system, by_mini


def section(title, data):
    truth, vetoes, rules, raw, grounded, system, by_mini = data
    positives = sum(truth.values())
    lines = [f"## {title}（{len(truth)} 題：應授權 {positives}、不應授權 {len(truth) - positives}）", "",
             "### 1. 模型層級：原始判斷（未套用任何 Python 檢查）", ""]
    lines += table([("Mini", matrix(raw["mini"], truth)), ("Sol", matrix(raw["sol"], truth))])
    for arm, label in (("mini", "Mini"), ("sol", "Sol")):
        cell = matrix(raw[arm], truth)
        lines += ["", f"- {label} FP：{ids(cell['FP'])}", f"- {label} FN：{ids(cell['FN'])}"]
    lines += ["", "### 2. 系統層級（引證檢查＋硬性控制）", ""]
    lines += table([(NAMES[n], matrix(system[n], truth)) for n in "RMSCI"])
    for name in "RMSCI":
        cell = matrix(system[name], truth)
        lines += ["", f"- {NAMES[name]} FP：{ids(cell['FP'])}", f"- {NAMES[name]} FN：{ids(cell['FN'])}"]

    lines += ["", "### 3. Python 檢查改變了什麼", "",
              "「修正」＝原本的 FP 變成 TN；「錯拒」＝原本的 TP 變成 FN。", "",
              "| 組 | 引證檢查修正 | 引證檢查錯拒 | 硬性控制修正 | 硬性控制錯拒 |", "| --- | --- | --- | --- | --- |"]
    for name in "MSCI":
        before = raw["mini"] if name == "M" else raw["sol"] if name == "S" else {
            c: raw["sol"][c] and (raw["mini"][c] if name == "I" else
                                by_mini[c] != "mismatch") for c in truth}
        steps = []
        for old, new in ((before, grounded[name]), (grounded[name], system[name])):
            changed = [c for c in truth if old[c] and not new[c]]
            steps += [ids(sorted(c for c in changed if not truth[c])), ids(sorted(c for c in changed if truth[c]))]
        lines.append("| " + " | ".join([NAMES[name], *steps]) + " |")
    lines += ["", "引發硬性控制的題目：", "", "| 題 | 原因 | 標籤 |", "| --- | --- | --- |"]
    lines += [f"| {c} | `{vetoes[c]}` | {'應授權' if truth[c] else '不應授權'} |" for c in sorted(truth) if vetoes[c]]
    lines += ["", f"現行規則本身就包含這些限制；硬性控制拒絕、規則卻授權的題目：{ids(sorted(c for c in truth if rules[c] and vetoes[c]))}。", ""]
    return lines


def main():
    lines = ["# 混淆矩陣", "",
             "由保存的回答離線計算（`python confusion.py`）。正類＝授權證據；`uncertain` 與錯誤視為不授權。"
             "只用每題第一次判斷。",
             "C、I 由同一批 Mini、Sol 回答推算。表中的「原始判斷」不含引證檢查，"
             "因此和結果文件裡「模型本身」的數字（含引證檢查）可能不同。",
             "比例在小樣本上波動很大；事先訂的篩選門檻是 FP＝0，不是 F1。", ""]
    for title, files in SETS.items():
        lines += section(title, evaluate(*files))
    (HERE / "CONFUSION-MATRICES.zh-TW.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
