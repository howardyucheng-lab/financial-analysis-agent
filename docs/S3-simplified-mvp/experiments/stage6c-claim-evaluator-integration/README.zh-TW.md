# Claim-Level Evaluator Integration｜小規模 Shadow A/B

狀態：未達下一階段整合條件。正式 S3、舊 Guard、Retrieval、Cross-Encoder 與 Merger 保留。

## 方法

evaluator.py 依現有 indexed_classification 的單次呼叫設計，保留逐段 relevance、reason、limitation、RequirementEvaluation 和索引欄位，並在每個 passage review 加入可有多筆的 claims。Python 依索引還原 Evidence ID。每筆 claim 有 target_account、period、accounting_basis、explicit_claim、source_quote、support_level、limitations。相同題目、同一段、相同財務上下文、同一模型各跑原版 A 和擴充版 B 一次，共四組。p0443 以固定輸入提供，與 Top 15 Retrieval 無關。

三段為保存的真實財報：Walmart p0443、Starbucks p0487、p0648。第四段為明確標記 fictional 的期末存貨原因 fixture，不能視為真實直接原因驗收。JSON 保存完整輸入、來源、A/B raw response、模型 metadata、索引映射、Validator 和用量。

## 真實模型結果

| 案例 | A 原始 R2／Keyword Guard | B 模型 R2／Python claim aggregate | 原文核對 |
|---|---|---|---|
| Walmart p0443 | partial／incompatible | unsupported／unresolved | 模型擷取了存貨與應收帳款增加及銷售成長的整句，但把整項標為 working capital deficit；Python 無法把子關係保留為 partial。**未通過要求**。 |
| Starbucks p0487 | supported／incompatible | partial／unresolved | 模型辨識 cash_flow_adjustment，未升格為經驗證的期末餘額原因。claim period 用 unknown，現有 Guard 因非 ISO 日期拒絕，不能將拒絕歸功於口徑檢查。 |
| Starbucks p0648 | unsupported／無直接原因 | unsupported／unresolved | 擷取存貨準備餘額，target_account 不等於 inventory；未產生整體存貨上升原因。 |
| Fictional direct | supported／需來源覆核 | supported／unresolved | 模型引用原句但 period 為 unknown，不符合 Guard 的 ISO 日期 schema。這是模擬，不能當真實財報通過。 |

擴充版四次原始結構化回應均解析並回傳完整 passage 索引及原有 Requirement 評估，Evaluator schema 成功率 4/4。七筆 claim 中三筆 period=unknown 無法通過現有 Guard 的 Pydantic 日期驗證；其餘四筆結構可解析，仍因科目／口徑不符而 unresolved。這不是全部引用驗證通過，尤其 unknown 日期的 claim 在逐字 quote 檢查前就已被拒絕。

B 模型的 Walmart Requirement 標 unsupported，而原文仍有一項未分別量化的部分線索。這是部分證據錯誤排除；未發現未攔截的完整 supported，但由於 claim 都未通過，不代表已證明對所有錯誤公司／期間／科目安全。模型對 policy 使用 supported 描述儲備金額，是對該 fact 的支持而非對整題 R2 的完整支持；Python 帳戶比對未升格。

## 成本與完整性

A：4 次，4,251 tokens；B：4 次，5,971 tokens；合計 10,222 tokens。每例 A/B 單次延遲分別約 1.43–2.90 秒與 1.59–3.16 秒。模型用量、raw 和 finish metadata 以各 JSON 為準。一次一段的短案例不足以預測 15 段 Schema 的成本或漏回風險。

## 缺口與後續

1. Claim 的 target_account／basis 預設只允許整段一種主體。應設計能表達「營運資金變動中，存貨與應收帳款並列」的子關係，與整體題目 separately 比較。不要用公司或段落 ID 例外。
2. 明確支援未知期間，但必須標為 unresolved；來源期末日應來自獨立的已核對 filing metadata，不能用 LLM 回填作自證。採納日期時仍需查核原文範圍。
3. 模型主張及部分支持的語意必須獨立原文覆核。原有 Python Validator 尚未比對已驗證金額；source_quote 逐字存在也不等於語意支持。
4. 完成 quote 檢查、錯誤公司／期間／科目、錯誤引用、過度宣稱與不同公司反例的實際整合測試後，才可討論 Gap Registry 與 18 題回歸。

raw A/B 模型輸出以各 case JSON 為準；原評估器與 Python 模擬的四類回歸在獨立前期原型中另有紀錄。
