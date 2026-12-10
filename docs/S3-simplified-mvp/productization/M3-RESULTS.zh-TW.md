# M3 驗收報告：受控 Live Analysis（Mock 驗證）

日期：2026-12-10　分支：`feature/web-ui`　Runtime：`382dd147…`（`fingerprint.py --check` ok）

結論：**離線達成**。M3 的 9 項要求都已實作，並以自動測試或實際瀏覽器驗證。Live Analysis 全程使用 MOCK 引擎，**沒有呼叫任何付費 API**，也沒有網路連線。真正的 Live 執行（付費 API）留到 M4，需另行核准。

以下 3 點尚未驗證：
- Linux 尚未實際執行。CI 設定已寫好，但本機沒有 remote，也沒有 WSL。
- Azure Easy Auth 只保留了介面，沒有實際部署驗證。
- 本報告未經獨立覆核。

## 1. 要求對照

| # | 要求 | 做法 | 驗證 |
|---|---|---|---|
| 1 | 整合 Live Analysis 與核心引擎 | `app/s3_ui/live_entry.py` 以獨立程序執行凍結的 `scripts/run_s3_one_click.py`。graph 子程序也改由同一個包裝執行，沿用同一份 ledger 與上限。核心引擎檔案沒有修改。 | 子程序轉接測試；fingerprint ok |
| 2 | 預算、重複請求與並行控制 | `app/s3_ui/live_runner.py` 在執行前檢查：Live 開關、runtime、操作員存取碼、覆核者名稱、ticker 與題目、同時只能一個執行（鎖檔）、10 分鐘內不可重複送出同一請求、每日預算。 | preflight 拒絕、重複請求、並行、每日預算的測試；截圖 15、22 |
| 3 | 每次 USD 0.20，區分預估與硬性上限 | 預估：由 7 份保存的 E2E 結果算出 USD 0.001–0.087，**只供參考**。硬性上限：引擎自己的支出閘門（`s3_acceptance_budget.Ledger` 與 `gated_send`）在**每次送出模型請求前**預留最壞情況成本，若已承諾成本加上預留會超過 USD 0.20，就不送出。 | 閘門測試（承諾成本 ≤ 0.20）；截圖 14、21 |
| 4 | Cached Demo 與 Live 隔離 | Live 結果、ledger、日誌、狀態只放在 `var/runs/live-…/`，run id 以 `live-` 開頭；`app/demo-data/` 不會被寫入。覆核資料以 source（demo／live）分開，Audit 存在 `var/audit/<source>/<run_id>/<工作區>.jsonl`。 | 執行前後比對 demo-data 雜湊；隔離測試 |
| 5 | 狀態處理 | 執行中、成功、失敗、逾時（停止整個程序樹）、因預算停止、伺服器重啟後中斷；執行前預算不足會拒絕。 | 每個狀態都有測試；截圖 16、17、19、20、21、22 |
| 6 | 覆核者隔離與 Azure 介面 | 覆核資料以（run_id, source, user_id）為範圍。`app/s3_ui/identity.py` 提供自填名稱（未驗證，預設）與 Azure Easy Auth 介面（讀取 `X-MS-CLIENT-PRINCIPAL*`，以 `S3_IDENTITY_PROVIDER=azure_easy_auth` 啟用，V1 未驗證）。 | 兩名覆核者的 AppTest 與單元測試；截圖 23 |
| 7 | Mock 驗證完整流程 | `app/s3_ui/mock_engine.py` 讓模擬請求通過**真實**的支出閘門，傳輸層是假的，並封鎖所有網路連線，輸出則複製保存的 Demo 結果。 | 從 Streamlit 表單送出 → 成功 → Live 覆核（AppTest 與瀏覽器） |
| 8 | Windows 與 Linux CI | `.github/workflows/app-ci.yml`：在 ubuntu-latest 與 windows-latest 上用 Python 3.13，依序執行 fingerprint、demo-data、ruff、完整 pytest。 | Windows 本機已依同樣步驟執行通過；**Linux 未實際執行**（見第 6 節） |
| 9 | M2 實際瀏覽器下載 | `tests/app/test_ui_browser_download.py` 啟動 Workbench，以 Playwright 操作 Edge，點擊 3 種下載。 | 通過：核准前為 UNREVIEWED；JSON 與原檔逐位元組相同；核准後為 APPROVED；zip manifest 雜湊相符；每次下載的 sha256 都和 audit 事件一致 |

## 2. 成本控制的說明（介面上的用語）

| 項目 | USD | 性質 |
|---|---|---|
| 預估成本 | 0.001–0.087 | 7 份保存 E2E 結果的範圍，只供參考，**不是限制** |
| 每次硬性上限 | 0.20 | 每次送出模型請求前執行。未知用量以預留金額計費 |
| 每日上限 | 1.00（可設定） | 只有在今天（UTC）仍有完整 0.20 可用時才開始。開始時預留 0.20，結束時改為 ledger 的實際金額 |

硬性上限有兩個前提，介面與本文件都寫明：
- 依賴引擎的價格表（RATES）與最壞情況預留。
- 只涵蓋 OpenAI 請求；SEC 請求免費。

## 3. 操作員設定（環境變數，不寫入程式或紀錄）

| 變數 | 用途 |
|---|---|
| `S3_LIVE_ENABLED=1` | 開啟 Live（預設關閉） |
| `S3_LIVE_ACCESS_CODE_SHA256` | 操作員存取碼的 SHA-256。輸入的存取碼不會被記錄，被拒後會清空 |
| `S3_LIVE_PER_RUN_USD`、`S3_LIVE_DAILY_USD` | 0.20、1.00 |
| `S3_LIVE_TIMEOUT_S`、`S3_LIVE_DUPLICATE_WINDOW_S` | 1200、600 |
| `S3_LIVE_ENGINE=mock` | 使用 MOCK 引擎（介面標示 MOCK） |
| `S3_IDENTITY_PROVIDER` | `self_entered`（預設）或 `azure_easy_auth` |

## 4. 測試結果（`.venv-app`，Python 3.13.5，Windows 11）

- 核心測試：340 項通過。app 測試：121 項通過（M2 為 101 項，M3 新增 20 項）。**合計 461 項通過，0 項失敗，0 項略過**。
- 新增測試：`tests/app/test_ui_live.py`（17 項）、`tests/app/test_ui_browser_download.py`（1 項）。M2 的 AppTest 改用覆核者工作區，並新增 2 項隔離測試；這 2 項計入上述 121 項。
- ruff check 與 format 通過；`build_demo_data.py --check` up to date；`fingerprint.py --check` 為 tree 382dd147be40 ok。
- 以 Python 3.11.1 編譯 app 與 tests/app 都通過（CI 舊 workflow 用 3.11）。
- `scripts/`、`src/`、`pyproject.toml` 與實驗紀錄沒有差異。

## 5. 實際畫面（`screenshots/streamlit-m3/`，MOCK 引擎）

| 檔案 | 內容 |
|---|---|
| 14-live-panel | 成本對照表（預估／硬性上限／每日剩餘）、MOCK 標示、表單 |
| 15-live-refused-wrong-code | 存取碼錯誤被拒 |
| 16-live-running | 執行中：狀態面板每 2 秒更新（經過時間、請求數、承諾金額） |
| 17-live-succeeded | 成功 |
| 18-live-review-center | Live 覆核（Source live、自填未驗證的工作區、tamper-evident 說明） |
| 19-live-failed | 失敗（exit 2） |
| 20-live-timeout | 20 秒逾時，程序樹已停止 |
| 21-live-budget-stopped | 支出閘門拒絕下一個請求（承諾 USD 0.1137，exit 75） |
| 22-live-refused-duplicate-and-budget | 重複請求與每日預算不足同時被拒；執行歷史 |
| 23-review-other-reviewer-workspace | 另一名覆核者看到自己獨立的工作區（0/2） |

截圖伺服器的設定為 MOCK、`by_ticker` 情境、時間上限 20 秒、每日上限 0.35，資料放在暫存資料夾。存取碼只用於截圖。

## 6. 限制

1. **Linux CI 未實際執行**。本機沒有 git remote、gh 或 WSL。Linux 專屬的程式路徑（`start_new_session` 與 `killpg` 停止程序樹）也還沒有在 Linux 上跑過。若要實際驗證，需要專案開發者提供 GitHub remote，或允許安裝 WSL。
2. **真正的 Live 執行尚未測試**。目前只用 MOCK 驗證；實際的引擎、SEC 請求與付費 API 留到 M4。
3. **身分**：自填名稱**不是已驗證身分**，任何人輸入同一個名稱就會進入同一個工作區。Azure Easy Auth 只保留介面，V1 未驗證；它信任 Azure 前端注入的標頭，不能在沒有 Easy Auth 的情況下對外開放。
4. **Audit Trail 是 tamper-evident，不是 tamper-proof**。能同時改寫 JSONL 與 SQLite 的人可以讓整條鏈重新一致。
5. **存取碼**是操作員共用的密碼，不是使用者驗證。
6. **單一伺服器**：鎖檔與每日預算只適用於同一個 `var/`。多台執行個體需要共用儲存。
7. **伺服器重啟**：重啟後，正在執行的程序不會被自動停止，只會在超過「時間上限 + 300 秒」後標示為中斷。
8. **MOCK 結果是保存 Demo 結果的複本**，不是新的分析；介面全程標示 MOCK。

## 7. 其他

- 完整測試結束後，專案根目錄出現 `var/`。查證後確認是專案開發者 13:55 自己開啟 Workbench 留下的瀏覽紀錄（actor 為自填名稱），不是測試寫入。該資料夾已被 git 忽略，未刪除。
- M2 的 13 張截圖保持原樣。M3 之後覆核者名稱欄位移到側邊欄，因此舊截圖中的欄位位置和現在不同。

## 8. 後續功能（已記錄，未實作）

- **指定歷史申報年度**（2026-12-10 專案開發者決定延後）：one-click 引擎固定使用最新兩份 10-K。之後可讓 Workbench 查詢指定年度的申報資訊，改走引擎的 graph 入口（`--accession`、`--current`、`--prior` 等參數），支出閘門與上限都不變，核心也不需修改。

