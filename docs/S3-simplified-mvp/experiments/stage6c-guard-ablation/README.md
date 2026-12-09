# 原始 Evaluator × Accounting Guard 消融

## 現況

Stage 6C 的 compatibility() 只針對期末存貨解釋題，先搜尋整段 cash flow／working capital，命中立即標不相容。qualified() 僅在 R2 被引用段落適用時覆寫狀態：任何段落為 scope_candidate_requires_source_review 則 partial，否則 unsupported，並只保留前者 ID。原始 Evaluator 用固定 passage 欄位回傳 relevance、reason、limitation 與每個 Requirement 的 status、evidence_indices、reason。Python Registry 檢查 status、重複／未知 ID、supported 是否有引用；python_constraints 可阻止 fully_answered。Final Answer 收到 registry 的 question_sufficiency，並攜帶 unconfirmed。源碼及原呼叫詳見 [Stage 6C](../s3-stage6c-integration/final/stage6c_final.py)、[Evaluator](../../../../scripts/run_s3_full_selected_batch.py)、[Registry](../../../../src/financial_analysis_agent/agent/experiments/s3_requirements.py)。

## A/B/C 與固定輸入

使用先前四次原版 Evaluator 的保存輸出和同一 question、passage 與 financial context。A 實際載入原 compatibility() 與 qualified()；B 保留原始評估並沿用 Registry；C 在 B 加入來源位置檢查與 not_verifiable 語意約束，強制未獨立覆核的 R2 不得讓整題 fully_answered。C 保留模型原始 status，不能將其當作 Python 已確認的狀態。

| 固定輸入 | Evaluator 原判 | A 狀態／引用 | B 狀態／引用 | C 結果與人工原文核對 |
|---|---|---|---|---|
| Walmart p0443 | partial | unsupported／無 | partial／p0443 | partial／p0443，整題未完成。原文把存貨與應收帳款增加並列、關聯銷售成長，未分別量化；是部分線索，仍須人工覆核。 |
| Starbucks p0487 | supported | unsupported／無 | supported／p0487 | 模型 status 仍為 supported，但 not_verifiable 約束令 fully_answered=false。原文是現金流項目，不能認定為期末餘額原因。 |
| Starbucks p0648 | unsupported | unsupported／無 | unsupported／無 | 政策與準備餘額，沒有整體期末存貨變動原因。 |
| Fictional direct | supported | partial／demo-1 | supported／demo-1 | not_verifiable，待人工。虛構段落僅控制測試，不計真實成功率。 |

Walmart 的 p0443 是固定輸入，並未通過 Stage 6C 實際 Top 15。Starbucks p0487 的 B 直接沿用模型錯誤 supported，且整題 fully_answered=true。C 不改寫模型，但額外產生未覆核缺口、使 fully_answered=false，因此防止自動結案；它不會自動改正錯誤的語意判斷，也不等於完成語意驗證。

## 來源與能力邊界

A/B/C 都使用同一固定原始模型輸出。B、C 保留現有 Schema、Evidence ID 和狀態驗證；C 檢查 HTTPS 來源、locator、來源文件文字存在、ticker/accession 與 Evidence ID accession 一致。這只能證明指標存在及識別欄位符合提供的資料，不能獨立證明 URL 真正包含該段或原始資料正確。逐項金額、期間、會計口徑、source_quote 與模型原因的支持關係均標 not_verifiable，不能以「原文存在」代替語意核對。對傳入的 python_constraints，三組都保留原有 Registry 的 fail-closed 行為。

C 保留 partial 引用及模型的 reason，並在未完成獨立語意審查時加入缺口；passage 的 reason／limitation 保留在原始 Evaluator raw 資料，尚未自動掛入最終答案。本原型沒有呼叫 Final Answer 生成，也不宣稱四組完成最終答案驗收。若只看 B，Starbucks 現金流原因存在未受控錯誤放行。C 降低自動結案風險，不會辨識並自行修正這項錯誤支持。

## 測試與成本

三項離線測試通過，涵蓋 partial 留存、模型 supported 不能自動核准、未知 ID／公司衝突。四個固定輸入無新 LLM、Embedding 或 API 呼叫。先前原始 Evaluator 曾花費 4,251 tokens，此次只重播。真實案例的原文是本助理所作 provisional 核對，沒有獨立財務查核者審核；模擬控制題不列真實成功率。

逐題輸入、原始回應、A/B/C 完整 Registry、引用與來源檢查見 A_B_C_comparison.json。離線程式是 ablation.py 與 run.py。
