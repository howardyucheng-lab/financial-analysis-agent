# 語意排序對最終答案的配對比較

以保存的相同 30 個 Paragraph、同一原始問句、同一已驗證財務值及現有 Evidence Evaluator／Final Answer Prompt，比較 Embedding 原始排序與 Cross-Encoder 排序。兩臂均由 Python 先保留必要結構化列，再依各自語意排序補足最多 15 段。每題每臂呼叫兩次，共八組獨立模型輸出。未重新檢索、未呼叫 Embedding API。

| 題目 | Embedding 原始順序，兩次 | Cross-Encoder，兩次 |
|---|---|---|
| Starbucks OCF R2 | supported／supported，均引用 p0487 | supported／supported，均引用 p0487 |
| Walmart REV R2 | supported／supported，均引用 p0410 | supported／supported，均引用 p0410；其中一次額外把背景 p0354 列入評估引用 |

逐字檢查八份生成答案後，Starbucks 四次都保留淨利下降與存貨增加兩項主要因素，以及資產處分／減損與應付帳款增加兩項抵銷。原文揭露較高咖啡價格主要解釋咖啡存貨增加，四份答案均保留此層關係。Walmart 四次都說明合併營收成長、淨銷售增加、可比銷售、匯率負面影響及會員收入。Cross-Encoder 評估器一次附帶引用 p0354 作背景，最終各項主張仍引用直接證據 p0410。八次 open_questions 均為空，與本次兩題均已有直接說明的 R2 判斷相符。

這個小樣本沒有觀察到重排帶來的最終原因解釋改善。它也不能證明兩種排序普遍等效：僅兩題、每臂兩次，且已核對的直接證據都進入每組 Top 15。此處 Final Answer 是 LLM 原始 claims，並未額外執行 Stage 6C 的 Python 固定數值組裝。財務上下文完全相同，但不能把答案文字中的約數視為完整精確數值組裝的驗收。

本次 8 次 Evaluator 與 8 次 Final Answer，共 51,228 tokens。兩臂各次候選 ID、完整輸入、回答、引用、用量、原文與逐項評估均保存為 JSON。模型名稱從本機設定讀取；實際模型欄位以每次保存的 response metadata 核對。
