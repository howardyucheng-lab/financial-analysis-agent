# Stage 6C 最終驗收｜Partial

相同題目、各公司相同候選索引及相同模型與回答提示，完成 18 題 A15 與整合版配對答案。Apple、Walmart 的索引表格只涵蓋 Stage 6B 已驗證列。整合版帶入 Python 指標、完整報表名稱與來源。

| 指標 | A15 | 整合版 |
|---|---:|---:|
| R1 supported | 11/18 | 18/18 |
| R2 模型 supported | 8/18 | 12/18 |
| R2 口徑檢查後 supported | 8/18 | 11/18 |
| 最終答案完成 | 18/18 | 18/18 |
| 完整答案正確率 | Not Verified | Not Verified |

18/18 題保留 Verified R1，沿用 63 筆已核對期間值及 15 筆保護列，Overflow 與 Unresolved 防護沿用已驗收合併器。Apple、Walmart 營業利益率補入 Python 值後 R1 均 supported；六個流動資產／負債案例補入完整報表名後 R2 均 supported。

## 原文抽查與 Bad Cases

- Starbucks OCF 的 p0487，以及 Walmart OCF 的 p0400、p0441，支持各自當期的管理階層說明。其他未逐筆審查的引用為 Not Verified。
- Starbucks 存貨將 p0487 誤評為直接支持，規則因現金流口徑降為 unsupported。整合答案雖保留 R2 缺口，卻漏寫兩期存貨金額。
- Walmart A15 存貨回答稱只有一期，實際引用列有兩期。整合答案依原表正確呈現兩期與約 2.8% 年增，原因仍保留缺口。
- 三次回答將指標 ID 當引用，重跑時透過已驗證的指標映射回原表 ID，未知 ID 仍被拒絕。實驗共 36 次評估、39 次答案生成，無新增 Embedding。
- 下一步將已驗證數據以 Python 固定組裝到答案，並完成剩餘來源覆核。Microsoft Holdout 未重跑。

逐題結果見 comparison.json，各組 JSON 保留實際輸入、原始模型答案、口徑檢查、引用及缺口。

Recorded tokens: 275,240.
