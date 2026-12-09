# Stage 6C｜R2 Source Basis Recognition Test

**驗收為 Partial。** 五題的來源口徑與原文覆核一致，支持程度及引文完整性仍有落差，暫不建議替換現行 Guard。

保留三個存貨固定案例。以相同 p0487 改問營業現金流，驗證口徑標記應一致、支持角色應隨題目而變。新增 Costco FY2025 10-K Item 7 的實際淨銷售原因，從封存 HTML 定位原段並保存文件雜湊。本題只查淨銷售，總營收另有會員費等口徑。模型輸入只有章節、原文、原始問題及 Requirement，未提供參考標籤或預期結果。

| 案例 | 模型原判與引文 | 舊有口徑原型 Guard 結果 |
|---|---|---|
| Walmart p0443／期末存貨 | 辨識營運資金下並列的餘額因素。Link 為 partial，但 R2 為 unsupported 且附支持引用。引文保留抵銷方向，漏掉 sales growth。 | 原樣送入 Guard，依核對過的引文判 unresolved。原段有部分線索，送進 Guard 的短句尚不足。 |
| Starbucks p0487／期末存貨 | 正確標記現金流，仍回 partial。 | incompatible，引用不納入原因，缺口保留。 |
| Starbucks p0648／期末存貨 | 正確標記政策，Link 誤標 partial，R2 unsupported 仍附引用。 | context，缺口保留。 |
| Starbucks p0487／營業現金流 | 同樣標記現金流，R2 supported；有原因短句，但抵銷的引文只有引介語，沒有因素。 | 有兩筆 partial 與一筆 unresolved，不足以完整回答 R2。 |
| Costco／FY2025 淨銷售 | 正確標記淨銷售，R2 supported，理由涵蓋可比銷售、購物頻率與平均客單及新倉庫。四筆引文中一筆只有結果數字，另外三筆各支持部分因素。 | 回傳三筆 partial 與一筆 unresolved。完整段落確有直接解釋，但逐句驗證沒有合併成完整支持。現有規則未驗證多條引文的合併充分性。 |

五次結構化輸出及索引均解析成功。來源口徑 5/5 題（10/10 筆）與覆核一致，10/10 短句在原段逐字存在。逐字存在不等於回答充分。五題都另外用同一 Guard 測試缺少獨立標記的情境，所有輸出保持 unresolved。核對後的 Guard 以獨立於模型標籤的原文審閱欄位為輸入。原文覆核由本助理完成，屬 provisional，未由第二位財務查核者複核。

保存的模型 metadata、逐題耗時、引文及 Guard 前後結果見逐題 JSON 和 comparison.json。新增 LLM 5 次，5,025 tokens（輸入 3,812，輸出 1,213），無 Embedding 呼叫。未改正式流程、Retrieval、Merger 或 Guard。建議下一輪先驗證引文能否保留完整因果片段，再處理多句共同支持；不根據模型自行回報的 Supported 自動關閉缺口。

重跑：用專案 Python 執行 run.py；已存在的 raw JSON 會跳過。review.py 重播本輪已核對的固定引文，模型改變引文時需重新人工覆核。
