# S3 Workbench V1.0｜Docker 化

2026-12-10，Claude 準備。分支 `deploy/docker-v1.0`，從 release commit `1a55b80`（tag `s3-workbench-v1.0`）建立。凍結的核心 `382dd147` 與應用 `e28996c0836c` 都沒有修改。

## 1. 內容

| 檔案 | 用途 |
| --- | --- |
| `Dockerfile` | `python:3.13-slim`，以非 root 使用者（uid 10001）執行 Streamlit，對外開放 8501，設定 `HEALTHCHECK` 呼叫 `/_stcore/health`，`S3_VAR_DIR=/data`，並把 `/data` 設為 `VOLUME` |
| `.dockerignore` | 白名單，依 [REPOSITORY-SCOPE](../docs/S3-simplified-mvp/release-app-v1/REPOSITORY-SCOPE.zh-TW.md) 第 4 節：核心 71 個檔案、2 個凍結紀錄、`app/s3_ui`、`streamlit_app.py`、`metadata`、`demo-data`、`.streamlit/config.toml`；其餘全部排除 |
| `deploy/requirements-runtime.txt` | 執行時需要的套件，版本與 CI 相同，不含 pytest 與 playwright |
| `deploy/container_check.py` | 在 container 內執行的驗收：`image`、`write`、`read` |
| `.github/workflows/docker.yml` | 在 `deploy/**` 分支上 build image 並驗收；不推送到 registry，不使用 secret |

## 2. 秘密與持久化

- **秘密只從環境變數提供**：`OPENAI_API_KEY`、`SEC_USER_AGENT`、`S3_LIVE_ACCESS_CODE_SHA256`。image 內沒有 `.env`。引擎的 `load_dotenv` 不會覆蓋已經存在的環境變數。
- **Live Analysis 預設關閉**：要設定 `S3_LIVE_ENABLED=1` 和額度變數（`S3_LIVE_PER_RUN_USD`、`S3_LIVE_DAILY_USD`）才會啟用。
- **持久化資料都放在 `/data`**：
  - 覆核紀錄：`reviews.sqlite`
  - Audit trail：`*.jsonl`
  - 預算帳本：`budget.sqlite`
  - Live 執行結果：`runs/`
- 部署時必須掛載持久 volume 到 `/data`；不掛載的話，container 重建後資料會消失。

## 3. 驗證

| 項目 | 結果 |
| --- | --- |
| 白名單模擬（依 `.dockerignore` 複製出與 image 相同的 221 個檔案，3.14 MB，在本機 Python 3.13 執行 `container_check.py`） | **通過**：runtime `382dd147` ok（71 個檔案）；catalog 9 筆，預設 MSFT；主頁和 Investigation、Review、Reports 頁都沒有錯誤；排除的路徑都不存在；沒有設定 API key；決定寫入後，另一個程序讀得到，audit chain 驗證通過 |
| Docker 驗收（GitHub Actions `docker.yml` run #1，ubuntu-24.04，commit `38011b8`，耗時 1 分 11 秒） | **通過**：<br>• build 成功，image **662 MB**<br>• `user=s3`（非 root），volume 為 `/data`<br>• HEALTHCHECK 從 starting 變成 **healthy**，`/_stcore/health` 回應 200<br>• container 內 `image` 檢查：runtime `382dd147` ok（71 個檔案）、catalog 9 筆、預設 MSFT、四個頁面都沒有錯誤、排除的路徑不存在、沒有 API key、`var_dir=/data`<br>• image 內沒有 `.env`、`.git`、`tests`、`notebooks`<br>• **持久化**：寫入決定後刪除 container，用同一個 volume 新建 container，決定（`further_investigation`）和 audit chain 都還在，`/data` 內有 `budget.sqlite`、`reviews.sqlite`、audit `.jsonl` |
| 本機 Docker | 未執行，這台電腦沒有 Docker；依專案開發者核准，改用 GitHub Actions 的 Docker 驗收 |
| 付費 API | 0 次 |

## 4. 剩餘風險

- image 662 MB，主要是 Python 相依套件（langchain、numpy、pandas、streamlit）。目前沒有縮小，延後處理。
- Docker 驗收是在 GitHub Actions 的 Linux 上執行，不是在專案開發者的電腦上。
- Streamlit 的使用者 session 存在記憶體中，所以只能跑單一 replica；要擴充成多 replica，需要 sticky session，或改用共享儲存。
- 覆核資料使用 SQLite。如果用 Azure Files（SMB）掛載，SQLite 的檔案鎖定有已知限制，建議只用單一 replica，並在部署驗收時測試。
- 覆核者名稱由使用者自行輸入，不代表身分已驗證；正式身分要等 Azure 身分整合（`S3_IDENTITY_PROVIDER`）。
- 這個分支沒有修改 Workbench CI 的 Node.js 20 淘汰警告（延到 V1.1）。

## 5. Azure 部署前置條件（需要專案開發者決定或提供）

1. Azure subscription 與 resource group，以及部署區域。
2. 執行平台：建議 Azure Container Apps，單一 replica。
3. Container registry：ACR，或 GitHub Container Registry。
4. 持久化儲存：Azure Files 掛載到 `/data`，或其他方案；並決定備份策略。
5. 秘密管理：Key Vault 或 Container Apps secrets，提供 `OPENAI_API_KEY`、`SEC_USER_AGENT`、`S3_LIVE_ACCESS_CODE_SHA256`。
6. 存取控制：Entra ID 驗證（Easy Auth）或網路限制；V1 的覆核者名稱並非已驗證的身分。
7. 雲端上的 Live Analysis 是否啟用，以及每次與每日的額度。
8. CD：用 GitHub Actions 推送 image 並部署，需要 OIDC federated credential，不使用長期金鑰。
9. 監控：Log Analytics 與健康探測。
