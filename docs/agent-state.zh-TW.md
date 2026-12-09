# Agent State 參考

目前的 Graph 從分析需求開始，經過 SEC 匯入與資料檢查，最後回傳財務篩選報告。欄位定義見 [state.py](../src/financial_analysis_agent/agent/state.py)，執行順序見 [graph.py](../src/financial_analysis_agent/agent/graph.py)。

## AnalysisState 的全部九個頂層欄位

| 欄位 | 型別 | 何時填入 | 範例 |
|---|---|---|---|
| `ticker` | `str` | 呼叫者傳入，`check_scope()` 正規化 | `" sbux "` → `"SBUX"` |
| `previous_year` | `int` | 呼叫者傳入 | `2024` |
| `current_year` | `int` | 呼叫者傳入 | `2025` |
| `analysis_goal` | `str` | 呼叫者傳入 | `"earnings_quality"` |
| `filed_on_or_before` | `str` | 呼叫者傳入，格式為 YYYY-MM-DD | `"2025-11-14"` |
| `scope_check` | `NotRequired[CheckResult]` | `check_scope()` | `status = "ready"` |
| `import_result` | `NotRequired[PartialFactsResult]` | `import_financial_data()` | `.facts` 有科目，`.missing` 有缺項 |
| `data_check` | `NotRequired[CheckResult]` | `check_data()` | `status = "partial"` |
| `screening_report` | `NotRequired[dict]` | `screen_financial_data()` | 含 13 個訊號及狀態統計 |

`NotRequired` 表示該鍵可以在流程開始時省略。工作節點回傳更新字典，LangGraph 將它合併進目前的 State。路由函式回傳狀態字串，供 Graph 選擇下一步。

## State 如何變化

| 步驟 | 讀取或接收 | 寫入或回傳 | 頂層欄位數 |
|---|---|---|---|
| `graph.invoke(request)` | 五個需求欄位 | 建立本次執行的初始 State | 5 |
| `check_scope()` | 五個需求欄位 | 更新 `ticker`、新增 `scope_check` | 6 |
| `route_after_scope()` | `scope_check.status` | 回傳 `ready` 或 `blocked` | 6 |
| `run_import()` → `import_financial_data()` | ticker、兩個年度、截止日、建圖時傳入的 client | `{"import_result": result}` | 7 |
| `check_data()` | `import_result.facts` 和 `.missing` | `{"data_check": check}` | 8 |
| `route_after_data_check()` | `data_check.status` | 回傳 `ready`、`partial` 或 `blocked` | 8 |
| `screen_financial_data()` | 財務科目、ticker、兩個年度 | `{"screening_report": report}` | 9 |

| 最終分支 | 回傳的 State |
|---|---|
| 需求檢查 `blocked` | 五個需求欄位與 `scope_check`，共 6 欄 |
| 需求通過，財務資料為零筆 | 再加 `import_result`、`data_check`，共 8 欄。此時 `data_check.status = "blocked"` |
| 資料檢查 `ready` 或 `partial` | 再加 `screening_report`，共 9 欄 |

## 各結果的內部欄位

**`CheckResult`** 用於 `scope_check` 和 `data_check`，包含 `status`、`checked_stage`、`reasons`、`missing_data`、`limitations`。範圍檢查的缺項來自需求，例如空白 ticker。資料檢查的缺項來自匯入，例如 `2024:operating_cash_flow`。

**`PartialFactsResult`** 有 `ticker`、`cik`、`company`、`facts`、`missing` 五個屬性。

- `FinancialFact` 的欄位為 `company`、`ticker`、`cik`、`fiscal_year`、`period_start`、`period_end`、`name`、`concept`、`value`、`unit`、`accession`、`filed`、`source_url`。
- `MissingFact` 的欄位為 `fiscal_year`、`name`、`concept`、`reason`。

**`screening_report`** 包含 `ticker`、`previous_year`、`current_year`、`signals`、`counts`。`counts` 分別統計 `triggered`、`not_triggered` 和 `unavailable`。訊號含名稱、狀態、比較年度、來源、缺項、規則與數值；部分訊號另有原因欄位。

## Starbucks 離線驗證範例

傳入 `" sbux "`、`2024`、`2025`、`"earnings_quality"` 和 `"2025-11-14"`。測試 client 提供一筆模擬營收並回報缺少 2024 年營業現金流。最終 State 中，`ticker = "SBUX"`、`scope_check.status = "ready"`、`data_check.status = "partial"`，且 `data_check.missing_data = ["2024:operating_cash_flow"]`。Graph 仍執行篩選，輸出含 13 個訊號的報告。這組單筆模擬資料不足以計算任何訊號，所以 `counts` 為 `{"triggered": 0, "not_triggered": 0, "unavailable": 13}`。

可用 [Graph 測試](../tests/test_agent_graph.py) 重跑各分支。
