# 05｜Benchmark Methodology

完整定義見 [方法論 v1.2](../experiments/scoring-framework/METHODOLOGY.zh-TW.md)，修改紀錄見 [SCORING-CHANGELOG](../experiments/scoring-framework/SCORING-CHANGELOG.zh-TW.md)。本頁只整理樣本與分母。

| Benchmark | 公司 | 期間 | 判準 | 能證明什麼 |
| --- | --- | --- | --- | --- |
| Development | MDLZ、UNP、ORCL | FY2024→FY2025 | 三家 Golden，人工核准 | 修正是否有效；**不能證明泛化** |
| Regression | SBUX、PEP、KO 重播＋pytest；VZ（BC-61 修正後） | 各自保存的財報 | 保存輸出比對；VZ 依專案開發者裁定（D-b） | 修正沒有破壞既有行為 |
| Held-out | SHW、VZ | FY2024→FY2025 | 執行前凍結（`approval.json`） | 有限的泛化證據（2 家）；正式結果為 `bb9bd377`，不改寫 |
| 商業效率 | — | — | — | **Not Evaluated** |

**範圍的定義（v1.1、v1.2）**：證據必須與題目在相同的財務範圍。v1.1 加入會計口徑（歸母 vs 含非控制權益），v1.2 加入財務指標（例如營業利益的解釋不能授權給營收題）。

**分母**
- 敘事題：入選題目扣掉 N/A。N/A 的條件是判準確認財報沒有直接揭露，而且系統也不作答。正確拒答（D-b）不計入覆蓋率。
- 數值：每家 6 個科目 × 2 期。SHW 的營業利益原表沒有這一列，不列入。
- 引用：逐 evidence_id 計算。
- 原子主張：依拆分規則計算。

**評分者**：Claude 先做 AI-assisted 評分，再由專案開發者核准。只有一位人工評分者。
