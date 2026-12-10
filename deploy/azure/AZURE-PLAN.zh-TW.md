# S3 Workbench V1.0｜Azure 部署計畫（v2，依唯讀檢查更新；尚未建立任何資源）

2026-12-10，Claude 準備。Image 與驗收沿用 [DOCKER.zh-TW.md](../DOCKER.zh-TW.md)。凍結的核心 `382dd147` 與應用 `e28996c0836c` 不修改，Live Analysis 保持關閉。

## 1. 唯讀檢查結果（Azure CLI 2.94.1，專案開發者已登入）

| 項目 | 結果 | 性質 |
| --- | --- | --- |
| 訂閱 | Azure for Students，`Enabled`，quotaId `AzureForStudents_2018-01-01` | 已驗證 |
| 花費上限 | `spendingLimit: On`：額度用完時服務停止，不會產生信用卡帳單 | 已驗證 |
| 允許的區域 | `eastasia`、`centralindia`、`malaysiawest`、`uaenorth`、`japaneast`。**Southeast Asia 不允許** | 已驗證（政策「Allowed resource deployment regions」） |
| Container Apps／Log Analytics 在 East Asia | 兩者都有提供 | 已驗證（provider metadata） |
| Resource provider | `Microsoft.App`、`Microsoft.OperationalInsights`、`Microsoft.Storage` 都是 **NotRegistered**；`Consumption`、`CostManagement` 已註冊 | 已驗證 |
| Container Apps 配額 | East Asia 與 Japan East 的 `ManagedEnvironmentCount` 上限都顯示 **0** | 已驗證數值；**原因未確定**：可能是 provider 還沒註冊，也可能是學生訂閱的限制 |
| 現有資源 | 0 個 resource group；budget 清單可讀取，目前 0 個 | 已驗證 |
| 本月費用 | Cost Management 查詢回傳空值，也就是 0 | 已驗證 |
| 剩餘額度（USD 100，2027-11-09 到期） | CLI 無法讀取 | 依專案開發者提供；可在 Microsoft Azure Sponsorships 網頁查看 |
| Budget 建立 | API 可存取，但還沒實際建立 | 假設可用，需要在部署時確認 |
| 權限 | 專案開發者是訂閱 **Owner** | 已驗證 |
| Entra app 註冊 | NTU tenant 的 `allowedToCreateApps = false` | 已驗證：**不能使用 Entra 內建登入**，除非 NTU IT 協助 |

## 2. 推薦架構（更新）

| 元件 | 選擇 |
| --- | --- |
| 區域 | **East Asia（香港）**，是允許區域中離台灣最近的 |
| 執行 | Container Apps（Consumption），0.5 vCPU／1 GiB，`minReplicas=0`、`maxReplicas=1`，單一 revision |
| Registry | GHCR 私有（目前免費）；Container Apps 以唯讀 token 拉取 |
| 持久化 | Azure Files 1 GiB（Standard LRS），掛在 `/data`，掛載選項 `nobrl`，部署前先做 snapshot |
| 存取控制 | **Ingress IP 白名單**，填專案開發者的家用 IP 和 NTU 網段。Entra 不可用，見第 1 節 |
| 秘密 | 只有 GHCR 唯讀 token，存成 Container Apps secret；不放 LLM key |
| 監控 | Log Analytics，每日上限 0.1 GB，保留 30 天；健康檢查 probe 打 `/_stcore/health` |
| 費用控制 | Spending limit（已驗證開啟），再加 USD 10／月 budget，在 50%、80%、100% 時通知 |

## 3. 每月費用估算（USD，East Asia；依公開價格頁估算，未經帳單驗證）

| 項目 | 估算 |
| --- | --- |
| Container Apps：免費額度約可用 100 小時，閒置時為 0 | 0～3 |
| GHCR | 0 |
| Azure Files 1 GiB 加交易 | 0.1～0.5 |
| Log Analytics（設上限） | 0～0.5 |
| 對外流量 | 約 0 |
| **合計** | **約 0.2～4**，低於 USD 10 的目標 |

## 4. 需要專案開發者處理或核准的阻礙

1. **核准註冊 3 個 resource provider**（`Microsoft.App`、`Microsoft.OperationalInsights`、`Microsoft.Storage`）。這是訂閱設定的變更，不收費。註冊後再讀一次 `ManagedEnvironmentCount`。
2. 如果註冊後上限仍是 0，需要由專案開發者在 Portal 申請 Container Apps 配額，或接受改用備案：**Azure App Service F1（免費）**。F1 有限制：每天 60 分鐘 CPU、1 GB 記憶體、沒有自訂 container；B1 約每月 USD 13，超出目標。這種情況需要另外決定。
3. **提供 IP 白名單**：家用 IP 和 NTU 網段。我不會猜測或查詢您的 IP。
4. **提供 budget 通知的 email**：部署時只放在環境變數，不寫進 Git。
5. **建立 GHCR 唯讀 token**（fine-grained PAT，只給 `read:packages`），只在部署 shell 內以環境變數 `GHCR_READ_TOKEN` 使用。

## 5. 風險與緩解

| 風險 | 緩解 |
| --- | --- |
| SQLite 放在 SMB 上會出現鎖定問題 | 用 `nobrl`，最多 1 個 replica，單一 revision；Live Analysis 關閉，所以只有一個寫入者；部署前先停舊的並做 snapshot。驗收時如果還是出現鎖定錯誤，就停下回報 |
| IP 白名單在家用 IP 變動或行動網路時會擋住自己 | 要在 CLI 更新規則；如果要改用 Entra 登入，需要 NTU IT 允許註冊 app |
| 冷啟動（縮到 0 之後） | 預期數十秒；驗收時記錄實際時間 |
| 配額上限 0 | 見第 4 節第 2 點 |
| 覆核者名稱是自行輸入的 | 文件標明不是經過驗證的身分；audit 是 tamper-evident |

## 6. 雲端驗收條件

1. 所有資源都在 `eastasia`；沒有政策錯誤。
2. HTTPS 可以開啟，`/_stcore/health` 回應 200；縮到 0 後冷啟動成功，並記錄時間。
3. 頁首顯示 `382dd147: verified`，預設 MSFT，四個頁面都沒有錯誤，Live Analysis 顯示關閉。
4. 雲端 container 內跑 `container_check.py image`；`write` 後重啟 revision，再跑 `read`，決定與 audit chain 都還在。
5. 從白名單以外的 IP 存取會被拒絕（403）。
6. image、環境變數、log、Git 中都沒有 key 或 token。
7. Budget 已建立（或記錄為不支援）；驗收當日的費用顯示在 Cost Management。
