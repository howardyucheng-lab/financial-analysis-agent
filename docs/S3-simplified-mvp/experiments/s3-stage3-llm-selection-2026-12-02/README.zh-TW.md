# S3 Stage 3｜LLM-assisted Evidence Selection Pilot

日期：2026-12-02  
狀態：三題離線 Pilot 完成；結果 provisional。未修改正式 Pipeline、Question Bank、Golden Cases 或 Vector Cache。

## 1. Candidate Generation

使用 1,185 段快取、原始問題 Query Embedding、既有 Metadata Filter、Cosine Ranking 與去重規則。Query Embeddings 及快取指紋沿用 Stage 1。

| 題目 | Top 50 段落 | Top 50 表格 | 必要證據是否全部存在 |
|---|---:|---:|---|
| Q_OCF_001 | 13 | 37 | 是，兩期 OCF 金額列 t0026-r024、管理階層說明 p0487 均在候選池 |
| Q_CA_001 | 8 | 42 | 是，六項指定資產列均在候選池 |
| Q_CL_001 | 14 | 36 | 是，七項指定負債列均在候選池 |

三題都沒有 Candidate Generation Failure。Baseline A15 中只有 Q_OCF_001 缺 p0487，Expanded50 已包含 p0487。

## 2. LLM Screening 與 Python Selection

150 個候選分成 15 批，每批 10 段。輸出 Schema 要求逐段回傳 relevance、reason、limitation，以及 R1、R2 的 assessment。Evidence ID 維持在 Python index mapping，模型只輸出固定欄位。

Python Selection 先保留與 Requirement 對應、且 Screening 未判 unsupported 的來源核對科目列，再依 Requirement 支持度、relevance、原始排名加入其他證據。Q_CA 與 Q_CL 額外按原始表格區塊核對 current／noncurrent，Q_OCF 限定在合併現金流量表。Q_CA 最終選出 14 段，因為排除錯誤科目範圍後候選不足 15。

### Coverage 比較

此表是對照專案開發者提供的操作性科目清單與原表得到的 provisional coverage，不是新增或升格的 Golden Evidence。

| 題目 | A15 | Expanded50 候選上限 | LLM15 |
|---|---|---|---|
| Q_OCF_001 | 1/2，缺 p0487 | 2/2 | 2/2，t0026-r024 與 p0487 均保留 |
| Q_CA_001 | 6/6 | 6/6 | 6/6，六個流動資產科目與總額均保留 |
| Q_CL_001 | 7/7 | 7/7 | 7/7，七個流動負債科目與總額均保留 |

Q_OCF_001 中 p0487 位於 LLM15 第 15 名，金額列 t0026-r024 位於第 2 名。Q_CA_001 的必要科目為現金、短期投資、應收帳款、存貨、預付及其他流動資產、流動資產總額。Q_CL_001 的必要科目為應付帳款、應計負債、應計薪資及福利、流動租賃負債、儲值卡負債及遞延收入流動部分、流動長期債務、流動負債總額。

依獨立來源核對，LLM15 相對 A15 沒有新增 Confirmed Regression，並在 Q_OCF_001 找回 p0487。這僅驗證三題與本次操作性標準。

## 3. Metadata Integrity

修正後的 Screening 輸入包含原始快取 section 與獨立核對的 source section。模型對九筆 metadata 不一致列均回報 context 並說明限制。Python 依原始報表區塊排除錯置科目列，未讓模型單獨解除 metadata 衝突。

本次選擇中，Q_CA 與 Q_CL 不會把 long-term assets/liabilities 或總資產／總負債當成 current-account components。快取與正式擷取程式尚未修改，Metadata Issue 仍待獨立處理。

## 4. Screening 完整性與用量

- 正確提供 metadata 的 Screening：15 次 LLM 呼叫，150/150 passage 都有完整 review，輸入 49,457 tokens、輸出 16,716 tokens，共 66,173 tokens。
- Embeddings API：0 次。重用了保存的 Query Embeddings。
- 另有兩次診斷呼叫誤送完整 Top 50，因輸出 Schema 未強制一段一欄而只回部分結果。這些回應已排除，不能作為 Screening 結果。其中一通記錄 8,975 tokens，另一通呼叫用量未保存。
- 整個實驗共 32 次 LLM API 呼叫。已記錄用量共 140,806 tokens，另有一次診斷呼叫用量未知。
- 第一輪 metadata 欄位映射有誤，相關輸出保存在 `pilot-result-metadata-omitted.json` 並明確排除。最終結果使用修正後的欄位映射及 source-section 範圍檢查。

## 5. 交付檔案

- [完整 Pilot 結果、候選池、索引映射、Screening 原始輸出與 LLM15](pilot-result.json)
- [正確 metadata 輸入下的分批輸出與 token 紀錄](screening-progress.json)
- [被排除的 metadata 欄位遺漏診斷輸出](pilot-result-metadata-omitted.json)

## 結論

值得擴大至固定 11 題進行下一輪比較，原因是本 Pilot 在 p0487 原本不入 A15 的情況下找回了它，並保留了 Q_CA 與 Q_CL 的全部操作性必要科目。此結果依賴 Python 的來源科目範圍檢查與本次三題規則，不能直接部署，也不能據此聲稱跨題有效。等待專案開發者確認後再擴大。
