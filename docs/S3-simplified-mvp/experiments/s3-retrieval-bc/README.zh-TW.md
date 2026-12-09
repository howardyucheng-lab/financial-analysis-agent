# S3｜Requirement-aware 與擴展查詢 B／C 對照

使用與 A／C 實驗相同的 1,185 段快取、文件篩選、embedding 模型及 cosine 排序。C 沿用上次結果。B 以原題加一項固定 Requirement 組成各查詢，各取去重後前 15 段，再用 RRF（k=60）合併。每題兩條查詢向量放在同一個 API 請求。RRF 同分按 Evidence ID 排列。

| 題目 | C 金額／原因 | B 金額／原因 | Recall@15 與 Coverage C → B | B tokens／延遲 |
| --- | --- | --- | --- | --- |
| Q_OCF_001 | 2／未入選 | 2／未入選 | 1/2 → 1/2 | 58／0.639 秒 |
| Q_INT_001 | 2／1 | 4／1 | 2/2 → 2/2 | 54／0.361 秒 |

B 的營業現金流原因查詢仍找回金額表格（該查詢第 3），p0487 在兩條查詢的前 15 中都缺席。B 與 C 都覆蓋 3/4 項已核對的代表證據。B 使用 112 tokens，C 原測試用 81 tokens，差 31 tokens。按 USD 0.02／百萬 tokens 估算，B 約 USD 0.00000224，C 約 USD 0.00000162。B 延遲為當次單次觀測，C 延遲沿用歷史單次觀測。原始 JSON 保存各查詢、個別 cosine 相似度、合併分數及排名。此實驗僅評分先前核對的四筆代表證據。

本案 A、B、C 覆蓋相同。B 在這組查詢與合併條件下未提高覆蓋。 [原始結果](result.json) · [OpenAI 公開價格](https://developers.openai.com/api/docs/models/text-embedding-3-small)
