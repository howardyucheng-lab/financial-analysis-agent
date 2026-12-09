# BC-48｜範圍授權有限驗證與修正

## 測試方式

使用明確標示的**模擬段落**：「某區域部門營收因定價增加；合併營收也增加。」第二句未建立部門原因對合併變動的貢獻。財務題與 R1 使用既有 PEP 保存資料只是為了走既有程式介面，模擬段落不是 PEP 財報，也不能視為真實公司發現。

先以模擬 Mini 提名重播正式 `run_question()`：原授權可回 direct，並將段落放入 Final Answer payload。這只證明條件式程式路徑可達，不表示真實 Mini 必然如此判斷。

接著對相同模擬段落執行一次**真實原版 Mini**：它判為 partial，並在 limitation 指出證據只解釋部門，沒有說明合併原因；原 Python 卻因另一句有 consolidated revenue，標示 `explicit_consolidated` 並將 R2 註冊為 partial，允許該段進入 Final Answer。再對保存的相同 payload 執行一次**真實原版 Final Answer**：回答沒有直接說定價造成合併營收成長，並有列出資訊不足，但描述為未提供「完整」合併說明。這次不能斷言模型已明確捏造合併因果；已確認的缺口是**尚未建立局部對合併貢獻，R2 即被標為 partial 並獲授權**。

## 最小修正

保留既有已知 scope 和授權流程。若 section_path 明示未映射的 segment／division／business unit／region，且同一名稱也出現在原文，並同時提到合併指標：Python 不再僅憑合併字樣直接放行。相同句子中若有既有規則辨識到的明示貢獻，保留 partial；若沒有、或屬否定／假設敘述，標記 `unconfirmed_financial_scope` 並留缺口。不依公司、段落 ID 加特例，不新增模型、改 Prompt 或 Retrieval。

這是保守規則，並非一般語意證明：未映射名稱不含上述詞彙、名稱未出現在摘錄、跨句代名詞或不同財報寫法仍未涵蓋；否定或假設詞可能造成誤拒。既有規則中其他情境的關係判斷也沒有因這次修正而全面驗證。

## 回歸

| 項目 | 結果 |
| --- | --- |
| 保存的真實 Mini 輸出＋原版授權 | 模擬段落為 partial，進入 Final Answer payload |
| 同一 Mini 輸出＋修正後授權 | `unconfirmed_financial_scope`，不進入 Final Answer payload，保留 R2 缺口 |
| 明示局部貢獻 | 模擬輸出回放維持 partial，保留不足缺口；未另呼叫 Mini |
| Apple Americas | 已有部分支持規則維持 partial |
| 否定／假設貢獻 | 不得因字面匹配而放行 |
| 正式專案測試 | **167 passed** |

本輪 Mini 和 Final Answer 各呼叫一次，合計 input 2,925、output 292 tokens；Ledger 保守估算 **USD 0.00350775**，不是實際帳單。修正後僅離線重播同一 Mini 輸出，沒有再次呼叫模型。完整原始結果、模擬 payload 與重播紀錄均在本目錄。此前正式驗收版本指紋因程式變更不再適用，下一次正式驗收前須重新凍結。
