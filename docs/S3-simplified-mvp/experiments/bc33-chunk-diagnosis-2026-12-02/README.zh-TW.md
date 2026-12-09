# S3 Q_OCF_001：p0487 Chunk-level 診斷

日期：2026-12-02  
範圍：只診斷 Retrieval 與單一 passage 表徵；不修改正式程式、1,185 段快取或 Golden Case。

## 結論摘要

p0487 原文與快取中的段落內容一致且完整，沒有截斷，也沒有把不同財務主題拼在一起。它和前一段的「Cash Flows」標題分開保存，因此標題沒有進入 p0487 的 embedding 文字。

本次以相同查詢與既有快取，只替 p0487 的 embedding 文字加上來源標題「Cash Flows.」，做單段隔離測試。名次由第 37 升至第 16，但仍在 Top 15 之外。分數由 0.50623 升至 0.56569；當次第 15 名門檻為 0.56628。Top 15 的段落完全沒有變動。

因此，標題缺失確實拉低 p0487 的相似度；但單補標題不足以讓它進入 Top 15。完整快取的前 15 名全是同一張現金流量表的表格列，這些列反覆包含「cash flow」「operating activities」「changes in operating assets and liabilities」等與查詢相近的字詞。表格列適合提供金額，卻沒有管理階層對變動原因的完整說明。

## 來源與 Chunk 核對

- 原始文件：Starbucks FY2025 10-K，SEC HTML：  
  https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm
- SEC 原文第 1220–1221 行先說明 2025 與 2024 營業現金流，再列主要因素及抵銷因素。
- 本機原始 HTML：`C:\Users\Howard Cheng\Downloads\sbux-20250928.html`
- 擷取方式可見 `notebooks/agent_development/16_filing_passage_preparation.ipynb` 與 `17_embedding_retrieval.ipynb`。
- 最新快取：`notebooks/agent_development/sbux_2025_embeddings.npz`；共 1,185 段，其中 narrative 1,094 段、表格列 91 段。
- 原始 HTML 擷取第 487 個文字區塊與最新快取 p0487 的 `text` 完全相同，長度 639 字元。
- p0487 在快取中的位置是第 520 筆（0 起算索引 519）；較前面長段落切分增加了資料列位置，但沒有改變 p0487 的 ID 或內容。
- p0487 低於 Notebook 17 的 1,800 字元切分上限，未被拆成多段。
- p0486 是獨立的「Cash Flows」標題；p0488 是 investing cash flow 說明，p0489 是 financing cash flow 說明。p0487 自身包含完整的 operating cash flow 變動說明，不需要依靠相鄰段落補完。
- p0487 涵蓋淨利下降、存貨增加，以及資產處分／減損與應付帳款變動的抵銷影響；這些都是同一個營業現金流變動主題，不是跨主題混段。

## Retrieval 與隔離測試

查詢：`How did management explain the change in operating cash flow during the period?`  
Embedding model：`text-embedding-3-small`  
完整快取中的基準前 15 名全部是 `t0026` 現金流量表列。

| 測試 | p0487 名次 | p0487 分數 | 金額證據 t0026-r024 | Recall@15 |
|---|---:|---:|---:|---:|
| 原始完整快取 | 37 | 0.50623（保存值） | 第 2 名 | 3/4 |
| 只在 p0487 embedding 文字前加「Cash Flows.」 | 16 | 0.56569 | 第 2 名 | 3/4 |

隔離測試將原始 1,185 段向量載入記憶體，只替換 p0487 的向量；沒有寫入或覆蓋任何快取。測試前重新嵌入原查詢後，p0487 仍為第 37 名。新版 Top 15 與基準 Top 15 的交集為 15/15，因此既有人工核對的 4 項證據仍是 3/4，原因項 p0487 仍在 Top 15 之外。金額證據 `t0026-r024` 維持第 2 名。

模型回傳的分數與先前保存值有極小差異（約 0.00005）；名次相同。造成該分數微差的原因未確認。

## 本次 API 用量

- Embedding API：1 次，輸入 2 段文字（原查詢與加標題的 p0487）。
- 輸入 Token：153。
- 實測延遲：約 1.186 秒。
- LLM 呼叫：0。
- 成本：僅有極小量的 embedding 輸入用量；未另外換算美元金額。

## 已確認問題與尚未確認事項

### 已確認

1. p0487 的正文完整，且和原始 HTML 擷取文字一致。
2. 「Cash Flows」標題獨立成 p0486，沒有附在 p0487 的 embedding 輸入。
3. 加入標題後 p0487 分數顯著提高，名次從 37 到 16。
4. 即使加標題，前 15 仍由 15 個現金流量表列占滿，p0487 未被找回。
5. 因此現階段的缺漏同時涉及段落表示少了章節標題，以及 Top 15 中表格列的排序競爭；只修補標題不足以達成 Required Evidence Recall@15 改善。
6. 本次沒有證據把問題歸因於 RRF，也未測試或改動 RRF。

### 尚未確認

1. 只將「Cash Flows」標題附加到其他 narrative chunks，是否能普遍改善相關問題；本次只測 p0487。
2. 下一步若要讓 p0487 進入 Top 15，需要如何平衡表格金額與管理階層說明的候選排序；本次沒有測試其他 Retrieval 策略。
3. `s3-full-live-2026-12-02/Q_OCF_001-retrieval.json` 保存的列表把 p0487 顯示為第 4 名，但其 Top 15 沒有表格列。從完整排名排除所有含 `table_id` 的表格後，p0487 也正好是第 4 名。該檔沒有快取雜湊或完整候選範圍紀錄，故無法確認它執行時使用的快取與篩選條件；不能拿它當作與表格整合版 1,185 段排名相同的結果。

## 建議的最小後續方向

在正式處理時，保留原始 `text`、Evidence ID 與 locator 不變，另外建立只供 embedding 使用的表示文字，把來源中實際存在的章節標題附加到 narrative chunk。先對多個人工核對案例做離線／隔離比較，再決定是否更新索引。因為 p0487 的標題版仍排第 16，後續還須另行評估表格與敘述段落的候選競爭；本次不建議直接改動正式 Retrieval 或快取。
