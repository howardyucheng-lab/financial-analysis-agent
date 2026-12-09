# Microsoft 流動資產小計核對

由 msft-fact-boundary 的隔離副本延續。Microsoft FY2025 原表小計 94,565 百萬美元，與前兩列現金及約當現金 30,242、短期投資 64,323 相符。程式僅在已知標準 US GAAP 小計 concept、相鄰明細的 concepts 與金額完全一致時，將小計排除於明細加總。保留原列與引用，並記錄被排除的小計及其明細 ID。未能核對的小計不自動跳過。

Microsoft Q_CA R1 原本為 Unresolved，修正後核對至流動資產原表總額 191,131 百萬美元。Company Facts 快照路徑由 5/6 到 6/6。原三家 API 快照及 Parser 各 18/18，無退步。另將小計測試值改為 1 美元，確認不會排除且總額仍不匹配。Microsoft Parser 未重跑，Microsoft 經除錯現為回歸案例，泛化仍待新公司驗證。

重跑：解壓 6B 與 Microsoft Holdout 兩份 source-cache.zip 到本目錄 inputs，再以專案 Python 執行 replay.py。結果保存在 result.json。
