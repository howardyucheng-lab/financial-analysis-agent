# S3｜MDLZ FY2025 單次正式驗收

2026-12-09。準則經專案開發者確認後凍結，評分資料與模型輸入分離。正式一鍵入口以已鎖定 FY2025 accession 0001628280-26-005345 及 FY2024 原始 10-K／保存 Company Facts 重播 SEC 來源。compiled Company 與 Question Graph 完成一次，無重跑。新的正式執行指紋 280762435cce43d48aa87f690f81b2ee3e81665d9af20022dc20f77825a3893a 執行前後一致。承接來源包含較新 Composer，核心其餘檔案與遷移版一致。

## Evaluation Scorecard

| 指標 | 實跑結果與依據 |
| --- | --- |
| 財務事實正確率 | 16/16，兩期已採用篩選事實逐筆對回合併原表的 Concept、單位、期間、值及錨點 |
| 訊號 | 10/13 可計算、10/10 獨立重算一致，另外三項正確標為不可計算。4 項觸發、6 項未觸發。凍結基準的 5 項均一致 |
| 自動題與完整流程 | 7/7 題完成，含五道敘事及兩道原表題。只建一次文件索引，七次查詢檢索 |
| Retrieval | Q_REV 的凍結正例是 Partial p0345，Inclusive Recall 0/1、Hit 0/1、MRR 0。Strict Recall 為 N/A，凍結集合沒有 Direct 正例。全 Top 15 Precision 及其他題的召回 N/A，沒有完整覆核分母 |
| Evidence Classification | 凍結的歐洲負例 p0365 排第 13，Mini 保留局部限制、Python 拒絕。此對照 1/1。全批分類正確率 N/A |
| Requirement 狀態 | 14 項，6 Supported、1 Partial、7 Unsupported |
| 敘事組答／原因覆蓋 | 2/5 題觸發 Final Answer。可採用的自動原因解釋 1/5（OPM）。REV 只生成報導營收變動數值 |
| 主張／引用 | 4/4 主張及 7/7 引用使用次數與已核對原文一致。未授權因果主張 0 筆 |

7 題為 Q_OPM_001、Q_NPM_001、Q_REV_001、Q_OPI_001、Q_NET_001、Q_CA_001 及 Q_CL_001。明示缺項涉及利息費用兩期與現金流對長債比率。不得將 unavailable 解讀成公司沒有揭露。

## 原文、授權與待覆核問題

- **OPM** 的三項主張均可由 p0352 逐項核對。兩期約 17.4% 至 9.2%，原因為衍生工具市價評價變化、調整後利益率下降、收購相關項目及 ERP 成本，保留重組及無形資產減損較低的抵銷。數值引用另含原表營收與營業利益。
- **REV** 的 p0345 未入榜，屬凍結正例漏檢。另有 p0338 排第 5，確實提供合併營收因果，但逐字摘錄沒有現行 Gate 可辨識的合併語詞或章節，Python 保守拒絕。p0343 Partial 獲授權，最後僅陳述營收增加 USD 2,096M、約 5.8%，引用與原表一致。p0365 歐洲負例拒絕，沒有錯寫為全公司原因。
- **CA／CL 客觀題缺口（BC-53）**：兩題均為 R1／R2 Unsupported。主表第 90 表已定位，篩選也已採用流動資產與流動負債總額，然而該表使用 ASSETS／LIABILITIES 大標直接列組成、再以 Total current assets／liabilities 小計結束。結構化組成掃描等待獨立 Current Assets／Current Liabilities 段首，因此兩道題均未組出清單。報告正確保留缺口，建議由專案開發者決定是否接受此覆蓋限制。本輪沒有放寬原表規則。

## 執行用量

| 階段 | 次數 | 輸入／輸出 tokens | HTTP 秒數 | 帳本估算 USD |
| --- | ---: | ---: | ---: | ---: |
| Embedding | 13 | 61,153／0 | 9.84 | 0.00122306 |
| Mini | 5 | 14,089／4,522 | 22.39 | 0.03091575 |
| Sol | 3 | 6,910／1,857 | 24.99 | 0.05312000 |
| Final Answer | 2 | 6,078／391 | 4.04 | 0.00631800 |

共 23 次，費用 **USD 0.09157681**，牆鐘 **99.07 秒**，低於本輪 USD 0.50。已停止，未啟動 UNP 或 ORCL，可由人員覆核 CA／CL 與既知覆蓋後再決定。

[Graph trace](live-01/workflow-trace.json) · [Composer 報告](live-01/composer/investigation-report.md) · [原表、訊號與逐題核對](audit.json) · [執行及費用](execution.json) · [判準凍結](approved-reference-freeze.json)
