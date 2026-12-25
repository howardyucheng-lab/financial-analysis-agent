# S3 實驗記錄

後續 S3 中文測試報告集中更新在本檔，按實際測試順序追加，並連到各次實驗的原始結果。


## S3 工程問題分類

目前的檢索實驗涉及兩類需要分開驗證的工程問題。

- **Retrieval Allocation｜候選配額分配**：Top 15 名額有限，數值表格與管理階層說明可能互相擠出。BC-33 的 Q_OCF_001 顯示，表格列提供兩期現金流金額，p0487 提供變動原因；T1／T2／T3 是尚待 11 題人工核對的候選分配方式。 [BC-33 配額實驗](../experiments/bc33-type-aware/README.zh-TW.md)
- **Evidence Integrity｜證據資料完整性**：入選段落的科目、期間、單位、會計分類及其原始表格位置必須正確，否則檢索即使命中也可能誤導分析。BC-28 記錄 HTML 表格擷取與驗證，Stage 2 初審另發現快取表格文字可能把流動資產／負債標題接到非該類科目。 [BC-28 表格處理](bc28-html-tables/README.zh-TW.md) · [Stage 2 核對](s3-retrieval-stage2-review-2026-12-02/README.zh-TW.md)

配額實驗回答「哪些類型段落進入 Top 15」，資料完整性核對回答「入選段落是否正確代表財報科目」。兩者分開記錄，並在人工確認後再比較它們對 Required Evidence 的影響。

## S3 開發入口

- [BC-53 流動科目區塊](bc53-current-subtotal-boundaries/RESULTS.zh-TW.md) 保存跨欄分組防護、MDLZ 原表題下游離線重播及待複核候選快照。
- [UNP、ORCL 離線預檢](unp-orcl-offline-preflight/RESULTS.zh-TW.md) 保存補齊的 SEC 來源、凍結版正式前半段重播、BC-54 判定及 BC-55 待核可營收。
- [ac22c780 後續診斷](post-ac22c780-diagnosis/RESULTS.zh-TW.md) 保存 UNP Q_OCF_003 與 MDLZ Q_OPI_001 的根因與最小修正方案（未實作）。
- [BC-56 公司層級章節授權](bc56-company-level-scope/RESULTS.zh-TW.md) 保存正反例、離線重播、SBUX 重錄與凍結指紋 `ac22c780…`。
- [三家 BC-56 E2E](three-company-bc56-e2e/RESULTS.zh-TW.md) 保存在 `ac22c780…` 上的三家正式執行，取代 `ddeed15d…` 那一輪。
- [三家凍結版 E2E](three-company-frozen-e2e/RESULTS.zh-TW.md) 保存 MDLZ、UNP、ORCL 在 `ddeed15d…` 上的正式執行與核對。
- [BC-55 等義 Concept](bc55-equivalent-concepts/RESULTS.zh-TW.md) 保存營收同值等義 Concept 自動採用的規則、A/B 重播及目前凍結版 `ddeed15d…` 指紋。

- 選題與缺項從 [選題實驗模組](../../../src/financial_analysis_agent/agent/experiments/s3_question_selection.py) 及 [對應測試](../../../tests/test_s3_question_selection.py) 開始。查詢批次輸出時，先看 [離線回放入口](s3-triggered-selection-replay/s3_selected_batch.py)。
- 分類、引用及 Summary 先按題號或 Bad Case 找下方報告段落，並使用該次保存的結果。需要檢查模型行為時，再重跑受影響的階段。
- 檢索比較依本頁 **Retrieval Strategy Baseline & Evaluation Plan**。Vector 是比較基準，固定資料版本、人工 Golden Evidence 與 Hybrid 比較仍是待辦。
- 更新本頁時附預期、結果、驗證範圍及原始結果連結。一般操作與測試資訊寫入開發日誌，涉及架構或判斷邊界的案例寫入 [S3 Bad Case](../../zh-TW/docs/S3-simplified-mvp/bad-cases/bad-cases.zh-TW.md)。

## 1. Q_INV_001 分類修改前後

兩次都使用同一組 Starbucks 10-K Top 15。修改後的 Prompt 依序檢查查核目的、會計口徑、期間與具體性，並要求說明具體數字如何幫助回答本題。

| 段落 | 修改前 | 修改後 |
| --- | --- | --- |
| p0648 存貨政策與準備餘額 | highly_relevant。模型因兩期期末準備餘額是具體數字而提高評級。 | context。準備餘額與整體期末存貨的變動原因沒有明確連結。 |
| p0487 現金流中的存貨變動 | highly_relevant，保留現金流口徑限制。 | 維持 highly_relevant。這段有當期具體線索，期末餘額變動原因仍待確認。 |

分類用量由 3,421 降至 3,338 tokens，少 83 tokens。兩次都只呼叫模型一次。 [修改前](qinv-handoff-2026-12-01/05_regression.json) · [修改後](qinv-topic-first-2026-12-01/02_classifications.json)

## 2. 同段換三題

固定使用 p0648 和 p0487，只更換查核問題。三組共六筆分類皆符合預期。

| 查核問題 | p0648 | p0487 |
| --- | --- | --- |
| 整體期末存貨餘額為什麼變動？ | context | highly_relevant，限於現金流口徑 |
| 兩期期末存貨準備餘額是多少？ | highly_relevant | irrelevant |
| 存貨變動如何影響 FY2025 營業現金流？ | context | highly_relevant |

三次分類共使用 3,025 tokens。這組測試驗證模型會依查核問題調整同一段的分類。下方營收題則驗證同一套流程能處理另一題及新檢索出的段落。 [逐題結果與理由](qinv-same-passages-three-questions-2026-12-01/comparison.json)

## 3. Q_REV_001 營收跨題驗證

- **範圍**：Starbucks FY2025 10-K。沿用既有向量快取，以營收題檢索去重後 15 段，完成分類並輸出 5 段引用。
- **結果**：引用保留原文、來源、分類、理由與限制。合併營收由 361.762 億美元增至 371.844 億美元，年增 2.79%。原文核對確認 p0407 支持合併營收說明：直營與其他營收增加，部分被授權門市營收下滑抵銷。p0437 屬國際部門說明。
- **驗證界線**：程式保留原因等待覆核。合併營收原因由助理另查原始 10-K 確認。本次驗證涵蓋同一公司的一道新增題目。
- **用量**：查詢 embedding 12 tokens。LLM 一次，輸入 1,886、輸出 945，共 2,831 tokens。

[檢索](qrev-cross-question-2026-12-01/06_revenue_retrieval.json) · [分類](qrev-cross-question-2026-12-01/revenue_02_classifications.json) · [回答](qrev-cross-question-2026-12-01/07_revenue_answer.json) · [用量](qrev-cross-question-2026-12-01/08_usage.json) · [原文核對](qrev-cross-question-2026-12-01/09_source_review.json) · [同段換三題重測](qinv-same-passages-three-questions-2026-12-01/comparison.json)

## 4. 營收覆核結果回填

兩組離線驗收都通過。提供已核對的合併營收揭露時，回答依證據 ID 帶入公司說法。只有國際部門段落時，合併營收變動原因仍列為待確認。兩組引用都與保存的分類欄位一致，新增 API 呼叫為 0 次。 [測試輸出](qrev-cross-question-2026-12-01/10_reviewed_answer_replay.json) · [重播程式](qrev-cross-question-2026-12-01/replay_qrev_review.py)


## 5. 兩題批次離線回放

兩題共用回答組裝入口。存貨題保留期末餘額原因的缺口，營收題保留已覆核的合併營收說法，各題引用維持獨立。兩題均通過，新增 API 呼叫為零。 [離線結果](s3-two-question-replay-2026-12-01/two-question-result.json)

## 6. 兩題實際批次測試

兩題分別以既有向量快取重新檢索，各取得 15 段並完成分類。兩題均達到本次驗收預期。

| 題目 | 結果 | 查詢 embedding | LLM 輸入 | LLM 輸出 |
| --- | --- | ---: | ---: | ---: |
| Q_INV_001 存貨 | p0487 高度相關並保留現金流口徑限制。p0648 為背景，期末存貨餘額原因仍待確認。 | 13 | 2,560 | 845 |
| Q_REV_001 營收 | p0407 再次入選，原文與來源和既有覆核紀錄相同，因此帶入已核對的合併營收說法。 | 12 | 1,910 | 904 |

合計 25 個查詢 embedding tokens，兩次 LLM 分類共 6,219 tokens。驗證範圍為 Starbucks 同一份 10-K 的兩道題，營收說法沿用先前人工式來源核對結果。 [實際批次結果](s3-two-question-live-2026-12-01/batch-result.json)

## 7. 逐題錯誤隔離

兩組離線測試皆通過。存貨題模擬分類逾時時，營收題仍保留已覆核的說法與引用。營收題模擬少回一個段落 ID 時，該題記錄分類錯誤，已完成的存貨題仍保留回答與資訊缺口。新增 API 呼叫為零。 [錯誤隔離結果](s3-batch-error-isolation-2026-12-01/s3-isolation-results.json)

## 8. 依觸發訊號選題後的批次回放

批次入口讀取 Python 篩選後保存的選題清單。這次限定回放清單中的存貨與營收兩題，並保留上游的題文、問題 ID 與來源訊號。

| 題目 | 來源訊號 | 驗收結果 |
| --- | --- | --- |
| Q_INV_001 | 存貨成長快於營收 | 保留財報引用與現金流口徑限制，期末存貨增加的原因仍待確認。 |
| Q_REV_001 | 營收與獲利背離、存貨成長快於營收 | 同一題執行一次，保留兩個來源訊號與已覆核的合併營收說明。 |

兩題皆符合預期。另以重複題與模擬單題失敗確認去重和錯誤隔離。這次使用保存的檢索及分類資料，新增 API 呼叫為零。新入口的即時檢索與分類仍待驗證。 [批次入口](s3-triggered-selection-replay/s3_selected_batch.py) · [回放結果](s3-triggered-selection-replay/s3-selected-result.json)


## 9. 依觸發訊號選題後的即時驗收

批次讀入 Starbucks 篩選後保存的選題清單，沿用兩題的驗收範圍。營收題執行一次並保留兩個來源訊號，沿用原文及來源相符的合併營收說明。存貨題保留期末餘額變動原因的缺口。兩題各檢索並分類 15 段，使用既有向量快取。

Embedding: 25 tokens. LLM: 6195 tokens. [Batch results](s3-triggered-selection-live/batch-result.json)


## 10. 從財務資料到逐題回答

獨立入口讀取保存的 22 筆 Starbucks 財務資料，重新篩選 13 個訊號、依題庫去重選題，再即時檢索與分類兩道入選的驗收題。營收題執行一次，保留兩個來源訊號及已核對的合併營收說明。存貨題保留期末餘額變動原因的缺口。另以離線測試移除 FY2025 存貨，確認缺項保留、存貨題未入選，營收題仍可由獲利背離訊號選出。

Embedding 25 tokens | LLM 6185 tokens. [Batch](s3-facts-to-answer/batch-result.json) | [Missing inventory](s3-facts-to-answer/missing-inventory-result.json)


## 11. 四題擴大驗收

四題均由上游觸發訊號選出，各檢索並分類 15 段。兩道對照題維持原結果。營收題保留已覆核的解釋，存貨題保留期末餘額原因缺口。

| 題目 | 查詢向量 tokens | LLM tokens | 驗收結果 |
| --- | ---: | ---: | --- |
| Q_OPM_001 | 13 | 2,745 | p0399 命中合併營業利益率及主要原因。p0439、p0433 保留部門範圍限制。程式仍標待覆核。 |
| Q_REV_001 | 12 | 2,729 | 保留已覆核的合併營收說法。 |
| Q_INV_001 | 13 | 3,436 | 保留期末存貨原因缺口。 |
| Q_DEBT_001 | 14 | 3,687 | 證據未達預期。最終引用多為附註指引、利息、估計公允價值及契約，未涵蓋原文可查的發債與償還數字，回答保留缺口。 |

合計 52 個查詢向量 tokens、12,597 個 LLM tokens。營業利益率的來源核對與債務對照另存。 [批次輸出](s3-four-question-live/batch-result.json) · [來源驗收](s3-four-question-live/source-review.json)


## 12. 表格證據接入回答

使用新快取保存的前 15 段執行一次分類，發債與償還兩列均入選。含流動部分的期末長期債務帳面額由 USD 15,568.4m 增至 USD 16,074.8m，增加 USD 506.4m。FY2025 發債淨收入 USD 1,748.5m、償還 USD 1,250.0m，兩項淨現金流 USD 498.5m，與帳面增幅相差 USD 7.9m。差額保留待調節。

本次耗用 2,734 個 LLM 分類 tokens，新增 embedding 為零。 [回答與引用](bc28-answer-validation/03_answer.json)


  ## 13. BC-28長期債務題文字總結

沿用已保存的回答 JSON，加入題目與範圍後呼叫一次 LLM。數值、年度、償還流出及 790 萬美元待調節差額皆保留。引用驗收部分通過。發債與償還有原表 ID，但兩者淨額未引用 Python 計算欄位，待調節事項也缺少獨立財務欄位引用。模型把兩項淨額寫成範圍較廣的淨融資現金流，期末帳面額也未清楚寫明包含流動部分。此版本仍需覆核。

用量為 2,193 input、463 output，共 2,656 tokens。 [Prompt 與輸入](bc28-summary-trial/01_input.json) · [原始輸出](bc28-summary-trial/02_response.json)


## 14. BC-29 總結的財務口徑與引用

第一輪重測用 3,134 tokens，驗證攔下漏列的長期債務發行與償還淨額。第二輪用 3,246 tokens，正確保留期末帳面額含流動部分、498.5 百萬美元淨額與 7.9 百萬美元待調節差額。後兩項各有 Python 指標 ID 及發債與償還原表 ID。 [驗收結果](bc29-summary-metrics/20261201T140515999067Z/03_validation.json)





- [營收跨題驗證與前後比較](qrev-cross-question-2026-12-01/README.zh-TW.md)
- [固定兩段、換三題的重測](qinv-same-passages-three-questions-2026-12-01/comparison.json)
- [存貨題 Golden Case](qinv-golden-2026-12-01/golden-case.md)
- [首次存貨單題 RAG 報告](q_inv_001_20261201T080722Z_e2efb1/README.zh-TW.md)
- [財務篩選與選題驗證](sbux-screen-selection-2026-12-01/README.zh-TW.md)
- [條件式候選題實驗](conditional-candidate-2026-12-01/README.zh-TW.md)

較少查閱的模型輸入、補分類回應及階段驗證檔保存在同層的 experiments-archive，依原實驗名稱查找。

- [S3 Q_INV_001 and Q_REV_001 batch replay](s3-two-question-replay-2026-12-01/two-question-result.json)

- [S3 live two-question batch](s3-two-question-live-2026-12-01/batch-result.json)

- [S3 batch error isolation](s3-batch-error-isolation-2026-12-01/s3-isolation-results.json)

- [S3 triggered-selection batch replay](s3-triggered-selection-replay/s3-selected-result.json)


## Retrieval Strategy Baseline & Evaluation Plan

狀態：規劃中。Hybrid Search 尚未實作，策略比較尚未執行。

### 1. Baseline 定義

以目前 S3 的 Vector Search 作為基準。未來加入 BM25 + Vector Search + RRF（Reciprocal Rank Fusion）作為比較策略。兩者各自獨立，保留切換能力，可在相同條件下分別執行。

### 2. 公平比較原則

固定相同的 10-K 文件、表格擷取結果、Chunk、Embedding Model、問題庫、Metadata Filter 與 Top K（預設 15）。建立固定資料版本後，先用這份資料重跑 Vector Baseline，再測 Hybrid。若更新擷取或分段，兩種策略都須用同一份新資料重跑，才能區分資料改善與檢索策略的影響。

### 3. Evaluation Metrics

- **主要指標**：Recall@15、Precision@5、Required Evidence Coverage。必要證據覆蓋率逐題檢查人工定義的必要資訊是否有對應證據被找回。
- **輔助指標**：nDCG@15、MRR@15、Latency。
- 評分以人工確認的 Golden Evidence 為準。LLM 的相關性分類可留作分析資料，不能作為 Ground Truth。

### 4. 實驗設計

先比較 Retrieval，記錄逐題排名、命中、缺漏及延遲。這一階段只執行到檢索。確認檢索品質有所改善後，再以相同的 Evidence Selection 與 Summary 流程比較最終回答品質、Token 用量及成本。

### 5. 判斷標準

Hybrid 須在重要證據召回率、必要資訊覆蓋率或排序品質至少一項呈現可重複的改善，且成本與延遲在可接受範圍內，才考慮採用。若品質相近，保留較簡單的 Vector Search。

### 待辦

- [ ] 固定資料版本及兩種策略共用的檢索設定。
- [ ] 逐題確認 Golden Evidence、必要資訊和相關程度，並約定延遲與成本的可接受範圍。
- [ ] 使用固定資料重跑 Vector Baseline，保存逐題排名、指標與延遲。
- [ ] 待 Hybrid 可切換執行後，以相同條件重跑並比較。
- [ ] 若檢索品質有可重複的改善，再比較下游回答品質、Token 用量與成本。

- [專案檔案盤點與清理](../../repository-cleanup.zh-TW.md)


## 2026-12-02｜Summary 跨題驗證

使用已保存的證據與覆核結果。Python 組裝兩期金額、年增率、指標 ID、引用及缺口，離線檢查兩題數值和引用驗證邏輯。兩題各呼叫一次 Summary。

| 題目 | 結果 | LLM 輸入／輸出 |
| --- | --- | --- |
| Q_INV_001 | 通過。引用兩期存貨及 22.97% 年增率的指標 ID。p0487 維持現金流口徑，期末餘額變動原因仍待確認。 | 1,306／403 |
| Q_REV_001 | 未通過。p0407 支持公司說法，但模型用財報敘述的約 3% 取代 Python 的 2.79%，並漏列兩期合併營收金額。雖回傳指標 ID，正文仍未呈現對應數字。 | 1,296／162 |

共 3,167 個 LLM tokens，新增 embedding 為零。營收題的指標來源優先順序仍待改善。 [實際輸入](summary-cross-question-2026-12-02/inputs.json) · [存貨輸出](summary-cross-question-2026-12-02/Q_INV_001.json) · [營收輸出](summary-cross-question-2026-12-02/Q_REV_001.json)


## 15. Python Summary 批次組裝回歸

以保存的 Q_REV_001、Q_INV_001 結果離線測試共用 Python 組裝器。營收保留 2.79% 指標及分開的已覆核管理階層說法；存貨保留兩期餘額、p0487 限制與未確認原因。兩題均通過。新增 4 項離線測試通過，沒有 LLM/API 呼叫。

- BC-30 Summary Assembly 跨題回歸：[Q_REV_001、Q_INV_001、Q_DEBT_001](bc30-summary-python-assembly/cross-question-regression.json)。


## BC-30 Numerical Discrepancy Handling

Python compares a Python metric with a disclosure only when source, metric, period, unit, accounting basis and disclosure precision metadata are present. The result is one of `consistent`, `rounding_difference`, `scope_mismatch`, `unexplained_difference` or `insufficient_metadata`.

Python remains authoritative for official financial values and Final Assembly. Same-scope rounded disclosures may be shown separately with their source. Scope mismatches stay separate with limitations. Unexplained differences and missing metadata remain `unconfirmed`. LLM can explain a difference but cannot choose the authoritative value, change accounting scope or clear an unconfirmed state.

Offline regressions use saved cases only:

| Case | Classification | Expected handling |
| --- | --- | --- |
| BC-30: 2.79% vs approximately 3% | `rounding_difference` | Keep Python 2.79% as the metric and the filing approximation separately. |
| Q_DEBT_001: 506.4m carrying-amount change vs 498.5m net issuance/repayment | `scope_mismatch` | Keep period-end carrying amount and financing cash flow separate; retain 7.9m as unconfirmed reconciliation difference. |
| BC-26: 22.97% ending-balance growth vs 451.2m cash-flow inventory adjustment | `scope_mismatch` | Do not use the cash-flow adjustment as the ending-balance growth or its cause. |

Four targeted tests and three saved-case classification checks passed offline. No LLM/API calls were made. This checks the comparison rules on these saved examples. Metadata extraction and complete accounting reconciliation still require review. [Regression output](bc30-summary-python-assembly/numeric-discrepancy-regression.json)

- [Upstream question-selection batch replay](s3-upstream-selection-replay/result.json): 7 triggered signals selected 11 unique questions, 4 with saved RAG results and 7 pending execution; shared revenue question retains both source signals. Offline, zero API calls.


## 16. 完整選題清單的 11 題實際檢索與分類

入口從已保存的 22 筆財務資料重新執行 Python 篩選與選題，7 個訊號觸發後產生 11 道不重複問題。11 題各檢索並分類 15 段，全部完成。四題第一次回應漏分類部分段落，系統保留原始回應，再只對漏掉的 ID 分批補分類並驗證覆蓋，沒有把漏掉的段落當成無關。

本次用量為 144 個查詢 embedding tokens、34,378 個 LLM tokens。營收共用題只執行一次並保留兩個來源訊號。這是檢索與相關性分類批次，不包含 11 題的 Summary 生成或人工逐段覆核。完整輸入、初次與補分類原始輸出見 [批次結果](s3-full-live-2026-12-02/batch-result.json)。


## 17. Q_DEBT_001 標準表格快取重跑

改用 Notebook 標準含表格快取，15 段候選找到發債與償還兩列，分別排第 5 與第 4，兩列均為高度相關。查詢 embedding 14 tokens，分類 LLM 2,623 tokens，未重新嵌入快取。此結果驗證表格檢索，Summary 數字口徑仍須依 BC-29 驗收。 [分類結果](bc28-table-cache-rerun-2026-12-02/result.json)


2026-12-02 Starbucks FY2025 10-K 全量重建。從原始 SEC HTML 重新擷取及切段，使用 text-embedding-3-small 重新嵌入全部 1,135 段，其中 41 段來自表格列。另保留 81 張待覆核的表格。全量 73,857 tokens，債務題查詢 14 tokens。償還與發債淨收入分別排第 4 與第 5。新快取獨立保存。 [重建清單](sbux-full-rebuild-2026-12-02/manifest.json) · [債務題 Top 15](sbux-full-rebuild-2026-12-02/retrieval.json)

- 2026-12-02: Starbucks FY2025 canonical cache now uses the full rebuild from SEC HTML. See [rebuild manifest](sbux-full-rebuild-2026-12-02/manifest.json). Earlier incremental cache preserved under bc28-html-tables/.


## Requirement-level Evidence Evaluation status

The 11 currently selected S3 questions now have fixed Required Evidence definitions (23 requirements total). The Python registry validates coverage, statuses and evidence IDs; missing rows become not_evaluated, and any non-supported item remains in unconfirmed. Existing relevance-only batch outputs do not contain requirement evaluations, so all 23 are explicitly recorded as not_evaluated. No evaluation is inferred from relevance labels.

Offline tests cover missing rows, invalid/duplicate IDs, Python scope constraints and gap preservation. A combined LLM evaluation prompt and Summary integration have not yet been run.


## Requirement-level Evidence Evaluation

題庫已為 11 道選用問題加入 23 項固定 Required Evidence。Python validator 會檢查評估覆蓋、狀態與 evidence IDs；缺漏、無效引用或非 supported 結果均保留在 unconfirmed，並與 LLM evaluation 分欄。BC-26 可另以 Python constraint 保留存貨餘額與現金流口徑限制。

現有 11 題分類批次只保存 passage relevance，沒有 requirement-level evaluation。基於此，本次產生的 11 題狀態清單將 23 項全部標為 not_evaluated，沒有把 relevance 當成 Requirement 支持度。4 項離線 registry 測試通過。Requirement 欄位尚未接進即時批次 LLM schema，Summary Final Assembly 亦未自動接收 registry。缺少相關評估資料的 Golden Case 本次未虛構通過結果。


## Requirement-level Evaluation 實際批次結果

批次使用單次分類呼叫同時回傳段落相關性與固定 Requirements 評估。11 題共 23 項 Requirement。7 題完成 Evaluation，4 題因模型分類缺少候選 Evidence ID 而保留錯誤及未評估狀態。Python Gap Registry 將缺少/無效列標為 not_evaluated，並將任何非 supported 項及存貨的會計口徑限制保留在 unconfirmed。最後輸出將 Registry 的缺口放入每題 Summary 區塊。

完整結果：2 題 fully_answered，9 題 incomplete_or_not_evaluated；Requirement 狀態 6 supported、3 partial、6 unsupported、8 not_evaluated。模型分類/補分類使用 31,185 tokens。具體每題狀態與缺口見 [最終輸出](s3-requirements-2026-12-02/requirement-gap-registry-and-final-output.json)，原始批次見 s3-full-live-2026-12-02。


## BC-32 重測後的證據覆核

本次沿用四題索引重測的保存結果，離線核對引用可支持的範圍。

| 題目 | 可支持的內容 | 仍需保留的缺口或限制 |
| --- | --- | --- |
| Q_REV_001 | p0398 提供兩期合併營收約數，p0407 提供公司對變動的說明。 | 正式數字沿用 Python 的 2.79%。財報約 3% 屬揭露精度差異，見 BC-30。 |
| Q_CA_001 | 可辨識期末現金與投資相關資訊。 | 引用包含現金流量表及流動性敘述，無法列出完整的合併流動資產組成。兩項 Requirement 均保留缺口。 |
| Q_INT_001 | p0424 支持管理階層對利息費用變動的說明。 | 這組候選未提供兩期利息費用金額。 |
| Q_OCF_001 | t0026-r024 支持兩期營業現金流金額。 | 這組候選缺少管理階層對變動的說明。 |

這次僅覆核固定候選及引用，新增 API 呼叫為零。下一步先用最新含表格快取核查資產負債表列、利息費用金額及營業現金流說明是否已收錄，從資料覆蓋與檢索排名著手定位缺口。 [重測紀錄](bc32-indexed-retest/README.zh-TW.md)


## BC-32｜三題證據缺口追查

離線比對目前標準向量快取的 1,135 段、同次重建的待覆核表格，以及 BC-32 使用的保存 Top 15。未新增 API 呼叫。

| 題目 | 已確認的位置 | 缺口定位 |
| --- | --- | --- |
| Q_CA_001 | 待覆核表格 t0025（合併資產負債表）保留兩期流動資產列，總額為 FY2025 7,382.3、FY2024 6,847.4 百萬美元。 | 快取只有表名及相關敘述，未找到可檢索的流動資產組成表格列。 |
| Q_INT_001 | 待覆核表格 t0023（合併損益表）的利息費用列保留 FY2025 (542.6)、FY2024 (562.0) 百萬美元。變動說明 p0424 已入選第 1 名。 | 未找到可檢索的兩期利息費用表格列。 |
| Q_OCF_001 | t0026-r024 的兩期金額已入選第 2 名。p0487 的管理階層說明在標準快取內，但缺席保存的 Top 15。 | 既有檢索結果未找回原因段落。未驗證 p0487 的完整排名。 |

兩張待覆核表的解析紀錄都是 Unsupported title, unit or nested table。這項訊息尚未指出是哪個條件觸發拒收。


## 表格單位修正與檢索重測

表級單位接受 in millions 或 in thousands 後接 except per share data。逐列仍核對期間、幣別、精度與表列數字。原始 Starbucks HTML 離線驗證通過，每股列仍為待覆核，未知單位會攔截。新增 50 列，候選快取共 1,185 段。

- Q_CA_001 總額與五項組成從 0/6 提升至 6/6，排名為 1、4、5、6、7、13。
- Q_INT_001 保留 p0424 於第 1，新增利息費用金額列 t0023-r022 於第 5。FY2025 與 FY2024 表列為負 542.6 與負 562.0 百萬美元。

新增段落 embedding 2,949 tokens，兩題查詢 26 tokens，無 LLM 分類呼叫。候選快取獨立保存。 [原始結果](sbux-table-unit-retest/result.json)

- 含 1,185 段的表格修正快取已設為 Starbucks FY2025 預設。原 1,135 段的 ID、原文與向量相同。 [檢索驗證](sbux-table-unit-retest/result.json)


## 表格修正後的 Requirement 驗收

沿用新版保存的 Top 15，各做一次索引分類與 Requirement 評估。Q_CA_001 的 R1 引用五項流動資產組成，R2 引用合併資產負債表與 2025-09-28 報導日。Q_INT_001 的 R1 引用 t0023-r022 的兩期金額，R2 引用 p0424 的管理階層說明。Python 最終輸出保留損益表負號，分別為負 542.6、負 562.0 百萬美元。四項均通過本案引用核對，兩題最終缺口清單均為空。兩次模型呼叫共 5,983 tokens，新增 embedding 為零。 [逐題輸出與驗收](table-requirement-validation/result.json)


## BC-33｜標準快取排名重測

固定 Q_OCF_001 原題與目前 1,185 段預設快取。去重後，t0026-r024 金額列第 2，p0487 原因段落第 37，距 Top 15 門檻 22 個名次。p0487 相似度 0.506226，第 15 名為 0.566237。金額有候選證據，原因缺口仍在檢索階段。兩筆未同時入選，因此未執行 Requirement Evaluation。本次只做一次查詢 embedding。 [Top 15 與目標排名](bc33-current-ranking/result.json) · [完整排名](bc33-current-ranking/full-ranking.json)

- [S3 A/C retrieval comparison](s3-retrieval-ac/README.zh-TW.md): 3/4 evidence requirements covered by both methods. Two expanded queries, 81 embedding tokens.

- [S3 B/C retrieval comparison](s3-retrieval-bc/README.zh-TW.md): both covered 3/4 requirements; 112 new B embedding tokens.


## BC-32 索引式輸出完整批次重測

11 題全部完成，165/165 passage 索引完整映射。23 項 Requirements 中 17 supported、4 partial、2 unsupported。28,335 LLM tokens，144 query embedding tokens。6 題保留缺口。詳見 [完整報告](bc32-indexed-retest/FULL_BATCH_REPORT.zh-TW.md)。




## Stage 3｜LLM-assisted Evidence Selection Pilot

三題離線 Pilot 已完成。A15 缺少的 Q_OCF_001 p0487 由 LLM Screening + Python Selection 找回；Q_CA／Q_CL 的操作性必要科目均保留。正確 metadata 版本 15 批輸入 66,173 tokens。 [報告](s3-stage3-llm-selection-2026-12-02/README.zh-TW.md) · [結果 JSON](s3-stage3-llm-selection-2026-12-02/pilot-result.json)

## Stage 2｜Required Evidence 核對起始紀錄

依指定操作標準完成 Q_CA_001、Q_CL_001、Q_NPM_001 provisional Requirement Review。T1–T3 在 Q_CA_001、Q_CL_001 的 R1 發現 Confirmed Regression；另確認表格 section metadata 延續錯誤。 [完整分析](s3-retrieval-stage2-review-2026-12-02/README.zh-TW.md) · [逐策略證據 JSON](s3-retrieval-comparison-11q-2026-12-02/stage2-requirement-review.json)

## 固定 11 題 Retrieval Strategy Comparison

A、T1、T2、T3 的 11 題完整 Top 15 已重建，A 與保存的 11 題 Baseline 順序全部一致。此資料集只供下一階段人工核對，未進行 Requirement Evaluation。 [摘要](s3-retrieval-comparison-11q-2026-12-02/README.zh-TW.md) · [完整 JSON](s3-retrieval-comparison-11q-2026-12-02/retrieval-comparison.json) · [Query Embeddings](s3-retrieval-comparison-11q-2026-12-02/query-embeddings.npz)

## BC-33 段落與表格配額實驗

[中文報告](bc33-type-aware/README.zh-TW.md)。三組配額於兩題共找回 4/4 筆證據，其他題目已做歷史引用流失初篩。

## Q_OCF Semantic Retrieval Ablation

Original Paragraph Top 10 包含 p0487（第 4），Requirement Query 前十未包含。兩者交錯合併後與結構化金額列模擬 Top 15，兩筆均保留。 [結果](s3-semantic-ablation-ocf/README.zh-TW.md)

## R2 Cross-Encoder 排名與下游比較決策

保留 Cross-Encoder，暫停優化並優先處理直接證據不足；五題排序與兩題下游實驗的限制、用量及重現路徑見 [實驗總結](r2-crossencoder-decision/README.zh-TW.md)、[決策](r2-crossencoder-decision/DECISION.md) 與 [交接](r2-crossencoder-decision/HANDOFF.md)。

## S3 MVP v1 最終輪（2026-12-09）

- [BC-57 調節起點備援](bc57-netincome-start/RESULTS.zh-TW.md)：UNP 調節 10 列，殘差 0。
- [BC-58 因果引言鄰段擴充](bc58-context-expansion/RESULTS.zh-TW.md)：MDLZ 原因段落進入候選；回歸 246/246。
- [Held-out SHW、VZ 判準](held-out-shw-vz/RESULTS.zh-TW.md)：執行前核准並凍結。
- [執行前預測登記](final-e2e-preregistration/PREDICTIONS.zh-TW.md)
- [五家 E2E](final-e2e/RESULTS.zh-TW.md)：runtime `bb9bd377`。
- [評分框架與核准](scoring-framework/)：方法論 v1.1、三個版本的重評、修改紀錄。
- [交付文件](../mvp-v1-deliverables/)（技術 Benchmark 01–09）；[專案成果報告](../mvp-v1-deliverables/PROJECT-IMPACT-REPORT.zh-TW.md)（以回答品質為核心，給非技術讀者）
- [獨立覆核後續](independent-review-followup/ASSESSMENT.zh-TW.md)：BC-57、61、62 反例重現與影響評估。
- [Sol 語意覆核實驗](semantic-adjudication-pilot/RESULTS.zh-TW.md)：15 案、48 次呼叫、USD 0.27，B1 達標。
- [B1 整合與 BC-57 修正](b1-integration/RESULTS.zh-TW.md)：候選 runtime `60da5a12`，330/330，離線重播 0 改變；[MDLZ 營收題 E2E 計畫](b1-integration/E2E-PLAN.zh-TW.md)（待核准）。
- [MDLZ 營收題 E2E（`60da5a12`）](b1-mdlz-revenue-e2e/RESULTS.zh-TW.md)：通過，USD 0.0108；之後凍結 runtime `60da5a12`（[freeze.json](b1-integration/freeze.json)）。
