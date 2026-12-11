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
