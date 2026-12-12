"""Build the per-value review sheet (VALUES.csv) from the saved baseline outputs and report the metrics. Offline.

Re-running keeps whatever the reviewer has entered in the review columns.
"""
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TICKERS = "MSI WST RCL RTX NOC DVN CF GIS ED TKO".split()
METRICS = ("revenue operating_income net_income operating_cash_flow accounts_receivable inventory current_assets "
           "current_liabilities current_long_term_debt noncurrent_long_term_debt interest_expense").split()
FATAL = {"NOC": "整家中止：前期封面日期格式 12/31/2024 不支援",
         "ED": "整家中止：合併申報含兩個登記人 CIK，取到子公司",
         "TKO": "整家中止：Company Facts 的 CIK 是字串，與整數比較不相等"}
# Preliminary reading of the statement rows; not yet checked by the Project Developer.
BALANCE4 = ("accounts_receivable", "inventory", "current_assets", "current_liabilities")
DEBT = ("current_long_term_debt", "noncurrent_long_term_debt")


def reason(ticker, metric):
    if ticker in FATAL:
        return FATAL[ticker]
    if ticker == "RTX" and metric in BALANCE4:
        return "主表辨識：資產負債表有兩個候選（另一個是合資附註）"
    if (ticker == "DVN" and metric in ("revenue", "net_income")) or (
            ticker == "CF" and metric in ("revenue", "operating_income", "net_income", "interest_expense")):
        return "主表辨識：損益表未定位"
    if ticker in ("WST", "GIS") and metric == "revenue":
        return "程式比較：小數列印的金額以字串比較"
    if metric == "interest_expense":
        return "Concept 不同或只有淨額"
    if metric == "accounts_receivable":
        return "Concept 不同（ReceivablesNetCurrent）"
    if ticker in ("RCL", "GIS", "RTX") and metric in DEBT:
        return "Concept 不同（債務與租賃合併列示）"
    return "待確認：可能未列報、金額為零或口徑不同"


REVIEW = ("申報是否列報", "取得值是否正確", "正確值", "核定人", "核定日期")
SHEET = HERE / "VALUES.csv"
entered = {}
if SHEET.exists():
    with SHEET.open(encoding="utf-8-sig", newline="") as handle:
        for old in csv.DictReader(handle):
            entered[(old["公司"], old["指標"], old["期末"])] = {k: old.get(k, "") for k in REVIEW}

rows = []
for ticker in TICKERS:
    folder = HERE / f"live-{ticker}"
    cfg = json.loads((folder / "settings.json").read_text(encoding="utf-8"))
    got = {}
    if (folder / "screening.json").exists():
        for fact in json.loads((folder / "screening.json").read_text(encoding="utf-8"))["selected_facts"]:
            got[(fact["name"], fact["period_end"])] = fact
    for metric in METRICS:
        for period in (cfg["prior"], cfg["current"]):
            fact = got.get((metric, period))
            rows.append({"公司": ticker, "指標": metric, "期末": period,
                         "取得值": fact["value"] if fact else "",
                         "Concept": fact.get("concept", "") if fact else "",
                         "原文位置": fact["source_url"] if fact else "",
                         "初步原因": "" if fact else reason(ticker, metric),
                         **entered.get((ticker, metric, period), dict.fromkeys(REVIEW, ""))})

with SHEET.open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)

output = [r for r in rows if r["取得值"] != ""]
checked = [r for r in output if r["取得值是否正確"] in ("是", "否")]
correct = sum(r["取得值是否正確"] == "是" for r in checked)
disclosed = [r for r in rows if r["申報是否列報"] == "是"]
decided = sum(r["申報是否列報"] in ("是", "否") for r in rows)
print(f"Raw Retrieval Rate: {len(output)}/{len(rows)} = {len(output) / len(rows):.1%}")
if decided == len(rows) and len(checked) == len(output) and disclosed:
    covered = sum(r["取得值是否正確"] == "是" for r in disclosed)
    print(f"Verified Data Coverage: {covered}/{len(disclosed)} = {covered / len(disclosed):.1%}")
else:
    print(f"Verified Data Coverage: not available (disclosure decided {decided}/{len(rows)}, "
          f"values checked {len(checked)}/{len(output)})")
print(f"Data Accuracy: {correct}/{len(checked)} checked" if checked else "Data Accuracy: not available (0 checked)")
count = {}
for row in rows:
    if row["初步原因"]:
        key = row["初步原因"].split("：")[0].split("（")[0]
        count[key] = count.get(key, 0) + 1
print(count)
