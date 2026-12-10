# S3 Workbench V1.0｜Azure 部署計畫（待核准，尚未建立任何資源）

2026-12-10，Claude 準備。Image 與驗收沿用 [DOCKER.zh-TW.md](../DOCKER.zh-TW.md)（image 662 MB，GitHub Actions Docker 驗收通過）。凍結的核心 `382dd147` 與應用 `e28996c0836c` 不修改。

## 1. 推薦架構

| 元件 | 選擇 | 理由 |
| --- | --- | --- |
| 執行 | **Azure Container Apps**（Consumption-only 環境），0.5 vCPU／1 GiB，`minReplicas=0`、`maxReplicas=1`，單一 revision 模式 | 有每月免費額度；沒有人使用時縮到 0 不計費；固定一個 replica，同時只有一個程序寫 SQLite |
| 區域 | Southeast Asia，**前提是 Azure for Students 的區域政策允許**（見第 4 節） | 每個學生訂閱只能使用少數指定區域 |
| Registry | **GHCR（私有）**，由 GitHub Actions 以 `GITHUB_TOKEN` 推送；Container Apps 用唯讀 token 拉取 | GitHub 文件說明 Container registry 的儲存與流量「目前免費」；ACR Basic 每月約 USD 5，列為備案 |
| 持久化 | **Azure Files**（Standard LRS，1 GiB share），以 SMB 掛載到 `/data`，mount option 設 `nobrl` | 最便宜；限制與緩解見第 5 節 |
| 秘密 | 一開始**不放任何 LLM 金鑰**，因為 Live Analysis 關閉；唯一的秘密是 GHCR 唯讀 token，存在 Container Apps secret | Cached Demo 不需要 OpenAI key 或 SEC User-Agent |
| 身分驗證 | 優先用 Container Apps 內建驗證（Microsoft Entra ID），只允許指定使用者；如果 NTU tenant 不允許學生註冊 app，就改用 ingress IP 白名單 | 兩者都不另外收費；覆核者名稱仍然只是自行輸入的 |
| 監控 | Log Analytics workspace，設 **每日上限 0.1 GB**，保留 30 天；HTTP 探測打 `/_stcore/health` | 控制費用 |
| 費用控制 | Azure for Students 的額度上限（用完即停，不會產生信用卡帳單），再加上 Cost Management budget（USD 10／月，50%、80%、100% 時通知），**需要確認這個方案是否支援 budget** | 雙重保護 |

## 2. 每月費用估算（USD，Southeast Asia）

| 項目 | 假設 | 估算 |
| --- | --- | --- |
| Container Apps | 免費額度每月 180,000 vCPU-秒、360,000 GiB-秒、200 萬次 request。0.5 vCPU／1 GiB 約可免費使用 **100 小時**；閒置時縮到 0 | 0（100 小時以內）～約 3（多用 50 小時，以 active 費率約 USD 0.054／小時估算，實際費率以價格頁為準） |
| GHCR | 目前免費 | 0 |
| Azure Files | 1 GiB 加上 SQLite 交易次數 | 0.1～0.5 |
| Log Analytics | 每日上限 0.1 GB | 0～0.5 |
| 對外流量 | 量很小 | 約 0 |
| **合計** | | **約 0.2～4**（如果改用 ACR Basic，再加約 5，合計仍低於 10） |

USD 100 的額度足以支撐到 2027-11-09。

## 3. 設定步驟（Azure CLI，見 [deploy.sh](deploy.sh)，**需要核准才執行**）

1. 由專案開發者安裝 Azure CLI：`winget install -e --id Microsoft.AzureCLI`，再執行 `az extension add --name containerapp`。
2. 由專案開發者登入：`az login`（NTU 帳號，互動式），再執行 `az account set --subscription "<Azure for Students>"`。
3. **確認限制**（唯讀，不收費）：允許的區域、Container Apps 與儲存的 provider 是否已註冊、能否建立 budget、能否註冊 Entra app。
4. CD：在 `deploy/docker-v1.0` 新增 GHCR 推送 workflow，image tag 用 commit SHA，只使用 `GITHUB_TOKEN`。
5. 執行 `deploy.sh`：建立 resource group → Log Analytics（設上限）→ Storage account 與 file share → Container Apps 環境與儲存掛載 → Container App（GHCR、`/data`、`nobrl`、0～1 replica、health probe）→ budget。
6. 驗收（第 6 節），然後停下回報。

## 4. Azure for Students 的限制（需要在第 3 步實際確認）

- 區域由 Microsoft 管理的政策「Allowed resource deployment regions」限制，每個訂閱只有少數幾個區域，因人而異，也不能申請變更。如果 Southeast Asia 不在其中，就改用清單中最近的區域，例如 East Asia。
- 社群回報這類訂閱可能只能有 1 個 Container Apps 環境；本計畫也只需要 1 個。
- Cost Management budget 是否支援，搜尋結果沒有確認，需要實測。如果不支援，就只依靠額度上限，並由專案開發者定期查看額度餘額。
- NTU tenant 可能禁止學生註冊 Entra app；如果被禁止，就改用 IP 白名單。

## 5. SQLite 放在 Azure Files 的風險與緩解

- SMB 不支援 SQLite 需要的 POSIX 鎖定，常見錯誤是 `database is locked`。常用的解法是 `nobrl`，但這等於關掉鎖定，所以必須確保**同一時間只有一個程序寫入**。
- 緩解做法：
  - `maxReplicas=1`。
  - 單一 revision 模式。
  - Live Analysis 關閉，所以沒有第二個寫入的子程序。
  - 部署時先把 replica 停到 0，再啟動新 revision，避免新舊 revision 重疊寫入。
  - 每次部署前建立 share snapshot。
- 更可靠的方案（PostgreSQL 等）需要修改應用程式，而且每月費用會超過 USD 10，所以不採用。如果驗收時出現鎖定錯誤，再回報並請您決定。

## 6. 雲端驗收條件

1. 所有資源都在允許的區域；`az` 沒有出現政策錯誤。
2. HTTPS 網址可以開啟；`/_stcore/health` 回應 200；沒有使用時縮到 0，再次開啟可以冷啟動，並記錄冷啟動時間。
3. 頁首顯示「Engine runtime 382dd147: verified」；Cached Demo 預設 MSFT；四個頁面都沒有錯誤。
4. 用 `az containerapp exec` 在雲端 container 內跑 `container_check.py image`，`write` 後重啟 revision，再跑 `read`，決定與 audit chain 都還在。
5. 沒有登入，或不在 IP 白名單內，就無法存取。
6. image、環境變數、log、Git 中都沒有 API key 或 token；Live Analysis 顯示為關閉。
7. Budget 與通知已建立，或已記錄為不支援。驗收當天的實際費用顯示在 Cost Management。
