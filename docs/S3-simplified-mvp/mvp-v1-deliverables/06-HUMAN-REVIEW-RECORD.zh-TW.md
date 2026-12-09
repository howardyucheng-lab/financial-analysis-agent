# 06｜Human Review Record

| 日期 | 項目 | 決定 | 紀錄 |
| --- | --- | --- | --- |
| 2026-12-09 | ac22c780 人工評分 | 14 題逐題評分 | [human-scores.json](../experiments/three-company-bc56-e2e/human-scores.json) |
| 2026-12-09 | SHW、VZ Held-out 判準 | 核准並凍結 | [approval.json](../experiments/held-out-shw-vz/approval.json) |
| 2026-12-09 | 淨利類不作答 | 三題改評 N/A | [SCORING-CHANGELOG](../experiments/scoring-framework/SCORING-CHANGELOG.zh-TW.md) |
| 2026-12-09 | runtime `bb9bd377` 凍結與付費 E2E | 核准執行 | [candidate-fingerprint.json](../experiments/final-e2e/candidate-fingerprint.json) |
| 2026-12-09 | Exit Criteria 第 5 條 | 先接受 BC-61（Held-out 錯誤授權 1 次，已記錄、不修正）為已處理 | `a2dad86` |
| 2026-12-09 | Exit Criteria 第 5 條 | **撤回上一項決定**：BC-61 不視為已處理，列為凍結前必要修正。VZ 原始 Held-out 結果保留，修正後的 VZ 列為 Regression Case | [BC-61 方案](../experiments/bc61-accounting-basis/PROPOSAL.zh-TW.md) |
| 2026-12-09 | 最終評分核准包 | A、B 原則同意；VZ Q_NET_001 改評 ✗；C 同意；D1 選甲 | [HUMAN-APPROVAL](../experiments/scoring-framework/HUMAN-APPROVAL.zh-TW.md)、[approved-scores.json](../experiments/scoring-framework/approved-scores.json) |
| 2026-12-09 | BC-61 方案 | 核准；D-a 選甲；D-b 正確拒答、不計入覆蓋率；五家 E2E 上限 USD 0.30 | [BC61-APPROVAL](../experiments/scoring-framework/BC61-APPROVAL.zh-TW.md) |
| 2026-12-09 | E1（BC-62） | 判為錯誤授權（方法論 v1.2），`1c7a5f6b` Development 錯誤授權計 1 | [BC61-APPROVAL](../experiments/scoring-framework/BC61-APPROVAL.zh-TW.md) |
| 2026-12-09 | BC-62 方案 A | 核准；只重跑 MDLZ | [BC-62 方案](../experiments/bc62-metric-alignment/PROPOSAL.zh-TW.md) |
| 2026-12-09 | MDLZ 第 2 次 E2E | 核准，單次預留上限 USD 0.60；第 1 次中止紀錄保留 | [candidate-fingerprint.json](../experiments/bc62-mdlz-e2e-attempt2/candidate-fingerprint.json) |
| 2026-12-09 | 最終評分（`mvp-final-scores.json`）與 E3 | 核准：29/29、7/7、錯誤授權 0、✓3 △2；接受 Final Composite Evaluation；Organic Net Revenue 未標示非 GAAP 選甲（揭露限制，不改分）；E3 核准並保留 p0349 錯誤授權 | [覆核表](../experiments/scoring-framework/FINAL-REVIEW-SHEET.zh-TW.md)、[mvp-final-approval.json](../experiments/scoring-framework/mvp-final-approval.json) |

## 獨立覆核

**尚未完成**。BC-57、BC-58、BC-61、BC-62、評分框架與交付文件都是由 Claude 實作並自我檢查。覆核範圍與檢查清單見 [REVIEW-REQUEST](REVIEW-REQUEST.zh-TW.md)，完成後在此補上結果。
