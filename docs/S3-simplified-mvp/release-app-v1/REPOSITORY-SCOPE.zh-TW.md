# Repository Scope 與 Deployment Inventory（推送前，待核准）

2026-12-10，Claude 整理，HEAD `7e7b30a`（`feature/web-ui`）。這份盤點只讀取資料，**沒有刪除、移動、取消追蹤任何檔案，也沒有改寫歷史**。

**資料來源：**
- 用 `git ls-files` 分類，大小是目前工作樹中的檔案大小。
- 參考的既有紀錄：[REPOSITORY-INVENTORY](../release-v1/REPOSITORY-INVENTORY.zh-TW.md)、核心 runtime 清單 `candidate-fingerprint.json`（71 個檔案）、應用凍結清單 [app-freeze.json](app-freeze.json)（153 個檔案）、[PUSH-PLAN](../productization/PUSH-PLAN.zh-TW.md) 的完整歷史掃描。

目前追蹤 **2,123 個檔案，約 107 MB**。`.git` 打包後約 30 MB（PUSH-PLAN 量測值）。

## 1. 分類

| # | 類別 | 主要路徑 | 檔案數／大小 | 已追蹤 | 放進 Private Repo | 正式部署需要 |
| --- | --- | --- | --- | --- | --- | --- |
| 1a | 核心 runtime（凍結 `382dd147`） | `src/financial_analysis_agent/`（不含 graphify 輸出）、`scripts/` 中 runtime 清單內的檔案、`scripts/s3_workflow/`、`scripts/s3_components/`（含題庫 JSON）、`pyproject.toml` | 71／0.43 MB | 是 | 是 | **是** |
| 1b | 應用（凍結 `e28996c0836c`，不含 Demo 資料） | `app/s3_ui/`、`app/streamlit_app.py`、`app/metadata/`、`app/requirements-app.txt`、`app/tools/`、`.streamlit/config.toml`、`Start S3 Workbench (Live).cmd` | 39／0.32 MB | 是 | 是 | **是**（`app/tools/` 與 `.cmd` 除外） |
| 1c | runtime 執行時讀取的凍結紀錄 | `docs/S3-simplified-mvp/experiments/s3-components-refactor/freeze.json`、`candidate-fingerprint.json` | 2／小 | 是 | 是 | **是**（`runtime_check.py`、`export.py` 會讀取） |
| 2 | 測試與 CI | `tests/`（含 `tests/app/`、`tests/fixtures/`）、`.github/workflows/`（`ci.yml`、`app-ci.yml`）、`app/requirements-app-dev.txt` | 69／0.30 MB | 是 | 是 | 否 |
| 3 | Cached Demo 資料 | `app/demo-data/`：9 筆執行結果與 `catalog.json` | 115／2.39 MB | 是 | 是 | **是** |
| 4 | Benchmark、Golden Case、Bad Case | `bad-cases/`、`held-out-shw-vz/`、`mvp-cross-company-holdout-preflight/`、`lightweight-scope-review-prep/`、`qinv-golden-*`、`ko-e2e-retrieval-evaluation/` 等，加上 `mvp-v1-deliverables/`（14 個檔案） | 約 81／10.5 MB | 是 | 是（不可修改） | 否 |
| 5a | 歷史實驗 | `docs/S3-simplified-mvp/experiments/` 其餘約 160 個資料夾，其中有已追蹤的 SEC 原始資料 60 個（41.6 MB，`sources/`、`front-half*/`，有重複）、截圖 14 個 | 約 1,438／71.7 MB | 是 | 是（建議，作為紀錄） | 否 |
| 5b | 研究與過程文件 | `docs/` 其他內容（S1、S2、架構、productization、release 文件，含截圖 71 個 17.7 MB）、`notebooks/`（92 個，1.5 MB）、根目錄說明文件 | 約 324／22.1 MB | 是 | 是 | 否 |
| 5c | 非 runtime 的程式 | `src/financial_analysis_agent/tools/graphify-out/`（25 個）、`scripts/` 中的舊版快照與 S2 腳本 | 約 40／0.5 MB | 是 | 是 | 否 |
| 6 | 本機專用與敏感資料 | 詳見第 2 節 | — | **否** | **否** | 否（由環境變數提供） |

類別 4 和 5a 的界線是依路徑名稱判斷的。檔案數是約略值，總數 2,123 是精確值。

## 2. 排除確認（本機專用與敏感資料）

| 項目 | 是否忽略 | 已追蹤 |
| --- | --- | --- |
| `.env`（OpenAI key、SEC User-Agent） | ignored | 0 |
| `.venv/`、`.venv-app/` | ignored | 0 |
| 覆核資料庫、預算帳本、audit（`var/`、`*.sqlite*`、各實驗 `var/`） | ignored | 0 |
| Live 原始輸出（`live-*/`）、模型原始回應、engine log | ignored | 0 |
| 機器設定 `.claude/launch.json`、`__pycache__/` | ignored | 0 |
| 根目錄早期輸出（例如 `s3-req-live-*`） | ignored | 0 |
| 已追蹤的檔名中有 `.env`、`.sqlite`、`.db`、`.pem`、`.key`、credential、secret、`.venv`、`.log`、`launch.json` | — | **0** |
| 未追蹤且未忽略的檔案 | — | 0（工作樹乾淨） |

## 3. 目前追蹤 vs. 只存在歷史中

- 曾經加入、但目前沒有追蹤的路徑共 70 個：
  - 65 個是舊版 `app/demo-data` 的路徑（重建後改名）。
  - 其餘 5 個是 `app/s3_ui/pages/placeholders.py`、`productization/metadata/` 的 2 份 draft JSON（已移到 `app/metadata/`），以及早期根目錄的 `ai-assisted-development-log.md`、`diagnose_qca_output.py`。
  - 這 70 個都沒有敏感內容。
- **完整歷史掃描**：PUSH-PLAN 掃描了 `df4bfe5` 之前所有分支與 tag 的 2,156 個 blob，沒有發現真實金鑰、SEC 聯絡資訊或個人 email。
- **`df4bfe5` 之後的 14 個 commit**：本次補掃了 176 個 blob。
  - `.env` 中的 `OPENAI_API_KEY` 與 `SEC_USER_AGENT` 的值都沒有出現。
  - 只有 `OPENAI_MODEL` 的值出現在 4 個 Demo 輸出中。它是模型名稱，不是秘密，引擎本來就會記錄。
  - 規則命中只有 `tests/app/test_ui_demo_data.py` 中刻意放的假值，用來測試掃描規則本身。
- **提交者**：只有 `Claude <claude@localhost>` 和 `Codex <codex@localhost>`。
- **既有異常（PUSH-PLAN 第 3 節）**：42 個歷史實驗紀錄含有本機使用者資料夾路徑。依規定不修改，建議在 Private Repo 中接受現況。

## 4. 未來 Docker image 需要的檔案

需要：
- 1a 核心 runtime：71 個檔案。
- 1b 應用：只需要 `app/s3_ui/`、`app/streamlit_app.py`、`app/metadata/`、`app/requirements-app.txt`、`.streamlit/config.toml`。
- 1c 凍結紀錄：2 個 JSON。
- 3 Demo 資料：115 個檔案。

**合計約 220 個檔案，3.2 MB**，另外加上 Python 相依套件。

不需要：
- 測試、CI、`app/tools/`、`.cmd` 啟動檔。
- 所有實驗、文件、notebooks、Benchmark、Golden Case。
- `.env`：改由部署環境變數或 Azure Key Vault 提供。
- `var/`：改為掛載的持久化 volume，因為覆核資料庫、audit 和預算帳本都需要保留。

**需要注意：**
- 核心 runtime 用相對路徑讀取 `scripts/` 和 `docs/.../s3-components-refactor/`，所以 image 內必須保留 repo 原本的目錄結構。
- Docker 化屬於延後項目，這裡只列出清單。

## 5. 建議

1. **Private Repo 推送目前所有已追蹤檔案**，不刪檔、不改寫歷史，因為改寫歷史會改變已凍結的 commit 與 tag。
2. 部署時用 `.dockerignore` 或白名單，只放第 4 節列出的檔案，不改變 repo 內容。
3. 推送步驟依 PUSH-PLAN 第 5 節進行，需要您另外授權。
