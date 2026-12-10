# UI/UX Refinement 驗收結果（Phase 1–3）

日期 2026-12-10。分支 `feature/web-ui`。由 Claude 實作與驗證，未經獨立覆核。本次沒有呼叫付費 API，也沒有推送。

## 變更摘要

**Phase 1　功能**（commit `4534b87`）
- **Evidence Decision Trace**：放在 Investigation 的「Evidence Decision Trace」分頁。
  - 依序顯示 RAG Retrieval、MINI Initial Assessment、Python Risk-based Routing、SOL Semantic Review、Python Evidence Authorization、Final R2 Decision。
  - 每個階段顯示執行狀態、評估結果、紀錄中的原因與來源欄位。
  - 支援題目層級與逐段落證據層級追溯。
  - 7 種狀態分開標示：Supported、Partially Supported、Unsupported、Rejected、Skipped、Not Applicable、Unavailable。
  - 所有內容只讀取既有的 `Q_<id>.json` 與 `workflow-trace.json`。沒有紀錄時標為 Unavailable／Not recorded，不推論、不使用 LLM。
  - 程式在 `app/s3_ui/decision_trace.py` 與 `app/s3_ui/pages/trace_view.py`。
- **Human-supplied Evidence**：預留區塊，標為 Planned feature。四個欄位與送出按鈕全部停用，沒有實作送出或重新評估。
- **歷史年報選擇**：Live 可選最新年報，或指定某一財政年度。
  - 年報清單用 SEC 免費 metadata 與一鍵入口相同的規則產生；比較期為下一份較舊的 10-K。
  - 指定年度時呼叫既有的 graph 入口（`--ticker --cik --accession --stem --filed --current --prior`），自動篩選訊號、選題與預算控制不變。
  - 真實執行結束後，會核對輸出中的公司、10-K accession、期末日、比較期末日與比較期 accession。不一致時，該次執行標為 failed。
  - 程式在 `app/s3_ui/filings.py`、`live_runner.py`、`pages/live.py`。

**Phase 2　UI**（commit 見下方）
- 全域標頭改為 Microsoft Blue #0078D4，白字；選中的資料來源用 #004E8C。白字在兩種藍色上都通過 AA 對比測試。
- 降低標頭高度、頁面留白與元件間距，維持 Fluent 2 淺色工作區。
- 題目導覽：
  - 清單改為「標題＋題號・AI 狀態・覆核狀態」。
  - 增加「‹ Previous／Next ›」。
  - 調查內容分為三個分頁：Findings and evidence、Evidence Decision Trace、Human-supplied evidence (planned)。
- 改善指標圖、原因說明與證據引文的可讀性。
- Trace 採 6 張階段卡片，下方是展開的明細，逐段落追溯放在可收合區塊。
- 四個頁面共用同一個標頭、資訊列與樣式。
- 驗收中發現並修正 2 個版面問題：
  1. 壓縮間距後，文字蓋到下一個元件（專案開發者指出的圖表標題）。
  2. 只有兩列的圖表，長條擠在同一列。

## 測試結果（Phase 3）

| 項目 | 結果 |
| --- | --- |
| 完整離線回歸（核心＋app） | **479 passed**（`tests/` 全部，420 秒） |
| app 測試（含 Phase 1 新增 13 項） | 139 passed（修正版面後重跑，見開發日誌） |
| Core runtime fingerprint | `tree 382dd147be40 ok` |
| `scripts/`、`src/`、`pyproject.toml`、experiments 對 M4 commit `6fe2817` 的差異 | 無 |
| Cached Demo 資料 `build_demo_data --check` | up to date |
| ruff（`app/`、`tests/app/`、本資料夾） | 通過 |
| Trace 建構：7 份 Cached Demo 加 SBUX Live，共 8 份輸出 | 全部題目可建構，原因逐字取自紀錄（測試） |

**瀏覽器驗收**：Edge，1440 寬，MOCK 引擎，腳本 [acceptance.py](acceptance.py)，結果 [result.json](result.json)。
- 標頭顏色實測為 `rgb(0,120,212)`，字為白色。Investigation 頁沒有元素重疊。
- Cached Demo 覆核：ORCL 2 題與報告核准，audit hash chain verified。3 種下載成功。
- 既有 Live 結果：使用 M4 真實 SBUX 執行的**副本**，原始 M4 紀錄未被修改。
  - Trace 正常，audit hash chain verified。
  - 下載的 AI JSON 與保存的 `investigation-report.json` 逐位元相同。
  - zip 含報告、AI JSON、review.json、audit-trail.jsonl 與 manifest。
- 歷史年報（MOCK）：
  - 從 SEC 查到 SBUX 年報，選擇 FY2025（`0000829224-25-000114`，期末 2025-09-28，比較期 `0000829224-24-000057`，期末 2024-09-29）。
  - 執行成功，傳給引擎的 graph 參數正確。模擬成本 USD 0.0297，上限 0.20。
- 預算控制（MOCK，自動化測試）：
  - 每日上限不足時拒絕執行。
  - 達到每次上限時停在 budget stop。
  - 重複請求被拒絕；指定年度與最新年報屬於不同請求。

## 截圖（實際 Streamlit）

| 檔案 | 內容 |
| --- | --- |
| [01](screenshots/01-overview-demo-MDLZ.png) | Overview（Cached Demo，MDLZ） |
| [02](screenshots/02-investigation-findings-MDLZ-Q_OPI_001.png) | Investigation：導覽、圖表、原因、Findings 分頁 |
| [03](screenshots/03-trace-sol-escalated-MDLZ-Q_OPM_001.png) | Trace：交給 SOL 覆核，全部 Supported |
| [04](screenshots/04-trace-evidence-rejected-VZ-Q_REV_001.png) | Trace：證據被授權規則拒絕，含逐段落追溯 |
| [05](screenshots/05-trace-reconciliation-not-applicable-UNP-Q_OCF_003.png) | Trace：reconciliation 路由，前 5 階段 Not Applicable |
| [06](screenshots/06-human-supplied-evidence-planned.png) | Human-supplied Evidence（停用） |
| [07](screenshots/07-review-center-demo-approved.png) / [08](screenshots/08-reports-demo-approved.png) | Review Center 核准、Reports |
| [09](screenshots/09-overview-live-SBUX-real.png)–[12](screenshots/12-reports-live-SBUX.png) | 真實 SBUX Live 結果：Overview、Trace、Review Center、Reports |
| [13](screenshots/13-live-specific-year-SBUX-FY2025.png) / [14](screenshots/14-live-specific-year-mock-run.png) | 指定 FY2025 年報、MOCK 執行完成 |

## 已知限制

- Human-supplied Evidence 只是預留畫面，不能送出，也不會重新評估。
- MOCK 引擎複製 Cached Demo 的輸出：指定 SBUX 年度後，標頭仍顯示 ORACLE。年報核對只在真實執行時進行，MOCK 只記錄傳給引擎的參數。指定年度的真實 API 執行**尚未驗證**，需專案開發者另外授權。
- 年報清單以 10-K 期末日標示年度，例如「Year ended 2025-09-28」；財政年度由引擎從年報本身判定。
- 查詢年報需要網路與 `SEC_USER_AGENT`；查詢本身免費，不呼叫模型。
- Trace 只能顯示引擎有保存的內容。
  - Retrieval 只保存相似度分數，沒有保存原因。
  - 前後文擴充加入的段落沒有排名，因此標為 Not Applicable。
- `/overview` 網址顯示 Page not found，這是改版前就有的問題（Overview 是根路徑 `/`），本次未修改。
- Linux CI 仍未實際執行（M3 遺留項目）。
- 核心 `tests/` 的舊檔案仍有 lint 問題，不在本次範圍內。
