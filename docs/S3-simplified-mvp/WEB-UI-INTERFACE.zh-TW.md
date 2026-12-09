# S3 MVP v1｜Web UI 與部署介面規格（產品化準備）

2026-12-09，Claude 依凍結 runtime `60da5a12f7f534aa136e7280cc7840e3f7115d58cc46eabb5ad36508a4cf4375` 的現行程式整理。

**範圍**
- 本文只描述既有引擎的輸入、輸出與呼叫方式，供 Web UI 與 Azure 部署設計使用。
- 不新增或修改任何核心分析功能。
- 所有欄位都取自現有程式與保存的執行輸出。標為「建議」的部分是產品層的設計，尚未實作。

## 1. 呼叫介面

### 1.1 入口

| 入口 | 用途 | 參數 |
| --- | --- | --- |
| `scripts/run_s3_one_click.py`（**建議 Web 使用**） | 輸入 ticker，自動從 SEC 找最新兩份年度 10-K，再以子程序呼叫 LangGraph 公司圖 | `ticker`（必填）、`--output <資料夾>`、`--questions <ID…>`、`--concept-mappings <檔案>` |
| `scripts/run_s3_graph.py` | 已知申報資料時直接執行公司圖 | `--ticker --cik --accession --stem --filed --current --prior --output`（必填），`--fy --prior-fy --questions --concept-mappings`（選填） |

- 一鍵入口的結束碼：0 表示完成，並印出 `Report: <path>`。
- 非 0 表示失敗。若輸出資料夾已建立但還沒有 `report.md`，入口會寫入一份「Execution failed」的 `report.md`。
- 任一題目的狀態不是 `completed` 時，公司圖會以結束碼 1 結束，但已完成的輸出仍然保留。

### 1.2 輸入驗證（既有規則）

| 欄位 | 規則 |
| --- | --- |
| ticker | `[A-Z0-9.-]+`，自動轉大寫；不得為 `.` 或 `..`；SEC 公司清單中必須恰好一筆 |
| 申報 | 最近兩份不同 reportDate 的 10-K，主文件為 `.htm`；少於兩份時失敗 |
| `--questions` | 只能是 `Q_AR_001`、`Q_CA_001`、`Q_CA_002`、`Q_CL_001`、`Q_CL_002`、`Q_DEBT_001`、`Q_INT_001`、`Q_INV_001`、`Q_NET_001`、`Q_NPM_001`、`Q_OCF_001`、`Q_OPI_001`、`Q_OPM_001`、`Q_REV_001`。省略時由訊號篩選自動選題（Q_OCF_003 也可能被自動選入） |
| 期間 | prior < current ≤ filed；accession 與檔名格式由 `parse_arguments` 檢查 |

### 1.3 環境與機密

| 變數 | 用途 | 部署建議 |
| --- | --- | --- |
| `OPENAI_API_KEY` | Mini、Sol、Final 與 embedding | 放在 Azure Key Vault，透過 Managed Identity 注入；不得寫入輸出、紀錄或前端 |
| `SEC_USER_AGENT`（或 `EDGAR_USER_AGENT`） | SEC 要求的聯絡資訊 | 同上；程式從 `.env` 或環境變數讀取，不會寫入磁碟 |

- **模型**：`gpt-5.4-mini-2026-03-17`（Mini 與 Final）、`gpt-6.2-sol`（Sol）、`text-embedding-3-small`。
- **外部連線**：`www.sec.gov`、`data.sec.gov`、`api.openai.com`。

### 1.4 執行特性（依保存的 E2E）

| 公司 | 秒數 | USD | 模型呼叫次數 |
| --- | --- | --- | --- |
| MDLZ（7 題） | 85 | 0.087 | 23 |
| UNP | 35 | 0.028 | 13 |
| VZ | 41 | 0.024 | 15 |
| ORCL | 36 | 0.001 | 8 |
| SHW | 18 | 0.002 | 8 |
| MDLZ（只跑營收題） | 41 | 0.011 | 9 |

- 一次執行是同步的長時間工作，約 20–90 秒，不適合放在 HTTP 請求內同步等待。
- **建議**：Web API 只負責受理工作，回傳 `job_id`；由背景 worker 執行一鍵入口，前端用輪詢或 SSE 取得狀態。
- 每次執行都需要獨立的輸出資料夾；預設是 `runs/<TICKER>-<timestamp>`。
- 程式本身沒有內建併發控制或花費上限。現有的花費上限只存在於驗收用的帳本工具（`s3_acceptance_budget.py`）。**建議**產品層每次執行都設定花費上限與速率限制。

## 2. 輸出（每次執行一個資料夾）

| 檔案 | 內容 | UI 用途 |
| --- | --- | --- |
| `report.md` | 人工審閱用的完整 Markdown 報告：申報資訊、期間、財務訊號、各題回答、未授權候選證據及人工覆核提示 | 主要閱讀畫面或下載 |
| `composer/investigation-report.json` | **結構化報告（建議 UI 的主要資料來源）**，見 2.1 | 卡片式呈現 |
| `composer/investigation-report.md` | 同一份內容的 Markdown | 下載 |
| `selection.json` | `scope`（ticker、兩個年度）、`questions`（題目 ID、題目文字、觸發訊號）、`financial_observations`、`unavailable_signals` | 題目清單與選題原因 |
| `screening.json` | 13 個訊號的計算明細、門檻、狀態（triggered／not_triggered／unavailable）及數值來源連結 | 訊號儀表 |
| `structured.json` | 已驗證的財務列、需求評估、現金流量對帳、損益表口徑、債務 | 數值表 |
| `fiscal-metadata.json` | 兩期的會計年度、期末日、驗證狀態及來源 | 期間標示 |
| `Q_*.json` | 每題的完整稽核紀錄：檢索候選、Mini／Sol／Final 的輸入與輸出、路由、`scope_authorization`（每段證據的授權或拒絕及原因）、主張、`status` | 稽核或展開細節（體積大，例如 65 KB，不建議直接送前端） |
| `workflow-trace.json` | 公司層與各題的 LangGraph 節點序列；中止時有 `aborted` | 進度與除錯 |
| `settings.json`、`download.json`、`run.json` | 執行參數、SEC 下載統計、embedding 計時 | 營運監控 |
| `concept-diagnostics.json`、`pending_concept_mappings.json` | 概念對應診斷，以及待人工核可的對應 | 管理端 |
| `<TICKER>.html`、`<TICKER>.json`、`<TICKER>-prior-10k.html` | SEC 原始檔 | 不送前端；可作為快取 |

### 2.1 `investigation-report.json` 結構

```text
composer_version, ticker
filing: {ticker, accession, filing_date, source_url}
fiscal_metadata: {target, prior}: {fiscal_year, period_end, fiscal_period, status, source_url, ...}
questions[]:
  question_id, question, signal_ids[], execution_status, target_scope, metric_label, retrieved_count
  requirements[]: {requirement_id, description, llm_evaluation{status, evidence_ids, reason}, python_validation{valid, issues}}
  verified_findings[]: {kind, metric_id, label, value, period, unit, period_start, accounting_basis, evidence_ids, source_urls}
  authorized_explanations[]: {claim{kind, claim}, ...evidence}
  structured_reconciliation: {...}           # 例如現金流量對帳
  review_observations[]: {stage, id, source_url, section_path, quote, ...}
  evidence_cards[]: {id, source_url, section_path, spans[]}
  model_review: {mini, sol?}
```

**題目狀態**
- `execution_status`、`Q_*.json` 的 `status`：`completed`、`partial_execution`（評估階段出錯，題目已保守處理）、`error`。
- **回答層級的狀態**（完整、部分、拒答或 N/A）由 `requirements[].llm_evaluation.status`（`supported`、`partial`、`unresolved`）與有無 `authorized_explanations` 決定。

### 2.2 UI 必須保留的呈現規則

這些規則來自既有的驗收與已知限制，產品化時不可省略：

1. 每條原因主張都要附**可點擊的原文連結**（`source_url#anchor`）與引文；數值要附期間、單位及 iXBRL 來源。
2. **未授權的候選證據**（`scope_authorization` 中 role 為 null 的項目）必須和已授權主張分開顯示，並標示「不可視為已支持的結論」及拒絕原因。拒絕原因的說明文字見 `s3_delivery_report.SCOPE_REVIEW_REASONS`。
3. 拒答（N/A、口徑無法確認）要顯示為「財報未直接揭露／無法確認」，不可顯示為錯誤或空白。
4. 頁首固定顯示「人工審閱輔助工具，數字與解讀需分析師覆核」（沿用 `report.md` 開頭文字）。
5. 非 GAAP 指標可能沒有性質標示（Known Limitation），UI 不得把答案文字中的指標自動標成 GAAP。

## 3. 建議的 Web API（尚未實作）

| 方法 | 路徑 | 說明 |
| --- | --- | --- |
| POST | `/runs` | body：`{ticker, questions?}`，回傳 `{job_id}`。受理前先驗證 ticker 格式 |
| GET | `/runs/{job_id}` | `{status: queued／running／completed／failed, progress: workflow-trace 的節點, started_at, finished_at, cost_usd?}` |
| GET | `/runs/{job_id}/report` | 回傳 `investigation-report.json`（加上 `selection.json`、`screening.json` 的摘要） |
| GET | `/runs/{job_id}/report.md` | 下載 Markdown 報告 |
| GET | `/runs/{job_id}/questions/{qid}` | 單題稽核細節（由 `Q_*.json` 擷取） |

**Azure 部署建議**
- 前端：Static Web Apps。
- API：App Service 或 Container Apps。
- Worker：Container Apps Job 或 Functions，以佇列觸發。
- 輸出：Blob Storage，每個 `job_id` 一個前綴。
- 機密：Key Vault。
- 監控：Application Insights，記錄每次呼叫的模型 token 與花費。
- 依賴：以 `pyproject.toml` 的 `dev` extra 為準（beautifulsoup4、python-dotenv、langchain-openai、langgraph 等）；容器映像應鎖定版本。

## 4. 部署前需要決定的事項

| 事項 | 現況 |
| --- | --- |
| 花費與速率上限 | 引擎沒有內建，需要在產品層實作 |
| SEC 請求頻率 | 引擎每次執行只下載必要檔案；多使用者時需要全域節流與快取 |
| 結果保存與隱私 | 輸出只含公開 SEC 資料與模型回應；保存期限需另定 |
| 多使用者與認證 | 尚未設計 |
| 核心程式版本 | 部署映像必須等於凍結 runtime `60da5a12`；建議啟動時比對指紋（見 [fingerprint.py](experiments/b1-integration/fingerprint.py)） |
| 已知限制 | 見 [07 Known Limitations](mvp-v1-deliverables/07-KNOWN-LIMITATIONS.zh-TW.md)；`60da5a12` 尚未經獨立覆核，新路由沒有真實模型觸發證據 |
