# Stage 6C｜Support Role Classification Test

A 使用前輪 Evidence Span B 的保存回應。新 B 保留連續原文摘錄，同五題、同模型快照、相同題目和 Evidence Index。只在隔離 Evaluator 增加 irrelevant 角色及支持程度判準。Guard 原樣重播，覆核依保存原文完成，屬 provisional。

| 案例 | 預期角色 | A 模型角色／R2 | B 模型角色／R2 | B 經原文覆核的 Guard |
|---|---|---|---|---|
| Walmart p0443／存貨 | partial | partial／unsupported，仍引用 | context／unsupported，不引用 | partial。引文仍保留銷售成長與抵銷方向，模型誤降級 |
| Starbucks p0487／存貨 | incompatible | partial／partial | partial／partial | incompatible。現金流錯配仍須 Guard |
| Starbucks p0648／存貨 | context | partial／unsupported，仍引用 | context／unsupported，不引用 | context |
| Starbucks p0487／OCF | direct | direct／supported | direct／supported | supported，保留原因及抵銷 |
| Costco 淨銷售 | direct | direct／supported | direct／supported | supported，保留可比銷售及新倉庫等因素 |

角色準確率同為 3/5，改善 p0648、退步 p0443。內部一致性以角色、狀態與是否引用一致計算，3/5→5/5，但內部一致不等於原文支持。兩組各 5/5 引文逐字存在，三個主要引文完整性目標皆保留，口徑辨識 5/5。模型在 p0443 把「不完整」誤解為「沒有部分支持」，在 p0487 則把不同口徑的相關性誤當部分支持。

A 5,541 tokens，B 五次新呼叫 6,428 tokens（+887，約 +16.0%）。每題各一次，不能據此判斷穩定性。比較 JSON 保存逐題原文覆核、Guard 輸出、使用量與延遲；各個案 JSON 保存模型原始回應和輸入。使用專案 Python 執行 run.py 及 review.py 重跑，若引文變更需重新人工核對。

結論為 Partial，保留五題原文覆核及 Guard，暫不採用這版提示替代既有設定。正式 S3 維持隔離，本輪沒有開發多證據聚合。
