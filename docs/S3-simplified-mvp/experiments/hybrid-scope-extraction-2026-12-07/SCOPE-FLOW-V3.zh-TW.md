# Scope 資料流與 candidate_id｜隔離實驗

## 結果

以保存的 CAT BC-44 實際 Mini 輸出與候選進行離線回放，p0342 未授權、p0323 保留 direct。擴充既有 Evaluator Schema 的隔離包裝加入 `scope_names` 並延伸原 Prompt；尚未對此擴充版呼叫 Mini，也未接入正式流程。section_path 與模擬 Mini 名稱可合併去重；排除條款文字可以提出名稱候選，不預設為已證實範圍。通用標題 stop-list 處理 Item 7、Sources of funds 等；此次 CAT 保存候選最後保留 MP&E 和 Financial Products，但這不證明 stop-list 對其他公司完整，也不證明不存在錯誤過濾。

對未知名稱，原型先匹配同 accession 的段落名稱與定義格式，無候選時回 unknown；可注入語意查找 callback，但**尚未串接實際 Embedding、既有語意搜尋或上下文擴充**。風險掃描目前只覆蓋部分英文排除句型與 section_path，未涵蓋所有公司寫法，不能視為完整的 Python 高風險掃描。已知來源有明確排除且 provisional 時可限制；不得單靠 provisional 核准；未解決或衝突保留缺口。Accounting Basis 與 Period Alignment 原程式未更動，離線 Adapter 也未重跑其完整管線。

## 固定索引的模型測試

保留的 CAT `Financial Products` 候選編為 `c1` 等固定 candidate_id，模型只收到編號及原文；Python 以編號還原 accession 與位置，並驗證逐字引文。一次 GPT-6.2 Sol medium 實測，回傳 `c2`，來源與引文驗證通過；模型將 scope_type 標為 unknown，Validator 維持 unknown，沒有升格 verified。模型語意判斷尚未獨立人工核准。

本次使用 440 input、157 output tokens，耗時約 4.54 秒，依本地費率估算 USD 0.00377，非帳單成本。存檔包含輸入、原始回應、usage 及驗證。固定索引測試不是完整端到端驗收；Validator 對 scope 與 candidate_id 的請求項目綁定仍須加強，目前只核對來源池、accession 和引用。

## 測試與未完成工作

離線 pytest 7 passed，包含候選索引、錯誤引用、標題、模擬 Mini 遺漏、字典衝突與有效 partial；CAT 實際回放結果見 `scope-flow-v3-replay.json`。排除句型辨識、語意候選不足處理與例外測試尚不完整。

正式端到端尚未執行：原型尚未整合正式 Mini、既有語意檢索與 Final Answer，也尚未完成真實模型及來源核對的整體驗收；不能以離線單元測試取代。建議先補齊這些資料流及 source ID 對應約束，再於餘額內執行。原程式、R1、排序、會計基礎與期間規則均未修改；沒有把模型結果寫入正式 Scope Dictionary。
