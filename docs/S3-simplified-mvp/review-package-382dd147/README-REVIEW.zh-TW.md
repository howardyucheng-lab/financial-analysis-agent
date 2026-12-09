# S3 runtime `382dd147`｜差異覆核資料包

給獨立覆核者。本次只覆核**上一份資料包（`60da5a12`）之後新增或修改的內容**：BC-63 修正與最小重構。不重新審查整體架構。

- 覆核時**不需要 API key**，也**不呼叫任何付費 API**。所有結論都能離線核對。
- 安裝套件需要網路（PyPI）。
- 覆核對象：runtime `382dd147be40aea6b12dbafcf078cda55cb877286516a778385f50423bfba366`，取代 `60da5a12`（凍結提交 `331364b`）。
- 範圍：
  - 程式與測試：`331364b..HEAD`。
  - 文件：`736e156..HEAD`，也就是上一份資料包的 HEAD 之後。
  - 實際的 HEAD 寫在 `PACKAGE-INFO.txt`。
- 驗收結果與說明：`docs/S3-simplified-mvp/experiments/s3-components-refactor/RESULTS.zh-TW.md`。方案：`docs/S3-simplified-mvp/release-v1/REFACTOR-PROPOSAL.zh-TW.md`。

## 0. 本輪改了什麼

| 變更 | 內容 |
| --- | --- |
| BC-63 | `scripts/s3_debt.py` 補上 `InvalidOperation` 的 import，只改一行 |
| 最小重構 | 正式程式原本以檔案路徑從 `docs/.../experiments/` 載入 7 個模組，其中一個還從寫死的家目錄路徑匯入檔案，導致換一台機器就無法執行。現在改由 `scripts/s3_components/` 提供，這個套件由 `derive.py` 從原檔**逐字**產生 |
| 測試 | 8 個測試檔改為匯入新套件；6 個測試檔把寫死的家目錄改成依 repo 位置計算；新增 BC-63 測試 3 項、等價測試 7 項 |
| 指紋 | 新的檔案集合（71 個檔案），雜湊改為先統一成 LF 行尾 |

**不應出現的變更**：業務邏輯、Prompt、模型、路由規則、檢索策略、評分、Benchmark、Held-out 結果、歷史凍結紀錄、實驗原檔。

## 1. 資料包內容

| 路徑 | 內容 |
| --- | --- |
| `s3-382dd147.bundle` | Git bundle，含 `main` 與 `s3/bc53-freeze` 的完整歷史 |
| `diff/runtime-60da5a12-to-382dd147.diff` | `scripts/` 的差異（含新套件） |
| `diff/tests.diff` | 測試差異 |
| `diff/deliverables-06-07.diff` | 交付文件的差異 |
| `diff/commits.txt`、`diff/stat.txt` | 提交清單與檔案統計 |
| `saved-data/` | 版本控制以外的保存資料，依 repo 內原路徑排列 |
| `requirements-lock.txt` | 開發環境的完整套件版本（Python 3.13） |
| `tools/same_json.py`、`tools/compare_json.py` | JSON 比對工具 |
| `MANIFEST.sha256` | 資料包內每個檔案的 SHA-256 |

CI 用的最小依賴清單在 repo 內：`docs/S3-simplified-mvp/release-v1/requirements-ci.txt`。

## 2. 環境準備

```powershell
git clone -b s3/bc53-freeze s3-382dd147.bundle s3-review
cd s3-review
py -3.13 -m venv .venv
.venv\Scripts\python -m pip install -r docs\S3-simplified-mvp\release-v1\requirements-ci.txt
.venv\Scripts\python -m pip install -e . --no-deps
$env:PYTHONIOENCODING="utf-8"
```

- 也可以改用 `..\requirements-lock.txt` 安裝完整的開發環境。
- `<pkg>` 代表資料包資料夾。以下指令都在 `s3-review` 根目錄執行。

## 3. 驗證步驟

**A. 先不放保存資料（等同 CI，並測試可攜性）**

| # | 指令 | 預期結果 |
| --- | --- | --- |
| 1 | `$env:USERPROFILE="$env:TEMP\s3home"; $env:HOME=$env:USERPROFILE; New-Item -ItemType Directory -Force $env:USERPROFILE` | 把家目錄改到別處 |
| 2 | `.venv\Scripts\python -m pytest -rs` | **293 passed, 47 skipped, 0 failed**。跳過的都需要保存資料 |
| 3 | `.venv\Scripts\python docs\S3-simplified-mvp\experiments\s3-components-refactor\fingerprint.py --check` | `tree 382dd147be40 ok` |
| 4 | `.venv\Scripts\python docs\S3-simplified-mvp\experiments\s3-components-refactor\derive.py --check` | `ok: 8 modules + question bank` |
| 5 | `.venv\Scripts\python -m pip install ruff==0.17.4`，再執行 `.venv\Scripts\python -m ruff check --select E9,F63,F7,F82 src scripts tests` | `All checks passed!` |
| 6 | 把 `src\`、`scripts\`、`pyproject.toml` 複製到一個空資料夾，在那裡執行 `..\s3-review\.venv\Scripts\python -c "import sys; sys.path.insert(0,'scripts'); import run_s3_mvp, run_s3_graph, run_s3_one_click; print('ok')"` | `ok`。正式程式不需要 `docs/` |

**B. 放入保存資料後**

先關掉 PowerShell 視窗，或把 `USERPROFILE`、`HOME` 改回原值，再執行：

```powershell
Copy-Item -Recurse -Force ..\saved-data\* .
```

| # | 指令 | 預期結果 |
| --- | --- | --- |
| 7 | `.venv\Scripts\python -m pytest` | **340 passed**（約 7–15 分鐘），包含 LangGraph 保存輸出等價測試與新舊解析器比對 |
| 8 | `.venv\Scripts\python docs\S3-simplified-mvp\experiments\b1-integration\replay.py`，接著 `.venv\Scripts\python <pkg>\tools\compare_json.py docs\S3-simplified-mvp\experiments\b1-integration\replay.json docs\S3-simplified-mvp\experiments\s3-components-refactor\replay-b1.json` | 主控台顯示指標、口徑、對帳的 `changed []`，路由的 `new Sol calls []`；與實作者的輸出比對為 `SAME` |
| 9 | `.venv\Scripts\python docs\S3-simplified-mvp\experiments\semantic-adjudication-pilot\score.py`，接著 `.venv\Scripts\python <pkg>\tools\same_json.py docs/S3-simplified-mvp/experiments/semantic-adjudication-pilot/results.json` | `SAME` |
| 10 | `.venv\Scripts\python docs\S3-simplified-mvp\mvp-v1-deliverables\build.py --check` | `checked 9 files; 116 metrics; 29 claims` |

步驟 8、9 會覆寫已提交的檔案，核對後可用 `git checkout -- .` 還原。

## 4. 覆核檢查清單

| # | 檢查項目 | 位置 |
| --- | --- | --- |
| D1 | BC-63 只補一行 import；新測試在修正前的程式上會以 `NameError` 失敗 | `diff/runtime-...diff` 的 `s3_debt.py`；`tests/test_s3_debt_bc63.py` |
| D2 | `s3_components` 只是逐字複製：只移除實驗入口、未使用的家目錄路徑、`replay.guard` 匯入，`numeric_assembly` 改為相對匯入 | `experiments/s3-components-refactor/derive.py` 的 `SPECS`；步驟 4 |
| D3 | `run_s3_mvp.py` 只改載入方式：變數名稱相同，`FINAL` prompt 的組成相同，題庫改讀套件內的位元組相同複本 | `diff/runtime-...diff` |
| D4 | Prompt、規則、Schema、題庫逐字相同；保存財報上的解析輸出相同 | `tests/test_s3_components_equivalence.py` |
| D5 | 保存輸出完全相同：財務數值、異常訊號、檢索候選、證據授權、最終回答、報告 | `tests/test_s3_langgraph_equivalence.py`（SBUX、PEP、KO）；步驟 7 |
| D6 | 歷史重播沒有改變 | 步驟 8 |
| D7 | 正式程式不再依賴實驗目錄與家目錄；唯一例外 `run_s3_full_selected_batch.main()` 確實不會被執行 | 步驟 1–2、6；等價測試的 `UNREACHABLE` |
| D8 | 測試修改沒有改變任何斷言 | `diff/tests.diff` |
| D9 | 新指紋涵蓋實際執行的全部程式；歷史版本與評分對應保留 | `s3-components-refactor/candidate-fingerprint.json`；06、07 |
| D10 | Benchmark、評分、Held-out、歷史凍結紀錄與實驗原檔都沒有改動 | `diff/stat.txt`：`scoring-framework/`、`final-e2e/`、`held-out-shw-vz/`、7 個實驗原檔都沒有變動 |

**請特別留意**
- `382dd147` 沒有新的 E2E，依指示不呼叫付費 API。行為相同的證據來自 D2–D6。
- 乾淨環境 CI 只在 Windows 上實測過，Linux 尚未實測。
- 舊版快照 `scripts/*_before_*.py` 仍載入實驗原檔，只能在原開發環境執行；這是刻意保留的歷史原貌。

## 5. 版本對應

| Runtime | 凍結提交 | 用途 |
| --- | --- | --- |
| `bb9bd377` | `b381786` | Held-out 正式結果（保留，不改寫） |
| `1c7a5f6b` | `e33cb5d` | Final Composite Evaluation 中 UNP、ORCL、SHW、VZ 的輸出 |
| `da2f8ed9` | `1ef25b0` | Final Composite Evaluation 中 MDLZ 的輸出 |
| `60da5a12` | `331364b` | B1＋BC-57；第二輪差異覆核有條件通過 |
| `382dd147` | 發版確認後凍結 | BC-63＋最小重構；本次覆核對象 |

## 6. 覆核結論建議格式

- **通過**、**有條件通過**（列出非阻擋問題）或**不通過**（列出阻擋項與可重現的反例）。
- 請一併記錄使用的環境、實際執行了哪些步驟、哪些步驟未能執行。
