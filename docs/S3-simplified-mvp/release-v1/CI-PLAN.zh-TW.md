# S3 MVP v1｜GitHub Actions CI 離線測試方案

2026-12-10，Claude 整理。只是方案，**尚未啟用**：repo 目前沒有設定遠端，現有的 `.github/workflows/ci.yml` 也沒有改動。

## 1. 依賴清單

[requirements-ci.txt](requirements-ci.txt) 只列頂層套件，版本取自開發環境的鎖定清單（Python 3.13.5）：

| 套件 | 版本 | 用途 |
| --- | --- | --- |
| beautifulsoup4 | 4.15.0 | 解析 10-K HTML／iXBRL |
| python-dotenv | 1.2.4 | 讀取 `.env`；CI 不提供這個檔案 |
| langchain-core、langchain-openai | 1.8.3 | 模型呼叫介面；測試以 stub 取代，不會實際呼叫 |
| langgraph | 1.2.22 | 工作流程圖 |
| openai | 3.55.1 | 模型與 embedding 介面 |
| httpx | 0.28.1 | SEC 下載；測試不連網 |
| numpy | 2.5.4 | 向量檢索 |
| pydantic | 2.14.3 | 結構化輸出 |
| pytest | 8.4.2 | 測試 |

- 這份清單涵蓋 `src/`、`scripts/`、`tests/` 中所有第三方 import。
- 不包含 Notebook 用的 pandas、ipykernel，也不包含 ruff；ruff 在 lint 步驟另外安裝。
- 第二輪覆核環境缺少的 `langchain_openai`、`langgraph`、`openai` 都在清單內。

## 2. 離線測試指令

在 repo 根目錄執行。不需要 `.env`、API key、SEC 聯絡資訊，也不需要保存資料。

```powershell
py -3.13 -m venv .venv-ci
.venv-ci\Scripts\python -m pip install -r docs\S3-simplified-mvp\release-v1\requirements-ci.txt
.venv-ci\Scripts\python -m pip install -e . --no-deps
.venv-ci\Scripts\python -m pytest -rs
.venv-ci\Scripts\python docs\S3-simplified-mvp\review-package-60da5a12\tools\verify_runtime.py
```

**實測**（2026-12-10，Windows，Python 3.13.5，從 bundle 建立的新 repo，移除所有保存資料，`OPENAI_API_KEY` 與 `SEC_USER_AGENT` 設為空值）：

| 項目 | 結果 |
| --- | --- |
| pytest | **295 passed, 35 skipped**，約 84 秒，0 失敗 |
| runtime 指紋 | `ALL OK` |

- 35 項跳過的測試都需要保存的財報或 E2E 輸出。每一項都有跳過原因，例如「Saved UNP sources unavailable」。
- 其中包括 BC-57 的 9 項對帳測試，以及覆核反例 R5。
- 測試過程沒有網路隔離，只確認了不提供任何金鑰時測試仍會通過。
- **更正（2026-12-10，同日稍晚）**：上面的實測仍在原本的電腦上執行，家目錄仍然指向原本的 repo。正式程式有一個模組會從 `Path.home()/"Desktop/financial-analysis-agent"` 匯入檔案；把家目錄改到別處後，**7 個測試檔在收集階段出錯，pytest 中斷**。GitHub runner 與容器的情況相同，所以這份 CI 方案要在[最小重構](REFACTOR-PROPOSAL.zh-TW.md)完成後才能通過。重構驗收會加入「換一個家目錄並刪除 `docs/`」的可攜性測試。
- **Linux 尚未實測**：語意實驗的行尾問題就是在跨平台時才出現的，第一次在 ubuntu 執行 CI 時可能還會發現類似的問題。

## 3. 建議的 workflow

見 [ci.yml.proposed](ci.yml.proposed)：Windows 與 Ubuntu 兩個平台，Python 3.13。

| 步驟 | 指令 | 備註 |
| --- | --- | --- |
| 安裝 | `pip install -r requirements-ci.txt`，再 `pip install -e . --no-deps` | |
| 語法與未定義名稱 | `ruff check --select E9,F63,F7,F82 src scripts tests` | **目前會失敗 1 項**：BC-63，`s3_debt.py` 沒有匯入 `InvalidOperation`。要等 BC-63 修正後這一步才會通過，見 07 |
| runtime 指紋 | `verify_runtime.py` | 確認 CI 測的是凍結的 `60da5a12` |
| 離線測試 | `pytest -rs --junitxml=pytest.xml` | 預期 295 通過、35 跳過 |

**現有 `ci.yml` 的問題**（只記錄，沒有修改）
- 使用 Python 3.11；目前的開發與驗收都在 3.13，3.11 從未測過。
- 執行完整的 `ruff check .`，目前有 6,362 項，主要是 Notebook 和歷史實驗的格式問題，一定會失敗。
- 以 `pip install -e ".[dev]"` 安裝版本範圍，而不是固定版本。

## 4. 需要保存資料的檢查（後續的選用 job）

以下檢查需要約 900 個保存檔案（約 52 MB，不在版本控制內）：
- 35 項跳過的測試。
- `build.py --check`。
- 語意實驗重新計分。
- `b1-integration/replay.py` 歷史重播。
- `verify_e2e.py`。

建議做法：
- 把 `saved-data` 以加密壓縮檔存放在私有位置，例如 Azure Blob，並附上 `MANIFEST.sha256`。
- 由手動觸發的 job 下載、核對雜湊，再執行上述檢查。
- 保存資料只有 SEC 公開財報和模型輸出，不含金鑰；打包工具 `build_package.py` 會在發現 `.env` 中的值時中止打包。

## 5. 重構後的實測（runtime `382dd147`）

2026-12-10，最小重構與 BC-63 完成後，以相同方式重測：
- 從 bundle 建立新的 repo，依 `requirements-ci.txt` 安裝。
- **家目錄改到別處**，不提供金鑰與保存資料。

| 項目 | 結果 |
| --- | --- |
| pytest | **293 passed, 47 skipped, 0 failed**，約 14 秒 |
| `ruff check --select E9,F63,F7,F82 src scripts tests` | 全部通過（BC-63 已修正） |
| `fingerprint.py --check`、`derive.py --check` | 通過 |
| 只含 `src/`、`scripts/`、`pyproject.toml` 的副本 | 三個入口都能匯入，`run_s3_one_click.py --help` 正常 |

- 第 2 節的 295／35 是在舊的家目錄下測得的，那時有 12 項測試透過寫死的家目錄路徑讀到原本 repo 的保存資料；重構後這些測試會正確跳過，所以跳過數變成 47。
- [ci.yml.proposed](ci.yml.proposed) 的指紋步驟已改為 `s3-components-refactor/fingerprint.py --check` 與 `derive.py --check`。
- **淺層 checkout**：`fingerprint.py --check` 需要讀取凍結提交 `331364b`。`actions/checkout` 預設只取最新提交，會以 git exit 128 失敗（第三輪覆核與本機都已重現）。提案已加上 `fetch-depth: 0`。
- Linux 仍未實測：第三輪覆核在 Linux 上只完成依賴不全的部分測試，不算 Linux CI 驗收。正式 CI 啟用時，必須實際確認 Windows 與 Linux Runner 都通過，才能宣稱 CI 驗收完成。
