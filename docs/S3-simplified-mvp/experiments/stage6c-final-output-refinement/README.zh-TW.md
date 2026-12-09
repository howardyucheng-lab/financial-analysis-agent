# Stage 6C｜Final Answer 輸出修正

日期 2026-12-04。僅重測 Apple OPM 與 Walmart OCF，沿用保存的授權候選、原 Registry、相同 Mini、Schema、Validator 和財務數值。既有 payload 只有 Python 指標附帶日期，沒有獨立比較期間，因此從已驗證的雙期指標補入目標及前期報導日。這兩家公司在此案例的會計年度標籤與期末年份一致。

隔離提示限定原因說明引用對應 Requirement 已授權的來源，缺口只能留在 open_questions，不附財報引用。原因須明示適用年度，僅解釋指定兩期變動。既有 Python 數值組裝及 Registry 缺口保留機制原樣沿用，保存結果分為已驗證數值、模型原因說明及 Registry 缺口。

| 案例 | 修改前 | 修改後 | Input／Output Tokens | 估算 USD | 延遲 |
| --- | --- | --- | ---: | ---: | ---: |
| Apple OPM | 把缺少管理階層解釋寫成帶有 R1 表格引用的主張 | 原因主張清單為空，八筆 R1 指標及 R2 缺口保留 | 3,029／64 | 0.00255975 | 2.59 秒 |
| Walmart OCF | 除 FY2025 對 FY2024 外，額外說明 FY2024 對 FY2023 | 僅保留 FY2025 對 FY2024 的原因及抵銷因素，引用 p0400 與 p0441，三筆 R1 指標保留 | 2,639／99 | 0.00242475 | 2.65 秒 |

兩題都通過保存結果的離線斷言。比對確認新增期間欄位外，其餘 payload 不變，R1 指標、來源與 Registry 缺口保持一致。兩次新 API 呼叫合計 5,831 Tokens，按 Mini API 牌價估算 USD 0.00498450。每題只實際生成一次，再離線重播檢查。未變更正式 S3、Schema、Evaluator、Guard 或 Router。此處期末年份換算只用於兩個已核對案例，尚未驗證不同會計年度命名方式。

comparison.json 保存輸出前後及展示區塊，raw/ 保存兩筆原始回應。重跑 run.py 會略過已保存的模型呼叫。
