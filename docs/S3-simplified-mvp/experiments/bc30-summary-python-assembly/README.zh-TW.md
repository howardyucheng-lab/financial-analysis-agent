# BC-30 Python 財務數值與 Summary Assembly 回歸

Python 將 Metric ID、完整標籤、值、單位、期間與引用作為正式財務數字輸出；LLM 管理階層說明則獨立保留為 disclosure，透過 evidence ID 連接。這次只用保存的結果離線回放，沒有新增模型呼叫。

| 題目 | 結果 | 核對 |
| --- | --- | --- |
| Q_REV_001 | 通過 | Python 精確輸出兩期合併營收與 2.79%。p0407 約 3% 的說法另列為已覆核管理階層說明，不能覆寫 Python 指標。 |
| Q_INV_001 | 通過 | Python 輸出兩期存貨餘額與 22.97%。現金流口徑限制與原因未確認事項仍保留。 |
| Q_DEBT_001 | 通過 | 七個指標的名稱、值與單位按 Python 資料輸出；發債淨額及 7.9 百萬美元差額保留原表 Evidence ID 與待調節狀態。 |

本回歸驗證 deterministic Final Assembly 和保存資料的欄位引用，不測試新的 LLM 文字生成。管理階層說明的語意仍須沿用既有人工覆核狀態。


### BC-30 回歸擴展至債務題

Summary Assembly 已納入 `Q_DEBT_001` 離線案例。包含流動部分的兩期期末帳面額、506.4 百萬美元增幅、發債與償還淨額，以及 7.9 百萬美元待調節差額，各自保留 metric ID。發債及償還類指標保留對應原表 Evidence ID。4 項 Summary Assembly 測試通過，無 LLM 呼叫。 [三題回歸輸出](cross-question-regression.json)


### Final Assembly 接入回歸

已將數值差異分類接入 Python Final Assembly。BC-30 以保存的 2.79% 指標和 p0407 約 3% 揭露回放，分類為四捨五入差異；Final Assembly 保留 Python 指標作正式值，並把財報約數及來源另列，不產生未確認事項。Q_DEBT_001 與 BC-26 口徑差異保留為 scope mismatch 並附限制。含缺少 metadata 的案例仍標記未確認。五項數值分類與整合回歸全部通過，無 LLM/API 呼叫。 [Final Assembly 回歸](numeric-discrepancy-regression.json)
