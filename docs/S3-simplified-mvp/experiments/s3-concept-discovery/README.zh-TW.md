# S3｜Concept Discovery 與人工核可

2026-12-06。以保存的 Coca-Cola FY2025 10-K、Company Facts 離線驗證。未使用 SEC API、Embedding 或 LLM。既有原表驗證維持啟用。

## 流程

Company Facts 原始 Concept 與已核可的限定候選逐一經同一原表驗證。候選條件限制公司、CIK、accession、目標指標、起訖日、單位、金額及來源文件。已核可候選需要紀錄核可人、時間及理由。若候選衝突，結果保留 unavailable。

原 Concept 在指定報表找不到相符 Fact 時，從同公司、同年度的原始 iXBRL 找相同數值候選，再以原有 validate_facts 重驗報表位置、公司、期間、無維度與 USD。候選存入 pending_concept_mappings.json，保留標籤、原 Concept、候選 Concept、scale、anchor、檢查項目及現有 Company Facts 可取得的 taxonomy 說明。同額及相同期間只能形成待核可線索，會計意義需人工判斷。

診斷類別包含 data_unavailable、concept_mismatch、period_mismatch、scope_mismatch、unit_mismatch、amount_mismatch、statement_location_mismatch、multiple_candidate_conflict。其他原因的判定取決於保存資料，不能以未找到項目推論財報沒有揭露。報告顯示候選與狀態，原始缺失資料不進入訊號或 R1。

## Coca-Cola 離線結果

| 期間 | Company Facts 原 Concept | 損益表候選 | 原表數值 | 原始 anchor |
| --- | --- | --- | ---: | --- |
| FY2024 | InterestExpense | InterestExpenseNonoperating | USD 1,656M | f-144 |
| FY2025 | InterestExpense | InterestExpenseNonoperating | USD 1,654M | f-143 |

兩筆均為 pending_approval。既有 Company Facts 中候選的 taxonomy label、description 為空。未核可時兩筆不進入訊號計算。離線測試使用明確標示的模擬人工核可，再經原表核對，兩筆才進入測試計算，保障倍數為 6.03×、8.32×，兩個訊號均 not_triggered。模擬拒絕、錯誤指標、不同金額及多個候選衝突均不會自動採用。這些模擬決定沒有寫入待審清單。

## 人工操作

檢視本目錄 pending_concept_mappings.json 的完整候選、來源與 candidate_id。若查核人員已自行核對會計定義及適用範圍，可對每一筆執行，將 ID、姓名與理由換成實際內容：

    .\.venv\Scripts\python.exe .\scripts\review_concept_mapping.py <mapping-json> <candidate-id> --decision approved --reviewer "Reviewer name" --reason "Reason for this filing and period"

拒絕使用 --decision rejected。CLI 記錄操作人自填名稱，並不驗證身分。核可紀錄是針對該公司、申報文件、科目、期間與金額，並非擴及全部公司的通用別名。執行新的分析時，用 --concept-mappings 指向已審核 JSON。系統仍會重新核對原表；不會自動修改 sec.py 的全域 CONCEPTS。

## 限制

本輪只有在已有可選的 Company Facts 數值但原 Concept 無法通過原表時，才能用同值搜尋未知候選。若所有既有 Concept 在 Company Facts 都缺失，無數值可用於反查，會顯示 data_unavailable，不會自動尋找任意公司自訂科目。候選搜尋與檢查可能產生多筆或不能判定的情況，需人工覆核。period_mismatch、scope_mismatch、unit_mismatch、amount_mismatch、statement_location_mismatch 等診斷取決於可取得的欄位；沒有建立完整 Taxonomy Parser。

新增 pytest 回歸使用同一保存資料和模擬審核，原始未核可測試仍保留預期失敗，直到真實核可及原表驗證完成。沒有更動訊號門檻、R1 架構或 RAG。
