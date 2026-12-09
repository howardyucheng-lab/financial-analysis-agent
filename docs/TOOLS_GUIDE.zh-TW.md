# 財務分析工具與函式手冊

本手冊整理目前 Financial Analysis Agent 專案中，從股票代碼輸入到財務數據取得、計算、篩檢、
來源追溯與應用入口的程式。它也是後續新增重要工具時的維護位置。

> 文件基準：2026-11-17 檢視的專案程式。函式具體行為以原始碼與測試為準。
> 目前尚未完成 Agent 自動調查、10-K 文件檢索或最終授信決策。

## 1. 整體流程

```text
股票代碼 + 指定期間 + 可選的申報截止日
    ↓
SecCompanyFactsClient：股票代碼對應 CIK，取得及選擇 SEC 年度數據
    ↓
FinancialFact 清單（含原始金額、期間、申報編號與來源）
    ↓
財務指標函式 metrics.py + 候選訊號函式 signals.py
    ↓
五組篩檢：獲利、現金流、營運資金、流動性、債務支應
    ↓
screen_financial_facts：合併 13 條訊號
    ↓
run_screening_tool：加入 ok / partial / error 狀態
```

另有 `screen_with_details` 可補上 13 條訊號的計算中間值與判斷規則。它目前是獨立入口，
`run_screening_tool` 不會自動附上這些明細。兩個入口都不會自行下載數據，必須先取得並選好 `facts`。

## 2. 使用前準備與輸入

使用已安裝本專案的 `.venv` kernel。Notebook 範例位於 `notebooks/01_sec_data_import.ipynb`。
股票代碼例如 `SBUX`，年份例如 `(2024, 2025)`，可選申報截止日例如 `2025-11-14`。
SEC 請求的 User-Agent 應使用能識別專案與真實聯絡方式的描述，不要提交個人密鑰。

以 Starbucks 歷史驗證案例為例：

```python
from financial_analysis_agent.ingestion import SecCompanyFactsClient

# Replace the placeholder with your own project identity and contact details.
client = SecCompanyFactsClient("YourProject your-contact@example.com")
result = client.annual_facts_partial(
    "SBUX", (2024, 2025), filed_on_or_before="2025-11-14"
)
facts = result.facts
print("Available facts:", len(facts))
print("Missing facts:", result.missing)
```

呼叫 SEC 需要網路。上述日期用於重現既有案例；實際新申報分析應選擇符合分析時點的截止日。

## 3. SEC 資料取得

來源：`src/financial_analysis_agent/ingestion/sec.py`；詳細選值政策另見 `SEC_INGESTION.md`。

| 方法／資料類別 | 輸入 | 回傳／用途 |
|---|---|---|
| `SecCompanyFactsClient(user_agent)` | 描述性的 User-Agent | 建立 SEC 客戶端 |
| `resolve_ticker(ticker)` | 股票代碼 | `(10 位 CIK, 公司名稱)`；找不到代碼時提出 `ValueError` |
| `annual_facts(ticker, years, *, filed_on_or_before=None)` | 代碼、年度 tuple、可選截止日 | `FinancialFact` 清單；必要科目缺漏時提出 `ValueError` |
| `annual_facts_partial(...)` | 同上 | `PartialFactsResult`；包含 `.facts` 與 `.missing`；模糊資料仍會提出錯誤 |
| `FinancialFact` | 公司、期間、科目、金額及來源 | 一筆已選取的財務事實 |
| `MissingFact` | 年度、科目、原因 | 一筆無法取得的必要科目資訊 |

目前 `years` 依**期間結束的曆年**選取，不一定等於公司正式會計年度標籤。系統會考慮 10-K 與
10-K/A，並在截止日前逐筆選擇最近符合條件的申報，因此不同數值可能來自不同申報；不表示已重建
整份重編財報。非 Starbucks 公司可能使用不同標籤。缺值不表示公司沒有揭露，亦不能當作零。

## 4. 財務指標計算

來源：`src/financial_analysis_agent/tools/metrics.py`。回傳的比率為小數或倍數；例如 `0.2` 代表 20%。

| 函式 | 參數順序 | 回傳 | 主要限制 |
|---|---|---|---|
| `calculate_revenue_growth` | `previous, current` | `(current - previous) / previous` | 前期為 0 回傳 `None` |
| `calculate_operating_margin` | `operating_income, revenue` | 營業利益 / 營收 | 營收為 0 回傳 `None` |
| `calculate_net_margin` | `net_income, revenue` | 淨利 / 營收 | 營收為 0 回傳 `None` |
| `calculate_cash_conversion` | `operating_cash_flow, net_income` | 營業現金流 / 淨利 | 淨利不大於 0 回傳 `None` |
| `calculate_earnings_cash_gap` | `net_income, operating_cash_flow` | 淨利減營業現金流 | 回傳金額，不是標準化應計比率 |
| `calculate_receivables_to_revenue` | `accounts_receivable, revenue` | 期末應收帳款 / 全年營收 | 營收為 0 回傳 `None`；非收款天數 |
| `calculate_inventory_to_revenue` | `inventory, revenue` | 期末存貨 / 全年營收 | 營收為 0 回傳 `None`；非存貨周轉率 |
| `calculate_current_ratio` | `current_assets, current_liabilities` | 流動資產 / 流動負債 | 流動負債不大於 0 回傳 `None` |
| `calculate_interest_coverage` | `operating_income, interest_expense` | 營業利益 / 利息費用 | 利息費用不大於 0 回傳 `None`；非完整契約計算 |
| `calculate_cash_flow_to_debt` | `operating_cash_flow, current_debt, noncurrent_debt` | 營業現金流 / 指定兩類長期債務合計 | 合計不大於 0 回傳 `None`；不代表全部債務與租賃 |

例如：

```python
from financial_analysis_agent.tools.metrics import calculate_operating_margin

margin = calculate_operating_margin(2_936_600_000, 37_184_400_000)
print(f"Operating margin: {margin:.2%}")  # 約 7.90%
```

這些低階函式假設輸入為適當的數值，不能視為完整資料驗證。缺漏、非有限數值與可比性需由呼叫端
及篩檢層處理；不同函式對零與負數的規則不同，請按上表及原始碼確認。

## 5. 候選訊號

來源：`src/financial_analysis_agent/tools/signals.py`。訊號是待調查提示，不是信用評分或授信結論。
原始函式一般回傳 `True`、`False` 或 `None`；`None` 表示資料不足或該規則不適用。

| 分組 | 訊號函式 | 調查方向 |
|---|---|---|
| 獲利 | `operating_margin_deterioration` | 營業利益率下降 |
| 獲利 | `net_margin_deterioration` | 淨利率下降 |
| 獲利 | `revenue_profit_divergence` | 營收上升、營業利益或淨利下降 |
| 現金流 | `weak_cash_conversion` | 淨利為正，但現金轉換比率偏低 |
| 現金流 | `cash_conversion_deterioration` | 現金轉換比率下降 |
| 現金流 | `income_cash_flow_divergence` | 淨利上升、營業現金流下降 |
| 營運資金 | `receivables_outgrow_revenue` | 應收帳款成長快於營收 |
| 營運資金 | `inventory_outgrows_revenue` | 存貨成長快於營收 |
| 流動性 | `low_current_ratio` | 流動比率偏低 |
| 流動性 | `current_ratio_deterioration` | 流動比率下降 |
| 債務 | `low_interest_coverage` | 利息保障偏低 |
| 債務 | `interest_coverage_deterioration` | 利息保障相對下降 |
| 債務 | `cash_flow_debt_deterioration` | 現金流 / 特定債務相對下降 |

預設門檻是專案的篩檢假設。門檻、比較方向、非正基期及浮點容差的實際定義，請查閱各函式與測試；
不得將它們表述為主管機關或特定銀行的正式授信標準。

## 6. 五組財務篩檢

各函式輸入均為 `facts, ticker, previous_year, current_year`，回傳訊號紀錄的 `list`。
篩檢假設 `facts` 已由匯入流程選取；它們不負責重新決定申報版本。

| 檔案與函式 | 回傳訊號 |
|---|---|
| `profitability_screening.py` / `screen_profitability` | 獲利能力 3 條 |
| `cash_flow_screening.py` / `screen_cash_flow` | 現金轉換 3 條 |
| `working_capital_screening.py` / `screen_working_capital` | 營運資金 2 條 |
| `liquidity_screening.py` / `screen_liquidity` | 流動性 2 條 |
| `debt_screening.py` / `screen_debt_coverage` | 債務支應 3 條 |

每條紀錄包含 `name`、`status`、`previous_year`、`current_year`、`sources`、`missing`；
部分情況另有 `reason`。`sources` 保存實際使用的資料來源；若資料不完整，受影響訊號標示 `unavailable`。
重複、幣別或期間衝突等不一致資料可能提出 `ValueError`，具體規則以各組原始碼為準。

## 7. 兩層篩檢入口

### 第一層：`screen_financial_facts`

來源：`tools/screening.py`。輸入已選取的 `facts`、股票代碼、前期及本期；回傳：

```python
{
    "ticker": "SBUX",
    "previous_year": 2024,
    "current_year": 2025,
    "signals": [...],  # 13 條訊號與來源
    "counts": {"triggered": 7, "not_triggered": 6, "unavailable": 0},
}
```

上面的數量是 Starbucks 既有標準案例的預期，不適用所有公司。年份順序、公司 CIK 或期間結束日
不一致等情況會提出 `ValueError`。這層不會自己呼叫 SEC 或選擇申報版本。

### 第二層：`run_screening_tool`

來源：`tools/screening_tool.py`。它呼叫第一層，並回傳：

```python
{"status": "ok", "data": report, "error": None}
```

`status` 為 `ok` 代表沒有 `unavailable` 訊號；`partial` 代表至少一條無法判斷；
`error` 代表捕捉到輸入或資料一致性的 `ValueError`，此時 `data` 是 `None`、`error` 是錯誤文字。
其他例外不會被隱藏。`ok` 指資料完整度，**不代表公司信用狀況良好**。

以第 2 節的 `facts` 接續：

```python
from financial_analysis_agent.tools.screening_tool import run_screening_tool

result = run_screening_tool(facts, "SBUX", 2024, 2025)
print(result["status"])
if result["data"] is not None:
    print(result["data"]["counts"])
else:
    print(result["error"])
```

## 8. 規則明細與來源追溯

| 函式 | 位置 | 用途 |
|---|---|---|
| `find_fact` | `tools/provenance.py` | 找唯一一筆指定公司、年度及科目；缺漏或重複會提出 `ValueError` |
| `source_record` | `tools/provenance.py` | 將 `FinancialFact` 轉成包含期間、金額及 SEC 來源的字典 |
| `cash_flow_signal_details` | `tools/cash_flow_details.py` | 為現金流訊號補充規則與計算中間值 |
| `other_signal_details` | `tools/signal_details.py` | 補充其他篩檢訊號的規則與中間值 |
| `attach_details` | `tools/attach_details.py` | 將明細附加到篩檢報告 |
| `screen_with_details` | `tools/signal_details.py` | 產生含全部 13 條訊號 `rule` 與 `values` 的報告 |

```python
from financial_analysis_agent.tools.signal_details import screen_with_details

detailed_report = screen_with_details(facts, "SBUX", 2024, 2025)
first_signal = detailed_report["signals"][0]
print(first_signal["name"], first_signal["status"])
print("Rule:", first_signal["rule"])
print("Calculated values:", first_signal["values"])
```

這些來源是結構化數據及申報識別資訊；它們不等於已檢索 10-K 附註段落或取得頁碼證據。

## 9. 早期骨架與未來 Agent

`domain/models.py` 定義早期的 `AnalysisRequest`、`AnalysisResult` 和 `Evidence`；
`tools/base.py` 的 `AnalysisTool` 是介面，`PendingAnalysisTool` 仍會回報尚未實作；
`service.py` 的 `AnalysisService` 是早期委派骨架。它們尚未與目前完整篩檢入口統整成 Agent 工作流。

建議未來 Agent 首先讀取完整篩檢與必要明細，再選擇後續分析及證據查詢；是否直接暴露五組篩檢、
是否將明細包進同一個 Tool，需在 Agent 設計時決定。財報檢索、LangGraph 調查、證據判斷與人工覆核
目前不在本手冊的已完成工具清單中。

## 10. 後續維護規則

每當新增、修改或移除重要工具／函式時，將下列資訊更新至本檔案，並同步檢查範例與測試：

1. 名稱、所在檔案及開發狀態。
2. 為什麼需要、何時使用，以及未來 Agent 是否預計呼叫。
3. 輸入參數、資料型別、單位、期間及必要前提。
4. 回傳格式與範例，包括空值、缺漏與錯誤。
5. 財務公式、門檻與判斷限制；避免將專案假設寫成法規。
6. 來源與可追溯性；測試檔案及已知限制。
7. 若由 AI 協助實作，更新 `ai-assisted-development-log.md`，如實記錄人員與 AI 的分工。

建議新增紀錄格式：

```text
名稱／檔案：
用途與業務問題：
輸入與前提：
輸出與範例：
缺漏、錯誤與邊界：
來源與測試：
預計由 Agent 如何使用：
限制與更新日期：
```
