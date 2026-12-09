# 獨立實驗｜動態財務範圍字典

2026-12-08。**向量找回一筆既有 Scanner 漏掉且可核對的定義，但擷取器未選入；進入第二階段的兩筆定義都可由既有 Scanner 找到，也無法安全改變九筆授權結果。建議結束本支線，維持正式流程。**

## 方法與既有工作的差異

既有 Hybrid Scope Discovery 已比較 glossary、iXBRL TextBlock、章節及候選縮減，也處理過 CAT MP&E 明示排除 Financial Products。BC-44／48 的局部或混合範圍防護與 BC-50 故障注入紀錄均作為控制。BC-45 記錄分類與完整性差異，BC-46／47／49 則各自處理利息口徑、報告與章節資料。Table Scope Proof 驗證的是特定表列的跨來源範圍證明。本輪新增的是**同一查詢在保存 dense 索引定位定義，與既有 Glossary 和 Scanner 對照**。

先從同一原始申報核對並凍結七項定義參考及九項授權控制，標記 source-audited provisional，未取得外部人工獨立覆核。源文字及確切案例可重驗，分母限於這批參考。Starbucks 及 CAT 各使用既有 text-embedding-3-small 段落矩陣，新增一支共用定義查詢向量。Starbucks 是較早的段落切分，因此 Top 15 另逐字核對現行原表身份；未唯一匹配的來源不具後續核准資格。CAT 矩陣 ID 與文字雜湊均匹配現行切分。

## 第一階段｜定義召回與擷取

| 來源方法 | Starbucks | CAT | 合計 |
| --- | ---: | ---: | ---: |
| 現行 Glossary | 0/3 | 1/4 | 1/7 |
| 既有 Scanner（含章節／iXBRL 與 Glossary 候選） | 3/3 | 2/4 | 5/7 |
| Vector Top 15，原文可驗證 | 0/3 | 2/4 | 2/7 |
| 既有 Scanner 與 Vector 聯集 | 3/3 | 3/4 | 6/7 |

CAT p0414 的「Consolidated – Caterpillar Inc. and its subsidiaries.」排第 15，補到 Scanner 漏掉的一項。Top 15 找回該定義，Mini 卻未提名。它只能適用於原文的 Supplemental Consolidating Data 分組，不能自動套至其他章節。CAT p0476 的合併政策排第 6，Scanner 已經由原表 TextBlock 找到。

Mini 批次擷取 **3 筆**，原詞組、摘錄與章節都可核對。獨立語意覆核接受 **2/3**。拒絕 CAT p0301 的分類，因原文定義 Corporate Items and Eliminations 為調節分組，未將其定義為 reportable operating segment。接受的兩筆均不在保守 Glossary，但**已有 Scanner 來源**。所以本批合格字典相對既有 Scanner 的新增量為 **0/2**。Starbucks p0428 為凍結召回分母之外的補充觀察，另存審核理由。

## 第二階段｜定義適用性及授權

| 已驗證定義 | 可查核的適用範圍 | 本輪候選適用 |
| --- | --- | --- |
| Starbucks p0428 | Item 8 Revenue Recognition 的合併營收及內部交易抵銷。可核對科目為合併營收 | REV 的 p0272、p0295、p0266 位於 MD&A，沒有這個段落的原文與章節綁定。對 INT、OCF 也不適用 |
| CAT p0476 | Item 8 Basis of Presentation 的財務報表及具有控制利益的子公司 | 不是候選 OCF 的科目定義，亦不證明 MD&A 中所有摘錄屬合併。對 p0323、p0342、BC-50 混合摘錄均不適用 |

逐筆保留同 accession、章節、科目及原摘錄詞組四項檢查。受測候選中有 **0/9** 筆具備全部適用條件，Baseline 與 Experimental 的結果一致。以固定原文判準，授權正例為 Starbucks INT、OCF 及 CAT 合併 OCF；三個 REV 候選、CAT 部門 OCF，以及 BC-48／50 控制為負例。BC-50 沒有提供合併期末現金增加的因果支持。

| 指標 | Baseline | Experimental |
| --- | ---: | ---: |
| TP／FP／TN／FN | 1／0／6／2 | 1／0／6／2 |
| Authorization Precision | 1/1 | 1/1 |
| Authorization Recall | 1/3 | 1/3 |
| 新增錯誤授權／減少錯誤拒絕 | — | 0／0 |

以上只評估九筆固定範圍與原因相容案例。即使找到同申報的合併政策，仍需要候選本身的來源綁定和獨立主張支持。兩件事都未透過模型分類予以取代。

## 成本與停止

只新增 **1 次查詢 Embedding（42 tokens）**及 **1 次 Mini（3,323 輸入／569 輸出 tokens）**。費用估算分別為 USD 0.00000084、USD 0.00505275，合計 **USD 0.00505359**。沒有重建財報 Embedding、呼叫 Sol／Final Answer 或修改正式 Scope Gate／Prompt／Graph。

向量檢索對一筆定義有新增定位價值，整體方法尚未增加可用的安全授權。依停止條件結束，保留固定判準、原始輸出及逐筆適用性。

[可離線重播 Notebook](dynamic-scope-two-stage.ipynb) · [凍結判準](frozen.json) · [Top 15](top15.json) · [原始擷取](extraction-raw.json) · [逐筆比較及候選字典](evaluation.json) · [成本](usage.json)
