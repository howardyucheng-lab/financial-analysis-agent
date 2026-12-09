# Stage 6C｜Final Answer 證據授權測試

2026-12-04。以 Guard Coverage Audit 的 18 題結果建立隔離授權。R1 使用已驗證財務列和 Python 指標。R2 按 Registry 可接受的 Evidence IDs、支持範圍和限制提供證據。僅傳送允許清單中的段落，並附上每段對應的 Requirement。Mini、Final Answer 提示和 Schema 沿用前輪；未改正式流程、Evaluator、Retrieval 或模型路由。

## 驗收

| 項目 | 原端到端基準 | 授權後 |
| --- | ---: | ---: |
| 成功產生答案 | 18/18 | 18/18 |
| R1 精確指標保留 | 90 | 90 |
| Registry 支持的 R2 | 3 | 11 |
| Registry 缺口全部傳入最終答案 | 15/15 | 7/7 |
| 答案主張 | 36 | 25 |
| 引用授權集合以外的主張 | 舊流程交付完整候選 | 0/25 |
| Final Answer API 成本估算 | USD 0.07802 | USD 0.04767 |
| 單題延遲中位數 | 2.25 秒 | 1.65 秒 |

八題恢復支持後，六個流動資產／負債案例都在文字中保留正確報導日與財務科目，舊有的報表日期缺口已解除。Starbucks OPM 採用 p0399 的四項合併營業利益率驅動因素，Walmart REV 用 p0410 交代淨銷售、匯率及會員收入，兩題均無原本矛盾的未確認訊息。Walmart OPM 未輸出因果主張，保留精確 R1 與原因缺口。Apple REV 的 Americas 部分支持及合併原因缺口皆保留；三題存貨只有 Python 數值區塊和原因缺口。

## 已知限制

授權表、引用聯集檢查和離線逐項查閱分開記錄。舊 EvidenceAnswer Schema 的主張沒有 Requirement ID，Python 可確定引用 ID 在授權聯集內，逐主張是否用在正確的 Requirement 仍須覆核。Apple OPM 仍把僅授權給 R1 的表格列附在「缺管理階層解釋」的主張上，該敘述應留在缺口。Walmart OCF 另提 FY2024 對 FY2023 的變化，原文支持該說法，但超出查核期間，顯示授權段落內仍可能包含其他期間。來源覆核由離線提供，這次結果沒有驗證自動語意判斷。

本輪新增 18 次生成，使用 44,845 輸入與 3,119 輸出 Tokens，較原基準投入成本低約 39%。牌價估算不含舊 Evaluator 或檢索，延遲為兩輪實測。comparison.json 保留逐題前後主張、缺口、授權和費用。raw/ 保存 API 回應與實際輸入。review.py 可離線重建比較。
