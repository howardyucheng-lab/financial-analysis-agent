# Stage 6｜Executive Summary

Financial Analysis Agent 要協助企業授信查核人員辨識財務變動並找到可覆核來源。A15 把數值表格與管理階層說明放在同一個相似度排序內。原文中的金額可能在序列化時只保留一期，也可能根本未進候選。模型即使讀對數字，仍可能漏寫它或混用報表口徑。

Stage 6A 先定位問題：Starbucks 的存貨表格列未送進 Merger。Stage 6B 將數值路徑改為從原表定位 iXBRL，對照 SEC Company Facts，並在 API 缺少可靠資料時回退到 HTML Parser。Stage 6C 保護已驗證數值，讓語意路徑集中搜尋管理階層說明，再以 Python 組裝已驗證金額及來源。模型評估、來源相容性檢查和最終主張覆核保留各自的結果。

| 固定 18 題 | A15 | Stage 6C 結案 |
|---|---:|---:|
| 必要財務數值完整 | 4/18 | 18/18 |
| 完整答案通過 | 2/18 | 11/18 |
| 可靠答案，允許明示 R2 缺口 | 4/18 | 18/18 |

**Fixed-Case Validation。** Starbucks、Apple、Walmart FY2025 的 18 項數值需求在有 API 與停用 API 時均通過，63 筆期間值一致，15 筆既有保護列保留。**End-to-End Evaluation。** 結案版 18 份答案可在標註缺口的條件下交付，其中 11 份完整回答 R1／R2。這是保存輸出與離線定稿的比較。

**Stage 7 數值 Holdout。** Microsoft 修正後回歸兩路各 6/6；凍結後的 Costco 兩路各 6/6，19 筆期間值一致。Costco 未做最終答案比較。**Production Readiness 未驗證。** 部署、負載、持續成本與監控不在本次驗收。保留 Hybrid 架構，凍結固定案例。各項結論以已測公司、申報與需求為界。[完整報告](Stage6_Development_and_Comparison_Report.md)
