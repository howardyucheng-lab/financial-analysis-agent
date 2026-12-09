# Sol Scope Extraction｜輸入準備

## 狀態與處理方式

本輪沒有呼叫 Sol，也未修改正式 RAG、R1 或 B–E；原始 TextBlock、表格和上一輪資料完整保留。隔離 Context Builder 使用 B（iXBRL）及既有名詞定義格式，依 accession、父 Concept、父 TextBlock 將事件按 continuation 與原始順序排列，避免在同一父 TextBlock 中為每個事件重複攜帶相鄰段落。格式候選與事件原文完全相同時才去重；不同父 TextBlock、不同 Concept 或不同字面內容仍保留以維持來源，故未保證全文件語意去重。

表格保存 caption、全部儲存格文字與合併欄列屬性。由於尚未可靠辨識哪些數字涉及持股比例或範圍，**本次未移除財務數值**，避免遺失範圍資訊；完整原表與來源亦保存在 `textblock-comparison.json`。尚未證明 caption 外的標題、跨頁表頭、註腳均正確關聯，也尚未驗證全部表格與跨段原文的語意完整性。來源關聯仍須人工覆核。

## 待人工核對的七項代表性定義

見 `SCOPE-HUMAN-REVIEW.zh-TW.md` 與對應 JSON，逐項列出原文、預期名稱、類型、涵蓋／排除與 accession、TextBlock Concept 和位置。這些是 AI 初步整理，**尚未取得人工核准，也不是完整 Golden Set**。列舉多個報告部門的片段，暫用 unknown，避免把一組部門直接假定為單一財務範圍。原文未明示的內容維持未確認。

## Token 與成本

使用已下載的 tiktoken `o200k_base` 真實 tokenizer，對預先保存的完整 request JSON 序列化文字計數；序列化包含 Prompt、Schema、上下文和參數。`gpt-6.2-sol` 在已安裝 tiktoken 中沒有模型映射，**無法確認 o200k 是此模型實際 tokenizer**；序列化 JSON 的轉義與 API 內部封裝也可能和實際服務端計費不同。因此以下是可重現代理估算，不能稱為實際 API input tokens。

| 公司 | 序列化 request 代理 tokens | 其中 user 內容 tokens | 父 TextBlocks | 格式額外候選 | 輸入費用參考 |
| --- | ---: | ---: | ---: | ---: | ---: |
| CAT | 81,422 | 72,766 | 7 | 48 | USD 0.407110 |
| Apple | 33,085 | 29,089 | 4 | 10 | USD 0.165425 |
| Walmart | 64,089 | 57,408 | 5 | 1 | USD 0.320445 |
| 合計 | 178,596 | 159,263 | 16 | 59 | USD 0.892980 |

費用僅使用既有本地 Ledger 的 Sol 輸入參考費率 USD 5／百萬 token，未包含輸出、reasoning、重試、服務端實際封裝或價格變化，非實際帳單。依既有參考輸出費率 USD 10／百萬，每公司最大 12,000 output tokens 的上限預留可再增加 USD 0.36。既有共享 USD 1 預算帳本截至準備時已占用或預留 USD 0.66915865（含用量不明的保留額），因此這次估算已超過剩餘約 USD 0.33084135；不能在該閘門下直接執行三家公司。

## 需先處理的問題

七項定義尚待人工核准。表格中不具範圍價值的數值尚未可靠辨識；三份完整輸入可能超過剩餘預算。更重要的是，現有 Prompt 原為平面候選設計，現在輸入按父 TextBlock 分組；必須先核對 Prompt 對事件數與 source_location 的要求和結構相容，不能在未檢查下視為同一控制條件。未執行 LLM，故未驗證輸出完整率或授權結果。現階段僅保存請求草稿供審核，不修改正式 Scope Dictionary。
