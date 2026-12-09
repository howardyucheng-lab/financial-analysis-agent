# B1 語意覆核整合與 BC-57 修正｜離線驗收結果（候選 runtime，待凍結核准）

2026-12-09，Claude 實作與整理。依據是專案開發者核准的 B1 架構（[實驗結果](../semantic-adjudication-pilot/RESULTS.zh-TW.md)）與 BC-57 Python 修正（[覆核後續評估](../independent-review-followup/ASSESSMENT.zh-TW.md)）。

**範圍**
- 只做離線驗證：沒有呼叫 API，也沒有執行 E2E。
- 既有評分、Held-out 結果、歷史凍結紀錄及舊重播輸出（bc57／bc58／bc61／bc62 資料夾）都沒有修改。
- 沒有新增其他核心功能。

## 1. 候選 runtime

| 項目 | 值 |
| --- | --- |
| 候選 runtime SHA-256 | `60da5a12f7f534aa136e7280cc7840e3f7115d58cc46eabb5ad36508a4cf4375` |
| 取代 | `da2f8ed9b0980d095fac3b3305e991722c4775ad60d5615ee79754a6c145ce20`（freeze `1ef25b0`） |
| 檔案集合 | 70 個檔案，與 `da2f8ed9` 相同，沒有新增檔案 |
| 改動檔案 | `scripts/run_s3_mvp.py`、`s3_accounting_basis.py`、`s3_metric_alignment.py`、`s3_reconciliation.py`、`s3_delivery_report.py`、`s3_workflow/routing.py` |
| 指紋檔 | [candidate-fingerprint.json](candidate-fingerprint.json)，由 [fingerprint.py](fingerprint.py) 產生 |

## 2. 新舊 runtime 差異

| 項目 | `da2f8ed9`（舊） | 候選版（新） |
| --- | --- | --- |
| **F3**：引文寫出題目指標，但引言講的是另一個指標（覆核反例 R4） | 因引文寫出題目指標而保留 | Python 標為「需要語意覆核」，送 Sol |
| **F1**：同一段同時寫歸母淨利和不分口徑的淨利，且損益表不是 `no_nci`（覆核反例 R1） | 視為歸母口徑，保留 | Python 標為「需要語意覆核」，送 Sol |
| **F3b**：引言同時點名題目指標和另一個指標，段落本身沒有寫出題目指標 | 保留 | **直接拒絕**（`ambiguous_financial_metric`）。調整後指標（如 Adjusted Operating Income）視為同一指標族，不觸發 |
| Sol 覆核 | 無 | 只在 F1／F3 觸發時使用。Sol 對該段落給出 direct 或 partial、期間相符、basis 等於 Sol 自己的目標口徑且不是 `unknown`，才恢復原本角色 |
| 保守拒絕 | — | 以下情況一律拒絕：Sol 沒有列出該段落、判為 none、basis 不符或為 unknown、呼叫失敗或無法解析。呼叫失敗時，該題整題為 unresolved |
| 確定性否決 | BC-61、BC-62 既有否決 | **完全保留**。Sol 只能恢復 F1／F3 檢查前的角色；之後的指標、口徑、期間、範圍、OCF 方向否決照常生效 |
| 路由 | Mini 後依 T2／T3 決定是否送 Sol | Mini 後再以純文字計算 F1／F3。任一觸發就送 Sol；如果原本就要送 Sol，沿用同一次呼叫，不另外呼叫 |
| **BC-57** | 現金流量表沒有 ProfitLoss 也沒有 NCI，就以 NetIncomeLoss 起算；理由寫「淨利等於合併損益」 | 損益表口徑（BC-61 讀取）若為 `nci_present`，**拒用 fallback**。損益表口徑改在對帳之前讀取。理由只陳述實際檢查到的內容，`unknown` 會照實揭露 |
| 報告 | — | 新增拒絕原因 `ambiguous_financial_metric`、`semantic_review_unconfirmed` 的說明文字；需要人工覆核的提示會寫明必須由 Sol 確認 |
| 紀錄 | — | 題目紀錄只在有風險時加入 `semantic_risk`；檢查欄位加入 `semantic_review`（是否確認、Sol 的 support 與 basis） |

**與實驗設計的一處差異（已揭露）**
- 實驗中，R01、R03、R06 也送給了 Sol。
- 正式整合時，這三案屬於既有的確定性否決（引言講的是別的指標，引文也沒寫出題目指標），依核准條件 3 **不交給 Sol**，仍直接拒絕。
- 兩種處理在實驗中的結果相同，都是拒絕。

## 3. 測試

完整回歸 **330/330 通過**（[regression.xml](regression.xml)）。原本 299 項，新增 31 項，並依核准的行為更新 2 項既有測試。

| 類別 | 測試 |
| --- | --- |
| 偵測（單元） | F3 對 S03、S04 觸發；引言點名題目指標時不觸發；F3b 對營收與營業利益都直接拒絕；多指標引言下，段落自己寫出題目指標時保留；調整後指標不構成歧義；既有 `financial_metric_mismatch` 不變；F1 在 `nci_present`／`unknown` 觸發；`no_nci` 時確定性通過；其他口徑判定不變；兩項檢查仍只能否決 |
| **路由整合（不呼叫 API）** | 經由真實的 `run_question` 流程，以 stub 取代模型呼叫：觸發後送 Sol，Sol 確認則授權；Sol 判為 none、沒有列出、basis 不符或為 unknown 時拒絕；Sol 失敗時整題 unresolved；原本就走 Sol 時只呼叫一次；沒有觸發時不呼叫 Sol；Sol 無法推翻指標否決；Sol 無法推翻口徑否決；F1 未獲確認時拒絕；LangGraph 的 `after_mini` 路由 |
| BC-57 | 損益表 `nci_present` 時拒用 fallback；`no_nci` 時照實記錄；runner 先讀損益表口徑；**覆核反例 R5**：損益表植入 NCI 事實後，BC-61 讀為 `nci_present`，fallback 被拒 |
| 既有測試更新 | BC-62 的多指標引言測試改為預期 F3b 拒絕（依核准的新規則）；BC-62 runner 重播的測試輔助函式改為帶入保存的 Sol 結果，與 runtime 相同；BC-57 的 fallback 理由字串更新 |

LangGraph 等價測試（SBUX、PEP、KO）全部通過：沒有風險的題目，紀錄格式與保存結果完全相同。

## 4. 四組歷史重播與路由重播

由 [replay.py](replay.py) 執行，輸出在 [replay.json](replay.json)。比較對象是凍結 commit `1ef25b0` 中的模組與目前工作樹。

| 重播 | 範圍 | 結果 |
| --- | --- | --- |
| BC-62＋B1 指標 | 137 筆保存題目紀錄、74 筆授權項目，其中 5 筆受引言管轄 | **0 筆改變** |
| BC-61＋B1 口徑 | 淨利題的 2 筆項目，損益表口徑由各次保存的財報讀取 | **0 筆改變** |
| BC-58 擴充 | 模組內容與凍結版相同（只差行尾 CRLF）；重新擴充的結果與已提交的 bc58 重播完全相同 | **不變**（5 題有擴充） |
| BC-57 對帳 | 10 份保存財報，狀態與所有數值逐列比較 | **0 份改變**。使用 fallback 的 2 份（UNP 兩次執行）損益表口徑都是 `unknown`，fallback 照舊使用，理由照實揭露 |
| 路由 | 89 筆有 Mini 結果的紀錄，重算 F1／F3 觸發 | **0 題新增 Sol 呼叫** |

另有 2 筆早期紀錄沒有保存財報，無法重播，維持既有揭露。

**對既有結果的影響**
- 保存的 E2E 輸出在新 runtime 下：授權、對帳數字和路由都沒有改變。
- 正式評分（`mvp-final-scores.json`，Human-approved）、Held-out 結果（`bb9bd377`）及 Final Composite Evaluation 都不需要調整。

## 5. 未驗證與揭露事項

1. **新路由沒有真實模型的端到端證據**：保存紀錄中沒有任何題目會觸發 F1 或 F3，觸發路徑只由 stub 測試驗證。MDLZ 營收題 E2E 計畫見 [E2E-PLAN.zh-TW.md](E2E-PLAN.zh-TW.md)；那一次執行**不一定會觸發**新路由。
2. **E2E 證據的 runtime**：最終評分的 E2E 證據仍然來自 `da2f8ed9`（MDLZ）與 `1c7a5f6b`（其他四家）。候選 runtime 只能以離線重播證明這些輸出不變。
3. **Sol 判斷的樣本小**：語意覆核實驗只有 8 案、3 輪，見實驗結果的限制一節。
4. 測試、重播和指紋都由實作者（Claude）執行，**尚未經獨立覆核**。
