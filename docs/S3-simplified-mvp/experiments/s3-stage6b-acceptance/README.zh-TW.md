# Stage 6B｜Prototype Definition of Done 驗收

結果：**Prototype Incomplete**。本次是既有程式的離線驗收與來源盤點，尚未建立符合條件的跨公司 Structured Evidence Prototype。

## 條件檢查

| 條件 | 結果 | 依據及缺口 |
|---|---|---|
| Cross-company | Fail | Stage 6A 將 Starbucks accession 與 Evidence ID 寫入 guards，尚無通用 Mapping。Apple、Walmart 的原始文件已定位，尚未建立可重現公司測試資料和共同程式執行紀錄。 |
| Coverage ≥90% | Unresolved | 逐公司適用、揭露與否及可驗證分母尚未建立，無法計算成功率。36 項 Requirement review slots 均列 Unresolved，這些 slots 包括非數值／語意需求，不能當作數值分母。 |
| Accuracy | Unresolved | 沒有可供三家公司獨立驗證的 Python-verified Evidence，不以零錯誤宣稱通過。 |
| Validation | Fail | 公司／accession 與部分列值有檢查；period type／duration、dimensions、單位 scaling 和會計口徑尚未端到端驗證。 |
| Citation | Fail | 現有 API fact 的 concept 與來源 URL 未完成獨立原始 10-K 精確列對照，不能標完整 Verified。 |
| Fallback | Fail | 未找到完整整合的 API failure → parser fallback → 驗證 → unresolved 流程。 |
| Merger | Fail | Stage 6A 只保護人工 ID，未整合 Verified Evidence。以等價選擇邏輯模擬 16 筆必要項，15 筆入選、1 筆進 overflow；尚未實測正式介面的 requirement 對應或錯誤回報。 |
| Regression | Unresolved | 重播 Stage 6A 已列出的 15 個保護 ID 無流失；Q_REV、Q_OPM 的保護清單為空，不能據此判定六題完整通過。 |
| Reproducibility | Fail | 有 SBUX 快取與現有實驗輸出；缺 AAPL／WMT 測試輸入、Fact 選擇理由、原表核對與可重放快取。 |

## Coverage 與逐題狀態

目前分母 **Unknown**，成功／失敗／未揭露／不適用不能以尚未驗證數量推算。機器可讀的 acceptance.json 列出 3 公司 × 6 題 × 各題 Requirement 的 36 個 review slots，均為 Unresolved，並記錄原因。不得把 36 當作「36 筆適用且已揭露數值」。

已知保護證據：SBUX Q_OCF 1、Q_INV 1、Q_CA 6、Q_CL 7，重播均保留；SBUX Q_REV、Q_OPM 各 0 筆已人工核對數值保護列。這是 guard 重播，不是跨公司來源或數值正確率測試。

## 最小修正順序

1. 建立與公司無關的 concept／報表需求 Mapping，取得三家公司 10-K 與 Company Facts 並固定 accession、原始資料雜湊及測試輸入。
2. 將 API Fact 的 entity、非維度 context、instant／duration、起訖、unit、scale、concept、原始數值與原表引用逐項比對；不一致或缺少原表對應輸出 unresolved。
3. 串接現有 parser 為 fallback，驗證失敗時保留來源及錯誤；修正或隔離已知 section 延續問題。
4. Merger 接受 Verified Evidence 與 Requirement 對應；實測 16 項以上必要證據的 overflow、缺口與錯誤回報。
5. 先逐公司核定適用與揭露分母，再計算 extraction coverage，獨立核對所有 Verified，並重跑 Stage 6A Regression。

來源：Starbucks FY2025 10-K、Apple FY2025 10-K、Walmart FY2025 10-K，完整連結列於 acceptance.json。沒有修改正式 Pipeline、Question Bank、Golden Cases 或 Cache，沒有 LLM/API 呼叫。
