# S3 Workbench V1｜UI/UX 設計方案（待核准）

2026-12-10，Claude 撰寫，分支 `feature/web-ui`。**這是設計方案，核准後才開始正式頁面開發。** 尚未撰寫任何 Streamlit 程式碼。

- **可操作原型**：[S3 Financial Analysis Workbench — UI/UX Prototype](https://claude.ai/artifact/AUnsYrVGy523zdevdaEBp1)（私人，只有專案開發者可見）。原始檔在 [prototype/](prototype/)。
- 原型使用 MDLZ 的真實保存輸出（`bc62-mdlz-e2e-attempt2/live-MDLZ`，runtime `da2f8ed9`；公開 SEC 資料）。
- 功能範圍與驗收標準依已核准的 [Streamlit V1 方案](STREAMLIT-V1-PLAN.zh-TW.md)，本文只處理介面與操作。

## 1. 產品定位與設計原則

**Financial Analysis Workbench，不是 Chatbot。**
- 沒有對話框、不能自由提問。
- 介面圍繞「一次分析（Run）」：檔案資訊 → 篩選訊號 → 調查題 → 證據 → 人工決策 → 報告。

**使用者**：財務分析師、授信查核人員、資淺審計人員。要能快速核對數字、追到原文、留下決策紀錄。

| 原則 | 在介面上的做法 |
| --- | --- |
| 三種資訊分層 | 每個區塊標示來源層級：**DATA**（已驗證財務數值，藍 `#0F6CBD`）、**AI**（模型分析，紫 `#6264A7`）、**HUMAN**（覆核決策，綠 `#107C10`）。同一個畫面上永遠看得出哪些是事實、哪些是推論、哪些是人的判斷 |
| 訊號不等於風險 | 篩選訊號只顯示「Flagged for review」「Not flagged」「Not computable」，不使用「High risk」或紅色警示；頁首固定聲明 |
| 未授權證據隔離 | 未授權候選使用獨立的琥珀色區塊與「NOT AUTHORIZED」標題，固定說明「Not a supported conclusion」；背景線索預設收合 |
| 證據不足不是錯誤 | 「Evidence insufficient」使用中性灰色，說明這是證據狀態，不是系統錯誤，也不是「沒有原因」 |
| AI 完成與人工核准分開 | 報告與執行狀態一律分兩列呈現：AI analysis 和 Human approval |
| 低裝飾 | 白底、細框線、表格為主；沒有漸層、圖示裝飾或圖表；數字用等寬字型、靠右對齊 |
| 英文介面 | UI 文字為英文；財報原文維持原樣 |
| 桌面優先 | 以 1280–1440 px 為主；窄螢幕時側欄移到上方，表格可水平捲動 |

## 2. 對初步頁面方向的評估

四頁架構合理，與 JSON 結構相符。調整如下：

| 原方向 | 調整 | 理由 |
| --- | --- | --- |
| Overview 的「公司選擇」「Cached Demo / Live 切換」 | 移到**全域頁首** | 這兩者決定所有頁面顯示哪一次分析，應在每一頁都看得到，避免在 Investigation 時忘記自己看的是哪家、哪個版本 |
| Overview 的「財務摘要」 | 保留，但資料來自 `screening.json` 的訊號數值與 `selected_facts` | 引擎沒有獨立的「財務摘要」輸出；UI 只做呈現，不新增財務計算。變動百分比由已驗證數值直接相除，表上註明 |
| Investigation 的「問題與訊號對應」 | 改為右側的 Investigation Rationale：列出觸發該題的所有訊號、數值圖、篩選規則與調查理由（見第 12 節） | 依專案開發者 2026-12-10 的要求改版；一題可對應多個訊號，全部列出 |
| Investigation 的「回答完整度」 | 直接使用組裝模組既有的 `display_status`（Answered／Partially answered／Evidence insufficient／Scope pending／Partial reconciliation／Undetermined），加上逐項需求 R1、R2 的評估 | 不另創新的完整度分數，避免與 Benchmark 的定義不一致 |
| Review Center 的 Audit Trail | 保留在 Review Center，Reports 只顯示摘要並可下載 | 覆核者需要在決策當下看到紀錄 |
| Reports 的「歷史分析紀錄」 | 保留；Held-out 依 runtime 版本分列 | 使用者要求區分原始 Held-out 與修正後結果 |

## 3. 資訊架構

```text
Global header ── Company / periods · Data source (Cached Demo | Live Analysis) · Run status
Disclaimer bar ── review aid only; signals ≠ confirmed risk; no credit decision
├── Overview
│   ├── (Live mode) Live Analysis panel: form, access code, budget table, concurrency
│   ├── Filing (DATA) + Result provenance (runtime, role, equivalence note)
│   ├── Key figures (DATA)
│   ├── Run status (AI analysis / human review / report approval)
│   └── Screening signals (rule, observed, result)
├── Investigation
│   ├── Question list (title, AI status, review status) ............ top left, ~30%
│   ├── Investigation Rationale ..................................... top right, ~70%
│   │   ├── Triggering signals (DATA): all signal_ids, each with metric chart, screening rule, observed value, result
│   │   ├── Why are we asking this? (fixed metadata)
│   │   └── Investigation objective (fixed metadata)
│   └── Investigation Findings ...................................... full width below
│       ├── Question ID, full question text, AI status, human status
│       ├── Evidence requirements R1/R2 with AI evaluation
│       ├── Verified financial figures (DATA) with iXBRL links
│       ├── Authorized explanations and citations (AI) | Evidence insufficient | Objective-only note
│       ├── Candidate evidence — NOT AUTHORIZED
│       ├── Context leads (collapsed)
│       ├── Information gaps & follow-up
│       └── Human review (decision, reviewer, notes, link to Review Center)
├── Review Center
│   ├── Review queue (all questions: AI status, decision, reviewer)
│   ├── Question decision form (HUMAN): Approve / Reject / Further Investigation Required, notes, reviewer
│   ├── Report Approval Gate: conditions, confirmation, three report decisions
│   └── Audit Trail
└── Reports
    ├── Completion: AI analysis vs Human approval
    ├── Downloads: Markdown (UNREVIEWED until decided), AI JSON (unchanged), Review package
    ├── Report contents (per question: AI status + human decision)
    └── Analysis history (demo + live runs; Held-out by runtime version)
```

## 4. 使用者流程

**A. 用 Cached Demo 覆核一份報告**（主要流程）
1. 開啟應用程式 → 預設顯示 Cached Demo 的 Overview。
2. 看財務摘要與訊號，確認有哪些項目被標記。
3. 進入 Investigation → 依清單逐題查看數值、引用原文、未授權候選與缺口。
4. 在題目詳情按「Review this question」→ 進入 Review Center，該題已選取。
5. 選擇決策、填寫 Notes（Reject 與 Further Investigation 必填）、填寫覆核者名稱 → Save decision。寫入持久化儲存與 Audit Trail。
6. 七題都決定後，Approval Gate 條件滿足 → 勾選確認聲明 → 對報告做出決定。
7. 到 Reports 下載。未決定前檔名與內文標示 UNREVIEWED；決定後可下載覆核包。

**B. 受控 Live Analysis**
1. 頁首切到 Live Analysis。Live 必須由操作者開啟，且 runtime 指紋相符，否則面板只顯示停用原因。
2. 輸入 ticker、題目（預設自動選題）、操作者存取碼。
3. 執行前檢查：
   - 今日剩餘額度至少要有單次上限 USD 0.20（估算控制）；
   - 沒有其他執行中的 Live；
   - 10 分鐘內沒有相同的送出。
   - 不通過時按鈕停用，並說明原因。
4. 執行中：頁首顯示進度，Overview 顯示步驟、已花費與硬性上限、SEC 請求數；其他頁面仍可使用。
5. 完成後進入流程 A 的第 2 步。失敗時顯示 Error 狀態，保留已完成的輸出，該次分析不能核准。

**C. 修改已做出的決策**
- 重新選擇某一題並儲存，會產生新的紀錄並取代舊決策；舊紀錄保留在 Audit Trail。
- 如果報告已有決定，該決定自動失效（`report.decision_superseded`），需要重新決定報告。

## 5. 頁面 Wireframe

**互動原型就是 wireframe**，四頁與各種狀態都能操作：
- 左側導覽切換頁面；
- 頁首切換 Cached Demo 與 Live；
- 左下「Prototype: screen state」切換 Loading、Empty、Error。

版面骨架：

```text
┌──────────────────────────────────────────────────────────────────────────────┐
│ S3 Workbench │ MDLZ · Mondelez │ FY2025 vs FY2024 │ [Cached Demo|Live] │ Run │
├──────────────────────────────────────────────────────────────────────────────┤
│ Review aid only — … signals are not confirmed risks … no credit decision     │
├────────────┬─────────────────────────────────────────────────────────────────┤
│ Overview   │  Page title · one-line purpose                     DATA AI HUMAN │
│ Investig.  │  ┌──────────────────────────────┐ ┌──────────────────────────┐  │
│ Review 3/7 │  │ primary table / detail       │ │ secondary panel           │  │
│ Reports    │  └──────────────────────────────┘ └──────────────────────────┘  │
│            │  ┌──────────────────────────────────────────────────────────┐   │
│ (proto     │  │ full-width table (signals / audit trail / history)       │   │
│  states)   │  └──────────────────────────────────────────────────────────┘   │
└────────────┴─────────────────────────────────────────────────────────────────┘
```

Investigation 是「上方雙欄、下方全寬」（第 12 節）：
- 左上（約 30%）：緊湊的題目清單，主文字是題目名稱，下方兩個小標籤是 AI 狀態與覆核狀態；選取中的題目以淺藍底 `#E5F1FB` 與藍色左側色條 `#0078D4` 標示。
- 右上（約 70%）：Investigation Rationale，說明為什麼問這題。
- 下方全寬：Investigation Findings，保留原有的全部證據內容，加上題號、覆核狀態。
- 寬度不足時，三塊依序上下排列，題目清單改為多欄網格。

## 6. UI 元件與互動方式

| 元件 | 用途 | Streamlit 實作 |
| --- | --- | --- |
| 全域頁首 | 公司、期間、資料來源切換、執行狀態 | `st.columns` 加自訂 CSS；切換用 `st.segmented_control` |
| 側欄導覽 | 四個頁面，Review 顯示進度 | `st.navigation`／`st.Page`（多頁應用） |
| 層級標籤 | DATA／AI／HUMAN／NOT AUTHORIZED | `st.markdown` 加固定 CSS class |
| 狀態徽章 | AI 回答狀態、覆核決策、訊號結果 | 同上；顏色同時以明暗區分，不只靠色相 |
| 數值表 | 財務數值、訊號、需求 | `st.markdown` 輸出 HTML 表格（等寬數字、靠右、iXBRL 連結）；長清單用 `st.dataframe` 加 `LinkColumn` |
| 引用連結 | 原文段落、iXBRL 數值 | 外部連結，新分頁開啟 SEC 原文 |
| 未授權候選 | 摘錄、章節、模型判斷、拒絕原因 | 獨立容器 `st.container(border=True)` 加琥珀色 CSS |
| 背景線索 | 只供定位的段落 | `st.expander`，預設收合 |
| 決策表單 | 三選一、Notes、覆核者 | `st.form`：`st.radio`、`st.text_area`、`st.text_input`；送出時驗證 |
| Approval Gate | 條件清單、確認、三個報告決定 | 條件即時計算；按鈕依條件 `disabled` |
| Audit Trail | 事件表 | `st.dataframe`，最新在上；可下載 JSONL |
| 下載 | Markdown、JSON、覆核包 | `st.download_button`；點擊時寫入 `report.downloaded` |
| Live 進度 | 步驟、花費、SEC 請求 | `st.status` 加 `st.fragment(run_every=2s)` 讀取 `workflow-trace.json` 與帳本 |
| Toast | 儲存與錯誤回饋 | `st.toast` |

## 7. 頁面欄位與 JSON 的對應

所有路徑都相對於一次執行的輸出資料夾。覆核資料（`var/reviews.sqlite`、`var/audit/<run_id>.jsonl`）是 UI 新增的儲存，不寫入引擎輸出資料夾。

**全域與 Overview**

| 畫面欄位 | 來源 |
| --- | --- |
| Company、ticker | `composer/investigation-report.json` → `ticker`；公司全名：`screening.json` → `selected_facts[].company` |
| Periods | `fiscal-metadata.json` → `target`、`prior` 的 `fiscal_year`、`period_end` |
| Accession、Filed、SEC 連結 | `investigation-report.json` → `filing.accession`、`filing_date`、`source_url` |
| Result provenance | Cached Demo：`app/demo-data/catalog.json`（runtime、角色、評分用途）；Live：執行當下的 runtime 指紋 |
| Key figures | `screening.json` → `screening.signals[].values`：營收、營業利益、淨利取自 `revenue_profit_divergence`；利潤率取自兩個 margin 訊號；營業現金流取自 `income_cash_flow_divergence`；流動比率取自兩個 current ratio 訊號。來源連結：`signals[].sources[].source_url`。訊號為 `unavailable` 時顯示「Not available」與 `missing` |
| Run status | 題數與狀態：`workflow-trace.json` → `questions[].status`；花費與呼叫數：Live 取自帳本，Demo 取自 catalog 中保存的 summary |
| Screening signals | `screening.json` → `screening.signals[]`：`name`、`rule`、`values`、`status`、`missing`；統計：`screening.counts` |

**Investigation**

| 畫面欄位 | 來源（`investigation-report.json` → `questions[]`） |
| --- | --- |
| 題目清單、題目文字 | `question_id`、`question` |
| Triggering signals | `signal_ids`（與 `selection.json` 相同），逐一對應 `screening.json` → `screening.signals[name]` |
| Observed financial metrics、圖表 | `screening.signals[].values`；欄位與單位依 `signal-display` metadata 對照，UI 只做格式化（×100、百萬元） |
| Screening rule | `screening.signals[].rule`：`operator`、`threshold`、`unit`（方向型訊號為 `description`）；結果取 `status` |
| 缺少的數值 | `values` 中為 null 的欄位顯示「Not available」，附上 `missing` |
| Why are we asking this?、Investigation objective、題目名稱 | UI 層 `question-rationale` metadata（固定內容，人工確認） |
| AI answer 狀態 | `display_status`，使用組裝模組既有的 `STATUS_LABELS` 定義 |
| 需求 R1、R2 | `requirements[].requirement_id`、`description`、`llm_evaluation.status` |
| Verified figures | `verified_findings[]`：`label`、`period`（以 `period_text` 轉成 FY）、`value`、`unit`（以 `formatted` 轉成 USD million）、`source_urls` |
| Authorized explanations | `authorized_explanations[]`：`claim.claim`、`sources[].id`、`source_url` |
| 段落連結（Open passage in 10-K） | 以 `sources[].id` 或 `evidence_cards[].id` 找到該段的 `spans[0]`，在 10-K 原檔中定位，產生 `source_url#元素id:~:text=開頭文字`（見第 12.7 節） |
| Evidence insufficient | 沒有 `authorized_explanations`，且不是全部需求都 `supported` |
| Objective-only | 全部需求 `supported`，且沒有敘事解釋（例如 Q_CA_001、Q_CL_001） |
| 未授權候選 | `evidence_cards[]` 中 `state == "Pending Review"`：`section_path`、`spans`、`records[].stage`、模型角色、`reason`（拒絕原因文字沿用 `reject_text`／`SCOPE_REVIEW_REASONS`） |
| Context leads | `evidence_cards[]` 中 `state == "Context Only"` |
| Gaps & follow-up | `limitations_follow_up.information_gaps`、`open_questions`、`execution_error`、`untraceable_saved_claims` |
| 技術細節（展開） | `model_review`；完整紀錄只在需要時從 `Q_*.json` 擷取 |

**Review Center 與 Reports**

| 畫面欄位 | 來源 |
| --- | --- |
| 題目決策 | `var/reviews.sqlite` → `decisions`：run_id、question_id、decision（approve／reject／further_investigation）、note、reviewer、`identity_verified=false`、時間戳、`report_sha256`（決策時報告的雜湊） |
| 報告決策 | `var/reviews.sqlite` → `report_decisions`；有任何題目決策比它新時自動失效 |
| Audit Trail | `var/audit/<run_id>.jsonl`：seq、時間戳、run_id、runtime 指紋、事件、question_id、decision、reviewer、`identity_verified`、`prev_hash`、`hash` |
| 完整報告 | `composer/investigation-report.md`（原樣）；UI 另外產生一段「人工覆核狀態」附在下載檔前面，不修改原檔 |
| 歷史紀錄 | `app/demo-data/catalog.json` 加 `var/runs/` 下的 Live 執行，各自的覆核狀態 |

## 8. 狀態設計

| 狀態 | 何時出現 | 呈現（原型可切換） |
| --- | --- | --- |
| Loading | Live 執行中 | 步驟與進度條；本次與今日的已花費及硬性上限；SEC 請求數；併發狀態。其他頁面可用 |
| Empty | 沒有開啟任何分析（Live 模式首次進入、清單為空） | 說明加兩個入口：開啟 Cached Demo、瀏覽歷史 |
| Error | Live 失敗：預算停止、SEC 找不到申報、ticker 不唯一、指紋不符、模型或網路錯誤 | 錯誤類型與原因、保留了哪些輸出、該次分析不能核准、Audit Trail 已記錄 |
| Evidence Insufficient | 題目沒有授權解釋 | 中性灰色說明區塊，加缺口清單；候選證據仍分開顯示（原型：Q_NPM_001、Q_NET_001） |
| Partially answered | 部分需求有支持 | 琥珀色狀態，加缺口（原型：Q_OPI_001） |
| Scope pending／Partial reconciliation／Undetermined | 組裝模組的其他狀態 | 同一套徽章，文字沿用組裝模組的說明 |
| Signal not computable | 缺少財務事實 | 虛線框徽章，加缺少的欄位 |
| Live 停用 | 未開啟、未提供存取碼、指紋不符、今日額度不足、已有執行中、重複送出 | 面板只顯示停用原因，按鈕停用 |
| 表單錯誤 | 未選決策、Reject／Further 未填 Notes、未填覆核者 | 表單下方以 `role="alert"` 顯示，不清除已輸入內容 |
| 決策被取代 | 報告決定後又修改題目決策 | Toast 加 Audit Trail 事件，報告狀態回到 In review |

## 9. 視覺規格：Fluent 2-inspired Enterprise Financial Workspace（2026-12-10 第二次改版）

依專案開發者要求，視覺設計由 Dark Institutional FinTech 改為參考 Microsoft Fluent 2 的淺色企業工作區，設計語言參考 Microsoft Fabric、Power BI 與 Microsoft 365 Copilot。

- **範圍**：套用到 M1 與後續 M2–M4 的所有頁面。
- **不變**：核心引擎、JSON Schema、業務邏輯、驗收標準與 runtime 指紋。
- **不做**：V1 只提供淺色主題，不做明暗切換；不導入 Fluent UI React 或其他前端框架。
- **品牌**：不使用 Microsoft 標誌，也不暗示產品與 Microsoft 有官方關係。「Fluent-inspired」只描述設計參考來源。
- 前一版深色規格的截圖保留在 [`screenshots/dark-theme/`](screenshots/dark-theme/) 作為紀錄，不再採用。

### 9.1 色彩

| 用途 | 色碼 | 對比度（在背景 `#F5F5F5`／白色面板上） |
| --- | --- | --- |
| 頁首、內容面板 | `#FFFFFF` | — |
| 工作區背景 | `#F5F5F5` | — |
| 側邊欄 | `#EBEBEB`（淺灰，與工作區區隔） | — |
| 框線 | `#E0E0E0` | — |
| 主要文字 | `#242424` | 14.2／15.5 |
| 次要文字 | `#616161` | 5.7／6.2（側邊欄上 5.2） |
| Primary（按鈕、選取指示、長條） | `#0078D4` | 白字在按鈕上 4.5 |
| 選取項目底色 | `#E5F1FB` | — |
| AI | `#6264A7` | 4.9／5.4 |
| Success、HUMAN | `#107C10` | 4.9／5.4 |
| Warning（Flagged、Partial、Pending、未授權） | `#986F0B` | 4.2／4.6 |
| Error、Rejected | `#C42B1C` | 5.2／5.7 |

**為了符合 WCAG AA 4.5:1 所做的調整**

| 色票 | 問題 | 調整 |
| --- | --- | --- |
| `#0078D4` 當文字 | 在 `#F5F5F5` 上 4.15、在選取底色上 3.95，不到 4.5 | 連結與 DATA 標題改用較深的品牌文字色 `#0F6CBD`（4.9／5.4／選取底色 4.7）。`#0078D4` 只用於按鈕底色、選取指示條、圖表長條與框線 |
| `#986F0B` 當標籤文字 | 在淺黃標籤底 `#FFF4CE` 上 4.14 | 標籤文字改用 `#835E09`（5.4）。`#986F0B` 用於框線與門檻虛線 |

這兩個較深的變體與 Fluent 2 本身的做法一致：品牌色的文字版本比填色版本深一階。

**輔助色**

| 用途 | 色碼 |
| --- | --- |
| 引用原文與說明文字 | `#424242`（白底上 10:1） |
| 細微填色 | `#FAFAFA` |
| 中性標籤底 | `#F0F0F0` |
| 輸入框邊線 | `#D1D1D1` |
| 狀態標籤底色 | 成功 `#DFF6DD`、警示 `#FFF4CE`、錯誤 `#FDE7E9`、AI `#F3F3FA` |

狀態一律有文字標示，不只靠顏色辨識。

### 9.2 字型、形狀與版面

| 項目 | 規格 |
| --- | --- |
| 字型 | Segoe UI Variable／Segoe UI，退回 system-ui；數字用 tabular-nums。ID 與雜湊用 Cascadia Mono／Consolas |
| 字級 | 頁面標題 26 px；正文 14 px；輔助文字 12–13 px |
| 圓角 | 面板 6 px；標籤與按鈕 4 px |
| 陰影 | 只有內容面板有一層低陰影 `0 1px 2px rgba(0,0,0,.06)` |
| 圖示 | 簡潔線條圖示。Streamlit 使用內建的 Material Symbols（Outlined），例如 `st.navigation` 的 `icon=":material/…"`，不另外加圖示庫 |
| 版面 | Wide layout：白色頁首、淺灰側邊欄、`#F5F5F5` 工作區、白色內容面板；四頁架構與 Investigation Rationale 版面不變 |
| 避免 | 漸層、玻璃擬態、過度卡片化、裝飾性元素 |
| 互動目標 | 主要按鈕高度 ≥ 44 px |

### 9.3 證據與圖表

- **DATA／AI／HUMAN**：以識別色呈現標題文字與細的左側色條，不用大面積色塊。
- **未授權候選**：淺琥珀框 `#E6CF95` 加琥珀色標題，與已授權解釋（淡紫灰底 `#F3F3FA`）分開。
- **證據不足**：中性灰框與 `#FAFAFA` 底，不使用錯誤色。
- **財報原文**：`#424242` 於白底，適合長時間閱讀。
- **圖表**（參考 Power BI 的企業分析風格）：
  - 白色背景，只保留一條基線，不加格線與圖例，標籤直接寫在長條旁。
  - 前期 `#A9C4E0`、本期 `#0078D4`，門檻用琥珀色虛線。
- **數值**：一律靠右、等寬數字，標示單位與會計期間（FY2024、FY2025）。
- **正負變動**：只用正負號與 ▲▼ 表示，不另外上色。理由與上一版相同：綠、紅、琥珀已分別代表 Success／HUMAN、Error、Flagged。

### 9.4 Streamlit 實作方式（M1 起套用，M2–M4 沿用）

全域主題放在 `.streamlit/config.toml`：

```toml
[theme]
base = "light"
primaryColor = "#0078D4"
backgroundColor = "#F5F5F5"
secondaryBackgroundColor = "#FFFFFF"
textColor = "#242424"
font = "sans serif"
```

- **側邊欄**：使用 `config.toml` 的 `[theme.sidebar]` 設定 `backgroundColor = "#EBEBEB"`。若部署的 Streamlit 版本不支援，就退回共用 CSS。
- **字型**：用共用 CSS 指定 Segoe UI Variable 的字型堆疊，不從外部載入字型。
- **共用 CSS**：一份 `app/s3_ui/theme.css`，只針對自己加的 class 與 `st.markdown` 產生的 HTML（面板框線、狀態標籤、DATA／AI／HUMAN 標題、證據區塊），不依賴 Streamlit 內部 class。
- **圖表**：Altair 水平長條圖，背景白色、關閉格線與圖例，顏色取自同一份色票常數。
- **原生元件**：下拉選單、表單、提示訊息使用 Streamlit 原生元件，由主題控制顏色。
- **M2–M4**：Review Center、Reports、Live 控制面板使用同一份色票與 CSS，不另訂樣式。
- **M1 驗收增加**：
  - 各頁截圖檢查淺色主題一致。
  - 表格、圖表、表單、提示與原文都清楚可讀。
  - 以自動測試核對色票組合的對比度 ≥ 4.5:1。
- **工時**：與深色版相同，M1 約增加 2–3 小時。

### 9.5 截圖

原型套用 Fluent-inspired 設計後的截圖存放在 [`screenshots/fluent-theme/`](screenshots/fluent-theme/)：

| 檔案 | 內容 |
| --- | --- |
| `01-overview-cached-demo.jpg` | Overview（Cached Demo） |
| `02-overview-live.jpg` | Overview 的 Live 控制面板 |
| `03-investigation-rationale.jpg` | Investigation：MDLZ Q_OPM_001 的調查理由 |
| `04-investigation-findings.jpg` | Investigation：下方的分析結果、段落連結、未授權候選 |
| `05-investigation-multi-signal-sample.jpg` | SBUX 原型樣本：Q_OPI_001 有兩個觸發訊號 |
| `06-investigation-evidence-insufficient.jpg` | 證據不足（Q_NPM_001） |
| `07-review-center.jpg` | Review Center：決策表單與驗證訊息 |
| `08-review-approval-gate-audit.jpg` | Approval Gate 與 Audit Trail |
| `09-reports.jpg` | Reports |

這些是**原型**截圖，不是 Streamlit 頁面：Streamlit 尚未開始實作。截圖由本機的簡易渲染器在 Windows 上產生，所以有使用 Segoe UI。

## 10. Streamlit 可行性

**可以直接做到**
- 多頁導覽、表單、下載、展開區塊、狀態元件；
- 定時刷新的進度（`st.fragment`）；
- 以 HTML 表格加 CSS 做出原型的視覺層級。

**限制與對策**

| 限制 | 對策 |
| --- | --- |
| 每次互動都會重新執行整個腳本 | 報告解析用 `st.cache_data` 依檔案雜湊快取；決策與稽核紀錄寫在 SQLite 與 JSONL，不依賴 Session State |
| 內建元件的樣式有限 | 只用少量全域 CSS 與 `st.markdown` HTML 表格；不依賴 Streamlit 內部 class 名稱，避免升級後失效 |
| 沒有真正的路由與瀏覽器返回 | 用 `st.navigation`；目前題目放在 query params（`?run=…&q=Q_OPI_001`），可分享連結、重新整理後不遺失 |
| 長時間任務 | 以子程序執行，UI 只讀取狀態檔；不引入工作佇列 |
| 多人同時使用 | SQLite 使用 WAL 模式加寫入鎖；稽核紀錄以檔案鎖保證只追加 |
| 身分驗證 | V1 為自填名稱並標示未驗證；部署 Azure 時改用 Container Apps 內建的 Entra ID 驗證 |

**原型與正式版的差異**
- 原型的決策只存在瀏覽器記憶體；雜湊是示意值；下載不產生檔案；Live 不會執行。
- 正式版依 [V1 方案](STREAMLIT-V1-PLAN.zh-TW.md)：決策持久化、雜湊鏈可驗證、硬性預算由帳本執行。

## 11. 預估工時（Claude 實作，含測試與文件）

| 里程碑 | 內容 | 預估 |
| --- | --- | --- |
| M1 | 版面骨架、全域頁首、Overview、Investigation（含第 12 節的調查理由）、Fluent-inspired 淺色主題（第 9 節）、Cached Demo（含資料打包與敏感資訊檢查）、啟動時的指紋核對 | 18–25 小時 |
| M2 | Review Center（題目決策、Notes、Approval Gate）、SQLite 持久化、Audit Trail 雜湊鏈、Reports 與下載 | 12–16 小時 |
| M3 | 受控 Live（存取碼、硬性與估算預算、防止重複送出、併發限制、SEC 節流與快取、進度、錯誤狀態），全部以模擬測試 | 10–14 小時 |
| 視覺調整 | CSS、窄螢幕、無障礙檢查 | 4–6 小時 |
| M4 | MDLZ 真實 Live 驗收（另行申請付費核准） | 1–2 小時 |

這些時間是估計值，不包含等待專案開發者核准的時間。

## 12. Investigation 改版：調查理由（2026-12-10）

依專案開發者要求，讓使用者在看 AI 結果之前，先理解每個問題背後的財務邏輯。

### 12.1 版面

```
┌ Question list (30%) ─┐┌ Investigation Rationale (70%) ─────────────────────────────┐
│ Operating margin chg ││ Operating margin change            [Profitability]          │
│  AI·Answered Rev·Not ││ DATA · TRIGGERING SIGNALS (n)                               │
│ Net margin change    ││ ┌ Operating margin deterioration ─── Flagged for review ┐   │
│  ...                 ││ │ FY2024 ████████████████  17.4%                         │   │
│                      ││ │ FY2025 ████████           9.2%                         │   │
│                      ││ │ Screening rule  Change in operating margin ≤ −2.0 pp   │   │
│                      ││ │ Observed        −8.2 pp                                │   │
│                      ││ │ Result          Rule met — flagged for review …        │   │
│                      ││ └────────────────────────────────────────────────────────┘   │
│                      ││ WHY ARE WE ASKING THIS?      │ INVESTIGATION OBJECTIVE      │
└──────────────────────┘└─────────────────────────────────────────────────────────────┘
┌ Investigation Findings · Q_OPM_001 (full width) ─────────────────────────────────────┐
│ Requirements + Verified figures        │ Authorized explanations + Candidates          │
│ Context leads (collapsed)                                                              │
│ Information gaps                        │ HUMAN · Review (decision, notes, → Review)   │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

點選左側題目時，右側理由與下方結果一起切換（同一個選取狀態）。

### 12.2 兩份 metadata（UI 層，草稿待確認）

| 檔案 | 內容 | 不包含 |
| --- | --- | --- |
| [`app/metadata/question-rationale.draft.json`](../../../app/metadata/question-rationale.draft.json) | 15 題的題目名稱、分析角度（lens）、Why are we asking this?、Investigation objective | 公司名稱、數值、門檻、訊號對應 |
| [`app/metadata/signal-display.draft.json`](../../../app/metadata/signal-display.draft.json) | 13 個訊號的顯示名稱、公式說明、圖表類型、`values` 欄位與單位的對照、運算子文字 | 數值、門檻、狀態（一律在顯示時從 `screening.json` 讀取） |

- 15 題是引擎可以執行的題目：`--questions` 接受的 14 個，加上 Q_OCF_003。題庫中的 Q_INV_002、Q_OCF_002 只是條件候選、不會被自動選取，所以不在範圍內。
- 訊號與題目的對應只取自每次執行的 `signal_ids`，metadata 不重複記錄，避免與題庫不一致。
- 理由寫的是這類問題在財務分析、盈餘品質或授信查核上的一般意義，不寫任何公司的歸因，也不預告答案。例如你提供的範例「Operating margin declined despite revenue growth」屬於特定公司的觀察，我改寫成通用說法；該公司的實際數值由上方訊號區顯示。
- metadata 不送進任何模型，不改題庫、Prompt、Retrieval、證據授權或 runtime 指紋。
- 某題沒有 metadata 時顯示「Not available」，不產生替代文字。

### 12.3 訊號圖表

| 圖表 | 用於 | 呈現 |
| --- | --- | --- |
| 雙期長條 | 營業／淨利率、現金轉換率、流動比率、利息保障倍數、現金流對負債的惡化 | 前期與本期兩條；規則看的是變動，所以門檻寫在規則列 |
| 本期對門檻 | 低流動比率、低利息保障、弱現金轉換 | 一條長條加門檻虛線 |
| 成長率比較（正負） | 應收、存貨成長超過營收 | 兩個成長率，以 0 為中線，可呈現負成長 |
| 方向對照 | 營收與利潤背離、淨利與營業現金流背離 | 每個項目兩期長條，觀察結果以 ▲▼ 表示方向 |

- 所有數值取自 `screening.json` 的 `values`；UI 只做 ×100、轉百萬元這類格式化，不重新計算，也不重新判斷是否觸發。
- 方向型訊號的引擎輸出只有兩期金額，沒有變動數，所以只顯示方向，不另算差額或百分比（**2026-12-10 專案開發者確認維持只顯示方向**）。
- 結果一律寫「Rule met — flagged for review」，並註明不是已確認的財務風險。

### 12.4 多訊號題目的驗證

V1 的 Cached Demo（MDLZ、UNP、ORCL、SHW、VZ）沒有任何一題由兩個以上的訊號觸發。原型另外加入 SBUX 的保存結果作為「僅限原型」的樣本：Q_REV_001（營收利潤背離 + 存貨成長超過營收）、Q_OPI_001（營收利潤背離 + 利息保障惡化）。這份結果的 runtime 是 `ac22c780`（早於 `382dd147`），只用來檢查版面，不列入 V1 範例資料，也不能覆核。

我用瀏覽器執行原型的邏輯，逐一檢查 MDLZ 7 題與 SBUX 11 題：每題的訊號、規則、觀察值都和 `screening.json` 一致。例如 MDLZ 營業利益率從 17.4% 變為 9.2%，變動 −8.2 pp，規則是「≤ −2.0 pp」。

### 12.5 Streamlit 對應與工時

- 版面：`st.columns([3, 7])` 加下方全寬容器；題目清單用 `st.radio`（隱藏圓點）或按鈕清單，選取狀態放在 query params。
- 圖表：`st.altair_chart` 的水平長條圖，門檻用 `rule` 標記；也可以用 HTML 長條，與原型相同。
- 其他段落沿用原本的元件。
- 工時：M1 增加約 4–6 小時（版面、四種圖表、metadata 載入與完整性測試）。

### 12.6 驗收方式（加入 M1）

1. 切換題目時，訊號、數值、理由與下方結果都來自同一題。
2. 多訊號題目列出全部訊號（以測試資料驗證，至少兩個）。
3. 數值、門檻、狀態與 `screening.json` 逐欄一致（自動測試比對）。
4. `values` 為 null 時顯示 Not available 與 `missing`，不推測。
5. metadata 完整性測試：涵蓋 15 題、13 個訊號；理由文字不含公司名稱、ticker 與數字。
6. 原有 AI 分析、引用、未授權候選、缺口與覆核功能不變。
7. runtime 指紋維持 `382dd147`。

### 12.7 引用段落直接連到 10-K（2026-12-10 確認）

已授權解釋、未授權候選與背景線索的連結，點下去會直接捲到 10-K 裡的那一段並反白。專案開發者已在自己的瀏覽器實測 MDLZ 營業利益率段落可以正確跳到並反白。

- **網址格式**：`<10-K 網址>#<最近的元素 id>:~:text=<段落開頭文字>`。瀏覽器支援 Text Fragment 時捲到該段並反白；不支援或比對失敗時，退回到段落前最近的元素 id，通常在同一頁範圍內。
- **開頭文字**：取段落前 8 個字；在 10-K 中出現不只一次時，每次加 4 個字，最多 24 個字，直到唯一為止。仍無法唯一定位時，連結只開到 10-K，不猜位置。
- **計算方式**：只在 UI 層進行，比對引擎已下載的 10-K 原檔，不改引擎、題庫、證據授權或 runtime 指紋。
  - Cached Demo：打包時先算好連結並存入範例資料，所以不必把 SEC 原檔放進 repo。
  - Live：引擎執行時已把 10-K 下載到執行資料夾，UI 讀取後計算。
- **檢查結果**：MDLZ 24 段、SBUX 21 段全部唯一定位。退回用的元素 id 與段落的距離：MDLZ 中位數約 900 字元、最多約 2,300；SBUX 中位數約 1,500、最多約 11,800。
- **限制**：舊版瀏覽器不支援 Text Fragment；SEC 若以 iXBRL 檢視器（`/ix?doc=`）開啟則無效；SEC 改版可能使反白失效，此時仍會開啟 10-K。
- **M1 驗收**：自動測試確認每個連結的開頭文字在保存的 10-K 中唯一，且元素 id 存在。

## 13. 需要專案開發者確認

1. 四頁架構與第 2 節的調整：公司與模式切換移到全域頁首；財務摘要沿用訊號數值，不新增計算。
2. 報告層級的規則：Approve 需要全部題目都 Approve；Reject 或 Further Investigation 需要全部題目都已決定。
3. ~~視覺方向~~：**已決定（2026-12-10）**，先改為 Dark Institutional FinTech，同日再改為 Fluent 2-inspired Enterprise Financial Workspace，見第 9 節。
4. **打包範例資料時發現**：`settings.json` 的 `output` 欄位含有開發機的本機絕對路徑（包含使用者名稱）。建議打包時移除這個欄位，並列入敏感資訊檢查規則。
5. 第 12 節 Investigation 改版的版面，以及兩份 metadata 草稿的內容（特別是 15 題的 Why are we asking this? 與 Investigation objective 的文字）。
6. ~~方向型訊號只顯示方向、不顯示差額~~：**已確認（2026-12-10）**，維持只顯示方向，UI 不計算差額。
7. ~~整體深色或維持淺色~~：**已決定（2026-12-10）**，最終採用淺色 Fluent-inspired 主題，V1 不提供明暗切換。
