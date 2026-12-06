# S3 Bad Case 紀錄

## S3 工程問題分類

目前實驗看到兩類不同問題，需分開記錄與驗收。

- **Retrieval Allocation（候選配額分配）**：Top 15 的有限名額可能讓數值表格擠掉管理階層說明，或讓敘述段落擠掉必要表格。BC-33 記錄 Q_OCF_001 的 p0487 漏段與 T1／T2／T3 配額候選，固定 11 題驗證尚未完成。
- **Evidence Integrity（證據資料完整性）**：進入 Top 15 的資料仍須確認科目、期間、單位、會計分類及原始表格位置。BC-28 記錄 HTML 表格擷取與檢查。Stage 2 初審又發現一些快取文字的表格標題與科目不一致，須回查原表，不可只依相似度或串接文字認定證據有效。

前者關注證據類型如何分配名額，後者關注證據內容和分類是否忠於原財報。兩者不能用同一個 Recall@15 數字一併驗收。

### BC-24｜AI 決定要不要查跌價時，判斷理由可能看錯重點【待驗證】【急迫】

- **發生什麼事**：2026-12-01，我們用 Starbucks 財報測試：有沒有必要進一步查「本期是否認列存貨跌價」。題庫原本要 AI 看段落有沒有提到當期跌價疑慮，但 AI 說沒有找到「已認列跌價」，因此沒有提出這道題。它引用了 `p0648` 和 `p0192`。
- **為什麼值得注意**：「有跌價疑慮」和「已認列跌價」是兩件事。就算還沒找到已認列的證據，也可能需要繼續查。AI 的理由沒有清楚說明它是否依原本的條件判斷；但這次還不能確定它的決定錯誤。
- **證據限制**：`p0648` 是存貨準備政策及期末餘額；`p0192` 的內容不完整，仍需看前後文。我們還不知道完整內容是否指出當期具體疑慮，也不能說整份財報沒有跌價揭露。段落不完整的既有問題另見 [BC-17](../../bad-case-log.zh-TW.md)。
- **決定怎麼改善**：專案開發者已同意，S3 不再安排 AI 先判斷是否啟用這類題目。改由 Python 根據觸發訊號及已確認的題庫對應選題，再由 RAG 搜尋資料、LLM 整理回答與缺口。問題要不要直接查，仍須先確認與訊號的關聯。
- **目前狀態**：新做法已決定，尚未完成正式整合及案例驗證。移除這一步只避開原本的啟用判斷，**不代表 AI 已能正確理解跌價證據，也不代表財報段落不完整的問題已解決**。
- **如何驗證**：先確認題庫選題規則，再測試 Python 是否依確認的訊號對應選題；另外用具體當期疑慮、一般政策或風險、已認列跌價及上下文不完整等案例，檢查最終回答與引用。是否存在具體當期疑慮仍需回查原文。
- **原始紀錄**：[這次實驗的段落、模型結果與用量](../experiments/conditional-candidate-2026-12-01/README.zh-TW.md)。

## 會計口徑混用與回答過度歸因

### BC-26｜同一段財報被用來解釋不同的存貨變動【本案重測通過】【急迫】

1. **首次發現**：同一段 p0487 第一輪被判為背景，補查後被判為直接證據。回答便把咖啡品類與價格寫成期末存貨增加的原因。 [首次實驗](../experiments/q_inv_001_20261201T080722Z_e2efb1/README.zh-TW.md)
2. **確認口徑**：對照 Starbucks 10-K 後，確認 p0487 位於現金流分析，提到的 4.512 億美元與資產負債表兩期餘額相減得到的 4.083 億美元口徑不同。已核對的段落沒有說明如何把兩者對起來，因此咖啡價格對期末餘額的影響仍待確認。 [Golden Case](../experiments/qinv-golden-2026-12-01/golden-case.md)
3. **只改提示仍會復發**：固定 Top 15 的一次重測曾正確保留缺口，但完整重跑又把 p0487 選為直接證據並跳過補查。後來加上 Python 對已核對段落的口徑檢查，才擋下這筆誤選。 [重測輸出](../experiments/qinv-golden-2026-12-01/run_summary.json) · [口徑檢查](../experiments/qinv-scope-fix-2026-12-01/02_scope_check.json)
4. **這次的突破**：模型改為判斷段落對查核有多大幫助，並逐段寫明理由和限制。p0487 可以是高度相關，因為它提供當期、公司特定的資訊。作答時，Python 將該段整理成有引用的現金流揭露，另外保留期末餘額的可追溯數字與未確認的原因。這讓查核人員同時看到線索及其適用範圍。 [原始分類](../experiments/qinv-relevance-2026-12-01/01_relevance_response.json)
5. **輸出補正**：原先最終回答只帶出引用和限制。現在依證據 ID 帶入 relevance、reason 和 limitation，離線核對三個欄位都與保存的分類一致，新增模型用量為 0 tokens。 [最終回答](../experiments/qinv-relevance-2026-12-01/03_answer.json)

**驗證範圍**：這次確認 Starbucks Q_INV_001 的輸出能保留相關線索與會計限制。回答仍使用這個案例已核對的揭露，其他題目、明確有因果揭露的段落，以及不同公司仍待回歸測試。


### BC-27｜有當期數字，仍可能只是查核背景【本案重測通過】【急迫】

- **發生什麼事**：在 Starbucks Q_INV_001 重測中，模型看到 p0648 列出兩期期末存貨準備餘額及估計政策，因此標為 `highly_relevant`。更新提示後，同一結果仍出現。
- **為什麼是問題**：本題要查管理階層如何解釋整體期末存貨餘額變動。準備餘額是具體的公司資料，但該段沒有說明準備變動是否影響整體存貨，或管理階層如何解釋總餘額變動。對本題預期分類為 `context`。若題目改查存貨準備，分類應依新的查核目的判斷。
- **已驗證的部分**：只提供 p0648 時，回答現在可保留原文、引用、分類理由與限制，期末餘額變動的原因仍列為待確認。
- **改善與驗收**：用同一段分別測試「整體存貨變動原因」與「存貨準備餘額」，確認模型會依問題調整分類。保留模型原始結果供核對。
- **原始紀錄**：[模型分類](../experiments/qinv-handoff-2026-12-01/02_classifications.json) · [三組回歸](../experiments/qinv-handoff-2026-12-01/05_regression.json)

- 2026-12-01 BC-27 retest: Topic Match first, then accounting alignment and period specificity. p0648 was classified context on the saved Top 15 because the reserve balances were not connected to the total ending inventory movement. See [model results](../experiments/qinv-topic-first-2026-12-01/02_classifications.json). This is one passing retest of the original question.

- BC-27 same-passage retest: all three questions matched expected labels. [Results](../experiments/qinv-same-passages-three-questions-2026-12-01/comparison.json).


### BC-28｜長期債務題找到相關文字，卻漏掉發債與償還資料【待解決】【急迫】

- **發生什麼事**：Starbucks 的 Q_DEBT_001 要查長期債務如何變動。第一輪前 15 段以標題、附註指引、利息、公允價值與契約背景居多，未找到 10-K 現金流量表的當期發債與償還資料。回答保留了缺口。
- **為什麼是問題**：談到債務的段落可能只說明背景。要回答期末帳面餘額如何變動，需要能找到兩期餘額、當期融資活動及相關附註，並區分未來到期金額。發債與償還也只能解釋部分餘額變動。
- **目前知道什麼**：原始 10-K 有相關表格。用原表列名與部分金額掃描既有快取，未找到匹配。表格可能未被抽取，也可能被拆開或改變格式，原因尚未確認。
- **改善與驗收**：對照原始表格、擷取結果與向量快取。先確認科目、年度、單位與金額能一起保留，再重跑原題，檢查能否檢索並引用當期發債、償還及期末債務餘額，同時保留未調節的差額。
- **原始紀錄**：[Top 15](../experiments/s3-four-question-live/Q_DEBT_001_retrieval.json) · [原文核對](../experiments/s3-four-question-live/source-review.json)


### BC-28｜表格擷取重測【本案檢索通過】

原先的文字擷取會略過表格。本次將可核對的表格列轉成文字段落，並保留表名、列名、期末日、金額、單位與來源。刻意把償還列的年度標記改錯後，程式拒絕該列，並保留原表供覆核。Starbucks 財報共產出 41 段表格文字，81 張表有未解析或須覆核的內容。沿用舊向量，只為新增段落建立向量後，債務題前 15 段找到了償還（第 4）及發債（第 5）。這次驗證到檢索，完整債務餘額調節仍待確認。 [重測結果](../experiments/bc28-html-tables/retrieval-result.json)

- BC-28 answer replay: both verified table rows selected and cited. Python preserved a USD 7.9m unreconciled difference between carrying amount change and net cash flows. One classification call used 2,734 tokens. See experiments/bc28-answer-validation/.


### BC-29｜總結把兩項債務現金流的淨額寫成全部融資現金流【本案重測通過】【急迫】

- **發生什麼事**：首次總結把 498.5 百萬美元稱為整體淨融資現金流，期末長期債務帳面額漏寫含流動部分，淨額和 7.9 百萬美元差額也缺少各自的 Python 指標引用。
- **怎麼修正**：Python 為每個指標提供 ID、完整名稱、期間、金額、單位與相關原表 ID。總結逐項帶入定義。淨額與待調節差額各自引用 Python 指標和兩筆原表資料。
- **重測結果**：第一次修正後仍漏了 498.5 百萬美元，驗證有攔下。補明淨額需單獨列出後，第二次通過名稱、金額及引用檢查。差額原因仍待調節。驗證範圍為本案。
- **原始紀錄**：[修正前](../experiments/bc28-summary-trial/02_response.json) · [修正後](../experiments/bc29-summary-metrics/20261201T140515999067Z/02_response.json)


### BC-30｜總結採用財報的整數百分比，漏掉 Python 提供的營收數字【離線回歸通過】【急迫】

- **發生什麼事**：營收題已提供兩期合併營收及 Python 算出的 2.79%。模型使用 p0407 的約 3%，兩期金額也未出現在正文。
- **為什麼是問題**：財報的約 3% 是合法的四捨五入說法，但正文引用精確指標 ID 時，應呈現該指標的金額、期間與精度。引用 ID 有效仍可能與正文數字不符。
- **改善方向**：明訂結構化指標用於數字呈現，財報敘述用於原因與背景。保留兩種來源各自的用途，重測有四捨五入差異的營收案例，並重播債務與存貨結果。
- **原始紀錄**：[營收輸出與驗證錯誤](../experiments/summary-cross-question-2026-12-02/Q_REV_001.json)

- **BC-30 修正結果**：Summary 改由 Python 產生財務指標的正式數字區塊，LLM 管理階層說明分開保存並按 Evidence ID 連結。Q_REV_001、Q_INV_001、Q_DEBT_001 離線回歸通過；未呼叫 LLM。

- **修正方向**：用 Numerical Discrepancy Handling 分類可比較數值。Python 先核對來源、科目、期間、單位、會計口徑與披露精度。同口徑可容許四捨五入，保留 Python 指標並分開呈現揭露約數；口徑不同分開呈現；解釋不了或 metadata 不足就標記 unconfirmed。LLM 只能協助說明，不能選定正式數值或解除 unconfirmed。
- **離線驗證**：2.79% 對約 3% 判為 rounding_difference；506.4m 帳面額變化對 498.5m 發債償還淨額，以及 22.97% 存貨餘額增長對 451.2m 現金流調整，都判為 scope_mismatch。四項程式測試及三個保存案例通過，未呼叫 LLM/API。
- **限制**：只驗證固定保存的案例；揭露值、期間、精度與會計口徑 metadata 的抽取，以及債務完整調節仍須人工核對。 [分類規則及結果](../experiments/README.zh-TW.md#bc-30-numerical-discrepancy-handling)


### BC-31｜多題批次中，模型可能把相關背景當成直接證據【待解決】【急迫】

- **發生什麼事**：S3 Starbucks 批次測試中，模型把 p0487 判為存貨餘額變動題的高度相關段落。該段說明的是現金流中的存貨變動，沒有直接把它連到資產負債表期末存貨餘額。模型也把談營業利益率的 p0399 判為淨利率題的高度相關段落。
- **為什麼是問題**：提到相同科目或相近財務主題，不代表段落回答了題目的同一指標、期間及會計口徑。錯誤分類可能讓後續答案引用不適合的證據。
- **另見的風險**：Q_CL_001 和 Q_DEBT_001 沒有高度相關段落。此次使用的向量快取未包含後續新增的債務表格 chunk，因此 Q_DEBT_001 結果不能用來評估含表格快取的債務檢索效果。
- **改善方向**：依題目逐一核對財務科目、期間及會計口徑。缺少直接證據時保留缺口；對債務題使用含表格的獨立快取重新檢索。
- **驗證狀態**：11 題均完成分類，但上述分類尚未全部人工核對。這次是單一公司與單一財報，不代表所有題目都發生相同錯誤。
- **原始結果**：[批次分類與結果](../experiments/s3-full-live-2026-12-02/batch-result.json)。


### BC-28｜含表格快取重跑【檢索通過】

- **重跑結果**：切換到已保存的含表格快取後，Q_DEBT_001 的 15 段候選中包含兩筆當期長期債務現金流表格列。償還列排第 4，發債淨收入列排第 5；兩段均被模型標為高度相關。
- **用量**：查詢 embedding 14 tokens；分類 LLM 2,623 tokens。未重新嵌入 1,135 段快取內容。
- **前後差異**：舊快取沒有表格列，完整債務題分類缺少當期發債及償還列。含表格快取讓兩列進入 Top 15。檢索階段已驗證，金額最終解讀及債務餘額調節仍須依既有 BC-29 規則核對。
- **原始結果**：[新快取重跑](../experiments/bc28-table-cache-rerun-2026-12-02/result.json) · [Top 15](../experiments/bc28-table-cache-rerun-2026-12-02/retrieval.json)


### BC-32｜LLM 評估多段證據時，漏回部分段落 ID【索引式修正通過】【急迫】

- **發生什麼事**：11 題 Requirement Evaluation 批次中，4 題的 LLM 沒有為 15 段候選逐段回傳分類。Q_REV_001 漏 1 段、Q_CA_001 漏 11 段、Q_INT_001 漏 10 段、Q_OCF_001 漏 9 段。結構化格式仍可解析，但逐段覆蓋不完整。
- **造成的影響**：Python 完整性檢查拒絕這 4 題的分類輸出，因此沒有採用其 Requirement 評估。23 項需求中有 8 項標為 not_evaluated，相關問題缺口保留在最終結果。7 題完成評估。
- **目前知道什麼**：單次回應的輸出用量介於 450 至 1,035 tokens；紀錄沒有截斷錯誤，尚不能確認是輸出上限或模型漏遵循完整性要求。
- **改善方向**：保留逐段 ID 覆蓋驗證。比較分批分類、縮短理由或其他輸出設計，確認漏項可降低且 Requirement 評估仍在同一次題目流程內完成。重測時保存每題缺漏 ID、原始回應及用量。
- **原始結果**：[11 題 Requirement 批次](../experiments/s3-requirements-2026-12-02/requirement-gap-registry-and-final-output.json) · [完整原始批次](../experiments/s3-full-live-2026-12-02/batch-result.json)

- BC-32 診斷補充：原始回應缺少 finish metadata，根因為 undetermined。三種相同輸入對照均完整回傳 15 IDs，finish_reason=stop。詳見 [診斷報告](../experiments/qca-classification-root-cause-2026-12-02/ROOT_CAUSE_REPORT.zh-TW.md)。

- **重現診斷**：同一 15 段與合併 Prompt/Schema 重跑三次，均回傳完整 15 IDs，finish_reason=stop。原漏段回應的 finish metadata 未保存，因此根因仍為 undetermined。三次原始回應及完整報告見 [BC-32 診斷資料夾](../experiments/qca-classification-root-cause-2026-12-02/ROOT_CAUSE_REPORT.zh-TW.md)。


## 離線定位｜原始回應與解析結果比對

逐題比對請求 ID、保存的原始模型 JSON、Pydantic 結果及批次錯誤。四題的原始與解析後 ID 清單完全相同。Q_CA_001 原始回應已有 11 段漏列，Q_INT_001 漏 10 段，Q_OCF_001 漏 9 段。Q_REV_001 共回傳 15 筆，但將 t0026-r021 寫為 p0026-r021，屬 ID 錯寫。批次於覆蓋驗證時拒收，缺漏不是在 Python 解析或保存時產生。當次停止原因未保存，模型為何產生不完整清單仍為 undetermined。此次離線比對未呼叫 API。

- BC-32 indexed retest: 4/4 complete, 60/60 passage IDs; 8/8 requirement evaluations accepted. Original root cause remains undetermined. [Report](../experiments/bc32-indexed-retest/README.zh-TW.md)
- **白話說明**：以前像交一份有 15 題的考卷。模型只答 4 題，程式也讀得懂，要比對清單才發現漏了 11 題。現在 Python 先把 15 段編成 15 格，指定每格必填。模型只填分類，程式檢查格子齊全且有效後，再依編號對回原始段落 ID。因此模型不必抄寫原始 ID，也就不會在這一步把 t 抄成 p。
- **本案驗證**：四題各重測一次，共 60 格全數填齊，且正確對回原始 ID。這驗證了分類輸出的完整性和 ID 對應。分類內容是否正確仍需看原文，原始漏段的根因也仍未確認。 [重測紀錄](../experiments/bc32-indexed-retest/README.zh-TW.md)



### BC-33｜營業現金流題漏掉管理階層說明【候選解法已驗證｜待擴大驗證】

- **發生什麼事**：Q_OCF_001 的原始 Top 15 全被同一張現金流量表的表格列占滿。兩期金額列 t0026-r024 排第 2，但管理階層說明 p0487 排第 37，原因因此沒有進入證據評估。
- **已確認原因**：p0487 已收錄且正文完整。它在純敘述段落中排第 4，和表格合併排序才落到第 37。只在向量輸入補上原文標題，名次升到第 16，仍差一名。 [段落診斷](../experiments/bc33-chunk-diagnosis-2026-12-02/README.zh-TW.md)
- **候選解法**：先各自依相似度挑選敘述段落和表格列，再合併成 Top 15。T1（5／10）、T2（8／7）、T3（10／5）分別把 p0487 提到第 14、11、9 名，兩期金額列仍排第 2。利息費用題的兩筆人工核對證據也都保留，兩題合計從 3/4 提升至 4/4。 [配額實驗](../experiments/bc33-type-aware/README.zh-TW.md)
- **配額風險初審**：人工核對保存的 Top 15、既有引用與段落內容後，Q_CA_001 的存貨列 t0025-r008 在 T1、T2、T3 都可能被擠出，屬高風險；Q_CL_001 的應付帳款、遞延收入、應計薪資等組成列可能被擠出，T3 涉及最多，屬中至高風險；Q_NPM_001 被擠出的 p0431 說明北美營收，沒有直接回答合併淨利率，初步列低風險。這是必要性初審，不是三題的人工 Golden Evidence，也未重算其 T1／T2／T3 完整排名。 [配額流失初審](../experiments/bc33-type-aware/README.zh-TW.md)
- **待驗證**：以固定 11 題的完整排名比較每項必要證據是否保留，並逐題確認可替代證據。三組方案仍是候選，尚未部署。

- **完整批次重測**：索引式 Schema 的 11 題批次有 165/165 passage 索引完整映射，23 項 Requirements 全部有評估列。分類結果為 17 supported、4 partial、2 unsupported；6 題的 Gap Registry 保留缺口。原始漏段根因仍未確認。 [完整報告](../experiments/bc32-indexed-retest/FULL_BATCH_REPORT.zh-TW.md)


## 最終答案的證據範圍

### BC-34｜引用找得到，答案仍把分部原因說成全公司原因【待解決】【急迫】

- **發生什麼事**：2026-12-04 的 Stage 6C MVP 隔離回歸中，Apple 合併營收題保留「部分支持」及尚未找到完整原因的缺口。但最終答案引用 p0287，將美洲區營收成長原因寫成合併營收變動原因；另引用 p0203，將一般性風險套到 FY2025 的營收敘述。
- **為什麼是問題**：兩筆引用都在本題授權清單內，但各段原文支持的範圍小於答案的說法。查核人員可能把分部變動或一般風險當成公司當期的已確認原因，即使同頁仍有缺口提示。
- **已確認與待確認**：問題出在最終回答對證據的使用範圍。此次同時換了授權輸入並重新生成答案，單靠這次結果無法判定移除舊 Guard 是否造成退步。R2 沒被升格成「充分支持」，所以只檢查 Registry 狀態或引用 ID 都抓不到這個問題。
- **待驗證解法**：傳入最終回答時保留每段允許支持的科目、報導範圍與期間。p0287 只能作為美洲區的部分解釋，p0203 可呈現為一般背景。合併營收的原因缺口繼續由 Registry 保留。用保存輸入重測本題，確認分部線索、引用及 R1 數字都保留，且正文與缺口一致。
- **驗證狀態**：已保存原始輸出並核對財報段落，修正待驗證。另有 Microsoft 產品線營收的部分支持漏判，發生在模型評估階段，可當作反向對照，避免為了攔下過度歸因而丟掉有效線索。 [整合回歸報告](../experiments/stage6c-mvp-integration/README.zh-TW.md) · [逐題結果](../experiments/stage6c-mvp-integration/comparison.json)

- **Apple 單題修正重測（2026-12-04）**：沿用保存的理由、原文範圍、限制和 Partial 狀態。p0287 只用於美洲區營收，背景段落 p0203 未傳入，合併營收原因缺口及三筆 R1 指標完整保留。新呼叫一次，估算 USD 0.002616。固定案例通過，其他公司和相似題仍待回歸，正式 S3 尚未套用。 [證據範圍重測](../experiments/stage6c-evidence-scope/README.zh-TW.md)


## Retrieval Recall｜MVP v1 與歷史排序

### BC-35｜NVIDIA 營收題漏掉財報已揭露的合併營收原因【待解決】【急迫】

- **發生什麼事**：MVP v1 的 NVIDIA FY2025 營收題只保留美國區域的部分說明。原始 10-K 的 live-p0387 說明資料中心運算及網路平台帶動當期營收，但未進 Top 15，因此 Evaluator 看不到這段，合併營收原因留在缺口中。
- **已確認的位置**：以相同原文、問句、Embedding 模型及去重規則重建後，live-p0387 排第 110，重建前 15 段的 ID 與順序和即時紀錄一致。這題的 MVP 路徑沒有 Cross-Encoder，問題落在初始向量排序。原即時執行未保存完整排名，第 110 是重建值。
- **待驗證解法**：在固定文件、Chunk 和 Top 15 下比較能改善初始召回的候選策略。驗收時檢查原文是否被找回、既有有效證據是否保留，以及新段落能否轉成有引用且口徑一致的回答。MVP v1 維持原設定。 [即時結果與排名稽核](../experiments/stage6c-mvp-retrieval-audit/README.zh-TW.md)



- **BC-35 單題候選策略重測（2026-12-04）**：聚焦查詢將 live-p0387 從第 110 提升到第 16，仍未進 Top 15。相同聚焦查詢的 BM25 排第 2，和聚焦向量以 RRF 融合後排第 7。最終答案實際引用該段解釋公司營收成長，區域段落未被當成合併原因，R2 仍保留 Partial。只驗證一題，維持待解決、待跨題回歸，正式 MVP v1 未改。 [對照結果](../experiments/stage6c-nvda-focused-retrieval/README.zh-TW.md)


- **FY metadata 同條件比較（2026-12-05）**：使用已驗證 FY 與期末日重建現行 MVP 原問句，NVIDIA 直接證據在 A／B1／B2／C1／C2 分別排名 102／35／54／57／72，均未進 Top 15。這和先前使用另一條聚焦查詢的結果採用不同查詢條件。三家公司已覆核代表證據不足以判定整體 Recall 或 Precision；新策略尚未顯示改善，MVP 維持原設定。 [實驗報告](../experiments/s3-hybrid-retrieval-test/README.zh-TW.md)
### BC-36｜Walmart 的有效存貨線索在歷史重排後掉出候選【待解決】【非急迫】

- **發生什麼事**：歷史 Stage 6C 隔離實驗中，Walmart FY2025 存貨題的 p0443 在原 Paragraph 排名第 8、全域第 9。經 Cross-Encoder 後降到第 26，未進最終 Top 15。這組排名來自歷史實驗，未用現行 MVP CLI 重跑。
- **為什麼有影響**：p0443 將存貨與應收款增加連到銷售成長，能保留部分查核方向。原文未分別量化，也未完整解釋全部期末存貨變動。候選少了這條線索，但原有原因缺口仍應保留。
- **待驗證解法**：若後續重啟重排，使用相同候選比較純向量與重排結果，分別檢查直接證據與部分支持線索的保留率。驗收應同時保留有用線索、引用及缺口，避免升格為完整歸因。 [歷史排名與原文覆核](../experiments/r2-recall-audit/r2_recall_audit.md)

- **現行 MVP 基準重建（2026-12-05）**：Walmart 的同一原文在目前段落擷取下為 live-p0347，A／B1／B2／C1／C2 分別排名 17／111／57／44／29，均未進 Top 15。現行路徑沒有 Cross-Encoder；上述結果與歷史重排第 26 的路徑分開記錄。部分支持與原因缺口的判斷不變。 [同條件比較](../experiments/s3-hybrid-retrieval-test/README.zh-TW.md)


### BC-37｜分部營業利益被標成營收證據，Router 沒有啟動覆核【待解決】【急迫】

- **發生什麼事**：第一次 NVIDIA 合併營收查核中，Mini 把 p0428 列為部分支持並標記為 `net_sales`。但原文解釋的是分部營業利益變動，Mini 自己的限制說明也指出它沒有直接回答合併營收原因。
- **為什麼有影響**：Router 看到的是 `net_sales`，既沒有命中 T2 已定義的口徑衝突，也不是觸發 T3 的 `unknown`，因此沒有交給 Sol 覆核。Python 隨後把 p0428 放進 R2 授權清單，並送給 Final Answer。最終回答沒有引用這段，但保存資料無法說明模型為什麼略過，也不能保證每次都會如此。
- **已確認的原因與限制**：離線重播確認 Mini 的口徑標籤與其文字理由不一致，且現有結構化口徑缺少清楚描述「分部營業利益」的選項。Router 依收到的欄位運作，未偵測這個錯配。Mini 為何選擇該標籤，尚未確認。這與 BC-34 最終回答擴大分部原因、BC-35 檢索漏掉合併原因有關，但發生在評估與授權階段。
- **待驗證解法**：讓既有 Evaluator 表達段落實際解釋的會計對象及其與 Requirement 的關係；資訊不明時回傳 `unknown`，由既有 B2 考慮交給 Sol 覆核。Python 繼續核對欄位、索引、逐字引文與來源。回歸時同時檢查 p0428 不被授權作合併營收原因，以及真正解釋分部營收的部分證據仍能保留。
- **驗證狀態**：已用保存資料重播，確認 T2、T3 均未觸發，p0428 進入授權與 Final Answer payload，最終未被引用。修正方案尚未實作或驗證。 [離線診斷](../experiments/s3-p0428-router-diagnosis/README.zh-TW.md) · [原始欄位與重播結果](../experiments/s3-p0428-router-diagnosis/diagnosis.json)

- **Prompt 單次隔離重測（2026-12-05）**：四個保存案例各重跑一次。NVIDIA p0428 仍被分類 highly_relevant，但理由指出分部營業利益，且沒有被列入 R2 支持或授權。因未輸出該段 link，無法驗證其新 source_basis。Apple 分部營收 partial、Starbucks 期末存貨口徑區分及 OCF supported 均保留。修正僅限隔離 Prompt，單次結果待更多案例驗證，狀態維持待解決。 [對照報告](../experiments/s3-evaluator-consistency/README.zh-TW.md)

- **27 題範圍的 Prompt 回歸（2026-12-05）**：六個 CA／CL 沿用 Python，其他 21 題實際重測。Microsoft 營業利益率把營業利益金額與成本背景標為部分支持，還將兩者標成不符原文的 grouped_balance_sheet_driver，導致原本觸發的 Sol 覆核沒有啟動。新版 Prompt 未通過，正式入口保留舊版。 [回歸結果](../experiments/s3-prompt-regression/README.zh-TW.md)


### BC-38｜現金流調節題把現金流年增原因當成調節項目【隔離防護已重測】【急迫】

- **發生什麼事**：Coca-Cola 的現金轉換訊號觸發 Q_OCF_003，題目問淨利與營業現金流之間的主要調節項目。模型卻把 p0490 解釋營業現金流相較前一年增加的原因，寫成淨利與現金流的調節項目。
- **為什麼是問題**：這是兩個不同的比較。相關的現金流文字不能直接回答淨利與現金流之間有哪些調節項目。
- **目前處理**：尚未完成 R1 數值與必要證據映射的題目保留檢索候選供人工覆核，R1／R2 保留缺口，不產生已確認的原因。第二次 Coca-Cola 一鍵執行沒有再輸出這項錯誤主張。
- **未解決**：這是保守防護，尚未證明模型能自行判斷各種調節表或所有題目的證據。待正式設計及核對該題的財務科目、需求與引用後，再開放有來源的答案。 [一鍵驗收](../experiments/s3-mvp-delivery/README.zh-TW.md)

- **Coca-Cola 原表調節驗證（2026-12-05）**：重跑一鍵流程，以合併現金流表的 ProfitLoss 起點和九個調節項加總至 2025 OCF 74.08 億美元，11 筆列保留原始來源。R1／R2 已按原表資料支持，未再把 OCF 年增原因當成淨利調節。此案通過；其他公司財報格式仍待回歸。 [整合驗收](../experiments/s3-question-coverage-integration/README.zh-TW.md)


### BC-39｜財報有利息費用，Concept 名稱不同使兩個訊號無法計算【待人工核可】【急迫】

- **發生什麼事**：Coca-Cola FY2024、FY2025 的 Company Facts 使用 InterestExpense，合併損益表的對應列使用 InterestExpenseNonoperating。兩期數值分別為 16.56 億及 16.54 億美元。原表驗證只接受同名 Concept，兩個利息保障倍數訊號因此標為 unavailable。
- **目前處理**：系統能在同一申報文件的指定報表中發現同期間、同金額的候選，保存原表 anchor、科目及檢查結果，狀態為 pending_approval。數字一致只代表候選線索，會計意義尚需人工核對。
- **離線回歸**：未核可時數據不進訊號。測試用模擬核可後再次驗證原表，兩期保障倍數為 6.03×、8.32×，兩個訊號均 not_triggered；拒絕核可、不同科目、數值衝突及多候選情況未自動採用。
- **剩餘限制**：實際候選尚未由查核人員核可，尚未更新全域映射。若原始 Concept 完全沒有可供比對的數值，尚無法自動以同值反查。 [發現與核可紀錄](../experiments/s3-concept-discovery/README.zh-TW.md)

### BC-39 後續修正｜已核可的利息 Concept 進入 Q_INT_001 R1【離線通過｜跨公司待驗證】

- 專案開發者已核可 Coca-Cola FY2024、FY2025 的 InterestExpenseNonoperating，理由、審核者與時間已保存於 Concept mapping 清單。
- Q_INT_001 R1 以重新通過原表驗證的兩筆數值計算：USD 1,656M → USD 1,654M，變動 -USD 2M，年增率約 -0.12077%。利息保障倍數由 6.03× 變為 8.32×，兩個利息訊號均 not_triggered。
- 測試亦確認原始 Concept 未核可時仍被拒絕、拒絕決定不會採用、多候選與金額衝突不會自動選取。
- 限制：目前證據僅適用這兩筆已核可的 Coca-Cola 財務列；其他公司不會自動繼承。R2 管理階層原因仍待檢索與人工覆核。


### BC-40｜Coca-Cola 長債口徑與融資現金流未能完整勾稽【待解決】

既有 Concept 在兩期均缺少合格資料，原表另有包含租賃字樣的 Concept。營業租賃列在其他科目，融資租賃是否包含仍待確認。融資現金流彙總含短期債，採 MD&A 長債分拆後仍有 USD 1,080M 待調節。R3 已登記為 not_implemented。先核可來源口徑，再逐筆核對非現金變動。 [離線診斷](../experiments/ko-debt-diagnosis.md)

- **BC-40 後續回歸**：Company Facts 缺原映射時，Label Aliases 找出 KO 四筆同期間候選，保留 concept_not_found。MD&A 拆出 673M／835M，模擬核可仍保留 +1,080M 待調節及 R3 partial。融資租賃實際範圍待確認。[回歸報告](../experiments/s3-debt-implementation/README.zh-TW.md)

### BC-41｜標籤備援找不到原表候選【離線防護通過｜待更多申報驗證】

- **問題與原因**：備援搜尋可能遇到未設定標籤或原表中找不到符合日期和口徑的行，空結果會讓查核人員漏掉失敗原因。
- **修正與回歸**：使用保存 KO 報表模擬缺 aliases 與不存在的報導日，保留 concept_not_found 並另記候選搜尋失敗、報表、標籤條件。重跑仍產生本次診斷。未命中的科目保留缺口。[離線回歸](../experiments/s3-debt-implementation/offline_test.py)


## MVP 驗收前案例狀態核對（2026-12-06）

- BC-24 待驗證。BC-26、27、29、30、32 僅限原案或已記錄的回歸通過，跨公司能力仍待驗證。
- BC-28 表格檢索原案通過，債務範圍及完整勾稽未結案。BC-31、33、34、35、36、37 保留開放，隔離改善或單次重測不足以結案。
- BC-38 的 KO 調節列已通過原表核對與一鍵驗收，其他申報格式待驗證。BC-39 的兩筆 KO 利息欄位已正式核可並離線驗證，核可範圍限原申報。BC-41 的無候選告警已通過離線防護，跨報表仍待驗證。
- BC-40 的四筆 KO 長債候選仍待人工核可，融資租賃口徑未確認。+USD 1,080M 是模擬核可後的初步差額。R3 條件式補查標記 deferred，MVP 驗收保留差額與缺口，後續依重大性門檻補查有金額、期間、口徑及來源的調節項。 [Backlog](../../roadmap.md) · [離線債務回歸](../experiments/s3-debt-implementation/README.zh-TW.md)


### BC-42｜CAT 資產負債表表頭日期解析中止【驗收阻擋】

CAT FY2025 原始 SEC 文件成功下載。合併報表擷取將表頭組成 STATEMENT 3, 2025 並嘗試按月份解析，拋出 ValueError，尚未進入訊號與 RAG。原始執行留下錯誤報告。待針對有效月份驗證表頭，並以同一財報做回歸。[驗收結果](../experiments/s3-final-acceptance-prep/RESULTS.zh-TW.md)

### BC-43｜KO 流動資產答案混用年度原因【驗收阻擋】

Q_CA_002 引用 p0946 的 FY2024 稅務押金敘述來說明 FY2025 變動。原表數值雖一致，原因與比較期間不一致；需做跨年引用驗證，保留 FY2025 原因缺口，並以本次保存輸出回歸。[驗收結果](../experiments/s3-final-acceptance-prep/RESULTS.zh-TW.md)


- **BC-42／43 定向重驗**：CAT 表頭解析與零選題報告通過；KO 財務數值保留，排除只明示 FY2024 的歸因，R2 缺口與 FY2025 長債來源保留。詳見 [重驗結果](../experiments/s3-final-acceptance-prep/RESULTS.zh-TW.md)。

### BC-44｜CAT 合併與部門 OCF 變動混用【驗收阻擋】

CAT 固定題 Q_OCF_001 使用 p0323 的合併現金流下降敘述，同時使用 p0342（原位於 Machinery, Power & Energy）作為當期 OCF 上升解釋。Python 合併現金流正確，生成結果混用範圍且互相矛盾。需保留段落所屬範圍或驗證與題目一致，才可讓兩種證據各自支持正確的主張。此次只記錄新阻擋。 [重驗結果](../experiments/s3-final-acceptance-prep/RESULTS.zh-TW.md)
