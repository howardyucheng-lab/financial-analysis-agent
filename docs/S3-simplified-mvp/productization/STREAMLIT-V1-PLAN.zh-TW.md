# S3 Streamlit V1｜實作方案與驗收標準（待核准）

2026-12-10，Claude 撰寫，分支 `feature/web-ui`（基於 `s3-mvp-v1`）。**本文件只是方案，核准後才開始開發。**

依據：
- 專案開發者指示：採用 Streamlit 與 Azure Container Apps 的最小架構；保留成本控制、SEC 節流、快取與指紋核對；不導入獨立 REST API 或複雜的背景工作佇列。
- [Web UI 介面規格](../WEB-UI-INTERFACE.zh-TW.md)：輸出檔案與 UI 必須保留的呈現規則。

## 1. 範圍

| V1 包含 | 說明 |
| --- | --- |
| Standard Mode | 審閱工作區：檢視一次執行的報告、訊號、各題答案與證據 |
| Cached Demo | 只讀的保存結果，不需要 API key，不產生費用 |
| 受控 Live Analysis | 預設關閉；由操作者開啟，有花費上限、併發限制、SEC 節流與快取 |
| Human Approval Gate | 機器輸出經人工核准後，才能下載「已覆核」版本 |
| Reviewer Notes | 每題與每條主張的覆核意見，與引擎輸出分開保存 |
| Audit Trail | 每次執行一份只能追加的事件紀錄，以雜湊鏈防止竄改 |
| 報告下載 | Markdown、JSON，以及核准後的覆核包 |

| 不包含 | 原因 |
| --- | --- |
| Guide Mode | 留到 V2 |
| 獨立 REST API、背景工作佇列 | 依指示採用最小架構；Live 執行以子程序在 Streamlit 工作階段內進行 |
| 修改核心引擎 | `scripts/`、`src/` 的 71 個 runtime 檔案不變，維持 `382dd147`；UI 只呼叫既有入口、讀取既有輸出 |
| 多租戶帳號系統 | V1 本機以自填的覆核者名稱識別；部署到 Azure 時改用 Container Apps 內建的 Entra ID 驗證（Phase 4） |
| PDF 匯出、授信結論 | 不在 V1；系統輸出僅供查核參考，最終決策由人類負責 |

## 2. 架構

```text
app/                              # 新增；不在 runtime 指紋內
  streamlit_app.py                # 入口與頁面切換
  s3_ui/
    runtime_check.py              # 啟動時重算 71 個檔案的雜湊，與 freeze.json 比對
    run_store.py                  # 讀取一次執行的輸出資料夾，轉成畫面用的資料
    presentation.py               # 呈現規則：授權／未授權分開、N/A、非 GAAP、頁首聲明
    live_runner.py                # 受控 Live：預算、鎖、節流、子程序呼叫一鍵入口
    review.py                     # 覆核狀態機與 Reviewer Notes
    audit.py                      # 只能追加的 JSONL 事件紀錄與雜湊鏈
    export.py                     # 下載：Markdown、JSON、覆核包 zip
  demo-data/                      # Cached Demo 的保存結果（不含 SEC 原始 HTML）
  requirements-app.txt            # streamlit 等，鎖定版本
var/                              # 執行期資料（gitignore）：runs/、reviews/、audit/、sec-cache/、budget.sqlite
tests/app/                        # 不需 API key 的單元測試與 Streamlit AppTest
```

- **與引擎的邊界**：UI 不匯入引擎內部函式，只做兩件事：
  - 以子程序呼叫 `scripts/run_s3_one_click.py`；
  - 讀取它寫出的檔案。
- **指紋核對**：`fingerprint.py --check` 需要 git 歷史，容器內沒有。`runtime_check.py` 改為只依 `freeze.json` 與 `candidate-fingerprint.json` 的清單，重算 71 個檔案的 LF 正規化雜湊。不一致時：
  - 停用 Live；
  - Cached Demo 仍可使用，但頁首顯示警告。

## 3. 功能設計

### 3.1 Standard Mode（審閱工作區）

主要資料來源是 `composer/investigation-report.json`，加上 `selection.json`、`screening.json` 和 `fiscal-metadata.json`。

| 區塊 | 內容 |
| --- | --- |
| 頁首（固定） | 「人工審閱輔助工具，數字與解讀需分析師覆核」；ticker、申報、期間；產生這份結果的 runtime 指紋；覆核狀態 |
| 訊號 | 13 個訊號的狀態、數值、門檻與來源連結；`unavailable` 單獨標示 |
| 各題 | 執行狀態；已驗證數值（期間、單位、iXBRL 來源）；已授權主張（附原文連結與引文）；需求評估狀態 |
| 未授權候選證據 | 與已授權主張**分開**顯示，標示「不可視為已支持的結論」及拒絕原因（`SCOPE_REVIEW_REASONS`） |
| 拒答 | 顯示為「財報未直接揭露／無法確認」，不顯示為錯誤或空白 |
| 稽核細節 | `Q_*.json` 只在展開時擷取需要的欄位，不整份送到前端 |

### 3.2 Cached Demo

- 資料是 Final Composite Evaluation 使用的保存結果：
  - MDLZ：`da2f8ed9`（`bc62-mdlz-e2e-attempt2`）；
  - UNP、ORCL、SHW、VZ：`1c7a5f6b`（`bc61-final-e2e`）。
  - 實作時以評分檔核對確切的資料夾。
- 只複製 JSON 與報告（每家約 4–5 MB），不複製 SEC 原始 HTML。
- 每份結果標示：
  - 產生它的 runtime，以及與 `382dd147` 的關係（等價重播證據）；
  - 開發集或 Held-out 的角色；
  - Held-out 的正式結果是 `bb9bd377`（0/4，錯誤授權 1），不以重跑結果取代。
- 只讀，不呼叫任何 API。可以練習覆核流程，但核准紀錄標示為「Demo」。

### 3.3 受控 Live Analysis

| 控制 | 設計 |
| --- | --- |
| 開關 | 環境變數 `S3_LIVE_ENABLED=1` 才顯示，預設關閉；指紋不符時強制關閉 |
| 機密 | `OPENAI_API_KEY`、`SEC_USER_AGENT` 只從環境變數讀取，不顯示、不寫入輸出或稽核紀錄 |
| 花費上限 | 沿用既有的 `s3_acceptance_budget.py` 帳本，在模型呼叫邊界攔截：單次與每日上限（數值待決定），超過時中止並保留已完成的輸出 |
| 執行前確認 | 顯示 ticker、題目、依保存 E2E 估計的花費範圍（每家約 USD 0.001–0.11），使用者確認後才執行 |
| 併發 | 全域只允許一個 Live 執行（檔案鎖）；其他使用者看到「執行中」 |
| SEC 節流與快取 | 每秒請求上限遵守 SEC 規範；依 accession 快取已下載的申報，相同申報不重複下載 |
| 輸入驗證 | 沿用一鍵入口的 ticker 與題目 ID 規則；UI 端先檢查一次 |
| 進度 | 子程序執行時讀取 `workflow-trace.json` 顯示節點進度；不阻塞其他頁面 |
| 失敗 | 非 0 結束碼時顯示入口寫出的「Execution failed」報告，並寫入稽核紀錄 |

### 3.4 Human Approval Gate 與 Reviewer Notes

覆核狀態：`draft`（機器輸出）→ `in_review` → `approved` 或 `returned`。`returned` 可以重新進入 `in_review`。

**核准條件**（全部滿足才能按下核准）：
1. 每一題都已標記為已檢視。
2. 有未授權候選證據的題目，已確認看過拒絕原因。
3. 每個標為「不同意」或「需追查」的項目都有文字說明。
4. 填寫覆核者名稱與核准聲明：「核准代表已人工覆核，不代表系統結論正確，也不構成授信決策」。

**Reviewer Notes**
- 可對每題、每條主張留下意見，分類為同意、不同意、需追查。
- 意見另存在 `var/reviews/`，**不修改引擎輸出，也不回送給模型**。

**下載**
- 未核准時也能下載，但檔名與內文標示「未經覆核」。
- 核准後的覆核包包含報告、覆核意見、稽核紀錄與 runtime 指紋。

### 3.5 Audit Trail

- 每次執行（含 Demo）一份 `var/audit/<run_id>.jsonl`，只能追加。
- 每筆事件記錄：時間、操作者、事件類型、內容摘要，以及前一筆事件的雜湊。竄改或刪除中間的紀錄時，雜湊鏈驗證會失敗。
- 事件類型：
  - 建立執行：參數、runtime 指紋、模型 ID；
  - 執行完成或失敗：花費、模型呼叫次數、SEC 請求數；
  - 檢視、新增意見、狀態轉換、核准或退回、下載。
- 不記錄 API key、SEC 聯絡資訊或完整的模型輸入。

## 4. 驗收標準

區分離線測試（CI，不需 API key）與真實 API 測試（需要專案開發者另行核准）。

| # | 標準 | 驗證方式 |
| --- | --- | --- |
| AC1 | 核心 runtime 不變：`fingerprint.py --check` 為 `382dd147`，`scripts/`、`src/` 沒有差異 | CI |
| AC2 | 啟動時的指紋核對：檔案一致時通過；竄改任一 runtime 檔案後 Live 停用、頁首出現警告 | 單元測試 |
| AC3 | Cached Demo 的 5 家公司都能開啟，數值、主張與連結與保存的 `investigation-report.json` 一致，不發生網路呼叫 | AppTest；測試中封鎖網路 |
| AC4 | 呈現規則：未授權候選與已授權主張分開並附拒絕原因；拒答顯示為「財報未直接揭露／無法確認」；頁首聲明固定；不自動把指標標為 GAAP | 以保存結果做單元測試，包含 MDLZ 與 UNP 的拒答題 |
| AC5 | Held-out 標示正確：SHW、VZ 標為 Held-out，並註明正式結果是 `bb9bd377` | 單元測試 |
| AC6 | 核准條件：任一條件不滿足時無法核准；狀態轉換只能依狀態機進行 | 單元測試 |
| AC7 | Reviewer Notes 不修改引擎輸出：核准前後輸出資料夾的雜湊相同 | 單元測試 |
| AC8 | 稽核紀錄完整且可偵測竄改（tamper-evident，不是 tamper-proof）：每個操作都有事件；修改或刪除中間的紀錄時，驗證失敗 | 單元測試 |
| AC9 | 稽核紀錄、覆核包與畫面中沒有 API key 或 SEC 聯絡資訊 | 單元測試：注入假的機密值後全文掃描 |
| AC10 | 下載：未核准的檔案標示「未經覆核」；核准後的覆核包內容完整，指紋與 freeze 紀錄一致 | 單元測試 |
| AC11 | Live 控制（以假的子程序與假的模型邊界模擬）：預設關閉；超過預算時中止並保留輸出；同時只允許一個執行；相同 accession 命中快取；非 0 結束碼顯示失敗報告 | 單元測試，不呼叫付費 API |
| AC12 | 既有測試全部通過（開發環境 340 項；CI 無保存資料時 293 通過、47 跳過），新增測試不需要 API key | CI |
| AC13 | 真實 Live 驗收：選一家公司跑一次一鍵分析，花費不超過上限，錯誤授權 0，稽核紀錄的花費與帳本一致 | **需要專案開發者核准付費呼叫**；結果另行記錄 |

**不算驗收完成的情形**
- Streamlit 畫面能開啟，不代表財務內容正確。內容正確性仍以既有 Benchmark 與人工覆核為準。
- CI 只在單一作業系統通過，不代表 Windows 與 Linux 都已驗收（見發版限制）。

## 5. 里程碑

| 里程碑 | 內容 | 驗收 |
| --- | --- | --- |
| M1 | `runtime_check`、`run_store`、`presentation`，Standard Mode 與 Cached Demo | AC1–AC5 |
| M2 | Reviewer Notes、Approval Gate、Audit Trail、下載 | AC6–AC10 |
| M3 | 受控 Live（模擬測試） | AC11、AC12 |
| M4 | 一次真實 Live 驗收（需核准） | AC13 |

完成後依序進入 Phase 4 的其他步驟：Docker → GitHub Actions CI（Windows 與 Linux 都要實際通過）→ Azure Container Apps → 有人工核准的 CD → 成本、安全與監控 → 公開 GitHub Portfolio。

每個里程碑都會：
- 更新 [AI 協作開發紀錄](../../ai-assisted-development-log.md)；
- 回報實際結果與未驗證項目。

## 6. 需要專案開發者決定的事項

| # | 事項 | Claude 的建議 |
| --- | --- | --- |
| 1 | Cached Demo 的資料是否放入 git（約 22 MB，不含 SEC 原始 HTML） | 放入 `app/demo-data/`，CI 與容器不必另外取得資料；資料都來自公開的 SEC 申報與模型輸出 |
| 2 | Cached Demo 是否包含 Held-out 的 SHW、VZ | 包含，並清楚標示 Held-out 角色與正式結果，避免只展示好的結果 |
| 3 | Live 的花費上限 | 單次 USD 0.20、每日 USD 1.00（保存 E2E 的最高單次花費約 USD 0.11） |
| 4 | V1 本機的覆核者身分 | 自填名稱並在稽核紀錄中標示為「自填」；Azure 部署時改用 Entra ID |
| 5 | AC13 的真實 Live 驗收 | M3 完成後再申請核准，建議用花費最低的 SHW 或 ORCL |
