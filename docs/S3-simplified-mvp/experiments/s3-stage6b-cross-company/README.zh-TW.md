# Stage 6B｜跨公司財務數值驗證原型

2026-12-03。以 Starbucks、Apple、Walmart 的 FY2025 10-K 及同一份申報文件中的比較期間為範圍。三家公司使用同一套報表、concept、原表區塊與驗證規則。公司名稱、CIK、accession 及日期只用來固定測試資料。Stage 6A 的 Evidence IDs 僅在回歸結果中比較。

| Requirement | Starbucks | Apple | Walmart |
|---|---|---|---|
| Q_OCF R1 兩期營業現金流 | Pass | Pass | Pass |
| Q_REV R1 兩期合併營收 | Pass | Pass | Pass |
| Q_OPM R1 兩期營業利益率與變動 | Pass | Pass | Pass |
| Q_INV R1 兩期期末存貨 | Pass | Pass | Pass |
| Q_CA R1 當期流動資產組成及總額 | Pass | Pass | Pass |
| Q_CL R1 當期流動負債組成及總額 | Pass | Pass | Pass |
| Q_CA、Q_CL R2 報表與報導日期 | Pass | Pass | Pass |
| Q_OCF、Q_REV、Q_OPM、Q_INV R2 管理階層解釋 | Unresolved | Unresolved | Unresolved |

數值分母為三家公司各六項 R1，共 18 項，成功 18、失敗 0、未揭露 0、不適用 0。流動資產及負債要求組成加總與原表小計一致。營業利益率由同期間的營業利益與總營收計算。四道原因解釋屬語意查核，因此不計入數值分母。

以原表列定位 iXBRL fact，核對 CIK、申報文件、報表位置、期間起訖或時點、無維度 context、USD、scale、原始儲存格與 exact accession 的 API 值。結果共 63 筆期間值與原表儲存格相符。每筆保存原表位置、列名、context、原始儲存格、連結和選擇理由。Walmart 同時揭露淨銷售額與總營收，通用規則在合併損益表優先取總營收 concept。流動項目從原表標題開始，到對應小計停止。

API 數值與原表衝突時，程式保留缺口。Merger 實測 16 筆必要項，保留 15 筆並回傳溢出 ID、錯誤代碼及未滿足 Requirements。送入 Unresolved 資料會被拒絕。Stage 6A 原有 15 筆數值保護列在新合併結果中全部保留。

三份 HTML 與三份 Company Facts 已保存在 source-cache.zip。解壓到 source-cache 後，使用專案 Python 執行：

    python stage6b_prototype.py source-cache replay.json --experiments ..

逐公司、逐 Requirement 數值、來源、驗證細節與失敗原因見 result.json。原型已達本次固定文件的數值覆蓋和保護門檻。更換年度或公司、額外報表會計口徑尚未驗證。此原型與正式 S3 隔離。

## 2026-12-03｜跨公司備援修正

Apple 的單位宣告同時註明股數或每股數字的例外。Walmart 的單位宣告在表格內，日期由明示的月日和同一表頭的年份組成。隔離原型在呼叫既有 Parser 前，將已辨識的貨幣單位和日期轉為它接受的格式。產出的數值仍需與未經修改的原表儲存格、iXBRL context、單位及縮放逐筆一致。

封存的三份 FY2025 10-K 離線重跑結果為 **Prototype Complete（固定三公司數值範圍）**。Company Facts 路徑 18/18，停用 Company Facts 後同樣 18/18。兩條路徑共用的 63 筆期間值逐筆一致，Stage 6A 的 15 筆必要數值保留。Overflow 仍可回報被擠出的 Evidence ID 與 Requirement。四道管理階層原因說明仍屬語意驗收範圍。正式 S3 維持隔離。
