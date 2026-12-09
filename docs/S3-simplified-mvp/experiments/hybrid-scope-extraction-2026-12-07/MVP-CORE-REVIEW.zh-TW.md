# S3 MVP 核心範圍與離線驗收

## 本輪決策

暫停 Hybrid Scope Discovery、動態字典、Sol Scope Resolver、批次範圍辨識與額外語意搜尋；保留既有實驗。正式流程維持 Hierarchical Section Metadata、`filing_scope_definitions`、`authorization_role`、Accounting Basis 與 Period Alignment。未因提升回答完整性更改 Prompt、檢索、模型或正式程式。

## 目前實作與邊界

正式入口將原文與 section_path 送入 Mini；其後先走 `router.objective` 的來源與逐字引用檢查，再排除可識別的僅前期揭露，交由 `authorization_role` 依已辨識的範圍決定授權；未獲授權時 Registry 保留缺口。合併貢獻或區域營收部分資訊在既有條件下可保留 partial，不能推廣為整體完整原因。若範圍未能辨識且沒有明示合併依據，授權回傳 unconfirmed。

已知限制：這些都是有限規則。未知範圍未必能自動發現；明示 consolidated 關鍵字的判斷也不是完整語意證明。Final Answer 依授權 evidence 與 Prompt 產生，引用 ID 存在不代表每一主張真正受原文支持。不能把此次回放或格式檢查視為全面防止錯誤主張。當需求本身缺 scope 時，現有題庫預設目標為合併，不等同能將未知證據自動確認為合併；仍需驗證實際來源。

## 本輪測試

正式專案既有完整 pytest：146 項測試執行成功。新增隔離測試 `test_mvp_core_review.py` 5 passed：

- CAT：以保存 p0342、p0323 原文及現行授權函式重算，前者拒絕、後者保留；保存的 Final Answer payload 不含 p0342 並含 p0323。
- 未知範圍：無明示合併依據時拒絕；明示局部影響合併的模擬例子保留 partial。
- Apple：以已保存 p0287 原文重新執行區域授權，維持 partial，不能擴張為合併原因。
- KO：使用保存的 Mini 引文與財務期間，重新執行 `prior_only_disclosure`，確認前期文字被排除。
- Starbucks：檢查保存的 R2 守衛回覆與 Registry，現金流存貨調整未被授權作為期末存貨變動原因，保留缺口；此項是保存輸出核對，並非重新呼叫模型或重新執行語意判斷。

這些測試未驗證所有公司的範圍、全部模型輸出及每個主張；Apple 的來源是先前已核對引用，部分貢獻用模擬資料。CAT 使用保存候選與引用，不是新 E2E 或新模型回答。既有正式程式未因本輪觀察被修改；BC-44 的 CAT 指定案例回放通過，跨公司未知範圍仍待查核。

## 正式驗收現況

保存的 formal-summary 顯示 CAT Holdout 2/13 個訊號可用、11 個 unavailable；NVDA 保存一鍵結果 10/13 可用、3 unavailable；KO 保存一鍵結果 12/13 可用、1 unavailable。這些屬該次輸出，不代表所有數據都已再次原表核對或可以推出跨公司比例。保存的 `observed_requirements` 記錄 13 道題的 Requirement IDs，不能取代 15 題、31 項的真實語意與引用驗收；缺乏等效資料的部分仍須依正式驗收計畫確認。尚未確認所有阻擋項已關閉，不宣稱 MVP 通過。

CAT 11 項 unavailable 的保存報告顯示共同缺項涉及營收、營業利益、淨利、利息費用及長期債務；診斷包含 `concept_mismatch`、`statement_location_mismatch`、`no_eligible_annual_fact` 和 `concept_or_usd_unit_missing`。這是程式報出的具體現象，尚不是各項資料缺失根因的最終判定，也不能據此認定原始財報沒有數值。

本輪未呼叫付費 API；剩餘共享 USD 1 預算以驗收帳本實際紀錄為準。後續優先依已凍結矩陣核對訊號 unavailable 原因、15 題與 31 Requirements 的來源及狀態、Final Answer 每項引用與缺口，重用可比較產物；僅對實際阻擋項修正，不將回歸通過誤稱正式 E2E 通過。
