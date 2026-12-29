# S3 Bad Case 紀錄

## S3 工程問題分類

目前實驗看到兩類不同問題，需分開記錄與驗收。

- **Retrieval Allocation（候選配額分配）**：Top 15 的有限名額可能讓數值表格擠掉管理階層說明，或讓敘述段落擠掉必要表格。BC-33 記錄 Q_OCF_001 的 p0487 漏段與 T1／T2／T3 配額候選，固定 11 題驗證尚未完成。
- **Evidence Integrity（證據資料完整性）**：進入 Top 15 的資料仍須確認科目、期間、單位、會計分類及原始表格位置。BC-28 記錄 HTML 表格擷取與檢查。Stage 2 初審又發現一些快取文字的表格標題與科目不一致，須回查原表，不可只依相似度或串接文字認定證據有效。

前者關注證據類型如何分配名額，後者關注證據內容和分類是否忠於原財報。兩者不能用同一個 Recall@15 數字一併驗收。

### BC-24｜AI 決定要不要查跌價時，判斷理由可能看錯重點【待驗證】【急迫】

- **發生什麼事**：2026-12-01，我們用 Starbucks 財報測試：有沒有必要進一步查「本期是否認列存貨跌價」。題庫原本要 AI 看段落有沒有提到當期跌價疑慮，但 AI 說沒有找到「已認列跌價」，因此沒有提出這道題。它引用了 `p0648` 和 `p0192`。
- **為什麼值得注意**：「有跌價疑慮」和「已認列跌價」是兩件事。就算還沒找到已認列的證據，也可能需要繼續查。AI 的理由沒有清楚說明它是否依原本的條件判斷；但這次還不能確定它的決定錯誤。
- **證據限制**：`p0648` 是存貨準備政策及期末餘額；`p0192` 的內容不完整，仍需看前後文。我們還不知道完整內容是否指出當期具體疑慮，也不能說整份財報沒有跌價揭露。段落不完整的既有問題另見 [BC-17](../../../../bad-case-log.zh-TW.md)。
- **決定怎麼改善**：專案開發者已同意，S3 不再安排 AI 先判斷是否啟用這類題目。改由 Python 根據觸發訊號及已確認的題庫對應選題，再由 RAG 搜尋資料、LLM 整理回答與缺口。問題要不要直接查，仍須先確認與訊號的關聯。
- **目前狀態**：新做法已決定，尚未完成正式整合及案例驗證。移除這一步只避開原本的啟用判斷，**不代表 AI 已能正確理解跌價證據，也不代表財報段落不完整的問題已解決**。
- **如何驗證**：先確認題庫選題規則，再測試 Python 是否依確認的訊號對應選題；另外用具體當期疑慮、一般政策或風險、已認列跌價及上下文不完整等案例，檢查最終回答與引用。是否存在具體當期疑慮仍需回查原文。
- **原始紀錄**：[這次實驗的段落、模型結果與用量](../../../../S3-simplified-mvp/experiments/conditional-candidate-2026-12-01/README.zh-TW.md)。

## 會計口徑混用與回答過度歸因

### BC-26｜同一段財報被用來解釋不同的存貨變動【本案重測通過】【急迫】

1. **首次發現**：同一段 p0487 第一輪被判為背景，補查後被判為直接證據。回答便把咖啡品類與價格寫成期末存貨增加的原因。 [首次實驗](../../../../S3-simplified-mvp/experiments/q_inv_001_20261201T080722Z_e2efb1/README.zh-TW.md)
2. **確認口徑**：對照 Starbucks 10-K 後，確認 p0487 位於現金流分析，提到的 4.512 億美元與資產負債表兩期餘額相減得到的 4.083 億美元口徑不同。已核對的段落沒有說明如何把兩者對起來，因此咖啡價格對期末餘額的影響仍待確認。 [Golden Case](../../../../S3-simplified-mvp/experiments/qinv-golden-2026-12-01/golden-case.md)
3. **只改提示仍會復發**：固定 Top 15 的一次重測曾正確保留缺口，但完整重跑又把 p0487 選為直接證據並跳過補查。後來加上 Python 對已核對段落的口徑檢查，才擋下這筆誤選。 [重測輸出](../../../../S3-simplified-mvp/experiments/qinv-golden-2026-12-01/run_summary.json) · [口徑檢查](../../../../S3-simplified-mvp/experiments/qinv-scope-fix-2026-12-01/02_scope_check.json)
4. **這次的突破**：模型改為判斷段落對查核有多大幫助，並逐段寫明理由和限制。p0487 可以是高度相關，因為它提供當期、公司特定的資訊。作答時，Python 將該段整理成有引用的現金流揭露，另外保留期末餘額的可追溯數字與未確認的原因。這讓查核人員同時看到線索及其適用範圍。 [原始分類](../../../../S3-simplified-mvp/experiments/qinv-relevance-2026-12-01/01_relevance_response.json)
5. **輸出補正**：原先最終回答只帶出引用和限制。現在依證據 ID 帶入 relevance、reason 和 limitation，離線核對三個欄位都與保存的分類一致，新增模型用量為 0 tokens。 [最終回答](../../../../S3-simplified-mvp/experiments/qinv-relevance-2026-12-01/03_answer.json)

**驗證範圍**：這次確認 Starbucks Q_INV_001 的輸出能保留相關線索與會計限制。回答仍使用這個案例已核對的揭露，其他題目、明確有因果揭露的段落，以及不同公司仍待回歸測試。


### BC-27｜有當期數字，仍可能只是查核背景【本案重測通過】【急迫】

- **發生什麼事**：在 Starbucks Q_INV_001 重測中，模型看到 p0648 列出兩期期末存貨準備餘額及估計政策，因此標為 `highly_relevant`。更新提示後，同一結果仍出現。
- **為什麼是問題**：本題要查管理階層如何解釋整體期末存貨餘額變動。準備餘額是具體的公司資料，但該段沒有說明準備變動是否影響整體存貨，或管理階層如何解釋總餘額變動。對本題預期分類為 `context`。若題目改查存貨準備，分類應依新的查核目的判斷。
- **已驗證的部分**：只提供 p0648 時，回答現在可保留原文、引用、分類理由與限制，期末餘額變動的原因仍列為待確認。
- **改善與驗收**：用同一段分別測試「整體存貨變動原因」與「存貨準備餘額」，確認模型會依問題調整分類。保留模型原始結果供核對。
- **原始紀錄**：[模型分類](../../../../S3-simplified-mvp/experiments/qinv-handoff-2026-12-01/02_classifications.json) · [三組回歸](../../../../S3-simplified-mvp/experiments/qinv-handoff-2026-12-01/05_regression.json)

- 2026-12-01 BC-27 retest: Topic Match first, then accounting alignment and period specificity. p0648 was classified context on the saved Top 15 because the reserve balances were not connected to the total ending inventory movement. See [model results](../../../../S3-simplified-mvp/experiments/qinv-topic-first-2026-12-01/02_classifications.json). This is one passing retest of the original question.

- BC-27 same-passage retest: all three questions matched expected labels. [Results](../../../../S3-simplified-mvp/experiments/qinv-same-passages-three-questions-2026-12-01/comparison.json).


### BC-28｜長期債務題找到相關文字，卻漏掉發債與償還資料【待解決】【急迫】

- **發生什麼事**：Starbucks 的 Q_DEBT_001 要查長期債務如何變動。第一輪前 15 段以標題、附註指引、利息、公允價值與契約背景居多，未找到 10-K 現金流量表的當期發債與償還資料。回答保留了缺口。
- **為什麼是問題**：談到債務的段落可能只說明背景。要回答期末帳面餘額如何變動，需要能找到兩期餘額、當期融資活動及相關附註，並區分未來到期金額。發債與償還也只能解釋部分餘額變動。
- **目前知道什麼**：原始 10-K 有相關表格。用原表列名與部分金額掃描既有快取，未找到匹配。表格可能未被抽取，也可能被拆開或改變格式，原因尚未確認。
- **改善與驗收**：對照原始表格、擷取結果與向量快取。先確認科目、年度、單位與金額能一起保留，再重跑原題，檢查能否檢索並引用當期發債、償還及期末債務餘額，同時保留未調節的差額。
- **原始紀錄**：[Top 15](../../../../S3-simplified-mvp/experiments/s3-four-question-live/Q_DEBT_001_retrieval.json) · [原文核對](../../../../S3-simplified-mvp/experiments/s3-four-question-live/source-review.json)


### BC-28｜表格擷取重測【本案檢索通過】

原先的文字擷取會略過表格。本次將可核對的表格列轉成文字段落，並保留表名、列名、期末日、金額、單位與來源。刻意把償還列的年度標記改錯後，程式拒絕該列，並保留原表供覆核。Starbucks 財報共產出 41 段表格文字，81 張表有未解析或須覆核的內容。沿用舊向量，只為新增段落建立向量後，債務題前 15 段找到了償還（第 4）及發債（第 5）。這次驗證到檢索，完整債務餘額調節仍待確認。 [重測結果](../../../../S3-simplified-mvp/experiments/bc28-html-tables/retrieval-result.json)

- BC-28 answer replay: both verified table rows selected and cited. Python preserved a USD 7.9m unreconciled difference between carrying amount change and net cash flows. One classification call used 2,734 tokens. See experiments/bc28-answer-validation/.


### BC-29｜總結把兩項債務現金流的淨額寫成全部融資現金流【本案重測通過】【急迫】

- **發生什麼事**：首次總結把 498.5 百萬美元稱為整體淨融資現金流，期末長期債務帳面額漏寫含流動部分，淨額和 7.9 百萬美元差額也缺少各自的 Python 指標引用。
- **怎麼修正**：Python 為每個指標提供 ID、完整名稱、期間、金額、單位與相關原表 ID。總結逐項帶入定義。淨額與待調節差額各自引用 Python 指標和兩筆原表資料。
- **重測結果**：第一次修正後仍漏了 498.5 百萬美元，驗證有攔下。補明淨額需單獨列出後，第二次通過名稱、金額及引用檢查。差額原因仍待調節。驗證範圍為本案。
- **原始紀錄**：[修正前](../../../../S3-simplified-mvp/experiments/bc28-summary-trial/02_response.json) · [修正後](../../../../S3-simplified-mvp/experiments/bc29-summary-metrics/20261201T140515999067Z/02_response.json)


### BC-30｜總結採用財報的整數百分比，漏掉 Python 提供的營收數字【離線回歸通過】【急迫】

- **發生什麼事**：營收題已提供兩期合併營收及 Python 算出的 2.79%。模型使用 p0407 的約 3%，兩期金額也未出現在正文。
- **為什麼是問題**：財報的約 3% 是合法的四捨五入說法，但正文引用精確指標 ID 時，應呈現該指標的金額、期間與精度。引用 ID 有效仍可能與正文數字不符。
- **改善方向**：明訂結構化指標用於數字呈現，財報敘述用於原因與背景。保留兩種來源各自的用途，重測有四捨五入差異的營收案例，並重播債務與存貨結果。
- **原始紀錄**：[營收輸出與驗證錯誤](../../../../S3-simplified-mvp/experiments/summary-cross-question-2026-12-02/Q_REV_001.json)

- **BC-30 修正結果**：Summary 改由 Python 產生財務指標的正式數字區塊，LLM 管理階層說明分開保存並按 Evidence ID 連結。Q_REV_001、Q_INV_001、Q_DEBT_001 離線回歸通過；未呼叫 LLM。

- **修正方向**：用 Numerical Discrepancy Handling 分類可比較數值。Python 先核對來源、科目、期間、單位、會計口徑與披露精度。同口徑可容許四捨五入，保留 Python 指標並分開呈現揭露約數；口徑不同分開呈現；解釋不了或 metadata 不足就標記 unconfirmed。LLM 只能協助說明，不能選定正式數值或解除 unconfirmed。
- **離線驗證**：2.79% 對約 3% 判為 rounding_difference；506.4m 帳面額變化對 498.5m 發債償還淨額，以及 22.97% 存貨餘額增長對 451.2m 現金流調整，都判為 scope_mismatch。四項程式測試及三個保存案例通過，未呼叫 LLM/API。
- **限制**：只驗證固定保存的案例；揭露值、期間、精度與會計口徑 metadata 的抽取，以及債務完整調節仍須人工核對。 [分類規則及結果](../../../../S3-simplified-mvp/experiments/README.zh-TW.md#bc-30-numerical-discrepancy-handling)


### BC-31｜多題批次中，模型可能把相關背景當成直接證據【待解決】【急迫】

- **發生什麼事**：S3 Starbucks 批次測試中，模型把 p0487 判為存貨餘額變動題的高度相關段落。該段說明的是現金流中的存貨變動，沒有直接把它連到資產負債表期末存貨餘額。模型也把談營業利益率的 p0399 判為淨利率題的高度相關段落。
- **為什麼是問題**：提到相同科目或相近財務主題，不代表段落回答了題目的同一指標、期間及會計口徑。錯誤分類可能讓後續答案引用不適合的證據。
- **另見的風險**：Q_CL_001 和 Q_DEBT_001 沒有高度相關段落。此次使用的向量快取未包含後續新增的債務表格 chunk，因此 Q_DEBT_001 結果不能用來評估含表格快取的債務檢索效果。
- **改善方向**：依題目逐一核對財務科目、期間及會計口徑。缺少直接證據時保留缺口；對債務題使用含表格的獨立快取重新檢索。
- **驗證狀態**：11 題均完成分類，但上述分類尚未全部人工核對。這次是單一公司與單一財報，不代表所有題目都發生相同錯誤。
- **原始結果**：[批次分類與結果](../../../../S3-simplified-mvp/experiments/s3-full-live-2026-12-02/batch-result.json)。


### BC-28｜含表格快取重跑【檢索通過】

- **重跑結果**：切換到已保存的含表格快取後，Q_DEBT_001 的 15 段候選中包含兩筆當期長期債務現金流表格列。償還列排第 4，發債淨收入列排第 5；兩段均被模型標為高度相關。
- **用量**：查詢 embedding 14 tokens；分類 LLM 2,623 tokens。未重新嵌入 1,135 段快取內容。
- **前後差異**：舊快取沒有表格列，完整債務題分類缺少當期發債及償還列。含表格快取讓兩列進入 Top 15。檢索階段已驗證，金額最終解讀及債務餘額調節仍須依既有 BC-29 規則核對。
- **原始結果**：[新快取重跑](../../../../S3-simplified-mvp/experiments/bc28-table-cache-rerun-2026-12-02/result.json) · [Top 15](../../../../S3-simplified-mvp/experiments/bc28-table-cache-rerun-2026-12-02/retrieval.json)


### BC-32｜LLM 評估多段證據時，漏回部分段落 ID【索引式修正通過】【急迫】

- **發生什麼事**：11 題 Requirement Evaluation 批次中，4 題的 LLM 沒有為 15 段候選逐段回傳分類。Q_REV_001 漏 1 段、Q_CA_001 漏 11 段、Q_INT_001 漏 10 段、Q_OCF_001 漏 9 段。結構化格式仍可解析，但逐段覆蓋不完整。
- **造成的影響**：Python 完整性檢查拒絕這 4 題的分類輸出，因此沒有採用其 Requirement 評估。23 項需求中有 8 項標為 not_evaluated，相關問題缺口保留在最終結果。7 題完成評估。
- **目前知道什麼**：單次回應的輸出用量介於 450 至 1,035 tokens；紀錄沒有截斷錯誤，尚不能確認是輸出上限或模型漏遵循完整性要求。
- **改善方向**：保留逐段 ID 覆蓋驗證。比較分批分類、縮短理由或其他輸出設計，確認漏項可降低且 Requirement 評估仍在同一次題目流程內完成。重測時保存每題缺漏 ID、原始回應及用量。
- **原始結果**：[11 題 Requirement 批次](../../../../S3-simplified-mvp/experiments/s3-requirements-2026-12-02/requirement-gap-registry-and-final-output.json) · [完整原始批次](../../../../S3-simplified-mvp/experiments/s3-full-live-2026-12-02/batch-result.json)

- BC-32 診斷補充：原始回應缺少 finish metadata，根因為 undetermined。三種相同輸入對照均完整回傳 15 IDs，finish_reason=stop。詳見 [診斷報告](../../../../S3-simplified-mvp/experiments/qca-classification-root-cause-2026-12-02/ROOT_CAUSE_REPORT.zh-TW.md)。

- **重現診斷**：同一 15 段與合併 Prompt/Schema 重跑三次，均回傳完整 15 IDs，finish_reason=stop。原漏段回應的 finish metadata 未保存，因此根因仍為 undetermined。三次原始回應及完整報告見 [BC-32 診斷資料夾](../../../../S3-simplified-mvp/experiments/qca-classification-root-cause-2026-12-02/ROOT_CAUSE_REPORT.zh-TW.md)。


## 離線定位｜原始回應與解析結果比對

逐題比對請求 ID、保存的原始模型 JSON、Pydantic 結果及批次錯誤。四題的原始與解析後 ID 清單完全相同。Q_CA_001 原始回應已有 11 段漏列，Q_INT_001 漏 10 段，Q_OCF_001 漏 9 段。Q_REV_001 共回傳 15 筆，但將 t0026-r021 寫為 p0026-r021，屬 ID 錯寫。批次於覆蓋驗證時拒收，缺漏不是在 Python 解析或保存時產生。當次停止原因未保存，模型為何產生不完整清單仍為 undetermined。此次離線比對未呼叫 API。

- BC-32 indexed retest: 4/4 complete, 60/60 passage IDs; 8/8 requirement evaluations accepted. Original root cause remains undetermined. [Report](../../../../S3-simplified-mvp/experiments/bc32-indexed-retest/README.zh-TW.md)
- **白話說明**：以前像交一份有 15 題的考卷。模型只答 4 題，程式也讀得懂，要比對清單才發現漏了 11 題。現在 Python 先把 15 段編成 15 格，指定每格必填。模型只填分類，程式檢查格子齊全且有效後，再依編號對回原始段落 ID。因此模型不必抄寫原始 ID，也就不會在這一步把 t 抄成 p。
- **本案驗證**：四題各重測一次，共 60 格全數填齊，且正確對回原始 ID。這驗證了分類輸出的完整性和 ID 對應。分類內容是否正確仍需看原文，原始漏段的根因也仍未確認。 [重測紀錄](../../../../S3-simplified-mvp/experiments/bc32-indexed-retest/README.zh-TW.md)



### BC-33｜營業現金流題漏掉管理階層說明【候選解法已驗證｜待擴大驗證】

- **跨公司驗收新觀察**：PEP 合併營業利益原因 `p0276` 未進本題 Top 15；JNJ 合併營收收購／出售部分影響 `p0224` 未進該題 Top 15。系統均保留資訊缺口；這是同類檢索遺漏，不代表財報未揭露，也不證明沒有其他有效段落。本輪未更動檢索策略。[結果](../../../../S3-simplified-mvp/experiments/mvp-cross-company-holdout-preflight/ACCEPTANCE-REPORT.zh-TW.md)

- **發生什麼事**：Q_OCF_001 的原始 Top 15 全被同一張現金流量表的表格列占滿。兩期金額列 t0026-r024 排第 2，但管理階層說明 p0487 排第 37，原因因此沒有進入證據評估。
- **已確認原因**：p0487 已收錄且正文完整。它在純敘述段落中排第 4，和表格合併排序才落到第 37。只在向量輸入補上原文標題，名次升到第 16，仍差一名。 [段落診斷](../../../../S3-simplified-mvp/experiments/bc33-chunk-diagnosis-2026-12-02/README.zh-TW.md)
- **候選解法**：先各自依相似度挑選敘述段落和表格列，再合併成 Top 15。T1（5／10）、T2（8／7）、T3（10／5）分別把 p0487 提到第 14、11、9 名，兩期金額列仍排第 2。利息費用題的兩筆人工核對證據也都保留，兩題合計從 3/4 提升至 4/4。 [配額實驗](../../../../S3-simplified-mvp/experiments/bc33-type-aware/README.zh-TW.md)
- **配額風險初審**：人工核對保存的 Top 15、既有引用與段落內容後，Q_CA_001 的存貨列 t0025-r008 在 T1、T2、T3 都可能被擠出，屬高風險；Q_CL_001 的應付帳款、遞延收入、應計薪資等組成列可能被擠出，T3 涉及最多，屬中至高風險；Q_NPM_001 被擠出的 p0431 說明北美營收，沒有直接回答合併淨利率，初步列低風險。這是必要性初審，不是三題的人工 Golden Evidence，也未重算其 T1／T2／T3 完整排名。 [配額流失初審](../../../../S3-simplified-mvp/experiments/bc33-type-aware/README.zh-TW.md)
- **待驗證**：以固定 11 題的完整排名比較每項必要證據是否保留，並逐題確認可替代證據。三組方案仍是候選，尚未部署。

- **完整批次重測**：索引式 Schema 的 11 題批次有 165/165 passage 索引完整映射，23 項 Requirements 全部有評估列。分類結果為 17 supported、4 partial、2 unsupported；6 題的 Gap Registry 保留缺口。原始漏段根因仍未確認。 [完整報告](../../../../S3-simplified-mvp/experiments/bc32-indexed-retest/FULL_BATCH_REPORT.zh-TW.md)


## 最終答案的證據範圍

### BC-34｜引用找得到，答案仍把分部原因說成全公司原因【待解決】【急迫】

- **發生什麼事**：2026-12-04 的 Stage 6C MVP 隔離回歸中，Apple 合併營收題保留「部分支持」及尚未找到完整原因的缺口。但最終答案引用 p0287，將美洲區營收成長原因寫成合併營收變動原因；另引用 p0203，將一般性風險套到 FY2025 的營收敘述。
- **為什麼是問題**：兩筆引用都在本題授權清單內，但各段原文支持的範圍小於答案的說法。查核人員可能把分部變動或一般風險當成公司當期的已確認原因，即使同頁仍有缺口提示。
- **已確認與待確認**：問題出在最終回答對證據的使用範圍。此次同時換了授權輸入並重新生成答案，單靠這次結果無法判定移除舊 Guard 是否造成退步。R2 沒被升格成「充分支持」，所以只檢查 Registry 狀態或引用 ID 都抓不到這個問題。
- **待驗證解法**：傳入最終回答時保留每段允許支持的科目、報導範圍與期間。p0287 只能作為美洲區的部分解釋，p0203 可呈現為一般背景。合併營收的原因缺口繼續由 Registry 保留。用保存輸入重測本題，確認分部線索、引用及 R1 數字都保留，且正文與缺口一致。
- **驗證狀態**：已保存原始輸出並核對財報段落，修正待驗證。另有 Microsoft 產品線營收的部分支持漏判，發生在模型評估階段，可當作反向對照，避免為了攔下過度歸因而丟掉有效線索。 [整合回歸報告](../../../../S3-simplified-mvp/experiments/stage6c-mvp-integration/README.zh-TW.md) · [逐題結果](../../../../S3-simplified-mvp/experiments/stage6c-mvp-integration/comparison.json)

- **Apple 單題修正重測（2026-12-04）**：沿用保存的理由、原文範圍、限制和 Partial 狀態。p0287 只用於美洲區營收，背景段落 p0203 未傳入，合併營收原因缺口及三筆 R1 指標完整保留。新呼叫一次，估算 USD 0.002616。固定案例通過，其他公司和相似題仍待回歸，正式 S3 尚未套用。 [證據範圍重測](../../../../S3-simplified-mvp/experiments/stage6c-evidence-scope/README.zh-TW.md)


## Retrieval Recall｜MVP v1 與歷史排序

### BC-35｜NVIDIA 營收題漏掉財報已揭露的合併營收原因【待解決】【急迫】

- **發生什麼事**：MVP v1 的 NVIDIA FY2025 營收題只保留美國區域的部分說明。原始 10-K 的 live-p0387 說明資料中心運算及網路平台帶動當期營收，但未進 Top 15，因此 Evaluator 看不到這段，合併營收原因留在缺口中。
- **已確認的位置**：以相同原文、問句、Embedding 模型及去重規則重建後，live-p0387 排第 110，重建前 15 段的 ID 與順序和即時紀錄一致。這題的 MVP 路徑沒有 Cross-Encoder，問題落在初始向量排序。原即時執行未保存完整排名，第 110 是重建值。
- **待驗證解法**：在固定文件、Chunk 和 Top 15 下比較能改善初始召回的候選策略。驗收時檢查原文是否被找回、既有有效證據是否保留，以及新段落能否轉成有引用且口徑一致的回答。MVP v1 維持原設定。 [即時結果與排名稽核](../../../../S3-simplified-mvp/experiments/stage6c-mvp-retrieval-audit/README.zh-TW.md)



- **BC-35 單題候選策略重測（2026-12-04）**：聚焦查詢將 live-p0387 從第 110 提升到第 16，仍未進 Top 15。相同聚焦查詢的 BM25 排第 2，和聚焦向量以 RRF 融合後排第 7。最終答案實際引用該段解釋公司營收成長，區域段落未被當成合併原因，R2 仍保留 Partial。只驗證一題，維持待解決、待跨題回歸，正式 MVP v1 未改。 [對照結果](../../../../S3-simplified-mvp/experiments/stage6c-nvda-focused-retrieval/README.zh-TW.md)


- **FY metadata 同條件比較（2026-12-05）**：使用已驗證 FY 與期末日重建現行 MVP 原問句，NVIDIA 直接證據在 A／B1／B2／C1／C2 分別排名 102／35／54／57／72，均未進 Top 15。這和先前使用另一條聚焦查詢的結果採用不同查詢條件。三家公司已覆核代表證據不足以判定整體 Recall 或 Precision；新策略尚未顯示改善，MVP 維持原設定。 [實驗報告](../../../../S3-simplified-mvp/experiments/s3-hybrid-retrieval-test/README.zh-TW.md)
### BC-36｜Walmart 的有效存貨線索在歷史重排後掉出候選【待解決】【非急迫】

- **發生什麼事**：歷史 Stage 6C 隔離實驗中，Walmart FY2025 存貨題的 p0443 在原 Paragraph 排名第 8、全域第 9。經 Cross-Encoder 後降到第 26，未進最終 Top 15。這組排名來自歷史實驗，未用現行 MVP CLI 重跑。
- **為什麼有影響**：p0443 將存貨與應收款增加連到銷售成長，能保留部分查核方向。原文未分別量化，也未完整解釋全部期末存貨變動。候選少了這條線索，但原有原因缺口仍應保留。
- **待驗證解法**：若後續重啟重排，使用相同候選比較純向量與重排結果，分別檢查直接證據與部分支持線索的保留率。驗收應同時保留有用線索、引用及缺口，避免升格為完整歸因。 [歷史排名與原文覆核](../../../../S3-simplified-mvp/experiments/r2-recall-audit/r2_recall_audit.md)

- **現行 MVP 基準重建（2026-12-05）**：Walmart 的同一原文在目前段落擷取下為 live-p0347，A／B1／B2／C1／C2 分別排名 17／111／57／44／29，均未進 Top 15。現行路徑沒有 Cross-Encoder；上述結果與歷史重排第 26 的路徑分開記錄。部分支持與原因缺口的判斷不變。 [同條件比較](../../../../S3-simplified-mvp/experiments/s3-hybrid-retrieval-test/README.zh-TW.md)


### BC-37｜分部營業利益被標成營收證據，Router 沒有啟動覆核【待解決】【急迫】

- **發生什麼事**：第一次 NVIDIA 合併營收查核中，Mini 把 p0428 列為部分支持並標記為 `net_sales`。但原文解釋的是分部營業利益變動，Mini 自己的限制說明也指出它沒有直接回答合併營收原因。
- **為什麼有影響**：Router 看到的是 `net_sales`，既沒有命中 T2 已定義的口徑衝突，也不是觸發 T3 的 `unknown`，因此沒有交給 Sol 覆核。Python 隨後把 p0428 放進 R2 授權清單，並送給 Final Answer。最終回答沒有引用這段，但保存資料無法說明模型為什麼略過，也不能保證每次都會如此。
- **已確認的原因與限制**：離線重播確認 Mini 的口徑標籤與其文字理由不一致，且現有結構化口徑缺少清楚描述「分部營業利益」的選項。Router 依收到的欄位運作，未偵測這個錯配。Mini 為何選擇該標籤，尚未確認。這與 BC-34 最終回答擴大分部原因、BC-35 檢索漏掉合併原因有關，但發生在評估與授權階段。
- **待驗證解法**：讓既有 Evaluator 表達段落實際解釋的會計對象及其與 Requirement 的關係；資訊不明時回傳 `unknown`，由既有 B2 考慮交給 Sol 覆核。Python 繼續核對欄位、索引、逐字引文與來源。回歸時同時檢查 p0428 不被授權作合併營收原因，以及真正解釋分部營收的部分證據仍能保留。
- **驗證狀態**：已用保存資料重播，確認 T2、T3 均未觸發，p0428 進入授權與 Final Answer payload，最終未被引用。修正方案尚未實作或驗證。 [離線診斷](../../../../S3-simplified-mvp/experiments/s3-p0428-router-diagnosis/README.zh-TW.md) · [原始欄位與重播結果](../../../../S3-simplified-mvp/experiments/s3-p0428-router-diagnosis/diagnosis.json)

- **Prompt 單次隔離重測（2026-12-05）**：四個保存案例各重跑一次。NVIDIA p0428 仍被分類 highly_relevant，但理由指出分部營業利益，且沒有被列入 R2 支持或授權。因未輸出該段 link，無法驗證其新 source_basis。Apple 分部營收 partial、Starbucks 期末存貨口徑區分及 OCF supported 均保留。修正僅限隔離 Prompt，單次結果待更多案例驗證，狀態維持待解決。 [對照報告](../../../../S3-simplified-mvp/experiments/s3-evaluator-consistency/README.zh-TW.md)

- **27 題範圍的 Prompt 回歸（2026-12-05）**：六個 CA／CL 沿用 Python，其他 21 題實際重測。Microsoft 營業利益率把營業利益金額與成本背景標為部分支持，還將兩者標成不符原文的 grouped_balance_sheet_driver，導致原本觸發的 Sol 覆核沒有啟動。新版 Prompt 未通過，正式入口保留舊版。 [回歸結果](../../../../S3-simplified-mvp/experiments/s3-prompt-regression/README.zh-TW.md)


### BC-38｜現金流調節題把現金流年增原因當成調節項目【隔離防護已重測】【急迫】

- **發生什麼事**：Coca-Cola 的現金轉換訊號觸發 Q_OCF_003，題目問淨利與營業現金流之間的主要調節項目。模型卻把 p0490 解釋營業現金流相較前一年增加的原因，寫成淨利與現金流的調節項目。
- **為什麼是問題**：這是兩個不同的比較。相關的現金流文字不能直接回答淨利與現金流之間有哪些調節項目。
- **目前處理**：尚未完成 R1 數值與必要證據映射的題目保留檢索候選供人工覆核，R1／R2 保留缺口，不產生已確認的原因。第二次 Coca-Cola 一鍵執行沒有再輸出這項錯誤主張。
- **未解決**：這是保守防護，尚未證明模型能自行判斷各種調節表或所有題目的證據。待正式設計及核對該題的財務科目、需求與引用後，再開放有來源的答案。 [一鍵驗收](../../../../S3-simplified-mvp/experiments/s3-mvp-delivery/README.zh-TW.md)

- **Coca-Cola 原表調節驗證（2026-12-05）**：重跑一鍵流程，以合併現金流表的 ProfitLoss 起點和九個調節項加總至 2025 OCF 74.08 億美元，11 筆列保留原始來源。R1／R2 已按原表資料支持，未再把 OCF 年增原因當成淨利調節。此案通過；其他公司財報格式仍待回歸。 [整合驗收](../../../../S3-simplified-mvp/experiments/s3-question-coverage-integration/README.zh-TW.md)


### BC-39｜財報有利息費用，Concept 名稱不同使兩個訊號無法計算【待人工核可】【急迫】

- **發生什麼事**：Coca-Cola FY2024、FY2025 的 Company Facts 使用 InterestExpense，合併損益表的對應列使用 InterestExpenseNonoperating。兩期數值分別為 16.56 億及 16.54 億美元。原表驗證只接受同名 Concept，兩個利息保障倍數訊號因此標為 unavailable。
- **目前處理**：系統能在同一申報文件的指定報表中發現同期間、同金額的候選，保存原表 anchor、科目及檢查結果，狀態為 pending_approval。數字一致只代表候選線索，會計意義尚需人工核對。
- **離線回歸**：未核可時數據不進訊號。測試用模擬核可後再次驗證原表，兩期保障倍數為 6.03×、8.32×，兩個訊號均 not_triggered；拒絕核可、不同科目、數值衝突及多候選情況未自動採用。
- **剩餘限制**：實際候選尚未由查核人員核可，尚未更新全域映射。若原始 Concept 完全沒有可供比對的數值，尚無法自動以同值反查。 [發現與核可紀錄](../../../../S3-simplified-mvp/experiments/s3-concept-discovery/README.zh-TW.md)

### BC-39 後續修正｜已核可的利息 Concept 進入 Q_INT_001 R1【離線通過｜跨公司待驗證】

- 專案開發者已核可 Coca-Cola FY2024、FY2025 的 InterestExpenseNonoperating，理由、審核者與時間已保存於 Concept mapping 清單。
- Q_INT_001 R1 以重新通過原表驗證的兩筆數值計算：USD 1,656M → USD 1,654M，變動 -USD 2M，年增率約 -0.12077%。利息保障倍數由 6.03× 變為 8.32×，兩個利息訊號均 not_triggered。
- 測試亦確認原始 Concept 未核可時仍被拒絕、拒絕決定不會採用、多候選與金額衝突不會自動選取。
- 限制：目前證據僅適用這兩筆已核可的 Coca-Cola 財務列；其他公司不會自動繼承。R2 管理階層原因仍待檢索與人工覆核。


### BC-40｜Coca-Cola 長債口徑與融資現金流未能完整勾稽【待解決】

既有 Concept 在兩期均缺少合格資料，原表另有包含租賃字樣的 Concept。營業租賃列在其他科目，融資租賃是否包含仍待確認。融資現金流彙總含短期債，採 MD&A 長債分拆後仍有 USD 1,080M 待調節。R3 已登記為 not_implemented。先核可來源口徑，再逐筆核對非現金變動。 [離線診斷](../../../../S3-simplified-mvp/experiments/ko-debt-diagnosis.md)

- **BC-40 後續回歸**：Company Facts 缺原映射時，Label Aliases 找出 KO 四筆同期間候選，保留 concept_not_found。MD&A 拆出 673M／835M，模擬核可仍保留 +1,080M 待調節及 R3 partial。融資租賃實際範圍待確認。[回歸報告](../../../../S3-simplified-mvp/experiments/s3-debt-implementation/README.zh-TW.md)

### BC-41｜標籤備援找不到原表候選【離線防護通過｜待更多申報驗證】

- **問題與原因**：備援搜尋可能遇到未設定標籤或原表中找不到符合日期和口徑的行，空結果會讓查核人員漏掉失敗原因。
- **修正與回歸**：使用保存 KO 報表模擬缺 aliases 與不存在的報導日，保留 concept_not_found 並另記候選搜尋失敗、報表、標籤條件。重跑仍產生本次診斷。未命中的科目保留缺口。[離線回歸](../../../../S3-simplified-mvp/experiments/s3-debt-implementation/offline_test.py)


## MVP 驗收前案例狀態核對（2026-12-06）

- BC-24 待驗證。BC-26、27、29、30、32 僅限原案或已記錄的回歸通過，跨公司能力仍待驗證。
- BC-28 表格檢索原案通過，債務範圍及完整勾稽未結案。BC-31、33、34、35、36、37 保留開放，隔離改善或單次重測不足以結案。
- BC-38 的 KO 調節列已通過原表核對與一鍵驗收，其他申報格式待驗證。BC-39 的兩筆 KO 利息欄位已正式核可並離線驗證，核可範圍限原申報。BC-41 的無候選告警已通過離線防護，跨報表仍待驗證。
- BC-40 的四筆 KO 長債候選仍待人工核可，融資租賃口徑未確認。+USD 1,080M 是模擬核可後的初步差額。R3 條件式補查標記 deferred，MVP 驗收保留差額與缺口，後續依重大性門檻補查有金額、期間、口徑及來源的調節項。 [Backlog](../../../../roadmap.md) · [離線債務回歸](../../../../S3-simplified-mvp/experiments/s3-debt-implementation/README.zh-TW.md)


### BC-42｜CAT 資產負債表表頭日期解析中止【驗收阻擋】

CAT FY2025 原始 SEC 文件成功下載。合併報表擷取將表頭組成 STATEMENT 3, 2025 並嘗試按月份解析，拋出 ValueError，尚未進入訊號與 RAG。原始執行留下錯誤報告。待針對有效月份驗證表頭，並以同一財報做回歸。[驗收結果](../../../../S3-simplified-mvp/experiments/s3-final-acceptance-prep/RESULTS.zh-TW.md)

### BC-43｜KO 流動資產答案混用年度原因【驗收阻擋】

Q_CA_002 引用 p0946 的 FY2024 稅務押金敘述來說明 FY2025 變動。原表數值雖一致，原因與比較期間不一致；需做跨年引用驗證，保留 FY2025 原因缺口，並以本次保存輸出回歸。[驗收結果](../../../../S3-simplified-mvp/experiments/s3-final-acceptance-prep/RESULTS.zh-TW.md)


- **BC-42／43 定向重驗**：CAT 表頭解析與零選題報告通過；KO 財務數值保留，排除只明示 FY2024 的歸因，R2 缺口與 FY2025 長債來源保留。詳見 [重驗結果](../../../../S3-simplified-mvp/experiments/s3-final-acceptance-prep/RESULTS.zh-TW.md)。

### BC-44｜CAT 合併與部門 OCF 變動混用【驗收阻擋】

- **candidate_id 後續實驗**：Sol 使用固定索引返回有效來源及逐字引用，Python 還原來源；模型仍回 unknown，並未升格 verified。CAT 的離線授權回放維持 p0342 排除及 p0323 保留；擴充 Schema、語意備援及正式端到端尚未整合，BC-44 不關閉。[隔離紀錄](../../../../S3-simplified-mvp/experiments/hybrid-scope-extraction-2026-12-07/SCOPE-FLOW-V3.zh-TW.md)


- **按需辨識隔離回放**：保存的 Mini 輸出與 section_path 可經非對稱授權排除 p0342，並保留 p0323；但 Mini Schema 沒有範圍名稱欄位，尚未接入正式 Evaluator 或語意備援。Sol 按需測試將 accession 與原位置合併成不同的來源 ID，Validator 拒絕並保留 unknown。候選解法是固定索引由 Python 還原來源，但尚未驗證；維持未解決。[實驗](../../../../S3-simplified-mvp/experiments/hybrid-scope-extraction-2026-12-07/EVALUATOR-ON-DEMAND.zh-TW.md)

- **Hybrid Scope Extraction 與 Sol 對照（2026-12-07，隔離實驗）**：CAT 原文定義 MP&E 包含 Caterpillar 與子公司，但排除 Financial Products。Mini 四筆均錯判為合併範圍；Sol medium 四筆均判為非合併範圍。Sol 另有兩段引文不逐字一致，已由 Python 引文驗證拒絕。固定 p0342 回放中，兩種方法都未授權：Mini 因範圍不明，Sol 因範圍不符。這是候選與授權的局部測試，不是完整端到端驗收；Apple、Walmart 的定義候選不足，跨公司泛化未驗證。
- **改善方向與限制**：保留每份財報的 Scope Dictionary、定義原文與來源，先改善跨 HTML 格式的候選擷取；由 LLM 解讀範圍，Python 驗證 Schema、逐字引用與來源。模型分類仍需以原文或人工覆核確認，未確認不得升格為已驗證；引用錯誤須保留缺口，不能自動修正。現行授權機制的實際下游效果仍須回歸。Sol 的 CAT 單次結果屬可行方向，尚未證明普遍可靠，BC-44 維持驗收阻擋。
- **成本考量**：Scope Dictionary 預期每份財報建立一次，供所有查核題共用，不是每題重新建立。基於此，專案開發者認為 Sol 的成本仍有接受空間；本次三份財報 Mini 與 Sol 估算合計分別 USD 0.0296 與 USD 0.1055，僅供比較，實際每份成本仍隨候選數量、token、重試與費率而異，不代表實際帳單。 [實驗與 Sol 對照](../../../../S3-simplified-mvp/experiments/hybrid-scope-extraction-2026-12-07/SOL-AB.zh-TW.md)

CAT 固定題 Q_OCF_001 使用 p0323 的合併現金流下降敘述，同時使用 p0342（原位於 Machinery, Power & Energy）作為當期 OCF 上升解釋。Python 合併現金流正確，生成結果混用範圍且互相矛盾。需保留段落所屬範圍或驗證與題目一致，才可讓兩種證據各自支持正確的主張。此次只記錄新阻擋。 [重驗結果](../../../../S3-simplified-mvp/experiments/s3-final-acceptance-prep/RESULTS.zh-TW.md)

- **章節 Metadata 控制重測（2026-12-06）**：p0342 已取得 Item 7. MD&A、Liquidity and Capital Resources、Machinery, Power & Energy 路徑，Top 15 與原文保持一致。Mini 仍將 p0342、p0323 皆標 direct，B2 未觸發，回答仍同時引用合併下降和部門上升，BC-44 維持驗收阻擋。R1 指標及來源完全一致。2 次 Mini，估算 USD 0.00830025。 [實際重驗資料](../../../../S3-simplified-mvp/experiments/bc44-cat-scope-diagnosis/metadata-recheck.json)

- **Scope Alignment 提示隔離重測**：固定含 section_path 的 CAT Top 15，新增兩句後，p0342 與 p0323 仍均 direct 且獲授權，B2 未觸發，最終答案仍混用範圍。部門證據可保留，但部門控制組暴露合併 R1 數值被誤套。提示未採用，BC-44 維持驗收阻擋。 [控制重測](../../../../S3-simplified-mvp/experiments/bc44-scope-alignment/README.zh-TW.md)

- **Scope-aware Authorization 回歸**：CAT 定向即時重驗已由原表定義辨識 MP&E，p0342 排除、p0323 和合併 R1 保留，答案只引用合併資料。人工標示的虛構貢獻測試僅驗證授權及 partial。其他格式無法辨識時保留缺口，跨公司辨識待驗證。 [重驗](../../../../S3-simplified-mvp/experiments/bc44-cat-scope-diagnosis/SCOPE-AUTHORIZATION.zh-TW.md)

### BC-45｜Sol 混淆財務範圍與回答完整性【待解決】【非急迫】

- **問題**：KO 的文字屬合併財報，但只解釋部分科目與前期，Sol 將範圍標成 partial；IBM 的局部營收段落沒有明示對合併營收的貢獻，Sol 卻回 partial。兩者分別與本輪凍結預期 aligned、unknown 不同。
- **影響**：若把範圍分類直接當成能否授權，可能誤解資料或擴大局部貢獻。KO 的期間及會計口徑限制仍須獨立生效；IBM 沒有保存的 Mini，尚不能判定正式流程是否會誤授權。
- **現階段處理**：不接入此 Sol Scope Review；維持 Python 原有範圍、期間及 Accounting Basis 防護，無法確認時保留缺口。四筆可比較授權回放中 A、B 均未改善 Baseline 的一筆誤拒，保留後續評估，不反覆調整 Prompt。
- **驗證限制**：七組九筆、單次模型測試；分類 7/9 符合凍結預期，非完整 E2E 或跨公司準確率。[原文、輸出與回放](../../../../S3-simplified-mvp/experiments/lightweight-scope-review-prep/limited-scope-review-v2/RESULTS-v2.zh-TW.md)

### BC-46｜淨利息及其他項目被當成利息費用【PEP／KO 離線修正通過｜跨公司待驗證】【急迫】

- **2026-12-07 修正**：原表驗證新增保守利息費用列名檢查；PEP 兩期淨額被拒並顯示列名與原表錨點，兩項利息保障改為 unavailable，Q_INT 不再由該訊號選出。KO 原表為獨立利息費用的已核准案例仍通過。正式專案 155 項測試通過；其他合法列名可能仍需核對，跨公司尚未全面驗證。[修正與回歸](../../../../S3-simplified-mvp/experiments/mvp-cross-company-holdout-preflight/BC46-INTEREST-FIX.zh-TW.md)

- **問題與證據**：PepsiCo FY2024、FY2025 原表分別為 USD 919M、1,121M，科目名稱為「Net interest expense and other」；原表 iXBRL 將數字標為 `us-gaap:InterestExpense`。現行流程因 Concept 與數值通過匹配，作為 `interest_expense` 帶入利息保障倍數與惡化訊號。原財報指出該科目變化也受現金餘額利率與規模影響。[PepsiCo 原始 10-K](https://www.sec.gov/Archives/edgar/data/77476/000007747626000007/pep-20251227.htm)
- **影響**：單靠 Concept 與數值一致不足以證明原表的淨額及其他項目等於題目所需的利息費用；由此得到的 14.02× → 10.26× 和 Q_INT_001 觸發不得視為已驗證。這是潛在 Release Blocker；實際會計等價性與是否影響其他公司仍待人員核對。
- **現階段處理**：停止受影響的利息題及訊號驗收，保留原表來源與數據缺口；未修改映射、公式或模型。後續需核對利息費用定義與原表口徑，使用可重現的共通驗證防護，並覆蓋相同 Concept、不同 Label 的跨公司案例。
- **驗證狀態**：離線已重現原表標籤、iXBRL `f-111`／`f-112`、兩期數值與計算路徑；尚未完成修正、人工會計核准或跨公司驗證。[樣本外驗收準備](../../../../S3-simplified-mvp/experiments/mvp-cross-company-holdout-preflight/HOLDOUT-PREFLIGHT.zh-TW.md)

- **口徑確認**：原表說明該淨額的變化受現金餘額利率及規模影響，與未經調節的獨立利息費用不同。原 Concept／數值吻合不足以放行兩個利息保障訊號；修復與跨公司回歸仍未執行。[離線診斷](../../../../S3-simplified-mvp/experiments/mvp-cross-company-holdout-preflight/CONDITIONAL-ACCEPTANCE-DIAGNOSIS.zh-TW.md)

### BC-47｜被拒絕的證據未顯示在人工查核報告【Scope 階段離線修正通過｜其他過濾待檢查】【急迫】

- **2026-12-07 修正**：報告讀取 `scope_authorization` 的未授權項目，顯示原文、來源、章節及原因，並標示不可作為已支持結論；CAT、PEP、JNJ 保存案例離線重製通過，正式 pytest 159 passed。未變更 Final Answer 證據；被 Accounting Basis、Period 等更早關卡排除且未建立 Scope 記錄者仍待檢查。[修正紀錄](../../../../S3-simplified-mvp/experiments/mvp-cross-company-holdout-preflight/bc47-scope-review-report/BC47-REPORT-FIX.zh-TW.md)

- **跨公司再次出現**：PEP 營收五段、營業利益一段及 JNJ 現金流一段被記於題目 JSON 的 `scope_authorization`，但各自 Markdown 報告未列出原文與拒絕原因；未改正式程式，維持待解決。[結果](../../../../S3-simplified-mvp/experiments/mvp-cross-company-holdout-preflight/ACCEPTANCE-REPORT.zh-TW.md)

- **問題**：CAT 實際執行時，p0342 的原文、來源、章節與 `different_financial_scope` 拒絕原因保存在題目 JSON，但最終 Markdown 報告沒有列出該筆；只看報告的人無法直接了解被排除的資料。
- **影響與處理**：這筆證據沒有進入 Final Answer，授權防護在該次生效；但不符合報告中顯示待覆核事項的 Human Review 要求。本輪只記錄，不修改正式報告；後續應保留拒絕原因與可追溯原文並標示未獲授權，再用真實執行結果回歸。
- **驗證狀態**：已對同一次 `bc44-scope-e2e/Q_OCF_001.json` 與 `report.md` 核對，尚未修復。[診斷](../../../../S3-simplified-mvp/experiments/mvp-cross-company-holdout-preflight/CONDITIONAL-ACCEPTANCE-DIAGNOSIS.zh-TW.md)

### BC-48｜局部原因旁有合併字樣時可能被當成直接支持【特定反例離線修正｜泛化待驗證】【急迫】

- **2026-12-07 有限驗證與修正**：模擬段落經真實 Mini 提名 partial 後，原授權因合併字樣放行；真實 Final Answer 沒有直接把部門定價寫成合併成長原因，但 R2 已過早標為 partial。現有授權新增無映射局部範圍的保守檢查；保存 Mini 輸出重播後保留 unknown 缺口、無 Final payload，明示貢獻控制仍 partial。正式 pytest 167 passed；尚未證明任意公司／寫法均可靠。[驗證與修正](../../../../S3-simplified-mvp/experiments/mvp-cross-company-holdout-preflight/bc48-validation/BC48-VALIDATION.zh-TW.md)

- **問題**：模擬段落先說某區域營收因定價上升，再說合併營收也上升；現行 `authorization_role()` 因段落包含合併營收文字回 `direct`，但兩句未明示局部原因造成合併變化。
- **影響與處理**：此結果顯示單靠合併字樣不足以保證範圍和因果正確；本次是**模擬輸入並假設 Mini 提名 direct**，尚未證明真實公司發生錯誤授權。應保留人工覆核並調查共通防護；本輪依指示不改 Python、Prompt 或 Router。
- **驗證狀態**：已重現現行函式輸出，尚未做真實來源驗收或修復。[診斷](../../../../S3-simplified-mvp/experiments/mvp-cross-company-holdout-preflight/CONDITIONAL-ACCEPTANCE-DIAGNOSIS.zh-TW.md)

### BC-49｜同層財報章節錯誤繼承前一個部門【四公司離線通過｜其他格式待驗證】【急迫】

- **2026-12-07 修正**：現有 Parser 在可核對目錄錨點與縮排時使用來源層級，PEP `p0294` 與 `p0346` 不再繼承錯誤部門；CAT、Apple、JNJ 指定路徑不變，四家完整段落 ID／文字雜湊不變。PEP 共 484 筆路徑改變，尚未逐筆人工核對。9 筆保存授權決策離線角色不變，正式 pytest 173 passed；舊快取 metadata 不會自動更新。[修正紀錄](../../../../S3-simplified-mvp/experiments/mvp-cross-company-holdout-preflight/bc49-section-metadata/BC49-SECTION-FIX.zh-TW.md)

- **問題**：PEP 的 `IB Franchise` 和 `PBNA` 是分開事業群，但輸出的 `p0294` section_path 卻包含 `PBNA → IB Franchise`；合併現金流討論 `p0346` 也留下前一節 `EMEA`。
- **影響**：模型與授權可能收到錯誤範圍背景。本次 `p0346` 沒有被授權為原因，尚無證據顯示已產生錯誤主張，不可把潛在風險描述為已發生的錯誤授權。
- **最小處理**：先核對標題層級並修正同層／上層切換，保存原文與位置，再對其他財報、短標題及有效 partial 回歸；本輪按要求未修改正式 Parser。
- **驗證狀態**：已依 PEP 原始 SEC 10-K 與本次模型候選的 section_path 對照，跨公司及修復尚未完成。[結果](../../../../S3-simplified-mvp/experiments/mvp-cross-company-holdout-preflight/ACCEPTANCE-REPORT.zh-TW.md)
### BC-50｜Sol 確認合併餘額範圍後錯放因果證據【故障注入重現｜不整合】【急迫】

- **問題**：Caterpillar FY2025 10-K 的 MD&A p0322 並列局部正營業現金流與集團期末現金增加。隔離實驗只將保存 Mini 的 Partial 連結角色改成 Direct。真實 Sol 回 Aligned 並重複逐字摘錄，模擬 Override 放行為 Scope Direct。
- **影響**：Sol 確認餘額屬於合併口徑。原文仍缺少將局部活動連到合併現金增加的因果說明，這個範圍判斷無法支持因果主張。
- **處理與狀態**：現行正式 Python 維持拒絕。已停止測試，未生成 Final Answer。Mini Direct 為注入故障，錯誤授權發生於隔離實驗。[逐筆比較](../../../../S3-simplified-mvp/experiments/sol-scope-override-fault-injection/RESULTS.zh-TW.md)
- **結案決策**：不採用本方案。此案例作為架構決策證據，未進入正式流程的 Bug 修復清單。根因是把財務範圍相符當成足以支持因果主張。[架構決策](../../../../S3-simplified-mvp/experiments/final-answer-step5/SCOPE-DECISION.zh-TW.md)
### BC-51｜Sol 摘錄省略合併主詞，營業利益率有效證據被拒【已重現｜待人工覆核】

- **問題**：同一 Starbucks FY2025 p0273 仍入榜第 3，Sol 保持 Direct。Graph 實跑的摘錄從比較兩期營業利益率開始，省略前一句「Consolidated operating income」。現行 Scope 回 unconfirmed，原可回答的 Q_OPM_001 留下缺口。
- **根因與影響**：用同一個 Python Scope Gate 重播兩份逐字摘錄，營業利益率段落、候選與期間均相同。保留開頭的合併字樣即可得 Direct，縮短摘錄後被拒。本次未生成 OPM Final Answer，未出現錯誤因果主張。
- **處理**：保留正式 Scope 防護與已保存原文，依驗收限制完成紀錄並停止。未放寬授權、修改模型提示或重跑。[差分重播](../../../../S3-simplified-mvp/experiments/sbux-final-langgraph-e2e/claim-and-scope-review.json)
### BC-52｜Mini 把合併營收事實與區域原因合評為 Supported【P2｜待跨公司驗收】

- **實際**：Starbucks Graph E2E Q_REV_001 中，p0272 只述整體增幅，p0295、p0266 只述北美或美國原因。Mini 依序提名 Direct、Direct、Partial，整體 R2 升為 Supported。
- **預期**：整體變動事實與局部原因須分開。兩段未明示部分合併貢獻，該批候選的合併原因 R2 維持 Unsupported。已知合併原因 p0279 未進 Top 15。
- **根因及攔截**：保存理由顯示把沒有合併連結的局部原因使用在整體評估，但未確立是哪段提示造成。Python 三筆均回 unconfirmed_financial_scope，正式 R2 Unsupported，沒有 Final Answer。與 BC-34、44、48、50 共用範圍及證據支持風險，本案發生於 Mini 提名及整體聚合。
- **處理**：P2，等五家未見公司驗收再評估 Prompt，保留全部安全條件。[診斷紀錄](../../../../S3-simplified-mvp/experiments/q-rev-mini-support-diagnosis/RESULTS.zh-TW.md)
### BC-53｜MDLZ 主表沒有獨立流動科目段首，CA／CL 組成未取出【已修正｜已凍結，待正式 E2E】

- **2026-12-09 離線修正**：缺少專用段首時，以既有合併主表大標及唯一的流動小計界定連續組成。逐列驗證並勾稽後，MDLZ 兩道原表題通過。遇到不明分組、以 Total 開頭的中間小計、重複總計列、期間或單位錯配時，整段保留缺口。非流動科目主要靠組成加總須與小計一致來攔截。尚未重新凍結候選版或重跑 E2E。[離線紀錄](../../../../S3-simplified-mvp/experiments/bc53-current-subtotal-boundaries/RESULTS.zh-TW.md)

原始 E2E 中，第 90 表已定位，原表有 ASSETS／LIABILITIES 大標、流動組成及各自小計。當時程式須先找到 Current Assets／Current Liabilities 段首才能收集表列，因此兩題留缺口，原表總額仍可用於訊號。未發生錯誤授權。[MDLZ 驗收](../../../../S3-simplified-mvp/experiments/mdlz-holdout-e2e/RESULTS.zh-TW.md)

- **2026-12-09 複核修正**：區間內整列無文字且無數值標記才可略過。其他欄有分組文字時保留缺口。MDLZ 的兩題經 Question Graph 離線重播及 Composer 組裝均為 Answered。[複核結果](../../../../S3-simplified-mvp/experiments/bc53-current-subtotal-boundaries/RESULTS.zh-TW.md)

- **2026-12-09 凍結**：Claude 第二輪覆核通過，專案開發者同意以 runtime SHA-256 `db64f0fd…` 凍結。目前只有離線驗證，尚待正式 E2E。已知限制：
  - 以 Total 開頭的重複小計會讓整段改留缺口，不會被排除後再加總。
  - 非流動科目的攔截主要靠組成加總須與原表小計一致。
  - 表頭含不換行空白時，兩條路徑都可能留下缺口。
  
  以上限制只會造成缺口，不會錯誤納入。[凍結指紋](../../../../S3-simplified-mvp/experiments/bc53-current-subtotal-boundaries/reviewed-candidate-fingerprint.json)

### BC-54｜UNP 合併主表複合欄頭使 HTML 備援無法核對原表列【正式路徑不受影響｜列為 HTML 備援限制】

UNP FY2025 三張合併主表及 CA／CL 表頭均可定位。但單位與月日寫在同一格表頭，年份放在隔壁欄，現行適配辨識不出來，三張主表都沒有產出 HTML 備援列。缺少 Company Facts 時，CA／CL、營收、營業利益及 OCF 的結構化列都會留下缺口。[離線預檢](../../../../S3-simplified-mvp/experiments/unp-orcl-offline-preflight/RESULTS.zh-TW.md)

- **2026-12-09 補齊來源後重播**：以保存的 Company Facts 與 FY2024 10-K 重播正式前半段後，UNP 全部結構化列都與 Company Facts 核對通過，CA／CL 兩題 Pass，0 筆未解決。正式路徑不依賴這條 HTML 備援，因此不修改程式、不重新凍結。只有在 Company Facts 缺少某一列時才會再出現缺口，列為已知限制。

### BC-55｜ORCL 營收 Concept 與原表標記不同，兩期營收待人工核可【已修正｜已凍結於 ddeed15d…，待正式 E2E】

ORCL 的 Company Facts 以 `Revenues` 與 `RevenueFromContractWithCustomerExcludingAssessedTax` 揭露相同的兩期營收，現行匯入選用前者。原表合併損益表的「Total revenues」標記的是後者，因此匯入的營收未通過原表核對，被排除在訊號計算之外。

- **影響**：營業利益率惡化、淨利率惡化、營收與利益背離三項訊號變成 unavailable，ORCL 可計算訊號降為 7／13。依判準草案，這三項本來都不會觸發，所以自動選題不受影響，仍為 Q_CA_001、Q_CL_001。
- **系統行為**：同值反查已找到兩期正確候選（USD 52,961M、57,399M），錨點與判準草案一致，所有檢查都通過。候選標記為 `pending_approval`，未自動進入計算。這是既有的人工核可流程，沒有發生錯誤授權。
- **處理選項**：專案開發者可在正式 E2E 前核可這兩筆候選，以 `--concept-mappings` 帶入，程式不需修改；或接受三項訊號 unavailable，列為 MVP 限制。[前半段重播](../../../../S3-simplified-mvp/experiments/unp-orcl-offline-preflight/RESULTS.zh-TW.md)
- **2026-12-09 人工核可**：專案開發者核可兩筆候選，紀錄存於 `unp-orcl-offline-preflight/approvals/ORCL-concept-mappings.json`。
- **2026-12-09 通用修正**：`s3_concept_discovery.py` 新增營收同值等義 Concept 的自動採用，使用封閉白名單，要求唯一候選、兩個 Concept 在 Company Facts 同值，且不覆蓋人工決定。專案開發者決定採用並重新凍結。ORCL 不帶核可檔重播時，兩期營收自動採用，草案事實 12/12、訊號 5/5，選題不變。另以前半段 A/B 重播確認 UNP、MDLZ、SBUX、PEP 結果完全相同，完整 pytest 212 項通過。專案開發者同意以 `ddeed15d…` 凍結，取代 `db64f0fd…`，人工核可檔不再需要。[驗證紀錄](../../../../S3-simplified-mvp/experiments/bc55-equivalent-concepts/RESULTS.zh-TW.md)

### BC-56｜單一事業公司的 MD&A 未寫「consolidated」，正確證據被範圍授權拒絕【已修正｜已凍結於 ac22c780…，三家 E2E 已驗證】

- **現象**：在凍結版 `ddeed15d…` 的 UNP 正式 E2E 中，營業現金流題（Q_OCF_001）的正確段落 p0265 排在檢索第 2 名，Mini 也判為 supported，最後卻沒有回答。判準草案把這段標為 Direct。
- **原因**：`scripts/s3_scope.py` 的 `authorization_role` 只有在引文含「consolidated」、或章節標題是 consolidated 開頭時，才授權合併範圍。UNP 只有單一事業，MD&A 原文沒有這個字，所以被判為 `unconfirmed_financial_scope`。
- **影響**：至少 1 題敘事題被漏授權。沒有錯誤授權。修正要調整授權規則，因此需要重新凍結。[Scorecard](../../../../S3-simplified-mvp/experiments/three-company-frozen-e2e/SCORECARD.zh-TW.md)
- **2026-12-09 修正**：MD&A 中最深一層標題屬於封閉的公司層級清單、且引文沒有提到任何局部範圍時，才授權合併範圍。離線重播 8/8 改善，部門或地區反例 14/14 維持拒絕。SBUX 重錄後 Q_OCF_001、Q_INT_001 有了回答。三家 E2E 中 UNP Q_OCF_001 已有回答，MDLZ Q_REV_001 多了原因。[驗證](../../../../S3-simplified-mvp/experiments/bc56-company-level-scope/RESULTS.zh-TW.md) · [三家 E2E](../../../../S3-simplified-mvp/experiments/three-company-bc56-e2e/RESULTS.zh-TW.md)
- **2026-12-09 Known Limitation**：UNP Q_OCF_001 的抵銷因素 p0212 位於〈Executive Summary > 2025 Results〉，不在公司層級標題清單內，因此被拒絕，人工評分為 △。依專案開發者決定，保留為已知限制，不擴充清單。[診斷](../../../../S3-simplified-mvp/experiments/post-ac22c780-diagnosis/RESULTS.zh-TW.md)

### BC-57｜UNP 現金流量表沒有 ProfitLoss，調節起點找不到【已修正｜已凍結於 bb9bd377…，E2E 已驗證】

- **現象**：UNP Q_OCF_003 的調節起點只找 `us-gaap:ProfitLoss`，UNP 的現金流量表標記的是 `NetIncomeLoss`，所以回報 data_unavailable。
- **修正**：只有整張現金流量表都沒有 `ProfitLoss`、也沒有任何非控制權益的事實時，才改用 `NetIncomeLoss`；有非控制權益就拒絕。改用時記錄預期 Concept、實際使用的 Concept 和改用原因。
- **驗證**：6 項負面測試通過。最終 E2E 中 UNP 調節 10 列，7,138M → 9,290M，殘差 0，人工核准 ✓。KO、MDLZ、SBUX、PEP 結果不變，ORCL 仍是 Known Limitation。VZ（有非控制權益）的現金流訊號沒有觸發，所以 `ProfitLoss` 優先的規則沒有在 E2E 中測到。[結果](../../../../S3-simplified-mvp/experiments/bc57-netincome-start/RESULTS.zh-TW.md)

### BC-58｜因果引言後的原因段落沒有進入候選【已修正｜已凍結於 bb9bd377…，覆蓋效果有限】

- **現象**：MDLZ p0347 以「due to the following:」結尾，原因寫在 p0349–351，但這幾段沒有寫出「operating income」，檢索排名很低。
- **修正**：段落以封閉清單內的因果引言結尾時，在同一章節中補入後面最多 3 段，並附上 metadata。這些 metadata 不作為因果證據，也不參與範圍授權。
- **驗證**：12 項對抗測試通過，檢索層驗收通過。E2E 中 MDLZ 淨利、淨利率、營收題都沒有誤用擴充段落。但 Sol 不從位置推論因果，只有寫出「operating income」的 p0351 被授權，Q_OPI_001 人工核准為 △。依規則不放寬。[結果](../../../../S3-simplified-mvp/experiments/bc58-context-expansion/RESULTS.zh-TW.md)

### BC-59｜SHW 損益表未被辨識，營收與淨利無法取得【Held-out 發現｜本輪不修正】

- **現象**：最終 E2E 中，SHW 的 `statement_matches.income` 為空。營收的 Concept 和系統預設不同，淨利的原始事實也無法和原表核對，所以都被排除，相關訊號全部判為 unavailable。
- **影響**：判準預期的 Q_REV_001、Q_AR_001 都沒有入選。SHW 原本要測的部門範圍誤授權，在本輪完全沒有測到。系統沒有推算出任何數值，只是留下缺口。[E2E 結果](../../../../S3-simplified-mvp/experiments/final-e2e/RESULTS.zh-TW.md)
- **V1.1 補充（2026-12-12，狀態不變）**：離線重現出兩個原因：標題語序「Statements of Consolidated Income」不被接受；營收備援以字串比較金額（另立 [BC-69](#v11-diagnostic-set-發現2026-12-12)）。同類案例見 BC-70、BC-71。[審查](../../../../S3-simplified-mvp/V1.1-CROSS-COMPANY-ROBUSTNESS-REVIEW.zh-TW.md)
- **V1.2 補充（2026-12-26）**：備援讀取器能找到這張損益表。開啟後，營收和淨利兩期共 4 個數字通過引擎驗證；利息費用仍待核可（BC-39）。程式已接入，但**預設關閉**，也還沒有用新財報獨立驗證，所以這個案例還不算結案。[結果](../../../../S3-simplified-mvp/experiments/v1.2-layer1-integration/RESULTS.zh-TW.md)
- **V1.2 補充（2026-12-28）**：只開啟備援時，題目仍然選不到，因為營收又被 BC-69 丟掉。BC-69 在本機修正後，營收題和應收帳款題都會被選到，但還沒有實際回答過。[結果](../../../../S3-simplified-mvp/experiments/v1.2-bc69-revenue-amount/RESULTS.zh-TW.md)

### BC-60｜VZ 合併營收原因被範圍授權拒絕【Held-out 發現｜本輪不修正】

- **現象**：p0224「Consolidated operating revenues increased … primarily due to revenue increases in our Consumer segment, partially offset by … Business segment」，判準標為 Direct，檢索排第 15，Mini 也判為 direct。但 Python 以 `unconfirmed_financial_scope` 拒絕。
- **原因**：引文同時提到 segment，而且 VZ 10-K 的章節路徑沒有 Item 7，BC-56 的公司層級規則不會套用。
- **影響**：漏授權 1 次，VZ Q_REV_001 人工核准為 ✗。
- **V1.2 補充（2026-12-28）**：開啟第二次審查後，這段仍被拒絕，因為第二次審查只看規則已接受的段落。同類問題不只這一件：保存的回答中，有 10 段正確證據（含這一段，Claude 判讀，待確認；原本寫 12 段，其中 2 段用現在的章節標題已會被接受）因範圍無法確認而被拒絕。修改方案待審查。[方案](../../../../S3-simplified-mvp/experiments/v1.2-scope-review/PLAN.zh-TW.md)
- **付費測試（2026-12-28）**：讓第二個模型判斷範圍後，這一段 2 次都被接受，10 段中補回 9 段。但整個測試只通過 4 / 6 項條件，所以還沒有實作。[結果](../../../../S3-simplified-mvp/experiments/v1.2-scope-review-validation/RESULTS.zh-TW.md)
- **已在本機實作（2026-12-29，預設關閉）**：範圍無法確認的段落改由第二個模型寫出「原因解釋的是哪個指標」，程式再比對。用保存的答案重播，這一段 2 次都被採用。還沒有完整的付費執行。[結果](../../../../S3-simplified-mvp/experiments/v1.2-measure-check/RESULTS.zh-TW.md)

### BC-61｜VZ 淨利題混用歸母淨利與含非控制權益的合併淨利【Held-out 發現｜錯誤授權｜已修正｜凍結於 1c7a5f6b…，E2E 已驗證，評分待核准】

- **現象**：R1 已驗證的口徑是歸母淨利（17,506 → 17,174）。Sol 把 p0263 的「Consolidated Net Income」（含非控制權益）判為 direct，Python 以 `explicit_consolidated` 授權，答案沒有說明兩者口徑不同。
- **原因**：Python 的範圍授權只區分「合併或局部」，不比對歸母與含非控制權益這類會計口徑。
- **判定**：專案開發者核准改評 ✗。依方法論 v1.1 的釐清，計為 Held-out **錯誤授權 1 次**。[評分修改紀錄](../../../../S3-simplified-mvp/experiments/scoring-framework/SCORING-CHANGELOG.zh-TW.md)
- **2026-12-09 決定**：專案開發者不接受「只記錄、不修正」，將此列為凍結前最後一項必要修正。原始 Held-out 結果保留，修正後的 VZ 列為 Regression Case。[診斷與方案](../../../../S3-simplified-mvp/experiments/bc61-accounting-basis/PROPOSAL.zh-TW.md)
- **修正（`6064825`）**：在範圍授權之後加入 Python 口徑否決。讀取兩期損益表的 ProfitLoss、NetIncomeLoss 與 NCI；缺少 ProfitLoss 時保留 unknown。區分 `accounting_basis_mismatch` 與 `unconfirmed_accounting_basis`，只能否決。31 項測試通過；107 筆歷史紀錄重播，只有 VZ Q_NET_001 改變；完整回歸 277/277。
- **E2E（`1c7a5f6b`，Regression Case）**：VZ p0263 被拒絕，系統不作答，報告列出人工覆核事項。原始 Held-out 結果保留不變。[結果](../../../../S3-simplified-mvp/experiments/bc61-final-e2e/RESULTS.zh-TW.md)

### BC-62｜因果引言擴充段落被用於另一項指標【Development 發現｜錯誤授權｜已修正（`47d2864`，runtime `da2f8ed9`）】

- **現象**：在 `1c7a5f6b` 的 E2E 中，MDLZ Q_REV_001 這次只經過 Mini，沒有呼叫 Sol。BC-58 從 p0347「Operating income decreased … due to the following:」擴充進來的 p0349，被 Mini 標為 net_sales 的部分證據。Python 依章節標題「Consolidated Results of Operations」以 `explicit_consolidated` 授權。答案因此多了一條營業利益的解釋（「higher net pricing was more than offset by increased input costs…」）。
- **原因**：擴充段落的 metadata 記錄了觸發段落，但授權時沒有檢查擴充段落是否用於觸發引言所點名的指標。章節標題授權不分指標。
- **影響**：句子都在原文中（忠實 ✓），但不支持營收題（要求範圍 ✗）。`bb9bd377` 中沒有發生，屬於模型變異下才會出現的情形。專案開發者同意判為錯誤授權（方法論 v1.2）。
- **診斷**：
  - Mini 收到了完整的引言段落，仍然誤判。
  - Mini 的 `source_basis` 沒有營業利益這個值，標成 `net_sales` 後路由不會送 Sol。
  - 同一引言管轄的 p0350 在 18 筆紀錄中直接進入 Top 15，只限制擴充段落會被繞過。
  - 8 份財報只有 1 個引言。
- [診斷與方案比較](../../../../S3-simplified-mvp/experiments/bc62-metric-alignment/PROPOSAL.zh-TW.md)：推薦方案 A，由 Python 依文件結構否決。專案開發者核准方案 A。
- **修正**（`47d2864`）：`scripts/s3_metric_alignment.py`。只要段落落在因果引言管轄範圍內（與 BC-58 共用停止條件），不論它是 Top 15 還是擴充進來的，都比對引言點名的指標與題目指標。不符為 `financial_metric_mismatch`，無法辨識為 `unconfirmed_financial_metric`，報告列出人工覆核事項。只能否決。營業利益、營業利益率、調整後營業利益分開比對。
- **離線驗收**：新增測試涵蓋正向、反向、多指標、主題轉換、指標不明與只否決；126 筆保存紀錄重播只有 `1c7a5f6b` MDLZ Q_REV_001 的 p0349 改變；BC-58 重播不變；完整回歸 299/299。`final-answer-step5` 的 AAPL、CAT 兩筆早期紀錄沒有保存財報，無法重播，列為限制。
- **E2E（`da2f8ed9`，只跑 MDLZ）**：第 1 次因預留上限設定不足而中止（USD 0.0841，紀錄保留於 `bc62-mdlz-e2e`）；第 2 次完成（USD 0.0874，[結果](../../../../S3-simplified-mvp/experiments/bc62-mdlz-e2e-attempt2/RESULTS.zh-TW.md)）。Mini 沒有再提出 p0349，所以否決沒有在 E2E 觸發；p0351 對營業利益題仍被授權（正向路徑已在 E2E 確認）。
- **殘留限制**：Mini 的 `source_basis` 沒有營業利益選項，營收題標為 `net_sales` 時不送 Sol；改由 Python 否決攔下，不修改 schema 與路由。

## V1.0 凍結後發現（Post-Freeze）

本節記錄 V1.0 凍結（核心 runtime `382dd147`，應用範圍 `e28996c0836c`）之後才發現的 Bad Case。本節以上的 BC-24～BC-63 都是凍結前發現的，兩者分開記錄。本節的案例不改變已凍結的程式、Benchmark 或 Golden Case。

### BC-64｜XBRL 利息費用 Concept 對照：MSFT、NVDA 使用 InterestExpenseNonoperating【Post-Freeze｜Open｜Deferred to V1.1】

- **發現**：2026-12-10，MSFT、NVDA 加入 Cached Demo 時的免費篩選（[篩選紀錄](../../../../S3-simplified-mvp/productization/demo-msft-nvda/SCREENING.zh-TW.md)）。
- **影響的公司**：
  - MSFT FY2025、FY2026（10-K `0001193125-26-323660`）。
  - NVDA FY2025、FY2026（10-K `0001045810-26-000021`）。
  - 凍結前的同類案例：Coca-Cola（[BC-39](#bc-39財報有利息費用concept-名稱不同使兩個訊號無法計算待人工核可急迫)）。當時只為 Coca-Cola 的兩筆資料做了人工核可，其他公司不會自動沿用。
- **根本原因**：核心的指標對照把 `interest_expense` 固定對到 `InterestExpense`（`src/financial_analysis_agent/ingestion/sec.py`），沒有處理 `InterestExpenseNonoperating`。`interest_expense` 也沒有設定報表列名稱別名，所以依名稱比對與原表驗證兩道備援都找不到候選。
- **影響**：
  - 利息費用數字缺失（`missing: interest_expense`）。
  - `low_interest_coverage` 和 `interest_coverage_deterioration` 兩項訊號被標為 unavailable。
- **目前的處理**：維持 unavailable，不以未經驗證的數字代替。這次 MSFT、NVDA 的選題與 Demo 結果維持原樣。
- **潛在風險**：如果某家公司的利息保障倍數實際上正在惡化，又使用了未對照的 Concept，篩選就會漏掉觸發，該問的題目不會被選出。

- **V1.1 基準評估補充（2026-12-12，狀態不變）**：未看過的 MSI、WST、RCL、RTX、DVN、GIS 兩期利息費用同樣缺失（共 12 個值）；部分只列淨額，不能直接當利息費用。[結果](../../../../S3-simplified-mvp/experiments/v1.1-baseline/RESULTS.zh-TW.md)

**未來解法（V1.1）：受控的 XBRL Concept Mapping 機制**

1. 每個標準化財務指標可以有多個候選 XBRL Concept。
2. 建立核可過的替代 Concept 與報表列名稱別名。
3. 逐項驗證候選：會計定義、報導範圍、期間、單位、正負號，以及原始 iXBRL 揭露。
4. 候選有歧義或互相衝突時，拒絕採用，不自動選一個值。
5. 之後可考慮加入 LLM 輔助的 Concept 探索，以及人工核可後登記對照的流程。

**未來驗收條件**

- MSFT、NVDA、Coca-Cola 的利息費用都能正確取得並通過驗證。
- 現有已正確驗證的財務數字維持不變。
- 能區分利息費用總額（gross）與利息費用淨額（net）。
- 防止錯誤的 Concept 對照與錯誤觸發。
- 以凍結基準比較財務事實取得、準確度與篩選結果的差異。

### BC-65｜合併營收問題檢索到產品層級證據（MSFT FY2026，LinkedIn）【Post-Freeze｜Open｜Deferred｜Post-initial deployment】

2026-12-11 由專案開發者測試回報並登錄。本次只記錄，不修改程式。

**1. 測試背景**
- 公司：Microsoft；期間：FY2026 對比 FY2025。
- 來源：Form 10-K，Item 7，Reportable Segments。
- 問題：管理階層如何解釋本期營收變化？

**2. 實際檢索結果**

檢索到的段落是：LinkedIn 營收增加 20 億美元（11%），各業務線都有成長。這只描述 LinkedIn 一個產品的營收，不足以解釋公司整體的合併營收變化。

**3. 預期證據**

原始申報文件中，三個 reportable segment 都有營收變化與原因：

| Segment | 營收變化 | 主要原因 |
| --- | ---: | --- |
| Productivity and Business Processes | +$19.2bn | Microsoft 365、LinkedIn、Dynamics 成長 |
| Intelligent Cloud | +$31.5bn | Azure 與其他雲端服務成長 |
| More Personal Computing | −$597m | Xbox 與 Devices 下滑，部分被搜尋廣告成長抵銷 |

三個 segment 合計約 +$50.1bn。這個數字尚未與合併損益表獨立核對。

**4. 可能原因（初步假設，未確認，需要檢查 retrieval trace）**
- 查詢沒有充分區分合併、segment、產品三個層級的營收。
- Chunking 可能沒有保留文件階層與章節脈絡。
- Retrieval 或 rerank 可能偏好本身完整、又明確寫出營收變化的產品層級段落。
- 證據選擇可能沒有充分評估證據的涵蓋範圍是否足夠。

**5. 部署後的處理步驟**
1. 檢查完整的候選池與排序結果，判斷問題出在 retrieval、rerank 還是證據選擇。
2. 評估依層級改寫查詢，但要維持原問題的意圖與會計範圍。
3. 評估在 chunk 加上階層 metadata，例如 section、segment、parent ID。
4. 評估 parent-child retrieval，或擴充相鄰 chunk。
5. 加強證據充分性檢查，避免把產品層級證據當成合併營收變化的完整解釋。

先查出根本原因，再決定最小必要修正，避免過早改動架構。

**6. 驗收條件**
- 能正確區分合併、segment、產品層級的財務證據。
- 優先取得合併營收的解釋；如果文件中沒有，就取得足夠的 segment 層級證據。
- 不把 LinkedIn 的成長推論成公司整體營收成長的解釋。
- 在適當情況下，正確判定為 Partially Answered 或 Insufficient Evidence。
- 每一項財務敘述都有對應的來源引用。
- 解法能套用到其他公司、產業與會計科目，不寫死公司名稱、產品名稱或 passage ID。

**7. 狀態**
- 狀態：Open — Deferred。
- 處理時點：首次部署之後。
- 根本原因：待調查。
- 回歸測試：尚未建立。
- 實作：尚未開始。

## V1.1 Diagnostic Set 發現（2026-12-12）

BC-66～BC-74 來自[基準評估](../../../../S3-simplified-mvp/experiments/v1.1-baseline/RESULTS.zh-TW.md)的 10 家診斷公司；BC-75 來自[架構審查](../../../../S3-simplified-mvp/V1.1-CROSS-COMPANY-ROBUSTNESS-REVIEW.zh-TW.md)。引擎 `382dd147` 未修改。修正方案與驗收條件見[修正計畫](../../../../S3-simplified-mvp/V1.1-REMEDIATION-PLAN.zh-TW.md)。缺失個數是引擎輸出的缺口，尚未經人工核定。

### BC-66｜前期封面日期格式不支援，整家公司中止（NOC）【V1.1 Diagnostic｜已在本機修正，離線測試通過】

- **現象與原因**：NOC 前期 10-K 的 `dei:DocumentPeriodEndDate` 寫成 `12/31/2024`（格式 `ixt:date-month-day-year`），`fiscal_metadata.cover` 只接受三種格式。前期財年標籤未驗證，訊號篩選直接中止。
- **影響**：22 個值全部沒有輸出；中止前已有 14 列原表值通過驗證。
- **確認程度**：已確認。
- **相關案例**：BC-42（單一解析錯誤中止整家公司）、BC-63。
- **補充（2026-12-29）**：Hilton 的**本期**封面日期寫成 `12/31/2025`，`verified_rows.py` 同樣不接受這個格式，整家公司中止。[結果](../../../../S3-simplified-mvp/experiments/v1.2-three-company-test/RESULTS.zh-TW.md)
- **修正（2026-12-29，本機）**：封面日期接受「月/日/年」，解析報表的程式本身沒有改。讀出的日期仍然要和 SEC 登記的期末日相同；例如財報若把 4 月 3 日寫成 `03/04/2025`，會因日期不符而停止，不會用錯年度。NOC 由中止變成 18 個數字（沒有規則被觸發，所以 0 題），HLT 由中止變成 14 個數字、4 題。[結果](../../../../S3-simplified-mvp/experiments/v1.2-new-company-fixes/RESULTS.zh-TW.md)
- **還沒確認**：HLT 的前期封面沒有保存，重放時假設前期財年標籤正確。修正後沒有付費執行過。

### BC-67｜合併申報含兩個登記人，身分核對取到子公司（ED）【V1.1 Diagnostic｜Open｜未實作】

- **現象與原因**：Consolidated Edison 與 CECONY 合併申報，有兩個 `dei:EntityCentralIndexKey`。`verified_rows.run_company` 以字典保存封面欄位，後者覆蓋前者，得到子公司 CIK，判定身分不符。
- **影響**：22 個值全部沒有輸出。身分核對本身是必要控制，問題在選錯值。
- **確認程度**：已確認。
- **相關案例**：BC-68（同一道身分核對）。

### BC-68｜Company Facts 的 CIK 是字串，身分核對失敗（TKO）【V1.1 Diagnostic｜Open｜未實作】

- **現象與原因**：TKO 的 Company Facts 回傳 `"cik": "0001973266"`，程式以整數比較。
- **影響**：22 個值全部沒有輸出。
- **確認程度**：已確認。
- **相關案例**：BC-67、BC-69（同屬型別比較）。

### BC-69｜小數列印的百萬金額以字串比較，已驗證營收被丟棄（WST、GIS、SHW）【V1.1 Diagnostic｜已在本機分支修正｜未部署】

- **現象與原因**：`s3_concept_discovery.verified_revenue_fallback` 以字串比較原表值與 API 值，例如 `3074100000.0` 與 `3074100000`。
- **影響**：兩家兩期營收共 4 個值缺失；依賴營收的訊號無法計算。GIS 本期淨利轉虧，卻只選出流動性兩題。
- **確認程度**：已確認。
- **修正（2026-12-28）**：改成比較金額。23 份保存財報中，WST、GIS 和開啟備援的 SHW 補回營收，共 6 個數字，都和 SEC 原始檔相同；其他數字和題目都沒有改變。新選到的題目還沒有實際回答過。[結果](../../../../S3-simplified-mvp/experiments/v1.2-bc69-revenue-amount/RESULTS.zh-TW.md)
- **相關案例**：[BC-59](#bc-59shw-損益表未被辨識營收與淨利無法取得held-out-發現本輪不修正)。

### BC-70｜comprehensive earnings 標題且不列營業利益，損益表未定位（DVN）【V1.1 Diagnostic｜Open｜未實作】

- **現象與原因**：損益表標題為「consolidated statements of comprehensive earnings」，且沒有 `OperatingIncomeLoss`；標題樣式不接受。
- **影響**：營收、淨利兩期共 4 個值缺失。
- **確認程度**：已確認損益表未定位；標題是主因屬推論，未做反事實測試。
- **補充（2026-12-28）**：反事實測試已完成，原因確認，見 [BC-91](#bc-91devon-損益表讀不到淨利的口徑檢查因此失去作用v12-會計口徑open)。
- **相關案例**：BC-59。
- **V1.2 補充（2026-12-26）**：備援讀取器能找到這張損益表。開啟後，4 個缺少的數字全部通過引擎驗證。程式已接入，但**預設關閉**，也還沒有用新財報獨立驗證，所以這個案例還不算結案。[結果](../../../../S3-simplified-mvp/experiments/v1.2-layer1-integration/RESULTS.zh-TW.md)

### BC-71｜歸母淨利未用 NetIncomeLoss，損益表未定位（CF）【V1.1 Diagnostic｜Open｜未實作】

- **現象與原因**：CF 損益表使用 `ProfitLoss` 與 `NetIncomeLossAvailableToCommonStockholdersBasic`，主表辨識要求 `NetIncomeLoss`。
- **影響**：營收、營業利益、淨利、利息費用共 8 個值缺失；利息費用原本以 `InterestExpense` 正確標記。
- **確認程度**：已確認損益表未定位與概念組合；單一概念為主因屬推論。
- **相關案例**：BC-59、BC-57。
- **V1.2 補充（2026-12-26）**：備援讀取器能找到這張損益表。開啟後，8 個缺少的數字補回 6 個；淨利兩期需要另外的引擎規則，列在階段 1b。程式已接入，但**預設關閉**，也還沒有用新財報獨立驗證，所以這個案例還不算結案。[結果](../../../../S3-simplified-mvp/experiments/v1.2-layer1-integration/RESULTS.zh-TW.md)

### BC-72｜附註中的摘要表與資產負債表混淆（RTX）【V1.1 Diagnostic｜Open｜未實作】

- **現象與原因**：`find_statements` 找到兩個資產負債表候選：主表，以及合資企業附註的摘要表。候選不唯一即不採用。RCL 有同樣的雙候選（關聯公司摘要），靠標題備援取得。
- **影響**：RTX 應收、存貨、流動資產、流動負債兩期共 8 個值缺失。
- **確認程度**：已確認。
- **相關案例**：BC-53、BC-59。
- **V1.2 補充（2026-12-26）**：備援讀取器能從兩個候選中指出主表。開啟後，8 個缺少的數字補回 6 個；應收帳款仍缺。程式已接入，但**預設關閉**，也還沒有用新財報獨立驗證，所以這個案例還不算結案。[結果](../../../../S3-simplified-mvp/experiments/v1.2-layer1-integration/RESULTS.zh-TW.md)

### BC-73｜應收帳款以 ReceivablesNetCurrent 列報（RCL、CF、GIS、RTX）【V1.1 Diagnostic｜Open｜未實作】

- **現象與原因**：指標只對應 `AccountsReceivableNetCurrent`。`ReceivablesNetCurrent` 可能包含其他應收款，是否等同需要先定義。
- **影響**：應收帳款缺失，應收成長訊號無法計算。
- **確認程度**：Concept 差異已確認；是否等同尚未決定。
- **相關案例**：BC-55、BC-64。

### BC-74｜長期債務與租賃負債合併列示（RCL、GIS、RTX）【V1.1 Diagnostic｜Open｜未實作】

- **現象與原因**：原表使用 `LongTermDebtAndCapitalLeaseObligations`（及 Current），指標只接受 `LongTermDebtCurrent`／`Noncurrent`。是否等同需要先定義。
- **影響**：三家共 12 個值缺失。
- **確認程度**：Concept 差異已確認；口徑尚未決定。
- **相關案例**：BC-40、BC-28。

### BC-75｜部門敘述在公司層級章節下會被授權為全公司原因（SHW）【V1.1 Diagnostic｜Open｜未實作】

- **現象與原因**：V1.1 審查離線重放：「Net sales in the Paint Stores Group increased 3.2%…」以 `support=direct` 送入 `authorization_role`，回傳 `company_level_section`；`LOCAL_SCOPE_TERM` 不含 Group。
- **影響**：潛在錯誤授權。只確認授權規則行為，沒有測模型是否提名，也沒有端到端重現。
- **確認程度**：授權規則行為已確認。
- **V1.2 補充（2026-12-28）**：BC-69 修正後，開啟備援就會選到 SHW 的營收題，所以這個錯誤現在真的有機會發生。用保存的財報確認：「Performance Coatings Group 的營收大致持平」（p0262）仍會被當成全公司的說明。處理方式和 BC-60 寫在同一份方案，待審查。[方案](../../../../S3-simplified-mvp/experiments/v1.2-scope-review/PLAN.zh-TW.md)
- **付費測試（2026-12-28）**：加入反向檢查後，p0260 和 p0262 共 4 次都被拒絕。代價是 Starbucks 只談直營店營收的 p0280 也會被拒絕。還沒有實作。[結果](../../../../S3-simplified-mvp/experiments/v1.2-scope-review-validation/RESULTS.zh-TW.md)
- **已在本機實作（2026-12-29，預設關閉）**：模型寫出的指標是某個部門的營收時，不再採用。用保存的答案重播，p0260 和 p0262 都被拒絕，正確的 p0259 保留。如果模型把部門寫成全公司，程式只能擋下一部分。[結果](../../../../S3-simplified-mvp/experiments/v1.2-measure-check/RESULTS.zh-TW.md)
- **相關案例**：BC-56、BC-48、BC-59、BC-69。

## V1.2 檢索實驗發現（2026-12-14）

### BC-76｜MSI MD&A 以「Item 7:」（冒號）開頭，未被辨識為 Item 7，章節路徑錯誤【V1.2 Diagnostic｜Open｜未實作】

- **現象與原因**：
  - `run_s3_mvp.section_heading()` 只把 `^Item\s+\d+[A-Z]?\.`（句點）當成第一層標題。MSI 10-K 寫的是「Item 7: Management's Discussion and Analysis…」（冒號），所以沒有被認成 Item 7。
  - 結果是 MSI 的 MD&A 段落 p0245–p0478 掛在 `PART II > Item 6: [Reserved.]`，或掛在 `MCN`（一條產品線名稱）之下。例如 p0294 的路徑是 `['MCN', 'Net Sales']`。
  - Item 8 等其他標題也用冒號，同樣受影響。
- **影響（離線重放，引擎 `382dd147`，MSI 的 `filing_scope_definitions` 為空）**：
  - `company_level_section()` 要求 `section_path[0]` 含有「item 7」或「md a」，所以 MSI 的 MD&A 段落無法透過公司層級章節取得授權。
  - 把路徑第一層換成 `Item 7. MD&A` 做反事實重放：234 段中有 3 段的授權結果改變，從 `unconfirmed_financial_scope` 變成 `direct / company_level_section`。其中 **p0412 是營業現金流題凍結標註中的 Direct 證據**：「The increase in operating cash flows … 2024 to 2025 was primarily driven by higher earnings, net of non-cash charges」。另外兩段是 Results of Operations 表格的註腳。
  - 交付報告中，章節顯示會變成「MCN → Net Sales」，查核人員可能誤以為這是產品線層級的說明。
  - 如果日後的範圍定義把 `MCN` 收為子集名稱，`authorization_role` 會把 MSI 整個 MD&A 判為 `different_financial_scope`。目前沒有觸發。
  - BC-58 上下文擴充只比較相鄰段落的 `section_path` 是否相同，不受影響。檢索覆蓋率也不受影響。
- **確認程度**：
  - 解析行為與授權規則的反事實結果，都已離線確認。
  - 沒有端到端重現：V1.1 基準中，MSI 入選的是 Q_REV_001、Q_INV_001、Q_CA_002 和 Q_CL_002，沒有營業現金流題。
- **相關案例**：BC-49（章節繼承錯誤）、BC-56（公司層級章節授權）、BC-75。
- **來源**：[新公司驗證](../../../../S3-simplified-mvp/experiments/v1.2-retrieval-granularity/FRESH-RESULTS.zh-TW.md) 第 6 節。

## V1.2 端到端配對與授權重放發現（2026-12-16）

以下四件由 [配對端到端驗證](../../../../S3-simplified-mvp/experiments/v1.2-e2e-paired/RESULTS.zh-TW.md) 與 [離線 2×2 授權重放](../../../../S3-simplified-mvp/experiments/v1.2-authorization-replay/RESULTS.zh-TW.md) 發現。前三件是解析器的章節資料問題，與授權規則分開記錄；本輪不修改解析器。授權重放的結果與程式保留在 `v1.2-authorization-replay/`（commit `c9ba42b`），不因後續實驗覆寫。

### BC-77｜CF 每頁頂端重複的公司名稱被當成章節標題，覆蓋真正的合併標題【V1.2 Diagnostic｜Open｜未實作】

- **現象與原因**：
  - CF 10-K 每頁頂端重複印出「CF INDUSTRIES HOLDINGS, INC.」，解析器把它當成章節標題。
  - 結果是 MD&A 中「Consolidated Results of Operations」之下的段落，路徑變成 `['Item 7. MD&A', 'CF INDUSTRIES HOLDINGS, INC.']`。真正的粗體標題被覆蓋，斜體小標題「Net Sales」「Interest Expense」也沒有被辨識。
  - 受影響的證據：p0410（營收題，凍結標註為 Direct）、p0430（利息費用題）。
- **影響**：
  - 兩段都被拒絕為 `unconfirmed_financial_scope`，造成「授權偽陰性」棄答（A、F 兩組都是）。
  - **反事實重放已確認**（[章節反事實重放](../../../../S3-simplified-mvp/experiments/v1.2-section-counterfactual/RESULTS.zh-TW.md)）：路徑改為 `Consolidated Results of Operations > Net Sales／Interest Expense` 後，p0410、p0430 在 A、F 兩組都以 `direct／explicit_consolidated` 授權，沒有新增錯誤授權；CF p0548 的既有授權不變。
  - 候選語意授權只救回 p0430（有 Sol 輸出）；p0410 沒有 Sol 輸出，無法用語意授權補救。
- **確認程度**：解析器原因已確認：頁首是粗體全大寫，`section_heading()` 把它當成第二層標題。修正後的授權結果已以離線重放確認（使用保存的模型輸出）。
- **相關案例**：BC-49、BC-76。

### BC-78｜DVN MD&A 小節層級無法從格式判斷，原因小節與「Results of Operations」同層【V1.2 Diagnostic｜Open｜格式本身不提供層級】

- **現象與原因**：
  - DVN 的「Production Volumes」「Realized Prices」原本是「Results of Operations」之下的小節，但解析器把它們放在同一層。
  - 例如 p0287 的路徑是 `['Item 7. MD&A', 'Production Volumes']`，p0289 是 `['Item 7. MD&A', 'Realized Prices']`；前面的引言 p0286 則是 `['Item 7. MD&A', 'Results of Operations']`。
- **影響**：
  - 淨利題 p0287、p0289 被拒絕為 `unconfirmed_financial_scope`。
  - **修正層級不一定就能授權**：現行 `company_level_section` 只看最深一層標題，要求它完全符合公司層級標題。即使路徑改成 `[..., 'Results of Operations', 'Realized Prices']`，最深一層仍是「Realized Prices」。這是要在反事實重放中驗證的預測，不是已確認的結果。
  - 候選語意授權在 A1 救回 p0289、在 F1 救回 p0287（都是 partial）。
- **反事實重放的修正**（[章節反事實重放](../../../../S3-simplified-mvp/experiments/v1.2-section-counterfactual/RESULTS.zh-TW.md)）：「Results of Operations」和「Production Volumes」等小節的 HTML 標記完全相同（粗斜體 10pt），Item 7 也沒有目錄。單從格式無法判斷前者包含後者，所以這**不一定是解析器錯誤**，而是財報格式沒有提供層級。7 個候選段落標為無法判定，維持原路徑。要判斷這種層級需要讀內容，屬於語意問題。
- **確認程度**：拒絕結果已確認；格式層級已逐一核對 HTML。「earnings 指淨利」的判讀待開發者覆核。
- **相關案例**：BC-49（同類的章節繼承問題）、BC-56。

### BC-79｜RTX 流動性與現金流段落被放在 SEGMENT REVIEW 之下【V1.2 Diagnostic｜Open｜未實作】

- **現象與原因**：
  - RTX 的營業現金流段落 p0422、p0423 路徑是 `['Item 7. MD&A', 'SEGMENT REVIEW', 'Cash Flow - Operating Activities']`，實際上它們屬於流動性與財務狀況的章節。
  - 另外，2025 年的 Raytheon 說明被放在「2024 Compared with 2023」之下（同一類章節錯置，未影響本輪題目）。
- **影響**：
  - 兩段都被拒絕。p0422 的引文本身也含「segment」。
  - **修正路徑不一定就能授權**：「Cash Flow - Operating Activities」正規化後不完全符合 `COMPANY_LEVEL_HEADING`（規則只接受「cash flows?」或「operating activities」單獨出現）；p0422 也會被 `LOCAL_SCOPE_TERM` 擋下。這是要在反事實重放中驗證的預測。
  - 這兩段沒有 Sol 輸出，語意授權無法補救。
  - 「SEGMENT REVIEW」不是 iXBRL 分部成員，候選規則不會因此否決（注入測試已確認）。
- **根本原因（反事實重放時找到，[章節反事實重放](../../../../S3-simplified-mvp/experiments/v1.2-section-counterfactual/RESULTS.zh-TW.md)）**：標題和其後的表格放在同一個 `<div>` 中，而 `paragraphs()` 會跳過任何含表格的節點，所以這些標題完全沒有被看到：「LIQUIDITY AND FINANCIAL CONDITION」、分部名稱（Collins Aerospace、Pratt & Whitney、Raytheon），以及 RESULTS OF OPERATIONS 之下的小標題（Operating Profit、Interest Expense, Net、Net Income Attributable to Common Shareowners 等）。
- **反事實重放結果**：
  - p0422、p0423 在正確路徑下仍被拒絕，與預測相同（最深標題是「2025 Compared with 2024 Operating Activities」）。
  - **既有的正確授權 RTX p0311（利息費用）會丟失**：正確路徑的最深標題變成「Interest Expense, Net」，`company_level_section` 只看最深一層，因此不再接受。原本能授權，是因為解析器漏掉了小標題。
  - 所以這個問題**不能單獨修正解析器**，必須與 `company_level_section` 的祖先標題規則一起設計，同時保留分部標題之下不繼承的保護。
- **確認程度**：根本原因與授權結果已離線確認。
- **相關案例**：BC-49、BC-56、BC-72（同一份 RTX 財報的附註表格混淆）。

### BC-80｜沒有說明原因的引言句被現行規則授權為原因證據（RTX p0317，V1.1 H32 類型）【V1.2 Diagnostic｜Open｜未實作】

- **現象與原因**：
  - RTX p0317「Net income attributable to common shareowners for 2025 includes the following:」本身只是引言，要靠後面的列表才有內容。
  - 路徑是 `['Item 7. MD&A', 'RESULTS OF OPERATIONS']`，引文沒有地區或分部字詞，所以現行規則以 `company_level_section` 授權。
  - 授權重放的注入測試中，兩個模型都提名這一段；這不是候選語意授權造成的，候選規則根本不會參與。
- **影響**：
  - 潛在的過度授權：最終回答可能引用一句沒有實質原因的引言。是否實際造成錯誤回答，尚未以端到端確認。
  - 這與 V1.1 semantic shadow 的 H32 是同一類型，但 shadow 紀錄的格式與引擎不相容，無法直接重放 H32 本身。
- **與 BC-79 的關係**：在正確路徑 `RESULTS OF OPERATIONS > Net Income Attributable to Common Shareowners` 下，現行規則不再授權 p0317（規則層級確認，[章節反事實重放](../../../../S3-simplified-mvp/experiments/v1.2-section-counterfactual/RESULTS.zh-TW.md)）。這個過度授權其實是 BC-79 漏掉小標題造成的副作用。
- **確認程度**：授權規則行為已以注入確認；最終回答的影響未確認。
- **相關案例**：BC-58（因果引言後的原因段落）、BC-62（引言擴充段落被用於另一項指標）、BC-75。

### BC-81｜Company Facts 沒有資料時，「已驗證」只代表讀得一致（引擎原有行為）【V1.2 Diagnostic｜Open｜未實作】

- **現象與原因**：`verify_row` 在 SEC Company Facts 沒有該筆金額時，改用 HTML 解析結果核對。兩邊讀的是同一張表，所以只能證明金額讀得一致，不能證明選對了表。
- **如何發現**：驗收 V1.2 第 1 層備援時，故意在財報中加入一張金額不同的假報表，並拿掉 Company Facts。
- **影響**：
  - 引擎單獨執行時，69 次故障中有 1 次把錯誤金額標成 Verified（SHW 營收兩期）。
  - 備援的第一版會放大這個問題（7 次、53 列）。備援已修正：Company Facts 必須確認整張表，否則不使用備援。引擎原有的 1 次沒有修改。
  - 可能發生的時機：財報剛發布，還沒有進入 Company Facts。Company Facts 整個下載失敗時，自動選題會直接停止。
- **確認程度**：已用人為損壞的財報在 `run_company` 層級確認；沒有在真實財報中見過，也沒有端到端測試。
- **相關案例**：BC-59、BC-72。[結果](../../../../S3-simplified-mvp/experiments/v1.2-layer1-integration/RESULTS.zh-TW.md)

### BC-82｜四類報告直接沿用舊的授權決定，沒有用現行規則重新檢查【V1.2 第 3 層｜呈現缺陷｜已修正，待開發者確認】

- **現象**：
  - Verizon 淨利題顯示「有支持的說明」，引用的句子談的是 Consolidated Net Income（p0263）。
  - 已驗證的數字卻是「歸屬於 Verizon 的淨利」，兩者差了非控制權益。
- **原因**：
  - 這次執行是在 BC-61 修正之前做的。保存的授權決定停留在當天的規則，之後新增的檢查從來沒有套用到它。
  - 四類報告把保存的決定當成事實使用，沒有重新檢查。
- **影響範圍**：49 次保存的執行中，舊報告共使用 55 段說明。用現行規則重新檢查後：
  - 2 段會被拒絕：Verizon p0263（會計口徑不同，BC-61）、MDLZ p0349（屬於另一個指標的說明，BC-62）。
  - 6 段是更早的格式，現行規則無法確認範圍。
  - 2 段缺少前一年度的資料，無法重新檢查。
  - 771 個數字都沒有這個問題。
- **修正**：
  - 產生報告時，把保存的模型輸出交給引擎現在的授權函式重新判斷一次，不呼叫模型。
  - 只會降級，不會升級。不通過或無法重新檢查的段落移到第 4 區，並說明「原本用過、現行規則不接受」。
  - 沒有針對公司寫例外。原始紀錄沒有修改。
  - 報告檔會記錄規則檔案的版本。規則改變後，舊的報告檔不再使用。
- **哪一層的問題**：授權規則本身（第 2 層）在 BC-61、BC-62 已經修好。這次是呈現層（第 3 層）沒有套用。
- **確認程度**：已用離線重算確認，並加入回歸測試。舊版畫面（預設）仍會照原樣顯示當時的結果，這份展示資料有註明它包含 BC-61 的錯誤授權。
- **相關案例**：BC-61、BC-62。[結果](../../../../S3-simplified-mvp/experiments/v1.2-layer3-integration/RESULTS.zh-TW.md)

### BC-83｜只說明「變了多少」的句子被當成「為什麼變」【V1.2 第 2 層授權缺陷｜已實作，預設關閉｜待獨立驗證】

- **現象**：Starbucks 營收題引用「Total net revenues increased 3% to $37.2 billion…」（p0272），這只是重述變動，沒有原因。MDLZ 營收題的 p0343 也一樣。
- **原因**：
  - 這兩題只經過第一個模型（Mini）。它的 `role` 欄位表示「和問題有多相關」，不表示「有沒有說原因」。
  - Mini 自己在備註中寫了「沒有說明原因」，但那是自由文字，程式沒有使用，也不適合用關鍵字判斷。
  - 只有第二個模型（Sol）的 `support` 欄位有定義「單純的變動不算原因」，而 Sol 只在部分題目執行。
- **影響範圍**：45 段有保存範圍檢查的說明中，21 段沒有經過 Sol。依我的閱讀，8 段只重述變動，13 段真的有寫原因（待開發者確認）。
- **第 3 層的處理**：沒有 Sol 確認的段落，一律移到第 4 區，標示「原因未確認」，並完整顯示原文。代價是 13 段真正的原因也暫時不算有支持。
- **還沒解決**：現行引擎仍會授權這類句子，舊版報告也仍會這樣顯示。修正方式見[提案](../../../../S3-simplified-mvp/experiments/v1.2-layer3-integration/LAYER2-PROPOSAL.zh-TW.md)。
- **小型付費驗證**（2026-12-26，[結果](../../../../S3-simplified-mvp/experiments/v1.2-layer2-second-review/RESULTS.zh-TW.md)）：同樣的段落交給 Sol 確認後，只有變動的 9 次全部沒有授權，有原因的 15 次全部授權，每段 3 次判斷相同。只用了開發資料的 5 題。
- **修正**（2026-12-26，[結果](../../../../S3-simplified-mvp/experiments/v1.2-layer2-integration/RESULTS.zh-TW.md)）：開關 `S3_SECOND_REVIEW=on` 時，規則本來會只憑第一個模型就授權的段落，要先經過 Sol 確認。本來就會被規則拒絕的段落不會送出。預設關閉，所以預設的引擎仍有這個問題。
- **付費完整執行**（2026-12-27，[結果](../../../../S3-simplified-mvp/experiments/v1.2-sbux-second-review-live/RESULTS.zh-TW.md)）：Starbucks 開啟後，「成長 3%」沒有被授權，營業現金流的原因有保留。只有一家公司、一次執行。
- **確認程度**：授權行為已用現行引擎重算確認。
- **相關案例**：BC-80（同一類：沒有原因的引言句被授權）。

### BC-84｜說明的是相關但不同的指標，卻放在這一題之下【V1.2 第 2、3 層｜第 3 層已修正；判斷的穩定度 Open】

- **現象**：
  - Starbucks 營業利益題引用的句子（p0273），原因是在解釋「營業利益率」下降，不是營業利益。
  - RTX 利息費用題引用的句子（p0311）談的是「Interest expense, net」，扣除了利息收入。
- **原因**：Sol 已經把 Starbucks 那一段標為「部分」，理由也寫得很清楚，但呈現層沒有區分「只說了一部分」和「說的是另一個指標」。
- **修正**（只用保存的欄位，不用關鍵字）：同一段文字在同一次執行中，如果已被確認為另一個指標的完整說明，或財報上的行名不同，就移到第 4 區，標示「說明相關指標」。
- **還沒解決**：Sol 對同一段的判斷不穩定。Starbucks p0273 在 4 次執行中，3 次標為部分、1 次標為完整。標為完整的那一次（`bc56-company-level-scope` 的實驗紀錄，不在展示資料中）仍會顯示為有支持。
- **確認程度**：已用離線重算確認，並加入回歸測試。
- **相關案例**：BC-62、BC-83。[提案](../../../../S3-simplified-mvp/experiments/v1.2-layer3-integration/LAYER2-PROPOSAL.zh-TW.md)
- **補充（2026-12-28）**：測試範圍判斷時，p0273 在 2 次回答中有 1 次變成「不支持」（以前保存的 7 次不同回答都接受：6 次部分、1 次完整）。CF 營業利益的三段說明也是一次接受、一次不接受。次數太少，還不能排除是測試新增的欄位造成。[結果](../../../../S3-simplified-mvp/experiments/v1.2-scope-review-validation/RESULTS.zh-TW.md)
- **和 BC-88 不一致（2026-12-28）**：淨利率題已規定「只說明相關指標不夠」，營業利益題沒有，所以同一類證據得到相反的處理。模型其實已回答這段在說哪個指標，但程式沒有比對。專案開發者已確認 p0273 是相關證據，不是部分支持。[政策](../../../../S3-simplified-mvp/experiments/v1.2-evidence-standard/POLICY.zh-TW.md)、[重新評估](../../../../S3-simplified-mvp/experiments/v1.2-evidence-standard/REASSESSMENT.zh-TW.md)
- **小實驗（2026-12-28）**：在要求文字中定義「部分支持」，並請模型填寫「原因解釋的是哪個指標」。p0273 從 4 次都被採用變成 4 次都不採用，正確的說明沒有被誤拒。只有 3 家看過的公司，正式 Prompt 還沒有修改。[結果](../../../../S3-simplified-mvp/experiments/v1.2-prompt-clarity-test/RESULTS.zh-TW.md)
- **已在本機實作（2026-12-29，預設關閉）**：這段要求文字和名稱比對都已加入引擎，只給第二個模型。RTX p0311 和 Starbucks p0273 寫成別的指標時都會被拒絕。還沒有完整的付費執行。[結果](../../../../S3-simplified-mvp/experiments/v1.2-measure-check/RESULTS.zh-TW.md)

### BC-85｜「See block 4」指向空白的第 4 區【V1.2 第 3 層｜呈現缺陷｜已修正】

- **現象**：4 份樣本報告中，5 題共有 7 處寫「See block 4」，其中 4 題的第 4 區寫著「沒有待確認事項」。
- **原因**：表格遇到空白的年度時，直接寫死這句話，沒有檢查第 4 區是否真的有對應項目。這些題目（例如流動資產的組成）本來就沒有要求前一年的明細。
- **修正**：
  - 第 4 區的每個項目都有編號（4.1、4.2…），所有引用都寫出編號。
  - 空白的年度分成五種狀態：沒有要求、無法取得、未驗證、數字互相矛盾、等待確認。「沒有要求」不需要引用。
- **確認程度**：49 次執行的所有引用都已檢查，沒有指向空白的情況，並加入回歸測試。[結果](../../../../S3-simplified-mvp/experiments/v1.2-layer3-integration/RESULTS.zh-TW.md)

### BC-86｜檢查中途失敗，報告卻寫成「檢查過、沒有找到」【V1.2 第 3 層｜呈現缺陷｜已修正】

- **現象**：第二個模型沒有回應時，四類報告寫「系統檢查了 15 段，沒有確認到說明」。實際上檢查沒有完成，不知道有沒有說明。
- **原因**：報告只看有沒有搜尋到段落，沒有看這一題的檢查是否失敗。
- **影響**：不會顯示錯誤的說明，但會讓人以為已經查過。保存的正式執行沒有這種情況；只有「不准呼叫模型」的預檢紀錄會出現。開啟第二次審查後，呼叫變多，比較容易遇到。
- **修正**：改為顯示「沒有檢查：搜尋沒有執行或沒有完成」，第一個模型選中的段落標示「檢查沒有完成」。
- **確認程度**：已用模擬逾時的完整流程重播確認，並加入回歸測試。[結果](../../../../S3-simplified-mvp/experiments/v1.2-layer2-integration/RESULTS.zh-TW.md)

### BC-87｜「比前一年增加」的句子被當成只談前一年【V1.2 授權規則缺陷｜已實作，預設關閉｜待獨立驗證】

- **現象**：Starbucks 財報寫「Total net revenues increased $1 billion, or 3%, over fiscal 2024, primarily due to…」（p0279）。這是本年度營收成長的原因，但現行規則會把它排除。
- **原因**：規則（`prior_only_disclosure`）只看句子有沒有提到年份。提到前一年、沒有提到本年度，就認定只談前一年，沒有分辨前一年是不是「比較基準」。「compared to fiscal 2024」這種寫法也會被誤擋。
- **影響**：目前還沒有已知的損失，因為 p0279 本來就沒有被檢索到。保存的 62 個執行資料夾中，這條規則排除過 6 句，都真的只談前一年。檢索改善後，這個問題就會出現。
- **調查**（2026-12-27，[結果](../../../../S3-simplified-mvp/experiments/v1.2-period-role-check/RESULTS.zh-TW.md)）：依專案開發者的建議，先檢查現有輸出。Sol 有 `period_matches` 欄位，但系統沒有告訴它本年度是哪一年，所以 8 個談 2024 年的 RTX 引文中，7 個被判為相符。現在不能直接使用。
- **建議的方向**：把已驗證的本年度交給 Sol 判斷語意；Python 只檢查明確的年度衝突並做最後授權。不增加句型規則，不改輸出格式。
- **小型付費驗證**（2026-12-27，[結果](../../../../S3-simplified-mvp/experiments/v1.2-period-role-validation/RESULTS.zh-TW.md)）：Sol 的輸入加上年度後，Starbucks p0279 3 次都接受，4 段談 2024 年的 RTX 內容 12 次都拒絕，本年度的對照段落沒有受影響。只用了 7 題開發資料。
- **修正**（2026-12-27，[結果](../../../../S3-simplified-mvp/experiments/v1.2-period-retrieval-integration/RESULTS.zh-TW.md)）：`S3_SECOND_REVIEW=on` 時，Sol 的輸入會寫明年度；只提到前一年的句子要由 Sol 確認，Python 仍排除明確衝突。檢索問題用另一個開關 `S3_RETRIEVAL_F=on` 改善，p0279 排到第 4。兩個開關都預設關閉。
- **付費執行**（2026-12-27，[結果](../../../../S3-simplified-mvp/experiments/v1.2-sbux-year-and-retrieval-live/RESULTS.zh-TW.md)）：兩個開關都打開，Starbucks 營收題找到並使用 p0279，回答正確。只有一家公司、一次執行。
- **確認程度**：已用現行引擎的規則直接測試原文確認。[發現經過](../../../../S3-simplified-mvp/experiments/v1.2-sbux-second-review-live/RESULTS.zh-TW.md)
- **相關**：營收題漏掉 p0279 的檢索問題是先前已知的。

### BC-88｜把「營收增加」寫成管理階層對淨利率下降的解釋【V1.2 Diagnostic｜來源歸屬與最後回答的缺陷｜已在本機修正並通過一次付費執行，預設關閉】

- **現象**：Starbucks 付費執行中，淨利率題的回答寫「Management explained that fiscal 2025 net margin declined … because total net revenues increased 3%」。引用的段落（p0272、p0279）只談營收，沒有提到淨利率。
- **錯在哪裡**：
  1. **說錯來源**：營收是淨利率的分母，營收增加在計算上確實會讓淨利率下降。但這是計算得出的關係，管理階層沒有這樣說。
  2. **漏掉主因**：淨利率由 10.40% 降到 4.99%，共 −5.40 個百分點。淨利減少約占 −5.12，營收增加約占 −0.28（換一種計算順序是 −5.26 與 −0.14）。回答只寫了營收。
- **怎麼發生的**：題庫對這一題的要求是「淨利率或它的計算項目」，所以 Sol 對營收段落回答「部分支持」，並註明「不能說明淨利率如何改變」。之後的步驟只留下「部分支持」，沒有分清楚這是「計算項目的資訊」還是「對淨利率的說明」，最後的模型就把它寫成管理階層的因果說明。
- **沒有攔下來的地方**：自動檢查只看引用和數字，看不出說明的是哪一個指標。四類報告也把 p0272 列為淨利率的部分說明。
- **影響**：使用者會以為管理階層說過這句話，也會以為營收是主要原因。保存的 12 次舊執行中，這一題從來沒有授權過段落，所以以前沒有發現。
- **與 BC-87 修正、檢索方式 F 的關係**：要求的文字和送審路徑都是舊的，關掉年度判斷也會發生。但候選段落改變後，第一個模型的判斷也變了，這一題才送到 Sol。一次執行無法分辨是候選改變，還是模型本來就會變動。
- **建議的方向**：保留營收段落，但分成三類：計算上的影響（Python）、管理階層對相關數字的說明、管理階層對淨利率的直接說明。只有第三類可以寫成「管理階層解釋淨利率」。[修正方案](../../../../S3-simplified-mvp/experiments/v1.2-net-margin-attribution/PLAN.zh-TW.md)。
- **目前進度（2026-12-27）**：
  1. 四類報告已分開這三類內容，Starbucks 的錯誤說法不再顯示為淨利率的說明（[結果](../../../../S3-simplified-mvp/experiments/v1.2-net-margin-report/RESULTS.zh-TW.md)）。原本格式的報告仍會顯示錯誤的句子。
  2. 新的要求文字已通過付費驗證：舊文字 3 次都出錯，新文字 0 次；自編的真正說明 6 次都接受（[結果](../../../../S3-simplified-mvp/experiments/v1.2-net-margin-attribution/RESULTS.zh-TW.md)）。
  3. 引擎已在本機使用新文字，只有 `S3_SECOND_REVIEW=on` 時生效，預設關閉。離線重播 Starbucks 的完整流程，兩種報告都不再出現錯誤的句子，其他 10 題不變（[結果](../../../../S3-simplified-mvp/experiments/v1.2-net-margin-requirement/RESULTS.zh-TW.md)）。開關關閉時，錯誤仍可能發生。
  4. 用新文字做了一次完整的付費執行：淨利率題回答「證據不足」，沒有錯誤的句子；其他題目沒有變差（[結果](../../../../S3-simplified-mvp/experiments/v1.2-sbux-net-margin-live/RESULTS.zh-TW.md)）。只有一家公司、一次執行，也還沒有真實的正面例子。
- **不是偶然**：同樣的輸入再問 Sol 3 次，每次都出現相同的錯誤。
- **更正（2026-12-27）**：最初的紀錄認為「營收增加不是淨利率下降的原因」，並建議不再接受營收段落。專案開發者指出營收改變在計算上確實是原因之一，所以改為上面的說法。
- **確認程度**：已用保存的紀錄逐步追查，拆分的數字由 Python 計算。[結果](../../../../S3-simplified-mvp/experiments/v1.2-sbux-year-and-retrieval-live/RESULTS.zh-TW.md)
- **相關**：BC-83（把變動當成原因）、BC-84（說明的是相關但不同的指標）。

### BC-89｜同一段話，模型對「期間是否相符」和「有沒有說明變動」的判斷前後不一【V1.2 授權判斷的穩定度｜Open】

- **現象**：Devon 財報寫「We generated $6.7 billion of operating cash flow in 2025, demonstrating resilience despite lower oil prices through higher production volumes and lower taxes」（p0281）。同樣的輸入問第二個模型兩次，理由幾乎相同，結論卻相反：

| 次數 | 期間是否相符 | 支持程度 | 新方案的結果 |
|---|---|---|---|
| 1 | 否 | 部分 | 拒絕 |
| 2 | 是 | 部分 | 接受 |

- **為什麼難判斷**：
  1. **期間**：句子說的是 2025 年，但沒有寫明和 2024 年比較。模型兩次都指出這一點，卻一次當成不相符、一次當成相符。
  2. **因果**：句子提到油價、產量和稅負，但沒有說現金流增加或減少，也沒有寫金額。
- **真正的缺口**：判準要求說明「本期相對比較期的變動」，但沒有規定「有寫原因、沒有寫明比較」時怎麼處理。模型只能自己猜。
- **影響**：目前沒有錯誤顯示，因為這一段會先被範圍規則拒絕。如果之後放寬範圍判斷（BC-60），它就有時會被接受。這也是付費測試 S2 沒有通過的原因。
- **不只一家公司**：Union Pacific p0212 也沒有寫明和前一年比較，但模型兩次都回答「不相符」。同類句子得到不同的處理。
- **建議的方向**：先由專案開發者決定這類句子算哪一類，再把標準寫清楚。不為單一公司或單一句子增加規則。
- **人工判斷（2026-12-28）**：D，證據不足，保留為背景資訊。所以拒絕是正確的，接受是錯誤的。
- **確認程度**：已用保存的兩次付費回答確認，尚未修正。[案例](../../../../S3-simplified-mvp/experiments/v1.2-evidence-standard/CASES.zh-TW.md)、[測試結果](../../../../S3-simplified-mvp/experiments/v1.2-scope-review-validation/RESULTS.zh-TW.md)
- **相關**：BC-84（判斷的穩定度）、BC-87（期間）、BC-60（範圍）。

### BC-90｜「題目問哪個指標」由模型自己填，程式只比對字面【V1.2 授權判斷｜Open】

- **現象**：第二個模型要填兩個欄位：題目問哪個指標（`target_basis`）、這段在說哪個指標（`basis`）。程式只檢查兩者的文字是否相同。但題目的指標也是模型自由填寫的，所以兩邊一起填錯時，仍然會通過。

| 題目 | 模型填的「題目指標」 | 問題 |
|---|---|---|
| Starbucks 淨利率 | `consolidated` | 這是範圍，不是指標。兩段營收說明因此看起來相同 |
| Devon 淨利 | 扣除非控制權益之前的淨利 | 題目要的是歸屬母公司的淨利（2,642，不是 2,681 百萬美元） |
| RTX 利息費用 | 利息費用淨額 | 題目問的是利息費用 |

- **根因**：題目的目標指標是已知事實，應該由程式固定，不該讓模型決定。
- **影響範圍**：正式引擎的語意確認（`semantic_gate`）和四類報告的「相關指標」判斷，都使用這種字面比對。
- **建議修正**：由題目固定目標指標，再把模型寫的短名稱分成相同、不同、看不懂；看不懂的不授權。離線重放中，錯誤授權從 4 段降為 2 段，沒有流失現在正確的授權。
- **專案開發者決定（2026-12-28）**：Devon p0287、p0289 和 RTX p0311 都是 C，不能作為直接說明。RTX 財報附註也證明兩個數字不同：利息費用 1,970→1,835，淨額 1,862→1,749 百萬美元。
- **下一步**：驗證方案已寫好，等待標記和核准。[計畫](../../../../S3-simplified-mvp/experiments/v1.2-basis-validation/PLAN.zh-TW.md)
- **已在本機實作（2026-12-29，預設關閉）**：題目的指標由程式固定，看不懂的名稱一律拒絕。46 份保存的答案中，錯誤授權 4 段降為 2 段，沒有流失正確的授權。[結果](../../../../S3-simplified-mvp/experiments/v1.2-measure-check/RESULTS.zh-TW.md)
- **確認程度**：已用保存的回答確認，還沒有用新題目驗證。[重新評估](../../../../S3-simplified-mvp/experiments/v1.2-evidence-standard/REASSESSMENT.zh-TW.md)
- **相關**：BC-61（會計口徑）、BC-84、BC-88。

### BC-91｜Devon 損益表讀不到，淨利的口徑檢查因此失去作用【V1.2 會計口徑｜Open】

- **現象**：題目問歸屬母公司的淨利。程式要先讀損益表，才知道公司有沒有非控制權益。Devon 的損益表讀不到，結果是「無法確認」。

| 百萬美元 | 2024 | 2025 | 變動 |
|---|---|---|---|
| 扣除非控制權益之前（原文說明的） | 2,942 | 2,681 | −261 |
| 非控制權益 | 51 | 39 | −12 |
| 歸屬母公司（題目問的） | 2,891 | 2,642 | −249 |

- **為什麼沒有擋下**：口徑檢查只處理寫出「net income」或「net earnings」的句子。Devon 的 p0287、p0289 只寫「earnings」，所以檢查沒有啟動，也沒有任何警告。
- **為什麼讀不到**：定位規則接受兩種損益表：有「營業利益」這一列，或標題是一般的損益表名稱。Devon 兩者都不符合，標題是「CONSOLIDATED STATEMENTS OF COMPREHENSIVE EARNINGS」。

| 離線測試（只改記憶體中的副本） | 結果 |
|---|---|
| 原始財報 | 讀不到 |
| 只改標題 | 讀得到 |
| 只補「營業利益」這一列 | 讀得到 |
| 開啟備援讀取器 | 讀得到，三個數字都正確，並判定「兩種淨利不同」 |

- **影響**：如果之後放寬範圍判斷，Devon 的兩段說明會被當成淨利的直接說明，但金額和變動都不是題目問的數字。目前因為範圍規則先拒絕，還沒有顯示出來。
- **原則**：無法完成口徑檢查，不等於口徑一致。
- **處理**：依專案開發者決定，這個階段不修改解析器。新的名稱比對會把這種情況標成「無法確認」並拒絕，即使模型自己寫「歸屬母公司」也一樣；目前只在實驗程式中。長期做法是驗證並開啟備援讀取器。
- **確認程度**：原因已用離線測試確認，尚未修正。
- **相關**：[BC-70](#bc-70comprehensive-earnings-標題且不列營業利益損益表未定位dvnv11-diagnosticopen未實作)（同一張表，影響的是營收和淨利數字）、BC-61（口徑檢查）、BC-90。

### BC-92｜利息費用的定義在程式、題目和標籤之間不一致【V1.2 會計口徑｜定義已決定，名稱比對和標籤已更正；列名字序 Open】

- **現象**：同樣是「利息費用」，三個地方的定義不同。

| 地方 | 已扣除資本化利息的數字算不算利息費用 |
|---|---|
| 正式程式（BC-46 核准的規則） | 算 |
| 新的名稱比對（實驗程式） | 不算，名稱有「net」就拒絕 |
| 標記文件的目標說明 | 不算 |

- **例子一，West**：損益表的「Interest expense」是 9.0 → 3.0，管理階層用「Interest expense, net」說明同一個數字。數字相同，卻會因為名稱被拒絕。如果改用扣除之前的總額，數字是 14.8 → 16.2，方向相反。
- **例子二，Royal Caribbean**：列名是「Interest expense, net of interest capitalized」。正式程式的列名檢查接受「net of capitalized interest」，但不接受這種字序。
- **例子三，PepsiCo**：列名是「Net interest expense and other」，混入利息收入和其他項目。SEC 標籤卻是利息費用。正式程式會拒絕，這是正確的；驗證題目直接用了這個數字，題目和數據因此不一致。
- **原因**：損益表的利息費用通常已經扣除資本化利息。撰寫標記文件和名稱比對時，把它和「扣除利息收入」混在一起。這不是第二個模型的錯誤。
- **影響**：目前只影響還沒執行的驗證，線上版本的答案沒有因此出錯。West 和 Royal Caribbean 在線上更早就停下：它們的 SEC 標籤還沒有對照（BC-64），取不到利息數字。之後修正 BC-64 時，Royal Caribbean 的字序問題才會顯示出來。
- **處理**：先由專案開發者決定定義。同意沿用 BC-46 的話，標籤和名稱比對會在凍結前一起更正；正式程式的字序問題另外處理。
- **專案開發者決定（2026-12-29）**：沿用 BC-46，損益表的利息費用包含已扣除資本化利息的數字。第 58、61 段改為 A，名稱比對也已更正。[結果](../../../../S3-simplified-mvp/experiments/v1.2-measure-check/RESULTS.zh-TW.md)
- **還沒解決**：正式程式的列名檢查仍不接受「net of interest capitalized」的字序。另外，模型如果把 West 的說明寫成「interest expense, net」，名稱比對仍會拒絕，因為單看名稱分不出扣除的是資本化利息還是利息收入。
- **確認程度**：三家公司的列名、數字和程式的判斷都已離線確認。
- **資料**：[標籤核對結果](../../../../S3-simplified-mvp/experiments/v1.2-basis-validation/LABEL-REVIEW.zh-TW.md)
- **相關**：BC-46（淨利息被當成利息費用）、BC-64（利息費用的 SEC 標籤）、BC-90。

### BC-93｜解釋營業利益率的段落，被用來回答營業利益的金額（3M）【V1.2 授權判斷｜專案開發者判定為 B，不是錯誤】

- **現象**：題目問 3M 的營業利益（4,822 → 4,629 百萬美元）為什麼變動。系統採用 p0202，說明重大訴訟費用增加是原因之一。這一段的主詞其實是營業利益**率**。
- **原文**：「GAAP operating **margins** were affected by the YoY impact of special items. These primarily included an increase in net costs for significant litigation **impacting operating income** …」
- **原因**：第二個模型從句子中間開始引用，引文裡沒有「營業利益率」，只剩「impacting operating income」。它把指標叫做「consolidated operating income」，名稱比對因此通過。它同時拒絕了只談營業利益率的 p0203，所以不是沒看懂差別，而是對這一句有不同的判斷。
- **判斷有兩面**：依「比率和金額不能互換」的標準算錯，執行前鎖定的答案也這樣寫。但原文確實寫明這筆費用影響營業利益，方向也一致。
- **影響**：3 家公司測試的上線條件 3 沒有通過，版本沒有上線。
- **專案開發者判定（2026-12-29，執行後）**：**B，部分支持**。這一段雖然主要談營業利益率，但明確寫出訴訟成本增加影響營業利益，而且有年度比較的背景。Starbucks p0273（BC-84）不同，它的原因只歸屬營業利益率。
  - 可以說：訴訟相關淨成本增加對營業利益造成不利影響，部分被保險理賠增加抵銷。
  - 不可以說：這是營業利益下降的**主要**原因。系統的回答寫「原因之一，只涵蓋一部分」，在允許範圍內。
- **之後查到的佐證（Claude）**：這串字在年報中也是一個項目名稱（p0806、p0210）。MD&A 的特殊項目表列出它在全公司營業利益中的淨成本是 81 → 541 百萬美元，方向一致。
- **處理**：不為這個案例增加限制規則。原始測試結果（5 項通過 4 項）保留不變。
- **確認程度**：付費執行一次，原文和模型回答都已核對。[結果](../../../../S3-simplified-mvp/experiments/v1.2-three-company-test/RESULTS.zh-TW.md)
- **相關**：BC-84（Starbucks p0273，同一類問題）、BC-90。

### BC-94｜程式的說明文字和名稱比對不一致，擋下正確的利息說明（Martin Marietta）【V1.2 授權判斷｜已在本機修正，離線測試通過】

- **現象**：財報寫明利息費用增加是因為 2024 年 11 月發行 15 億美元債券。第二個模型判斷「直接說明」，系統卻沒有採用。
- **原因**：給第二個模型的說明寫「interest expense as reported in the **income statement**」。它照著把指標叫做 `income_statement_interest_expense`。名稱比對不認得「income statement」，依規則判為無法確認，因此拒絕。說明和比對程式都是 Claude 在 2026-12-29 寫的。
- **影響**：正確說明被漏掉，沒有產生錯誤答案。
- **為什麼沒有先發現**：這段說明文字是付費小實驗之後才改的，離線測試只使用舊的模型回答，裡面沒有這個名稱。
- **其他指標也有同樣問題**：存貨和應收帳款的說明用了「balance」，營業利益用了「amount」，兩個利潤率用了「ratio」。模型如果照著寫，也會被拒絕。
- **修正（2026-12-29，本機）**：比對程式現在認得「程式自己用來說明指標的字」。說明文字沒有改，所以模型收到的內容不變。新的測試會把每一句說明文字讀回比對程式，之後兩邊不一致就會失敗。[結果](../../../../S3-simplified-mvp/experiments/v1.2-bc94-wording/RESULTS.zh-TW.md)
- **還沒確認**：修正後沒有付費執行過，最後的回答文字還沒有產生。
- **確認程度**：已直接執行比對程式確認。其他寫法（`interest_expense`、`consolidated_interest_expense`）都會通過。
- **資料**：[結果](../../../../S3-simplified-mvp/experiments/v1.2-three-company-test/RESULTS.zh-TW.md)
- **相關**：BC-90、BC-92。

### BC-95｜兩個營收標籤的金額不同，營收沒有採用，大部分題目消失（Hasbro）【V1.2 取數｜已在本機修正，離線測試通過】

- **現象**：損益表的「Net revenues」是 4,701.3 和 4,135.5 百萬美元，程式也有讀到並驗證。但營收沒有進入選題用的數字，營業利益率、淨利率等需要營收的警訊無法計算，系統只剩 2 題，而且都不詢問原因。
- **原因**：SEC 資料中有兩個營收標籤。`Revenues` 是 5,365.9 和 4,745.9，來自部門附註的表格，包含部門之間的內部銷售（2025 年是 664.6）；`RevenueFromContractWithCustomerExcludingAssessedTax` 才是損益表的數字。系統先取 `Revenues`，和損益表核對不符，就不採用。
- **影響**：沒有錯誤的數字，但使用者幾乎得不到分析。
- **修正（2026-12-29，本機）**：SEC 匯入的營收和損益表不符時，改用損益表上已驗證的營收總額。條件全部符合才採用：兩年都有、匯入的標籤不在這張損益表上、同一張表同一年沒有更大的金額、沒有人工決定過。任何一項不符就和以前一樣不採用。報告會記錄原本的金額和改用的理由。Hasbro 由 17 個數字、2 題變成 19 個數字、7 題。[結果](../../../../S3-simplified-mvp/experiments/v1.2-new-company-fixes/RESULTS.zh-TW.md)
- **已知限制**：費用總額大於營收的公司（營業虧損）不會套用這個修正，營收仍然留白。這是刻意的保守做法。
- **確認程度**：已核對 SEC 資料和財報表格。
- **資料**：[結果](../../../../S3-simplified-mvp/experiments/v1.2-three-company-test/RESULTS.zh-TW.md)
- **相關**：Oracle 的同類問題（當時兩個標籤的金額相同，已有自動處理；這次金額不同）。

### BC-96｜下載 SEC 資料逾時，整家公司無法分析（Synopsys）【V1.2 下載｜已在本機修正，只用模擬的錯誤測試過】

- **現象**：財報原文在 0.6 秒內下載完成，SEC 的公司資料（Company Facts）約 41 秒後逾時。程式仍繼續讀財報，最後停在「Company Facts unavailable for signal screening」。
- **影響**：使用者看到的是「無法準備這份財報」，看不出只是暫時的網路問題，再試一次可能就會成功。
- **修正（2026-12-29，本機）**：逾時、斷線和暫時性的錯誤最多試 3 次，間隔 2 秒和 5 秒；找不到檔案之類的永久錯誤不重試。仍然失敗就立刻停止，畫面寫明是 SEC 網站沒有回應、可以稍後再試。[結果](../../../../S3-simplified-mvp/experiments/v1.2-new-company-fixes/RESULTS.zh-TW.md)
- **確認程度**：下載紀錄顯示逾時。修正只用模擬的錯誤測試過，**沒有遇過真正的 SEC 逾時**，也沒有重新下載 Synopsys，所以「再試就會成功」還沒有確認。
- **資料**：[結果](../../../../S3-simplified-mvp/experiments/v1.2-three-company-test/RESULTS.zh-TW.md)

### BC-97｜只說明金額「包含什麼」，被當成年度變動的原因（Martin Marietta）【V1.2 授權判斷｜Open — Known Limitation】

- **現象**：題目問營業利益（2,479 → 1,437 百萬美元）為什麼變動。系統採用 p0473，並回答「管理階層因此把出售利益列為 2024 年較高的原因之一」。
- **原文**：「Consolidated earnings from operations were $1.4 billion, $2.5 billion, $1.3 billion in 2025, 2024 and 2023, respectively. The 2024 amount **included** a $1.3 billion pretax gain on the Divestiture.」
- **專案開發者判定（2026-12-29）**：**C，相關證據**。原文只說明 2024 年的金額包含出售利益，沒有說這是 2025 年下降的原因。這個推論在財務上合理，但不是管理階層寫的。和 Royal Caribbean 第 75 段的原則相同：金額組成不等於年度變動原因。
  - 可以：呈現「2024 年營業利益包含 13 億美元出售利益」，當作相關背景。
  - 不可以：寫成管理階層對下降原因的說明。
- **原因**：2026-12-13 核准的判準就寫明「只有組成、沒有變動原因的段落不授權」，但**這一條沒有寫給第二個模型**。它收到的要求只定義「部分支持」是說明部分變動，沒有提到組成。指標、年度和公司範圍都正確，所以程式的其他檢查也不會擋下。
- **影響**：錯誤授權 1 段。3 家公司測試依修訂標籤計算，仍然有 1 段錯誤，上線條件 3 仍然沒有通過。
- **修正方向**：這是語意判斷。用「included」等關鍵字阻擋會誤擋正確說明，專案開發者已明確排除。可以在給第二個模型的要求中加入已核准的判準，並用付費小測試確認。**修改 Prompt 需要另外核准。**
- **計畫（2026-12-29）**：[小測試計畫](../../../../S3-simplified-mvp/experiments/v1.2-composition-wording/PLAN.zh-TW.md)已寫好，標準在付費前固定。
- **小測試結果（2026-12-29，付費 USD 0.552）**：在要求中加兩句話後，p0473 的錯誤從 4/4 變成 0/5，但 3M p0202 的正確證據從 2/2 變成 1/4。依事先固定的標準，寫法太嚴，**不採用**。專案開發者 2026-12-29 決定：維持原有 Prompt，保留 K3 未通過的判定，停止針對 BC-97 修改 Prompt，也不再用相同案例調整及重跑。[結果](../../../../S3-simplified-mvp/experiments/v1.2-composition-wording/RESULTS.zh-TW.md)
- **確認程度**：付費執行一次，原文、模型回答和要求文字都已核對。
- **資料**：[測試結果](../../../../S3-simplified-mvp/experiments/v1.2-three-company-test/RESULTS.zh-TW.md)、[執行後的標籤](../../../../S3-simplified-mvp/experiments/v1.2-three-company-test/labels-after-run.json)、[證據政策](../../../../S3-simplified-mvp/experiments/v1.2-evidence-standard/POLICY.zh-TW.md)
- **相關**：BC-60（證據授權）、BC-88、BC-89。

### BC-98｜全公司營收的說明沒有進入前 15 段（UnitedHealth、Constellation Brands）【V1.2 檢索｜Open】

- **現象**：題目問營收為什麼變動，系統回答「沒有找到足夠的說明」。財報其實寫得很清楚：
  - UnitedHealth p0258：「The increases in revenues were primarily driven by growth in people served through Medicare Advantage …」
  - Constellation Brands p0334：「Net sales decreased 10% largely due to (i) the loss of net sales as a result of the Wine and Spirits Divestitures …」
- **影響**：第二次 3 家公司測試中，財報有正確說明的 4 題漏掉 2 題，兩題都是營收。沒有錯誤的說法；畫面寫明「這不代表財報沒有說明」。
- **原因**：兩段都不在檢索的前 15 段，兩個模型都沒有看到。檢索只依文字相似度排序。進入前 15 段的有投資活動現金流、管理費用和營業利益的段落。**為什麼排名低還沒有確認**，確切名次也沒有計算（需要另外付費產生向量）。
- **修正方向**：先用已保存的財報離線比較，例如增加名額，或用財報的章節結構找出「營收」小節。不針對單一公司加規則。需要另外核准。
- **確認程度**：付費執行一次，候選段落和原文都已核對。
- **資料**：[測試結果](../../../../S3-simplified-mvp/experiments/v1.2-three-company-test-2/RESULTS.zh-TW.md)
- **相關**：BC-65、BC-87（Starbucks 營收段落也曾經沒有被檢索到）。

### BC-99｜封面日期的另外兩種寫法，整家公司無法分析（Zimmer Biomet、Live Nation）【V1.2 資料匯入｜Open】

- **現象**：
  - Zimmer Biomet：日期的標記只有「December 31」，年份寫在標記外面，停在「Filing cover period mismatch」。
  - Live Nation：同一個日期寫了兩次，「2025-12-31」和「December 31, 2025」，程式當成兩個不同的值，停在「Missing or ambiguous DocumentPeriodEndDate」。
- **影響**：看過的 9 家中有 2 家因此無法分析。沒有錯誤的數字。Carnival 的日期標記也只有「November 30」，但它先被 BC-67 擋下。
- **原因**：BC-66 的修正只增加「月/日/年」的寫法，沒有處理這兩種。
- **修正方向**：先把每個值轉成日期再比較是否相同；缺少年份時用同一份封面的會計年度補上，並且仍然要和 SEC 紀錄的期末日相同。需要另外核准。
- **資料**：[測試結果](../../../../S3-simplified-mvp/experiments/v1.2-three-company-test-2/RESULTS.zh-TW.md)
- **相關**：BC-66、BC-67。

### BC-100｜營收使用程式不認得的標籤，大部分題目消失（J.M. Smucker）【V1.2 資料匯入｜Open】

- **現象**：損益表有「Net sales」9,050.9 百萬美元，標籤是 `RevenueFromContractWithCustomerIncludingAssessedTax`。系統沒有讀到營收，13 條規則中有 10 條無法判斷（至少 5 條是因為沒有營收），只剩流動資產和流動負債 2 題。
- **影響**：沒有錯誤的數字，但公司等於沒有被分析。
- **原因**：這個標籤不在對照表中。BC-95 的修正也沒有作用，因為它只處理「已經讀到一個營收，但和損益表不符」的情形。
- **修正方向**：完全沒有讀到營收時，也可以使用已驗證的損益表營收列，條件和 BC-95 相同。需要另外核准。
- **資料**：[測試結果](../../../../S3-simplified-mvp/experiments/v1.2-three-company-test-2/RESULTS.zh-TW.md)
- **相關**：BC-95。

### BC-101｜資產負債表分成兩頁、兩張表格，程式找不到（NiSource）【V1.2 報表辨識｜Open】

- **現象**：資產在第 71 頁，負債和股東權益在第 72 頁，是兩張表格。程式找不到完整的資產負債表，流動資產、流動負債、應收帳款和債務都沒有讀到，最後 0 題。V1.2 的報表備援也回報「找不到」。
- **影響**：沒有錯誤的數字，但公司沒有題目。利息費用也沒有讀到（BC-64）。
- **修正方向**：兩張相連的表格標題都是資產負債表、期末日相同，而且總資產等於負債加權益時，才合併。需要另外核准。
- **資料**：[測試結果](../../../../S3-simplified-mvp/experiments/v1.2-three-company-test-2/RESULTS.zh-TW.md)

### BC-102｜成本項目和營收項目名稱相同，畫面沒有寫明是成本（Palo Alto Networks）【V1.2 畫面｜Open】

- **現象**：營業利益率的說明寫「Subscription and support (−2.59 pp)」。這是訂閱與支援的**成本**，但損益表的營收也有同名的項目，畫面看不出是哪一個。
- **影響**：數字正確，但讀者可能誤以為訂閱營收讓利潤率下降。營業利益題也有相同的情形（−797 百萬美元）。
- **原因**：畫面只顯示該列的名稱，沒有帶上它所屬的「Cost of revenue」標題。
- **修正方向**：同一張報表有相同名稱時，加上所屬的標題。只改畫面，不影響計算。
- **資料**：[測試結果](../../../../S3-simplified-mvp/experiments/v1.2-three-company-test-2/RESULTS.zh-TW.md)
