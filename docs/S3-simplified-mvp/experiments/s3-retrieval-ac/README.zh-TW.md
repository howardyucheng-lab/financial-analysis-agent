# S3｜原題與擴展查詢 A／C 對照

固定 Starbucks FY2025 10-K、1,185 段相同快取、文件篩選、text-embedding-3-small、cosine 排序、去重與 Top 15。A 重用保存的原題排序，未重新量測延遲。C 直接串接題庫的原題及固定 Requirements，各題一個向量。Q_INT_001 的 A 來自同一快取的既有合併請求，Q_OCF_001 的 A 來自既有原題排名重測。結論限此固定資料與兩題。

| 題目 | A：金額／原因排名 | C：金額／原因排名 | Recall@15 A → C | Requirement Coverage A → C | C 新增 tokens／延遲 |
| --- | --- | --- | --- | --- | --- |
| Q_OCF_001 | 2／未入前 15 | 2／未入前 15 | 1/2 → 1/2 | 1/2 → 1/2 | 42／1.305 秒 |
| Q_INT_001 | 5／1 | 2／1 | 2/2 → 2/2 | 2/2 → 2/2 | 39／0.269 秒 |

每項 Requirement 使用一筆先前核對的代表證據，因此本次兩個指標分母相同。原始 JSON 含各查詢、完整 Top 15、排名順序、ID、相似度與分段延遲。其餘段落未納入人工評分範圍。A 本次新增零呼叫，C 新增兩次查詢 embedding，共 81 tokens。按公開牌價 USD 0.02／百萬 tokens，估算約 USD 0.00000162。A 已保存的延遲無法取得，C 延遲為單次觀測。

兩種方法合計均覆蓋 3/4 項。擴展查詢改善利息費用金額的名次，但現金流原因段落仍未進前 15。以本案覆蓋率與用量衡量，保留 A。B 留待下一組對照。 [逐題原始結果](result.json) · [OpenAI 公開價格](https://developers.openai.com/api/docs/models/text-embedding-3-small)
