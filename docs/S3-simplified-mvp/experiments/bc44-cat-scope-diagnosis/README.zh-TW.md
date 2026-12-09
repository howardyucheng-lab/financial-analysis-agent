# BC-44｜CAT p0342 原表結構與實際請求診斷

使用保存的 CAT FY2025 10-K 與固定題 Q_OCF_001 實際執行紀錄。trace.json 保存 p0342 原始 Chunk、原始 HTML 節點與前後段落、標題、完整 Mini 請求與回應、路由、授權及 Final Answer 輸入與回應。來源指紋可核對同一版本。全部為離線讀取。

| 檢查點 | 確認結果 |
| --- | --- |
| 原表結構 | Item 7 MD&A → LIQUIDITY AND CAPITAL RESOURCES → Machinery, Power & Energy。部門標題位於 p0342 緊鄰的前一個文字區塊。 |
| Chunk | 只保存內文和申報 metadata，沒有章節、子章節或財務範圍欄位。子標題不足七個詞，在擷取時即被排除。 |
| Context Expansion | 現行 S3 執行入口在擷取、排序後及送入 Evaluator 前均未做相鄰段落或標題擴張。流程是獨立 Chunk → 向量排序和去重 → Mini 請求。 |
| 實際輸入 | p0342 為索引 1，section 是空字串，沒有原表標題。較前的 p0340、p0341 未入選。後方 p0343、p0344 分別因排名在索引 5、4 被送入，同樣沒有 section。這是獨立檢索命中。 |
| 可辨識範圍 | p0342 內文有營業現金流、年度、金額、原因與抵銷，但沒有 MP&E 名稱。可比對 p0323 的合併金額發現不一致；要從原表確定 p0342 屬於 MP&E，需要其前一個標題或等效財務範圍資訊。 |
| Evaluator | p0342 被標 highly_relevant，link role 為 direct、source_basis 為 operating_cash_flow_movement，理由及限制都未指出口徑不同。R2 標 supported，引用 p0342 與 p0323。T2/T3 都未觸發，沒有 Sol 覆核。 |
| 後續處理 | Authorization 接受兩筆逐字引文，Final Answer 收到兩筆並都加以引用，輸出合併 OCF 下降與另一口徑上升的敘述。 |

已確認最早的資訊缺失發生於 Chunk 擷取。Mini 在沒有原表標題的輸入下也未辨識兩筆數字的口徑衝突，授權與組答沿用此結果。沒有證據顯示 Mini 已判定 scope mismatch 而被後續程式反轉。不能從保存資料推斷補上標題後模型一定會判對。若下一階段進行修正，最小的待驗證做法是保留內文對應的原表子標題，並以同一候選重播確認 p0342 被限制在 MP&E，p0323 仍可支持合併 OCF。

沒有呼叫 API 或修改執行程式。原始文件與完整執行資料保留在工作區 s3-formal-run/cat-fixed-recheck。


## 章節 Metadata 控制重測

正式 Chunking 新增 section_path。標題擷取在詞數過濾前執行，記錄 HTML heading 或可辨識的粗體標題，遇同層或上層標題清除已離開的層級。標題未確認時不填入猜測的財務範圍。

固定 CAT 原 Top 15、排序、模型、提示及其他 Evaluator 輸入。移除 section_path 後，重測的 Evaluator payload 與保存版本完全一致；所有候選的原文、ID、來源均比對相同。p0342 的 Metadata 如預期為 Item 7. MD&A、LIQUIDITY AND CAPITAL RESOURCES、Machinery, Power & Energy。p0323 保留並帶有 Sources of funds 子標題。

| 檢查項目 | 前 | 後 |
| --- | --- | --- |
| p0342 判定與授權 | direct，獲授權 | direct，獲授權 |
| p0323 判定與授權 | direct，獲授權 | direct，獲授權 |
| B2 | T2/T3 均 false | T2/T3 均 false |
| Final Answer | 同時敘述合併下降與部門上升 | 仍同時敘述兩種方向，p0342 的主張沒有標明部門 |
| R1 | FY2024 12,035M 至 FY2025 11,739M USD | 指標、引用與原輸出完全一致 |
| Mini tokens 輸入／輸出 | 2,038／807 | 2,460／727 |
| Final tokens 輸入／輸出 | 2,831／282 | 2,799／241 |

重測兩次 Mini 合計估算 USD 0.00830025，沒有 Embedding 或 SEC API 新呼叫。145 個原測試加新增階層切換測試，總計 146 通過。離線比較 Apple、Walmart、Starbucks 的全部 Chunk，移除新欄位後皆與舊擷取完全相同；Apple、Starbucks 能辨識 Item 7 到 Item 8，Walmart 的保存 HTML 未辨識出 Item 7 層級。CAT 實際同層切換至 Financial Products，短標題保留。尚未以部門專屬問題驗證模型是否能正確使用部門證據，結論限此單題。BC-44 仍是驗收阻擋。未追加模型實驗。
