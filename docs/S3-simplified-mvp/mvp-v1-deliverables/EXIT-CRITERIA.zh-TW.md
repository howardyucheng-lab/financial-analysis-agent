# S3 MVP v1｜Exit Criteria 核對

2026-12-09 由 Claude 核對。**11/11 通過**，最終 runtime `da2f8ed9`。最終評分與 E3 已由專案開發者以[人工覆核表](../experiments/scoring-framework/FINAL-REVIEW-SHEET.zh-TW.md)核准（[核准紀錄](../experiments/scoring-framework/mvp-final-approval.json)）。條目依最終輪任務規格第十二節。

| # | 條件 | 結果 | 依據 |
| --- | --- | --- | --- |
| 1 | UNP Q_OCF_003 通過結構化調節驗證 | **通過** | 10 列，殘差 0，人工核准 ✓ |
| 2 | MDLZ Q_OPI_001 完成上下文擴充驗收 | **通過（合理的部分拒答）** | 檢索層 3/3；只授權 p0351，△。`da2f8ed9` 上 p0351 通過 BC-62 檢查（段落本身寫出營業利益） |
| 3 | 既有財務數值與訊號判斷不退步 | **通過** | MDLZ 原表數值列、選取事實、訊號與 `1c7a5f6b` 相同；判準數值 54/54，錯誤 0；Development 訊號 39/39 |
| 4 | 本輪新增主張都完成原文與引用核對 | **通過** | 最終 runtime 6 條主張、29 個原子主張逐一核對並經人工核准，[mvp-final-scores.json](../experiments/scoring-framework/mvp-final-scores.json) |
| 5 | 沒有未處理的錯誤授權 | **通過** | BC-61 於 `1c7a5f6b` 修正，VZ 改為正確拒答（Regression Case）；BC-62 於 `da2f8ed9` 修正，126 筆重播只改變 p0349 那一筆。最終 runtime Development 錯誤授權 0、VZ Regression 0。Held-out 正式結果（`bb9bd377`）的 1 次錯誤授權保留並揭露 |
| 6 | 既有負例與對抗測試通過 | **通過** | 含 BC-61、BC-62 的負例、多指標、主題轉換與指標不明測試 |
| 7 | 三家公司 E2E 重新執行完成 | **通過** | `bb9bd377` 三家；`1c7a5f6b` 五家；`da2f8ed9` 重跑 MDLZ（其他四家無因果引言，重播不變） |
| 8 | 兩家未見公司驗收完成 | **通過（結果不佳）** | SHW、VZ 在判準凍結後執行，有效回答 0/4，問題照實記錄 |
| 9 | Benchmark 與人工核准紀錄完成 | **通過** | 01–09 交付文件與 `04-benchmark.json` 已更新為最終 runtime；`approved-scores.json`（Human-approved）不變 |
| 10 | 完整回歸測試通過 | **通過** | `bc62-metric-alignment/regression.xml` 299/299 |
| 11 | 更新交接文件、Bad Cases、Known Limitations、實驗索引 | **通過** | BC-61、BC-62、07 Known Limitations、HANDOFF |

**尚未完成**
- **獨立覆核**：Codex 目前無法使用，請求見 [REVIEW-REQUEST](REVIEW-REQUEST.zh-TW.md)。
- **合併與 Tag**：要等獨立覆核完成並經專案開發者確認。

**揭露要求**：README 與 CV 必須寫明 Held-out（`bb9bd377`）有 1 次會計口徑錯誤授權；修正後的 VZ 只能作為 Regression Case，不能重新宣稱為 Held-out 成果；最終結果為 Final Composite Evaluation；Organic Net Revenue 等非 GAAP 指標尚未保證附性質標示（Non-GAAP Disclosure Limitation）。
