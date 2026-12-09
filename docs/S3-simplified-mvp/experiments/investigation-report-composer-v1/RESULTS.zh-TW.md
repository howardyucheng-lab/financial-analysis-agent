# S3｜Investigation Report Composer v1

2026-12-08。Composer 讀取已保存的 S3 逐題輸出，獨立寫出 JSON 和 Markdown。純 Python 模板將原表數值、授權主張、結構化勾稽、模型提名及拒絕理由、後續查核分開呈現。相同輸入會得到逐位元組一致的報告，缺少欄位會顯示保存狀態。既有執行產物保留原樣。

只有原執行已生成且引用可對回授權來源的主張，會出現在 Authorized Explanations。Mini／Sol 提名、判定理由和摘錄放在 Review Observations。這些摘錄是人工覆核材料。缺口描述限於本次保存證據和現行驗證結果。沒有重新計算財務指標或覆寫 Registry。

## 驗收 Scorecard

| 項目 | 結果 | 核對依據 |
| --- | ---: | --- |
| 報告生成覆蓋率 | 19/19 | Starbucks 11、PEP 5、KO 1、CAT 1、Apple 1 |
| 保存數值、授權主張與 Requirement 狀態一致 | 19/19 | 逐題比對原財務指標、授權主張、Requirement 與執行狀態 |
| 授權主張保留 | 5/5 | 逐筆比對既有 Final Answer 主張及引用 |
| 新增未授權因果主張 | 0 | Composer 模板無產生新因果主張，拒絕及未核對候選僅列在覆核區 |
| 待覆核證據可追溯率 | 45/45 | 每筆保存紀錄均有證據 ID、摘錄與可對回原候選的來源 |
| 勾稽一致率 | 2/2 | 比對 Starbucks 長債與 KO 現金流調節的完整既有物件 |
| 完整 pytest | 187/187 | 含同輸入逐位元組一致、保存資料不變、來源追溯、缺欄及拒絕主張控制 |
| 財務、訊號與檢索模型成效 | N/A | 此次只整理保存資料，未執行新 E2E、檢索、分類或組答。原公司驗收數據仍在各來源實驗 |
| 新增 API 次數、Token 或費用 | 0、0、USD 0 | Composer 與測試只讀本機保存資料 |

Starbucks 的 OPM／OPI 保留完整及部分授權主張。OCF／INT 的候選、原文及 Scope 拒絕可對照。REV／INV 的局部或口徑線索保持待覆核。長債保存 USD 7.9M 未解釋餘額及融資列。CA／CL 保存客觀查核，NET／NPM 留原缺口。模板可以呈現可追溯的數值及理由；若保存的判斷理由本來簡略，Composer 僅呈現現有資訊，不會補推原因。

## 修改與使用

- 新增 [獨立 Composer](../../../../scripts/s3_report_composer.py) 和 [回歸測試](../../../../tests/test_s3_report_composer.py)。
- 以五家保存結果產出各自的 JSON 與 Markdown。來源檔案一致性及核心 60 份雜湊皆已核對，候選指紋仍為 952e04a4d565ba5df1271f364bc9282fedcede8e83fec956de25794469cd9ab2。
- 從 Repository 根目錄執行 scripts/s3_report_composer.py，提供 --source 保存執行目錄及 --output 新目錄。已有輸出目錄時拒絕覆寫。

[Starbucks 完整 Markdown](SBUX/investigation-report.md) · [Starbucks JSON](SBUX/investigation-report.json) · [跨公司驗證摘要](verification.json)
