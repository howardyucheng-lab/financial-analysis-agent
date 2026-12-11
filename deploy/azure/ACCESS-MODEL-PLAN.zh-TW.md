# S3 Workbench｜Public Demo ＋ 密碼保護 Live Analysis 存取模型（提案，尚未實作）

2026-12-11，Claude 依專案開發者的要求，檢視現有應用架構後提出。沒有修改任何程式，也沒有建立 Azure 資源。

## 1. 現有架構中已經有的控制（已檢查程式碼）

Streamlit 沒有 REST API。所有操作都經由 websocket 回到伺服器端的 Python callback 執行；對外的 HTTP 路徑只有靜態檔與 `/_stcore/health`。所以只要 callback 內做檢查，就是**後端驗證**，沒有可以繞過的「Live API 端點」。

`app/s3_ui/live_runner.py` 已經有：
- `S3_LIVE_ENABLED`：總開關，預設關閉。
- `S3_LIVE_ACCESS_CODE_SHA256`：存取碼的 SHA-256，在伺服器端用 `hmac.compare_digest` 比對。
- 每次與每日的花費上限（`S3_LIVE_PER_RUN_USD`、`S3_LIVE_DAILY_USD`）。
- 執行逾時（`S3_LIVE_TIMEOUT_S`）。
- 重複請求在時間窗內會被擋下（`S3_LIVE_DUPLICATE_WINDOW_S`）。
- 一次只能有一個 Live 執行（`live.lock`）。
- 執行前會檢查核心 runtime。

Cached Demo 的結果放在 image 內的 `app/demo-data/`，是唯讀的，訪客改不到。

## 2. 缺口與最小修改

| 需求 | 目前狀況 | 最小修改 |
| --- | --- | --- |
| 匿名訪客可以操作覆核，但紀錄不能共用（專案開發者 2026-12-11 釐清） | 任何人輸入名字就能在 `/data` 寫入；工作區依名字區分，所以輸入別人的名字就能進入別人的工作區 | 新增 `S3_REVIEW_WRITES=session`，作為公開部署的預設：<br>• 訪客可以輸入名字，也可以儲存決定與備註<br>• 寫入的位置是每個瀏覽器 session 自己的沙盒：以隨機 session ID 區分，**不是用名字**，存在 container 的暫存空間（`/tmp`），不是 `/data`<br>• 不同訪客、即使輸入相同名字，也看不到彼此的紀錄<br>• Session 結束或 container 重啟後紀錄就消失，畫面上會標示「Demo sandbox，不保存」<br>• `/data` 裡的持久紀錄（既有 audit 與 UAT）對訪客唯讀，後端拒絕寫入 |
| 密碼解鎖 session 與過期 | 每次執行 Live 都要輸入一次存取碼，沒有 session 的概念 | 新增 `access.py`：密碼驗證通過後，在 server 端的 session state 記錄解鎖時間，`S3_ACCESS_TTL_S`（預設 1800 秒）後失效。Live 與 UAT 寫入的 callback 每次都重新檢查是否還有效 |
| 驗證頻率限制 | 沒有 | 依 `X-Forwarded-For`（Container Apps 前端代理加上的最右邊 IP）與 session 計算失敗次數：每個 IP 15 分鐘內 5 次，全域 15 分鐘內 30 次，超過就鎖定 15 分鐘。只有一個 replica，所以放在程序記憶體裡即可 |
| 密碼不能被離線破解 | 只用沒有加 salt 的 SHA-256 | 改成 PBKDF2-HMAC-SHA256，加 salt，迭代 600,000 次，存成一個 secret（`S3_ACCESS_PBKDF2`）。另提供產生 hash 的小工具。同時要求使用長的隨機密碼 |
| UAT 覆核紀錄要和原始資料隔開 | 沒有區分 | 密碼解鎖後的寫入一律存到 `/data/uat/`，畫面上標示「UAT」。原始驗證資料（在 image 內）與既有 audit 紀錄不會被修改 |
| 每月花費上限 | 只有每日上限（預設 USD 1，一個月最多約 USD 30） | 新增 `S3_LIVE_MONTHLY_USD`（預設 USD 5），用現有的預算帳本計算 |
| SQLite 放在 SMB 上 | **`review.py` 設定了 `PRAGMA journal_mode=WAL`。WAL 需要共用記憶體，SQLite 官方說明它不能用在網路檔案系統上**，Azure Files（SMB）就是網路檔案系統 | 新增 `S3_SQLITE_JOURNAL`，部署時設為 `DELETE`。加上單一 replica、單一程序，`nobrl` 才安全 |
| 公開頁面的請求頻率 | Container Apps 本身沒有內建 rate limit；要用 WAF（Front Door）每月約 USD 35 以上，超出預算 | 不增加基礎設施。公開 Demo 只讀取 image 內的資料，不呼叫 LLM。限制來源只有：最多 1 個 replica、0.5 vCPU、budget 警示，以及下面的關閉開關 |

**不需要改動凍結的核心（`382dd147`）。** 但應用程式會改動，所以應用凍結要升級成新版本（V1.0.1），重新產生 fingerprint，並重新跑測試與 Docker 驗收。

## 3. 安全限制（需要專案開發者接受）

1. 共用密碼不能辨識個人。Audit 裡的覆核者名稱仍然是自己輸入的。
2. 密碼外流的話，任何人都能用 Live，直到輪換密碼為止。損失上限是每月花費上限；輪換方式是 `az containerapp secret set` 後重啟 revision，不需要重建 image。
3. 頻率限制只存在程序記憶體，容器重啟就會重設。
4. 公開頁面沒有 WAF。惡意流量可能讓 replica 一直處於 active 狀態（見第 4 節）。
5. 只要瀏覽器分頁還開著，Streamlit 的 websocket 就會讓 replica 無法縮到 0。

## 4. 額外營運成本（USD／月）

| 情境 | 估算 |
| --- | --- |
| 正常 Demo 使用（每月少於 100 小時 active） | 0～4，不變 |
| 最差情況：有人整個月一直開著分頁（大多是 idle 費率） | 約 5～10（**是估算值，還沒有實際帳單驗證**） |
| 最差情況：整個月都有流量讓 CPU 保持 active | 約 30。所以需要 budget 警示，加上關閉開關：`az containerapp ingress disable`，或把 max replicas 設為 0 |
| Live Analysis（OpenAI 費用，不是 Azure 費用） | 受每月上限控制，預設 USD 5 |

## 5. 開發工作量估算

- 應用程式碼：約 250～350 行，包括 `access.py`、`live.py`、`review.py` 與 review 頁面、預算帳本、PBKDF2 工具。
- 測試：約 200 行。後端拒絕、session 過期、頻率限制、唯讀覆核、UAT 隔離、每月上限、journal mode。
- 驗收：完整離線回歸、Docker 驗收，並更新應用凍結。
- 大約是 1 個工作階段的工作量。不呼叫付費 API；Live 的驗收用現有的 `S3_LIVE_ENGINE=mock`。

## 6. 修正後的部署計畫

1. 在 `deploy/docker-v1.0` 實作第 2 節的修改，跑測試，凍結 V1.0.1，推送後由 GitHub Actions 做 Docker 驗收並推送 GHCR image。
2. 更新 `create_app.ps1`：
   - 移除 IP 白名單，ingress 保持 external HTTPS。
   - 設定環境變數 `S3_LIVE_ENABLED=0`、`S3_REVIEW_WRITES=session`、`S3_SQLITE_JOURNAL=DELETE`。
   - Secrets 只放 GHCR token；OpenAI key 與密碼 hash 先不放。
3. 在雲端驗收公開 Demo（第 7 節第 1～3、6～8 項）。
4. 另外核准後，才加入 secrets：`OPENAI_API_KEY`、`SEC_USER_AGENT`、`S3_ACCESS_PBKDF2`。先用 `S3_LIVE_ENGINE=mock` 做安全與成本控制驗收，通過後再請專案開發者核准設定 `S3_LIVE_ENABLED=1`。

Azure 資源（resource group、Log Analytics、Storage 與 file share、WorkloadProfiles 環境）已經建立，不需要變更。Container app 還沒有建立。

## 7. 驗收條件

1. 匿名訪客可以從 HTTPS 網址看到 Cached Demo 四個頁面與覆核紀錄（唯讀）。
2. 公開 Demo 期間，OpenAI 用量帳本是 0 筆呼叫。
3. 沒有解鎖，就無法執行 Live 或寫入 `/data`，而且是後端拒絕。測試直接呼叫 callback 與 `ReviewService`，不是只看按鈕有沒有顯示。訪客的覆核寫入只會進到自己 session 的沙盒，兩個 session 即使輸入相同名字也互相看不到。
4. 解鎖後，用 mock engine 可以執行 Live；session 過期後就無法再執行。
5. 第 6 次錯誤的密碼會被鎖定。同時只能有一個執行；重複請求會被擋下；達到每月上限就停止。
6. 回應內容、log、image、Git 中都沒有密碼、hash 或 key。
7. `/data` 使用 `DELETE` journal mode。UAT 紀錄寫在 `/data/uat/`，原始資料不變。
8. 既有的應用測試全部通過，核心 `382dd147` 不變。
