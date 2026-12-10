# S3 Workbench V1.0｜應用範圍凍結與發版準備

日期 2026-12-10。分支 `feature/web-ui`。由 Claude 準備，未經獨立覆核。**尚未推送、尚未合併 main、尚未建立 tag**，這三件事都需要專案開發者授權。

## 1. 凍結

| 項目 | 值 |
| --- | --- |
| 應用範圍 | **已凍結**（專案開發者 2026-12-10 指示），紀錄見 [app-freeze.json](app-freeze.json) |
| 應用指紋 | `e28996c0836c…`：153 個檔案（2026-12-10 加入 MSFT、NVDA 後重新凍結，原值 `9d2ef7cea150`，見 [demo-msft-nvda](../productization/demo-msft-nvda/RESULTS.zh-TW.md)），包括 `app/` 下所有追蹤檔與桌面啟動檔。檢查指令：`python docs/S3-simplified-mvp/release-app-v1/app_freeze.py --check` |
| 凍結時的 commit | `c30fc36`（原為 `478f0e3`） |
| 核心 runtime | `382dd147`，本次未變動，紀錄見 [freeze.json](../experiments/s3-components-refactor/freeze.json) |

**V1.0 包含：**
- 四個頁面。
- Cached Demo（9 筆，預設 MSFT，NVDA 排第二）與受控的 Live Analysis。
- 最新年報或指定年度年報。
- Direct Answer。
- Evidence Decision Trace。
- 人工覆核與報告核准。
- Audit trail。
- 三種下載：Markdown 報告、AI JSON、review package。

**延後到之後的版本：**
- PDF 匯出與報告視覺設計。
- Human-supplied evidence 的送出功能。
- 核心問題 C1–C3。
- Guide Mode、Azure 身分與部署、Docker、CI/CD 啟用。

## 2. Markdown 報告（V1.0 格式）

報告依序為：
1. 人工覆核狀態：報告決定、覆核者、各題決定總表。
2. 各題內容：
   - Direct Answer，與 Investigation 頁使用同一個 `answer.build()`。
   - 已驗證數字，附單位與 iXBRL 來源。
   - 授權說明與原文引文。
   - Evidence assessment：要求、數字、未授權的候選證據、引擎原始缺口文字。
   - 該題的人工決定與覆核者備註。
3. 限制。
4. Audit 資訊：事件數、hash chain、AI 報告 SHA-256，以及 runtime 指紋是否與凍結紀錄一致。
5. 附錄：引擎原始報告，逐位元不變。

Review package 內含同一份報告。實際下載比對：package 內報告與單獨下載的報告，只有 audit 的事件數與最後一筆事件不同，因為下載本身會寫入 audit；其餘內容逐位元相同。

## 3. 驗證結果

| 項目 | 結果 |
| --- | --- |
| 完整離線回歸（核心＋app） | **512 passed**（加入 MSFT、NVDA 後；先前為 508） |
| 報告測試（新增 16 項） | 每份 Demo 報告的 Direct Answer 文字與頁面相同；來源、授權說明與要求都完整；原始報告附錄與 AI JSON 逐位元不變；決定、備註、核准狀態與 audit 都寫入報告與 package |
| 實際瀏覽器（Edge，MOCK 引擎，[acceptance/result.json](acceptance/result.json)） | 四個頁面正常；Demo 與 M4 Live 副本都能完成覆核與核准；audit chain 驗證通過；Live 的 AI JSON 與保存檔相同；指定年度年報的參數正確；圖文沒有重疊 |
| Core runtime fingerprint | `tree 382dd147be40 ok` |
| 應用指紋 | `app tree e28996c0836c ok` |
| 受保護路徑（相對 M4 `6fe2817`） | `scripts/`、`src/`、`pyproject.toml`、experiments（含 Golden Case 與 Benchmark 證據）、mvp-v1-deliverables、release-v1、`app/demo-data`：**0 差異** |
| Demo 資料 | `build_demo_data --check` up to date |
| 敏感資訊掃描（M4 之後變動的 34 個文字檔） | 3 個命中，都是誤報：2 個是環境變數名稱 `SEC_USER_AGENT`（不是值），1 個是測試用的假金鑰 `sk-FAKE…`（M4 之前就存在） |
| 付費 API | 發版準備本身 0 次；MSFT、NVDA Demo 經授權執行 27 次，USD 0.052964 |

## 4. 發版前待專案開發者決定

1. **推送授權**：`feature/web-ui` 目前在本機。推送前要依 [PUSH-PLAN](../productization/PUSH-PLAN.zh-TW.md) 處理歷史紀錄中的本機路徑。
2. **合併 main 與 tag**：建議 tag 名稱 `s3-workbench-v1.0`，指向加入本文件的 commit。
3. **Metadata 確認**：題目原因與訊號標籤仍是草稿，畫面上標示「draft metadata, pending developer review」。確認表見 [METADATA-CONFIRMATION](../productization/METADATA-CONFIRMATION.zh-TW.md)。
4. **CI**：Linux runner 尚未實際執行（M3 遺留項目）。`app-ci.yml` 啟用後，Windows 與 Linux 都必須實際通過。
5. 核心問題 C1–C3 是否修正。修正會改變核心輸出，需要另開一輪驗證。
6. 之後的階段：Docker、CI/CD、Azure Deployment。

## 5. 已知限制

- 未經獨立覆核；所有驗證都在離線或 MOCK 下進行。
- 指定年度的真實 API 執行尚未驗證。
- 題庫 17 題中有 8 題沒有保存輸出，Direct Answer 只用合成資料測試。
- 覆核者名稱由使用者自行輸入，不代表身分已驗證；Audit trail 是 tamper-evident，不是 tamper-proof。
- MOCK 引擎會複製 Demo 資料，所以標頭顯示的公司與指定的 ticker 不同。
- `/overview` 網址會顯示 Page not found，這是改版前就有的問題。
