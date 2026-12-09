# S3 MVP v1｜Exit Criteria 核對

2026-12-09 由 Claude 核對。**10/11 通過，第 5 條未通過**。專案開發者撤回先前「接受為已處理」的決定，把 BC-61 列為凍結前最後一項必要修正，[方案](../experiments/bc61-accounting-basis/PROPOSAL.zh-TW.md)待核准。條目依最終輪任務規格第十二節。

| # | 條件 | 結果 | 依據 |
| --- | --- | --- | --- |
| 1 | UNP Q_OCF_003 通過結構化調節驗證 | **通過** | 10 列，殘差 0，人工核准 ✓ |
| 2 | MDLZ Q_OPI_001 完成上下文擴充驗收 | **通過（合理的部分拒答）** | 檢索層 3/3；Sol 不從位置推論因果，只授權 p0351，人工核准 △。依規格允許保留合理拒答，已記錄實際結果，沒有降低授權標準 |
| 3 | 既有財務數值與訊號判斷不退步 | **通過** | 客觀題逐列相同；訊號判定 39/39 一致；判準數值 36/36 |
| 4 | 本輪新增主張都完成原文與引用核對 | **通過** | 5 條主張、21 個原子主張，人工核准 |
| 5 | 沒有未處理的錯誤授權 | **待決定** | BC-61 已修正，並在 `1c7a5f6b` 驗證：VZ 改為正確拒答（Regression Case）。修正後的 E2E 出現 BC-62（MDLZ 營收題引用營業利益的解釋）。是否計為錯誤授權待決定（[E1](../experiments/scoring-framework/BC61-APPROVAL.zh-TW.md)） |
| 6 | 既有負例與對抗測試通過 | **通過** | 完整回歸（見 Scorecard D） |
| 7 | 三家公司 E2E 重新執行完成 | **通過** | MDLZ、UNP、ORCL 在 `bb9bd377` 上執行完成 |
| 8 | 兩家未見公司驗收完成 | **通過（結果不佳）** | SHW、VZ 在判準凍結後執行，有效回答 0/4，問題照實記錄 |
| 9 | Benchmark 與人工核准紀錄完成 | **通過** | 01–09 交付文件、`approved-scores.json` |
| 10 | 完整回歸測試通過 | **通過** | `regression-final.xml` |
| 11 | 更新交接文件、Bad Cases、Known Limitations、實驗索引 | **通過** | BC-57–61、07 Known Limitations、HANDOFF、實驗索引 |

**另外兩項尚未完成**
- **獨立覆核**：Codex 目前無法使用，請求見 [REVIEW-REQUEST](REVIEW-REQUEST.zh-TW.md)。
- **合併與 Tag**：要等 BC-61 修正、新 runtime 驗收與獨立覆核都完成後才能進行。

**對第 5 條的說明**：BC-61 是正確性問題，不只是覆蓋率問題。如果發布 MVP，README 和 CV 必須寫明「Held-out 有 1 次會計口徑錯誤授權」，不能只寫 Development 的 0。
