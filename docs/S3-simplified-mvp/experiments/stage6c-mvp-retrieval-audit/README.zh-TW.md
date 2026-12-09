# S3 MVP v1｜Retrieval Recall 稽核與凍結

2026-12-04。將目前 CLI、B2 路由、數值組裝、提示與主要依賴的 SHA-256 保存為 MVP v1 基準。這是可核對的基準清單，未建立 Git 標籤，未修改正式排序、候選上限、模型或回退入口。

| 案例 | 起始排序 | 進入模型前 | 判定 |
| --- | --- | --- | --- |
| NVIDIA 營收 live-p0387 | 同一 FY2025 10-K、原查核問句與 Embedding 模型重建。敘述段落 cosine 排序並去重後第 **110**，相似度 **0.32099**。重建 Top 15 的 ID 和順序與即時紀錄完全一致。 | MVP 即時路徑使用敘述向量 Top 15，沒有 Cross-Encoder 或敘述與表格候選合併重排。該段未進入 Evaluator。 | 原文與段落存在，屬初始排序未召回。它直接說明當期合併營收的核心驅動。 |
| Walmart 期末存貨 p0443 | 既有 Stage 6C 隔離資料中，全域第 **9**、Paragraph 第 **8**。 | Cross-Encoder 降至第 **26**，未入實際合併的 Top 15。 | 流失的是經原文核對的部分支持。段落把存貨及應收款增加連到較高銷售成長，未分別量化或完整解釋期末存貨。 |

兩筆來自不同流程。Walmart 的排名是歷史 Cross-Encoder 路徑，不能當成目前 MVP CLI 的重跑結果。NVIDIA 屬同配置重建值，原即時執行只保存 Top 15，未保存全向量。因首次讀取既有 Walmart 紀錄時欄位名稱用錯，NVIDIA 向量重建實際執行兩次，共 12 次 Embedding 呼叫、111,240 Tokens，牌價估算 USD 0.00222。生成式模型呼叫 0。重建結果與來源保存於 audit.json。

## 凍結後第一優先

以保留的 Top 15、模型及題庫作為比較基準。先量測 NVIDIA 類的初始召回，以及 Walmart 類的重排流失，並將直接證據與有效部分線索分開評分。兩筆案例是診斷用，不能用來證明整體 Recall 或決定一套新排序。維持目前有來源的數值、引用與缺口作為 MVP v1 交付基準。

[現行 MVP 實測](../stage6c-mvp-live/README.zh-TW.md) · [歷史 Walmart 排名](../r2-recall-audit/r2_recall_audit.md) · [NVIDIA 原始 10-K](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000023/nvda-20250126.htm)
