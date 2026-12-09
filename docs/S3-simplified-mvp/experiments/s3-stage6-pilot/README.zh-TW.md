# S3 Stage 6｜Cross-Encoder 隔離 Pilot

## 狀態

六題已完成 Original Question 向量檢索、固定 Cross-Encoder 對 30 個 Paragraph 重排、候選合併、現有 LLM Evidence Evaluation 和現有 Python Requirement Registry。這是可回退的實驗資料，不是可正式整合的完成版。

Structured Track 目前只重用 Stage 4 的 Q_OCF、Q_CA、Q_CL 原表對應原型，尚未完整逐欄核對 iXBRL 期間起訖、金額、單位與會計口徑，故本次標為 prototype candidates，不能宣稱已經是經 Python 驗證的 Structured Evidence。Q_REV、Q_OPM、Q_INV 尚無完成的 Structured Track。候選合併先保留這三題的結構化原型候選，再填入重排的語意段落；未達使用者要求的「保護已驗證 Structured Evidence」。

| 題目 | 已核對代表證據 A → Pilot | LLM R1／R2 | 已知限制 |
|---|---|---|---|
| Q_OCF_001 | p0487 缺→有；兩期 OCF 列保留 | supported／supported | 原表金額列的完整 context 尚待 Python 驗證 |
| Q_REV_001 | p0407 有→有 | supported／supported | 無已驗證 Structured Track；R1 引用 p0398 約數 |
| Q_OPM_001 | p0399 有→有 | supported／supported | 無已驗證 Structured Track；R1 引用文字約數 |
| Q_INV_001 | A 的存貨表格 t0025-r008 有→無 | partial／partial | **已確認 R1 數值證據流失**；R2 引用 p0487 時明示現金流口徑，仍需人工判斷措辭 |
| Q_CA_001 | 六筆主要流動資產列均保留 | supported／supported | 原表區塊候選為原型，尚欠逐欄驗證 |
| Q_CL_001 | 七筆主要流動負債列均保留 | supported／supported | 原表區塊候選為原型，尚欠逐欄驗證 |

LLM 評估的 supported 不是人工確認正確結論。Python Registry 檢查 Requirement 是否存在、狀態和引用 ID 等結構有效性；本次未提供可驗證財務期間、會計口徑的額外 Python constraints，**不能宣稱已完成期間及會計口徑驗證**。Q_INV 的 p0487、p0648 沒被列為直接 Golden Evidence。LLM 對 R2 標 partial，但其理由提到咖啡與存貨增加，須人工防止讀成期末餘額原因。

固定模型 revision 233902d25c440f23af6f7d6e94d2946bac0bee0a，權重 SHA-256 821d1aa69520101d6e0737f78a042ae25b19e5cb9160701909d10434f4aeb0ae。Cross-Encoder 對六題各 30 段 CPU 推論分別約 1.48、0.39、0.51、1.40、0.64、1.40 秒。重用保存的查詢向量，新增 Embedding 呼叫 0；LLM Evaluation 六次共 14,189 tokens。

本 Pilot 未完成使用者要求的已驗證 Structured Track、數值期間與口徑約束；Q_INV 發生 R1 Regression。不得正式整合。完整候選在 reranked.json，逐題模型輸出與 Registry 在各題 evaluation.json 與 evaluation-summary.json；prepared.json 保留候選輸入。
