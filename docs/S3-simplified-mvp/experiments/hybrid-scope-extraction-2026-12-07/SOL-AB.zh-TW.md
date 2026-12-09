# GPT-6.2 Sol 範圍辨識 A/B 對照

沿用已保存的 CAT 52、Apple 10、Walmart 1 筆候選、相同 Prompt、Schema 與每公司一次呼叫；模型從 gpt-5.4-mini-2026-03-17 改為 gpt-6.2-sol，reasoning effort 為 medium。其他正式流程未更動。

| 指標 | Mini | Sol medium |
| --- | --- | --- |
| 回傳筆數 | 63/63 | 63/63 |
| 引用與位置檢查 | 63/63 | 61/63 |
| CAT 四筆 MP&E 定義 | 4 筆誤判 consolidated | 4 筆均判為 non_consolidated |
| CAT p0342 合併問題授權回放 | 範圍不明，拒絕授權 | 範圍不相符，拒絕授權 |
| 輸入／輸出 tokens | 5,457／5,662 | 5,457／7,821 |
| 估算成本 | USD 0.02957175 | USD 0.105495 |
| 三次呼叫耗時總和 | 約 23.3 秒 | 約 94.3 秒 |

Sol 的兩處引用錯誤在 CAT html:div:1339、html:div:1344；它分別省略了原文中間一段及修改了一個冠詞，因此不是逐字引文，Python 已拒絕。這兩筆分類為 not_financial_scope，並非本次 MP&E 證據，但仍是引用正確性問題。

Apple 的附註標題 `Note 6 – Consolidated Financial Statement Details` 被 Mini 判 unknown、Sol 判 consolidated；標題未定義涵蓋哪些實體，不能據此聲稱已取得完整財務範圍。Walmart 候選只有法律案件，兩模型均判非財務範圍，無法評估範圍辨識。

CAT p0342 使用保存的候選、section_path 及現有 authorization_role 回放；Sol 字典僅使用引用通過且標為 non_consolidated 的候選，並非完成獨立自動語意驗證。四筆 MP&E 中名稱有完整名稱和含縮寫兩種；均已列入原始結果，回放依既有 normalize 與 section_path 比對。

本次並未對 63 筆做完整獨立人工標註，不能計算整體分類正確率、財報覆蓋率或錯誤授權率。只核對 CAT 定義和 p0342，沒有證明跨公司泛化或 downstream 最終答案正確。Python 候選擷取覆蓋限制仍在，換模型不能修正。無法根據單次測試斷言 Sol 整體優於 Mini，也不能直接部署。

三次 Sol 呼叫成功，合計 reasoning tokens 167，成本使用本地預算閘門的費率與用量估算，並非實際帳單；快取寫入的計費與帳單應以供應商紀錄核對。完整原始回應、驗證及 usage 見 `*-sol-response.json`、`sol-ab-comparison.json`。建議保留未解決狀態，先擴充跨格式候選並建立獨立標註，再比較模型與整體成本。
