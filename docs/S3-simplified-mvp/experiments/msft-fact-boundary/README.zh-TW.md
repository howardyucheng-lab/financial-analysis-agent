# Microsoft Q_CA｜金額欄 fact 選取

以隔離副本讀取既有 6B 與 Microsoft 來源快照。通用規則只讀取原表金額欄的 iXBRL facts，避免將科目標籤內的備抵文字當成另一筆同期間報表數值。原始 Stage 6 及 Holdout 結果保留。

Microsoft 的應收帳款列 t0026-r014 現為 Verified。2025-06-30 淨額為 69,905 百萬美元，與 Company Facts 和 10-K 原表一致。原表錨點、context、數值和重播紀錄見 result.json。

Q_CA R1 整題仍為 Unresolved。現金與短期投資的中間小計與其組成明細一起納入計算，導致無法對上流動資產總額。後續需依原表關係處理中間小計。Microsoft API 仍為 5/6，Parser 路徑本輪未重跑。原三家 API 與停用 API 均為 18/18。

重跑時將 6B 和 Holdout 的 source-cache.zip 解壓至本目錄的 inputs，以專案 Python 執行 replay.py。
