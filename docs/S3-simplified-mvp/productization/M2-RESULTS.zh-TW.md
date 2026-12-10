# S3 Workbench V1｜M2 前補充確認與 M2 實作驗收結果

2026-12-10，Claude 實作，分支 `feature/web-ui`。依專案開發者 M1 條件式核准的指示進行：先完成 6 項補充確認，再實作 M2。**未經獨立覆核；API 呼叫 0 次；未修改核心引擎（`scripts/`、`src/`）、`pyproject.toml`、Runtime Fingerprint 或既有 Benchmark；原始實驗紀錄（`docs/S3-simplified-mvp/experiments/`）無變更。** M2 完成後停止，待核准再進入 M3。

## 1. M2 前的 6 項補充確認

| # | 要求 | 結果 | 證據 |
| --- | --- | --- | --- |
| 1 | 15 題 Rationale／Objective 與 13 個訊號的完整 metadata 對照表 | 已產生，內容與 M1 草稿相同，等待確認 | [METADATA-REVIEW.zh-TW.md](METADATA-REVIEW.zh-TW.md) |
| 2 | 5 家公司、7 份保存結果都能獨立選擇與查看，SHW、VZ 的原始 Held-out 與修正後結果都保留 | **達成**。Cached Demo 由 5 份改為 7 份，以 `run_id`（公司-runtime）為單位，各自一個資料夾、一個選項，原始結果的內容不改 | 見下方說明；截圖 04–07；`test_seven_saved_results_five_companies`、`test_original_held_out_is_kept_not_replaced` |
| 3 | 不依賴 SEC HTML，離線也能讀到引用段落原文 | **達成**。引用、未授權候選、Context leads 都可展開「Read the full saved passage (offline)」，原文取自保存的 `Q_*.json` 候選段落；外部 SEC 連結保留，改名為「Open in SEC 10-K (external)」，作為第二種閱讀方式 | 截圖 06、07；`test_every_cited_passage_is_readable_offline`（7 份結果中所有被引用或顯示的敘事段落都有全文） |
| 4 | 統一的依賴環境，同時跑核心測試與 AppTest | **達成**。`.venv-app`（Python 3.13.5），由 [`app/requirements-app-dev.txt`](../../../app/requirements-app-dev.txt) 安裝：核心測試的 CI 版本鎖定、Streamlit、Altair、Playwright。完整測試在同一環境執行，無跳過 | 第 4 節 |
| 5 | 實際 Streamlit 頁面截圖 | **達成**。13 張，以 Playwright 驅動本機已安裝的 Edge 擷取真實執行中的 Streamlit，其中 6 張是在瀏覽器實際操作 Review Center 的過程 | [screenshots/streamlit-m1-m2/](screenshots/streamlit-m1-m2/)；擷取程式 [`app/tools/capture_screenshots.py`](../../../app/tools/capture_screenshots.py) |
| 6 | 敏感資訊掃描規則與測試結果 | **達成**。8 條規則，集中在 `app/s3_ui/sensitive.py`，M2 的覆核資料與下載也套用 | [SENSITIVE-SCAN.zh-TW.md](SENSITIVE-SCAN.zh-TW.md) |

**第 2 項的 7 份結果**

| run_id | 公司 | 產生的 runtime | 角色（畫面標示） | 來源資料夾 |
| --- | --- | --- | --- | --- |
| `MDLZ-da2f8ed9` | MDLZ | da2f8ed9 | Development | `bc62-mdlz-e2e-attempt2/live-MDLZ` |
| `UNP-1c7a5f6b` | UNP | 1c7a5f6b | Development | `bc61-final-e2e/live-UNP` |
| `ORCL-1c7a5f6b` | ORCL | 1c7a5f6b | Development | `bc61-final-e2e/live-ORCL` |
| `SHW-bb9bd377` | SHW | bb9bd377 | Held-out · official (original) | `final-e2e/live-SHW` |
| `SHW-1c7a5f6b` | SHW | 1c7a5f6b | Held-out · re-run after BC-61 | `bc61-final-e2e/live-SHW` |
| `VZ-bb9bd377` | VZ | bb9bd377 | Held-out · official (original) | `final-e2e/live-VZ` |
| `VZ-1c7a5f6b` | VZ | 1c7a5f6b | Held-out · re-run after BC-61 | `bc61-final-e2e/live-VZ` |

- 原始 Held-out（bb9bd377）照保存內容顯示，包括 VZ Q_NET_001 的 BC-61 錯誤授權（畫面顯示為 Answered，附授權解釋）；修正後的重跑（1c7a5f6b）同一題為 Evidence insufficient。兩者可以分別開啟比較（截圖 06、07）。
- 原始結果的來源說明寫明「照原紀錄保存，之後的 runtime 加入 BC-61、BC-62 否決，382dd147 不會產生相同輸出」；重跑結果寫明「不取代正式 Held-out 結果」。兩者都列出正式結果：bb9bd377，0/4 有效回答，1 次錯誤授權。
- Cached Demo 由約 1.6 MB 增為約 1.9 MB（66 → 90 個檔案），仍不含 SEC HTML 與 Company Facts JSON。

## 2. M2 交付內容

| 位置 | 內容 |
| --- | --- |
| `app/s3_ui/review.py` | 覆核儲存（`var/reviews.sqlite`，WAL）、題目決策、Reviewer Notes、報告決策、Approval Gate 條件、狀態判定 |
| `app/s3_ui/audit.py` | `var/audit/<run_id>.jsonl`，只能追加，雜湊鏈，並在 SQLite 留存最新序號與雜湊（防止刪除結尾） |
| `app/s3_ui/export.py` | 三種下載：Markdown 報告、原樣 AI JSON、覆核包 zip |
| `app/s3_ui/sensitive.py` | 敏感資訊規則（由打包程式移出共用） |
| `app/s3_ui/pages/review.py` | Review Center：覆核佇列、題目決策表單、決策歷史、Reviewer Notes、Report Approval Gate、Audit Trail |
| `app/s3_ui/pages/reports.py` | Reports：AI 分析與人工核准並列、下載、報告內容、分析歷史（7 份結果各自的覆核狀態） |
| Overview、Investigation、頁首 | 顯示實際的覆核狀態；Investigation 每題顯示人工決策與 Notes 數，並有「Review this question」按鈕直接帶到 Review Center 的同一題 |
| `tests/app/test_ui_review.py`、`test_ui_review_apptest.py` | AC6–AC10：25 項單元測試、5 項 AppTest |
| `.gitignore` | 新增 `.venv-app/`、`/var/` |

M1 的設計與架構沒有重做。只做了支援 7 份結果與 M2 所需的修改：選單改以 `run_id` 選擇、頁首欄位寬度、引用段落加上離線全文。

## 3. 設計重點

**原始 AI 結果不可覆寫**
- 覆核資料只寫在 `var/`，引擎輸出資料夾只讀不寫。
- 測試在完整流程前後比對資料夾內每個檔案的雜湊（AC7）。
- 下載的 AI JSON 與原檔逐位元組相同。
- Markdown 是「人工覆核狀態區塊＋原始 `investigation-report.md`」，原檔內容不改。

**人工決策獨立儲存、可追溯**
- SQLite 四個表（`decisions`、`report_decisions`、`notes`、`audit_anchors`）都由觸發器禁止 UPDATE 與 DELETE。
- 修改決策時新增一筆紀錄；每題最新的一筆是目前決策，舊紀錄保留，畫面上可展開「Decision history」。
- 每筆決策記錄覆核者（自填，`identity_verified=0`）、時間、決策時的報告雜湊，以及是否確認已讀未授權候選的拒絕原因。

**修改題目決策時，報告核准失效但保留歷史**
- 報告決策記錄它所依據的最新題目決策編號。
- 之後只要再有題目決策，報告決策即失效：狀態回到 In review，資料列保留在「Superseded report decisions」。
- 同時寫入 `report.decision_superseded` 事件，畫面顯示通知。

**狀態與 Approval Gate**

| 狀態 | 條件 |
| --- | --- |
| Not started（draft） | 沒有任何題目決策 |
| In review | 有題目決策，但沒有有效的報告決策（包括報告決策已被取代） |
| Approved | 有效的報告決策為 Approve |
| Returned · rejected | 有效的報告決策為 Reject |
| Returned · further investigation | 有效的報告決策為 Further Investigation Required |

退回的報告會在題目決策修改後回到 In review，符合方案「returned 可以重新進入 in_review」。

已有有效報告決策時，不能再送出另一個報告決策，必須先修改題目決策重開覆核。

報告決策的條件（方案 3.4 與設計 13.2）：

| 條件 | Approve | Reject／Further |
| --- | --- | --- |
| 每題都有決策 | 必要 | 必要 |
| 每題都是 Approve | 必要 | 不需要 |
| 有未授權候選的題目，已勾選「已讀拒絕原因」 | 必要 | 必要 |
| Reject／Further 的題目決策有 Notes | 必要 | 必要 |
| 題目決策都是針對目前這份保存報告（雜湊相同） | 必要 | 必要 |
| 覆核者名稱 | 必要 | 必要 |
| 勾選核准聲明 | 必要 | 不需要 |
| 報告 Notes | 不需要 | 必要 |

核准聲明的文字是：「Approval means a person reviewed this report. It does not mean the system's conclusions are correct, and it is not a credit decision.」

**Audit Trail**

事件類型：
- 開啟執行
- 開啟 Review Center／Reports
- 檢視題目（每個瀏覽工作階段記一次）
- 儲存題目決策（含取代的舊決策編號）
- 報告決策被取代
- 新增 Note
- 儲存報告決策
- 下載（檔名與 SHA-256）

每筆記錄的欄位：
- 序號、UTC 時間、run_id、runtime、操作者（自填）、`identity_verified=false`；
- `prev_hash` 與 `hash`。

Notes 原文不進 Audit Trail，只記長度與 SHA-256。

驗證會重算整條雜湊鏈，並比對 SQLite 中最新的序號與雜湊：
- 下列任一情形都會驗證失敗，失敗後也不再接受追加：
  - 修改、刪除中間、刪除結尾、調換順序、重放事件。
- 畫面上顯示驗證狀態。

**下載**

| 檔案 | 何時可下載 | 檔名與內容 |
| --- | --- | --- |
| Markdown 報告 | 隨時 | 沒有有效報告決策時，檔名為 `…-report-UNREVIEWED.md`，第一行是 UNREVIEWED 聲明；決定後為 `APPROVED`、`RETURNED-REJECTED`、`RETURNED-FURTHER-INVESTIGATION` |
| AI 分析 JSON | 隨時 | `investigation-report.json` 原樣 |
| 覆核包 zip | 有有效報告決策時 | 報告 Markdown、原樣 AI JSON、`review.json`（目前決策、全部歷史、Notes、報告決策含已取代者、Audit 驗證結果）、`audit-trail.jsonl`、`manifest.json`（各檔雜湊、報告雜湊、產生該結果的 runtime、Runtime Fingerprint 與 freeze 紀錄的比對） |

## 4. 驗收結果

| # | 標準 | 結果 | 驗證 |
| --- | --- | --- | --- |
| AC6 | 任一核准條件不滿足就無法核准；狀態轉換只能依狀態機 | **通過** | 草稿不能決定；6 種題目決策驗證錯誤；未全部 Approve、未勾聲明、無覆核者時不能核准；Reject／Further 需要 Notes；已決定不能再決定；取代後回到 In review，退回後可重開；報告雜湊不同時阻擋；SQLite 拒絕 UPDATE／DELETE |
| AC7 | Reviewer Notes 不修改引擎輸出 | **通過** | VZ 原始 Held-out 跑完整流程（決策、Notes、核准、三種下載、取代），資料夾每個檔案雜湊相同；`var/` 不在保存資料內 |
| AC8 | 每個操作都有事件；竄改、刪除時驗證失敗 | **通過** | 事件序列逐一比對；5 種竄改（修改、刪中間、刪結尾、調換、重放）都驗證失敗，且之後拒絕追加 |
| AC9 | Audit、覆核包與畫面沒有 API key 或 SEC 聯絡資訊 | **通過** | 注入虛構的 `OPENAI_API_KEY`、`SEC_USER_AGENT` 後全文掃描，詳見 [SENSITIVE-SCAN](SENSITIVE-SCAN.zh-TW.md) |
| AC10 | 未核准的檔案標示 UNREVIEWED；核准後覆核包完整，指紋與 freeze 一致 | **通過** | 檔名、第一行、原檔逐位元組附在後面；覆核包 5 個檔案、manifest 雜湊逐一相符、`frozen_runtime == computed_runtime == 382dd147…`、71 個檔案、已取代的報告決策保留在歷史 |
| 頁面流程 | Review Center 實際操作 | **通過** | AppTest 5 項（表單錯誤保留輸入、候選確認、敏感 Note 被拒、取代通知與歷史、Investigation／Overview／Reports 顯示）；並在瀏覽器實際操作一次（截圖 08–13） |

**M1 驗收沿用**
- AC1：`fingerprint.py --check` 結果為 `tree 382dd147be40 ok`，`scripts/`、`src/`、`pyproject.toml` 無差異。
- AC3–AC5 的測試已改為 7 份結果，全部通過。
- 原方案 AC3「5 家公司」與 AC5「SHW、VZ 標為 Held-out」的文字，依本次要求擴充為「5 家公司、7 份結果；Held-out 分為正式原始結果與重跑」。

**測試與 lint（統一環境 `.venv-app`，Windows，離線）**

| 項目 | 結果 |
| --- | --- |
| 完整測試（核心 340 項＋ app 101 項） | **441 passed、0 failed、0 skipped**（約 6 分鐘；M1 程式在同一環境的基準為 393 passed） |
| app 測試（`tests/app`） | 101 passed（M1 53 項擴充為 71 項，新增 M2 30 項） |
| `ruff check app tests/app`、`ruff format --check` | 通過（未處理 repo 既有的歷史 lint 問題） |
| `build_demo_data.py --check` | `demo-data up to date` |

## 5. 未驗證與限制

- 只在 Windows 與 Python 3.13.5 執行。CI（Ubuntu、Python 3.11）還沒有安裝 app 依賴，因此 CI 上 app 的 AppTest 會被 `importorskip` 跳過。已用本機 Python 3.11.1 編譯 `app/` 與 `tests/app/` 全部檔案（語法相容），但測試未在 3.11 實際執行。
- AppTest 無法在重新執行時序列化單選的 `segmented_control`（Streamlit 1.45.1 測試工具的限制），所以互動式 AppTest 不畫頁首。頁首由其他 AppTest 與瀏覽器截圖驗證。
- 瀏覽器中的下載按鈕沒有實際點擊。下載事件的寫入與檔案內容由單元測試驗證，但「點擊後產生事件」只在程式層面確認。
- 覆核者身分是自填的，V1 不驗證身分（方案決定 4）。Azure 部署時改用 Entra ID。
- Audit Trail 是 tamper-evident（可偵測竄改），不是 tamper-proof（防止竄改）：`var/reviews.sqlite` 與 Audit 檔案的變更只能偵測，不能防止有檔案權限的人同時改寫 JSONL 與 SQLite。真正的不可否認性需要外部存放或簽章，屬於部署階段的工作。
- 頁面流程只在單一使用者下測試；多人同時覆核同一份報告的情境未測試。寫入有鎖，SQLite 使用 WAL。
- 財務內容的正確性仍以既有 Benchmark 與人工覆核為準，畫面能開啟不代表內容正確。

## 6. 需要專案開發者確認

1. [METADATA-REVIEW](METADATA-REVIEW.zh-TW.md) 的 15 題與 13 個訊號文字。
2. 7 份結果的呈現方式，以及原方案 AC3、AC5 文字的擴充。
3. 報告狀態的對應：方案的 `returned` 拆成 Rejected 與 Further investigation 兩種顯示，兩者都可以經由修改題目決策重新進入 In review。
4. 覆核包只在有有效報告決策時提供；Markdown 與 JSON 隨時可下載。
5. 統一環境 `.venv-app` 中 pandas 為 2.3.3：Streamlit 1.45.1 要求 pandas < 3，而核心開發環境是 3.1.1。核心程式與測試都沒有匯入 pandas，完整測試已在此環境通過。
6. M2 核准後才進入 M3（受控 Live，模擬測試）。
