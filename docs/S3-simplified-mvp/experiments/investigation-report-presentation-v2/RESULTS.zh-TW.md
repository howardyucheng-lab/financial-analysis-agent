# S3｜Report Composer 使用者版呈現驗收

2026-12-08。依保存資料重新產生 Markdown、JSON，原輸出保留。修改只在 Composer 與相應離線測試。報告先呈現查核摘要，再分列已驗證數值、授權主張、勾稽與人工覆核。技術紀錄移至題尾。空白或不適用的區塊不顯示。Display Status 由既有 Registry、授權拒絕與勾稽狀態確定性組合，Execution Status 原樣保留。

## 修改前後

| 項目 | 原呈現 | 新呈現 |
| --- | --- | --- |
| 查核狀態 | 首先顯示執行狀態與原始 Requirements | 首先顯示問句狀態，再保留原始技術資料 |
| 財務數值 | 按指標逐條列印原始值 | 使用期間／數值／單位／原表引用表格，USD 顯示為 million，百分比保留兩位。JSON 值不變 |
| OCF 覆核 | 模型及 Scope 分筆展示同一證據 | p0327 合併為一張卡，同一摘錄只列一次，附原拒絕碼、易讀說明及具體後續核對 |
| 勾稽與其他缺口 | 技術式顯示各筆資料 | 先展示 USD 7.90 million 未解釋差額，並保留其他未滿足需求 |
| 候選篩選 | 模型輸出與拒絕紀錄直接列出 | 待覆核候選合併，必要背景最多一筆。完整 Top 15 由原逐題紀錄回查 |

[原 Starbucks Graph Composer 報告](../sbux-final-langgraph-e2e/live-01/composer/investigation-report.md) · [更新後 Starbucks Graph Markdown](SBUX-Graph/investigation-report.md) · [更新後 Graph JSON](SBUX-Graph/investigation-report.json) · [更新後遷移前 CLI 對照報告](SBUX-CLI/investigation-report.md)

## 離線驗收 Scorecard

| 項目 | 分子／分母 | 依據 |
| --- | --- | --- |
| 報告覆蓋 | 22/22 題 | 最新 Graph、遷移前 CLI 各 11 道保存題 |
| 原財務值、查核狀態、授權主張與缺口一致 | 22/22 題 | 逐題對照原始 JSON。格式化僅用於 Markdown |
| 原有授權主張保留 | 4/4 | Graph 一筆與 CLI 三筆。覆核卡未轉成正式主張 |
| 新增未授權因果主張 | 0 筆 | 不從模型判定產生正式主張或新增原因結論 |
| 指定驗收狀態 | 通過 | 最新 Graph 的 OCF／INT 是財務範圍待確認，INV 是證據不足，OPI 部分回答，CA／CL 已回答，DEBT 勾稽未完成。Graph 的 OPM 保留拒絕，CLI 的 OPM 維持已回答 |
| 檢索、模型分類、授權與因果覆蓋評估 | N/A | 本輪只重製呈現，保留原引擎結果，無新增可評估模型輸出 |
| API、Token、成本 | 0、0、USD 0 | 沒有付費回歸或 E2E |
| 回歸測試 | 194/194 | [完整 pytest 紀錄](regression.xml)，最後呈現調整另通過 8 項 Composer 測試 |

同一 Passage ID 的不同摘錄有各自編號，Mini、Sol 及 Python 紀錄指回對應摘錄。若既有 JSON 沒有獨立逐欄語意判定或合併貢獻說明，報告只呈現已有資訊。使用者可回查原文後作人工判斷。

## 修改清單與界線

- [Composer](../../../../scripts/s3_report_composer.py) 新增報告狀態、表格顯示、逐段去重及依拒絕原因產生覆核說明。
- [測試](../../../../tests/test_s3_report_composer.py) 新增最新 Graph 狀態、歷史 OPM 對照、候選去重及跨階段摘錄對應。
- 遷移版凍結清單中只有 Composer 變更，其他 66 份檔案的雜湊一致。R1、R2、R3、Authorization、Registry、Retrieval、Prompt、Schema 和 Graph 未修改。原候選指紋保留為前版基準。[原始值與影響範圍核對](verification.json)

停止於本輪離線驗收，等待人工覆核。新的 LangGraph E2E 與五家公司正式驗收另行啟動。
