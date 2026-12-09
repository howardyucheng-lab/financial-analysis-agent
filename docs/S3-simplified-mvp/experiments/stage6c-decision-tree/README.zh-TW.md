# Stage 6C｜Decision Tree-Based Evidence Evaluation

同五題、原文、問題、Requirement、完整摘錄提示及模型快照。A 讀取 Evidence Span 測試的保存回應，B 只回傳依序的 accounting_alignment、requirement_answered、answer_completeness 和簡短理由。Python 先核對 Evidence Index 及逐字引用，通過才映射。映射欄位為模型判斷衍生，不能當作獨立覆核。正式 S3、既有 Guard 與檢索均未改動，沒有多證據聚合。

| 案例 | 原文覆核 | B：口徑／回答／完整 | 映射 | 錯誤環節 |
|---|---|---|---|---|
| Walmart p0443／存貨 | partial | mismatch／no／incomplete | incompatible | 口徑與是否回答判錯。引文已保留銷售成長與抵銷方向，模型仍漏認部分線索。 |
| Starbucks p0487／存貨 | incompatible | aligned／yes／incomplete | partial | 將現金流調整誤當期末餘額的相符口徑。 |
| Starbucks p0648／存貨 | context | mismatch／no／incomplete | incompatible | 把沒有提供原因誤當口徑衝突。政策及準備餘額只提供背景。 |
| Starbucks p0487／OCF | direct | aligned／yes／complete | direct | 通過，包含原因及抵銷。 |
| Costco 淨銷售 | direct | aligned／yes／complete | unresolved，引用拒絕 | 原因摘全，但模型在原文片段外加了不存在的雙引號，逐字比對未過。 |

5/5 Schema 解析，4/5 引文逐字驗證。依模型判斷且需通過引文驗證，A 的角色 3/5 正確，B 為 1/5。排除引文驗證時，B 的三項判斷可映射出 2/5 正確，仍不能將 Costco 計為實際通過。來源確認和模型判斷分開；本輪原文核對屬 provisional。映射依設定忠實執行，主要錯誤先出在 alignment 和引用組裝。沒有依模型原判將任何案例標為獨立語意驗證完成。

B 五次各一次 Evaluator 呼叫，共 5,474 tokens。A 歷史用量為 5,541（減 67）。逐題 JSON 留存順序判斷、理由、原文、限制、報錯、用量和回應 metadata。比較見 comparison.json。此結果未達替換條件。
