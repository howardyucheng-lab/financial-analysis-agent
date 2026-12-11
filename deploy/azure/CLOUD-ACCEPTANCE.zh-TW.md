# S3 Workbench V1.0.1｜Azure 雲端驗收紀錄（公開 Demo，Live 關閉）

2026-12-11，Claude 執行，專案開發者核准（「核准，推送並部署到 East Asia」「核准，實作並凍結 V1.0.1」）。

## 部署內容

| 項目 | 值 |
| --- | --- |
| 網址 | https://s3-workbench.lemonpond-35c39e89.eastasia.azurecontainerapps.io/ |
| 區域 | East Asia（Azure for Students 允許的區域；Southeast Asia 不允許） |
| Image | `ghcr.io/howardyucheng-lab/financial-analysis-agent/s3-workbench:732328b89107`（私有 GHCR；GitHub Actions Docker acceptance #4、GHCR #2 通過） |
| 版本 | 應用 V1.0.1 `ed668cbf377b`，核心 `382dd147` |
| 資源 | `rg-s3-workbench`：<br>• Log Analytics `law-s3-workbench`（每日上限 0.1 GB，保留 30 天）<br>• Storage `sts3wbpgo9ih` 與 file share `s3data`（1 GiB）<br>• Container Apps 環境 `cae-s3-workbench`（WorkloadProfiles／Consumption）<br>• App `s3-workbench`（0.5 vCPU／1 GiB，replica 0～1，單一 revision） |
| 環境變數 | `S3_VAR_DIR=/data`、`S3_REVIEW_WRITES=session`、`S3_SQLITE_JOURNAL=DELETE`。沒有 `S3_LIVE_ENABLED`、`S3_ACCESS_PBKDF2` 或 OpenAI key |
| 秘密 | 只有 GHCR 唯讀 token（classic PAT `read:packages`）。由專案開發者在自己的 shell 以 `Read-Host -AsSecureString` 輸入，存成 Container Apps secret；沒有經過 Claude，也沒有寫入檔案或 Git |
| 費用控制 | Spending limit 開啟；budget `s3-workbench-monthly` 每月 USD 10，50%、80%、100% 時以 email 通知 |

## 驗收結果

| # | 條件 | 結果 |
| --- | --- | --- |
| 1 | 資源都在允許的區域，沒有政策錯誤 | ✅ 全部在 `eastasia` |
| 2 | HTTPS 可以開啟，`/_stcore/health` 回應 200 | ✅ `200 ok`，首頁 200，不需要 IP 白名單 |
| 3 | 縮到 0 與冷啟動 | ✅ 補上明確的 HTTP scale rule（`http-rule`，concurrentRequests 10；revision `0000002`），並關閉所有開著的分頁後：<br>• `Replicas` 指標在 04:35 UTC 變成 0，`RxBytes` 也是 0<br>• 04:46 時 `replica list` 為空<br>• 第一個請求 **36.7 秒** 後回應 200 ok，之後頁面 0.1 秒內回應，並啟動了新的 replica |
| 4 | 頁首與 Demo | ✅ 「Engine runtime 382dd147: verified」「Live Analysis: off」，預設 MSFT |
| 5 | 雲端 container 內的 `container_check.py image` | ✅ runtime 382dd147（71 個檔案）、9 筆 Demo、四個頁面 ok、排除的路徑不存在、`openai_key_set=false`、`var_dir=/data` |
| 6 | 訪客沙盒 | ✅ 輸入覆核者名稱後顯示「Demo sandbox… not saved」。訪客紀錄只寫在 `/tmp/s3-sandbox/<隨機 ID>/`，`/data` 沒有新增檔案 |
| 7 | Azure Files 上的持久化 | ✅ `/data` 是 cifs（Azure Files）掛載，volume 設定 `mountOptions=nobrl`。執行 `write`，重啟 revision，再執行 `read`：決定 `further_investigation` 與 audit chain 都還在 |
| 8 | SQLite journal | ✅ `/data` 沒有 `-wal` 或 `-shm` 檔，DELETE 模式生效，寫入時沒有鎖定錯誤 |
| 9 | 秘密 | ✅ App 環境變數只有上述 3 個，image 內沒有 key（第 5 項），Git 中沒有 token 或密碼 |
| 10 | Budget | ✅ 已建立。`az consumption budget create` 在這個 CLI 版本沒有 `--notifications` 參數，所以改用 REST API（`Microsoft.Consumption/budgets`，2023-05-01） |

`/data` 內有一筆驗收寫入的紀錄（覆核者「Container Check」，MSFT-382dd147，Q_INV_001）。訪客的 session 看不到它。

## 部署過程中的問題與處理

- Azure CLI 2.94 預設建立 **Express** 環境，不支援 Azure Files。刪除該空環境後，改用 API `2026-03-02-preview` 指定 `environmentMode=WorkloadProfiles` 重建。
- 只有 default branch 上的 workflow 才能手動觸發，所以 GHCR workflow 改成在 push 到 `deploy/**` 時執行。
- 第一次建立 budget 失敗，原因同第 10 項，已改用 REST 建立。
- 建立 app 時沒有 scale rule（`rules: null`），沒有請求時 replica 也不會縮到 0。已補上 HTTP scale rule，`create_app.ps1` 也一併更新。
- **只要有任何瀏覽器分頁開著，Streamlit 的 websocket 就會讓 replica 維持運作**。這次驗證時，就是在專案開發者關閉所有分頁、等 cooldown（300 秒）結束後才縮到 0。這是提案中已列出的成本風險。
- 背景監看腳本讀 `replica list` 的數量有誤，所以縮到 0 改以 Azure Monitor 的 `Replicas` 指標判定。

## 尚未驗證，延後處理

- Live Analysis 的安全與成本控制雲端驗收：尚未設定密碼 hash 與 OpenAI key，需要另外核准。
- 長時間的實際帳單金額。

## Live Analysis（mock engine）安全與成本控制驗收｜2026-12-11

經專案開發者核准（「核准，開始 Live mock 雲端驗收」）。只使用 mock engine，**沒有呼叫付費 API**，沒有放 OpenAI key 或 SEC User-Agent（最小權限）。

**設定方式**
- 專案開發者在自己的終端機執行 `deploy/azure/set_access_password.ps1`：以隱藏輸入的方式輸入密碼，在本機計算 PBKDF2-HMAC-SHA256 hash（600,000 次迭代，隨機 salt），只存成 Container Apps secret `access-pbkdf2`，再以 `secretref` 提供給 `S3_ACCESS_PBKDF2`。密碼與 hash 都沒有經過 Claude，也沒有寫入檔案或 Git。
- 這個 PowerShell 的 PBKDF2 結果已用測試值與 Python `hashlib.pbkdf2_hmac` 比對，兩者一致。
- 換密碼時只要重跑這個腳本，不需要重建 image。

**驗收用的暫時設定**：`S3_LIVE_ENABLED=1`、`S3_LIVE_ENGINE=mock`、`S3_MOCK_DELAY=6`、`S3_ACCESS_TTL_S=300`（第一輪是 120），驗月上限時另設 `S3_LIVE_MONTHLY_USD=0.10`。

| # | 條件 | 結果 |
| --- | --- | --- |
| L1 | 沒有解鎖時，Live 被後端拒絕 | ✅ 送出 MSFT 請求，回應「Unlock with the access password first (sidebar).」，沒有產生任何 run |
| L2 | 解鎖後可以執行 Live | ✅ 專案開發者在內建瀏覽器自行輸入密碼解鎖，側欄顯示「Unlocked for this session」「UAT workspace」。mock run `live-MSFT-20261211T051033Z-7abaf9` 成功啟動並完成，模擬費用 USD 0.0297 |
| L3 | 同時只能有一個執行、重複請求會被擋下 | ✅ 執行中再送相同請求，回應「Another Live run is in progress (...); one run at a time.」與「The same request was submitted at ...」 |
| L4 | 解鎖後的覆核寫入與原始資料分開 | ✅ 產生 `/data/uat/reviews.sqlite` 與 `/data/uat/audit/...`。`/data` 根目錄的原有紀錄不變 |
| L5 | Session 過期後無法執行 | ✅ 解鎖約 5 分鐘後（05:15:49 UTC），同一個 session 送出 ORCL 請求，被拒絕（「Unlock with...」），側欄回到「Demo sandbox」 |
| L6 | 每月上限有效 | ✅ 上限設為 USD 0.10 時，回應「Monthly Live budget reached: USD 0.0703 is left this month...」（0.10 − 0.0297） |
| L7 | 猜錯密碼次數限制 | ✅ 連續 5 次錯誤都回應「not correct」，第 6 次回應「Too many failed attempts. Try again in 15 minutes.」 |
| L8 | 沒有秘密外露 | ✅ 頁面 HTML 中沒有 `pbkdf2`、`access-pbkdf2` 或測試密碼字串。Log Analytics 最近 3 小時 217 筆 console 與系統 log 中，`pbkdf2`、測試密碼、`sk-` 都是 0 筆。App 設定只顯示 `secretRef`，看不到值 |

**驗收後還原**（revision `0000007`）：
- 移除 `S3_LIVE_ENABLED`、`S3_LIVE_ENGINE`、`S3_MOCK_DELAY`、`S3_LIVE_MONTHLY_USD`、`S3_ACCESS_TTL_S`。
- **Live Analysis 恢復關閉**，session 有效時間回到預設 1800 秒，每月上限回到預設 USD 5。
- 保留密碼 secret，所以 UAT 可以用密碼解鎖寫入 `/data/uat`。

**驗收中發現的限制（沒有修改程式）**
1. Mock 的模擬費用（USD 0.0297）會記入同一本預算帳本，所以本月與當日的額度少了這個金額。
2. Live run 的歷史清單（`/data/runs`）對所有訪客都可見，包括 Operator 欄位的自填名稱。輸出內容是 mock，Cached Demo 也不受影響。如果之後要讓真的 Live 結果只有解鎖者看得到，需要另外決定是否修改。
3. 猜錯次數的鎖定是依 IP 計算，同一個網路（例如同一個 NAT）後面的所有使用者會一起被鎖；container 重啟後計數會重設。

**尚未驗收**：真的 engine（OpenAI）執行。需要另外核准，並且要先放入 `OPENAI_API_KEY` 與 `SEC_USER_AGENT` secret。
