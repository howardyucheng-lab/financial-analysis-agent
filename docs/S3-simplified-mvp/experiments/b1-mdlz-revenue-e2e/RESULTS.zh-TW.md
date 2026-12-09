# MDLZ 營收題 E2E｜候選 runtime `60da5a12`（B1＋BC-57）

2026-12-09 執行，單次，沒有重試。Claude 整理，專案開發者事前核准（[approval.json](approval.json)）。

**執行條件**
- 經正式一鍵入口與 LangGraph，只跑 Q_REV_001。
- 財報使用保存的 MDLZ FY2025 10-K、前一年 10-K 及 Company Facts，沒有新增 SEC 請求。
- 題庫、模型和提示詞都沒有修改，也沒有為了觸發 F1／F3 而調整任何輸入。

**結論：通過。** 題目完成，沒有錯誤授權，數字與財報一致，沒有新增錯誤論述。**新路由沒有被觸發**；依指示記錄，不重跑。

## 1. 執行與成本

| 項目 | 結果 |
| --- | --- |
| Runtime | `60da5a12f7f534aa136e7280cc7840e3f7115d58cc46eabb5ad36508a4cf4375`。執行前比對指紋、驗證產物與 330/330 回歸結果，執行後再比對一次 runtime 檔案 |
| 狀態 | completed，41.4 秒 |
| 模型呼叫 | embedding 7 次、Mini 1 次、Sol **0 次**、Final 1 次 |
| 實際花費 | **USD 0.0108**（上限 USD 0.30；最大單次預留 USD 0.026） |
| E2E 帳本 | USD 1.1995 → 1.2103（總上限 2.00） |
| 原始紀錄 | [execution.json](MDLZ/execution.json)、[preflight.json](MDLZ/preflight.json)、[raw-chat](MDLZ/raw-chat/)、[輸出](live-MDLZ/)、[摘要](summary.json) |

## 2. 路由

| 項目 | 結果 |
| --- | --- |
| T1／T2／T3（既有 Sol 路由） | 都沒有觸發 |
| F1／F3（新語意風險） | **沒有觸發**。紀錄中沒有 `semantic_risk` |
| F3b | 沒有出現在授權項目中 |
| Sol | 沒有呼叫 |
| BC-58 擴充 | p0347 之後加入 p0349、p0351，與前幾次相同。Mini 沒有提出這兩段 |

**原因**：Mini 提出的三段都不在營業利益引言之下（p0338、p0343、p0365），所以新路由沒有機會觸發。觸發路徑仍然只有離線整合測試的證據。

## 3. 授權與引用

| 段落 | 決定 | 原因 | 判準 |
| --- | --- | --- | --- |
| p0338 | direct | company_level_section | 合併營收的原因句（GAAP），正確 |
| p0343 | partial | explicit_consolidated | 合併營收增加金額與百分比；同句的 Organic Net Revenue 沒有被引用為原因 |
| p0365 | 拒絕 | unconfirmed_financial_scope | 部門層級營收；MDLZ Golden 判為「Reject as consolidated」，正確 |

**錯誤授權：0**。

## 4. 回答核對

| # | 主張 | 引用 | 核對 |
| --- | --- | --- | --- |
| 1 | 營收增加的原因為：淨價格提高、Evirth 收購（2024-11-01）帶來的增量營收、有利的匯率項目；部分被不利的量／組合，以及口香糖業務出售相關的短期經銷協議高基期抵銷 | p0338 | 每一項原因、抵銷因素與日期都逐字出現在 p0338，沒有新增推論 |
| 2 | 營收增加 USD 2,096 million（5.8%），達 USD 38,537 million | p0343、結構化列 t0086-r003 | 38,537 − 36,441 = 2,096；2,096 ÷ 36,441 = 5.75%，四捨五入為 5.8%；與原表一致 |

- 沒有 open question 或 information gap。
- 回答沒有提到 Organic Net Revenue，所以沒有新增非 GAAP 揭露問題。
- 與 `da2f8ed9` 那一次（`bc62-mdlz-e2e-attempt2`）相比，授權的段落相同（p0338、p0343），主張內容等價。差異在 p0343 由 direct 改為 partial（Mini 的判斷不同，不是規則改變），以及這次 Mini 多提出 p0365，但已被拒絕。

## 5. 限制

- **新路由沒有真實模型證據**：F1／F3 觸發、Sol 覆核和結果回傳，仍然只由不呼叫 API 的整合測試與 48 次 Sol 語意實驗驗證。
- 單次執行，Mini 的選擇有隨機性。
- 這次結果不改寫任何 Benchmark、評分、Held-out 結果或歷史凍結紀錄。
