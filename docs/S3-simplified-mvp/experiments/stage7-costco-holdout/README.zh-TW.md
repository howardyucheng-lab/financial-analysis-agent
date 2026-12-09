# Stage 7｜Costco FY2025 Holdout

Costco 為未參與修正的公司。測試申報為 0000909832-25-000101，申報日 2025-10-08，報導日 2025-08-31，比較期 2024-09-01。原型在讀取 Costco 原表前以 SHA-256 固定，兩條路徑均使用同一份原始 iXBRL，未為 Costco 新增選擇規則。

| 範圍 | Company Facts 快照 | 停用 Company Facts |
|---|---:|---:|
| Costco | 6/6 | 6/6 |
| Microsoft 回歸 | 6/6 | 6/6 |
| Starbucks、Apple、Walmart 回歸 | 18/18 | 18/18 |

Costco 兩條路徑的 19 筆不重複期間值逐筆一致。比對包含金額、概念、期間起訖與類型、縮放、context 及原表引用。六項需求均適用且有揭露，沒有出現缺漏或不適用。原四家公司也逐筆一致。詳細財務列、來源與計算結果保留於 result.json。

只驗證本件 10-K 與六項 R1 的結構化數值。尚無證據判斷其他產業、年度或報表變體的成功率。此次取得 SEC 公開來源後離線執行，沒有使用 LLM 或 Embedding。

## 重跑

解壓本目錄 source-cache.zip 至本目錄。將 Stage 6B 與 Microsoft Holdout 的 source-cache.zip 解壓到相鄰 stage7-parser-statements/inputs，再以專案 Python 執行本目錄 replay.py。

[SEC 原始 10-K](https://www.sec.gov/Archives/edgar/data/909832/000090983225000101/cost-20250831.htm)
