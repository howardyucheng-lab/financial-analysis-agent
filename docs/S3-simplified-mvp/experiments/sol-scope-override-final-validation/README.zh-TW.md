# S3｜Sol Scope Override 最終有限驗證

## 凍結與人工確認

四筆候選均來自保存的 SEC 10-K。使用現行解析器取得逐字原文、段落 ID 與章節。以 Direct 作為純 Python 分支探針，四筆均回傳 `unconfirmed_financial_scope`，且 `unmapped_local_scope_decision()` 均未命中。這項探針沒有呼叫 Mini，無法預測實際提名。

| 案例 | 原表位置 | 預期 Sol | 預期授權 |
| --- | --- | --- | --- |
| Microsoft 合併營收，FY2025 | MD&A p0314 | Aligned | Scope Direct |
| Caterpillar 旗下 Cat Financial，FY2025 | MD&A p0330，子公司契約利息保障倍數 | Mismatch | 拒絕 |
| Microsoft 365 Commercial，FY2025 | MD&A p0322，產品與雲端服務營收 | Mismatch | 拒絕 |
| Caterpillar，FY2025 | MD&A p0322，局部營運資金來源與合併期末現金並列 | Unknown／Mismatch | 拒絕 |

[人工判準](human-reference.json) 保存同一 10-K 的佐證段落及原表錨點。[模型輸入](model-inputs.json) 只含查核問題、來源、原文、章節與階段設定。Sol 的 Mini 評估欄位在實際執行時才由真實輸出填入。[凍結指紋](freeze-manifest.json) 保存兩份資料及正式程式依賴的 SHA-256。判準不隨新模型輸出而修改。

Microsoft 產品段落的舊 Mini 曾評為 Context。現行 Mini Schema 也沒有專用的契約利息保障倍數或期末現金科目，可能回傳 unknown basis。若實際輸出落入既有 B2 或其他前置關卡，保留該結果並排除於真正進入 Override 的分母。兩筆 CAT 測試共享一份 10-K，四筆結果只適用於這組樣本。

## 擬議隔離路由

1. 各題以正式 Mini Evidence Evaluator 的既有 Prompt、Schema、模型及 2,600 輸出 token 上限評估一次。保留原始輸出，執行逐字引用、來源、期間、會計口徑、支持性提名與現行 Python Scope 檢查。
2. 只有真實 Mini 通過 Direct 提名與前置關卡，且 Python 因辨識不足拒絕時，送入原 Scope Review 的 Sol Prompt。沿用已保存 Scope Review 的 Sol medium 與 1,200 輸出 token 上限；正式 B2 的 5,200 上限屬於另一階段。傳入的 Mini 評估含 R2 判斷、段落評估和該摘錄連結，與原文、章節及期間一起保存。
3. 只有 Aligned 且 Sol 逐字引文可核對至同一支持性摘錄時才可以模擬解除 Scope 限制。人工判準只供回應後評分。前置關卡排除、Sol 過度保守，以及 Sol 判 Aligned 但客觀驗證失敗，分別記錄。若沒有真實負向提名進入 Sol，就把 Sol 負向驗收標為不足。模擬提名可另行核准並獨立記錄。
4. 每題至多一次 Mini 和一次 Sol，不重試。出現新增錯誤授權時停止並記錄 Bad Case。正式流程與 Final Answer 尚未整合或執行。

## 預算與執行狀態

原共享 SQLite Ledger 已以唯讀方式核對。128 筆已結算 **USD 0.37403487**，4 筆用量未明仍保留 **USD 0.39097400**。共享上限 **USD 1.00**，目前可用 **USD 0.23499113**。

按帳本保守費率，規劃 Mini 每筆 2,500 輸入／900 輸出 tokens，約 **USD 0.005925**。Sol 每筆 1,800 輸入／450 輸出 tokens，約 **USD 0.0135**。四組都呼叫時共約 **USD 0.0777**。實際執行擬使用既有序列化請求保守預留公式與共享帳本，另外限制本輪最多 **USD 0.15**。逐筆送出前核對兩項額度，預留不足即停止並保留已完成資料。估計費用會隨實際路由及 token 用量變動。

本次完成準備與凍結，新增 API 呼叫 **0 次**。等待專案開發者確認四筆判準與預算後，才執行真實模型驗證。
