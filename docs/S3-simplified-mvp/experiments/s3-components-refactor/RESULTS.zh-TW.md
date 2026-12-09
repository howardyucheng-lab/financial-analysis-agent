# 最小重構與 BC-63｜驗收結果（發版候選 runtime `382dd147`）

2026-12-10，Claude 實作與驗收。依據是專案開發者核准的[最小重構方案](../../release-v1/REFACTOR-PROPOSAL.zh-TW.md)，以及 BC-63 修正指示。

**範圍**
- 只調整程式組織與依賴方向，加上 BC-63 的一行 import 修正。
- 沒有改變業務邏輯、Prompt、模型路由或檢索策略。
- 沒有呼叫付費 API，也沒有執行 E2E。
- Benchmark、評分、Held-out 結果與歷史凍結紀錄都沒有修改；實驗原檔保留在原位。

## 1. 候選 runtime

| 項目 | 值 |
| --- | --- |
| 候選 runtime SHA-256 | `382dd147be40aea6b12dbafcf078cda55cb877286516a778385f50423bfba366`（以 [fingerprint.py](fingerprint.py) 重算；`--check` 會核對） |
| 取代 | `60da5a12f7f534aa136e7280cc7840e3f7115d58cc46eabb5ad36508a4cf4375`（freeze `331364b`） |
| 檔案集合 | 71 個檔案：移除 7 個實驗模組與 docs 中的題庫，加入 `scripts/s3_components/` 的 8 個模組與套件內題庫 |
| 內容有改變的原檔 | `scripts/run_s3_mvp.py`（改為匯入套件、移除家目錄後備）、`scripts/run_s3_one_click.py`（移除家目錄後備）、`scripts/s3_debt.py`（BC-63） |
| 雜湊方式 | **改為先把 CRLF 統一成 LF 再計算**，Windows 與 Linux 的 checkout 會得到相同值。`60da5a12` 以前的紀錄維持原本的計算方式，不改寫 |

## 2. 變更內容

| 變更 | 說明 |
| --- | --- |
| BC-63 | `s3_debt.py` 補上 `InvalidOperation` 的 import。修正前，長債交叉核對遇到非數字的 iXBRL 值時會發生 `NameError`，整家公司的執行中止；修正後改為跳過該值 |
| `scripts/s3_components/` | 由 [derive.py](derive.py) 從實驗原檔**逐字**產生。只移除實驗入口（`main()`、`__main__`）、未使用的家目錄路徑、`replay.guard` 匯入；`numeric_assembly` 的 `sys.path` 匯入改為套件內的相對匯入 |
| 正式程式的匯入 | `run_s3_mvp.py` 不再以檔案路徑載入實驗模組；變數名稱（`structured`、`adapter`、`router`、`span`、`semantic`）不變，其餘程式碼不動 |
| 測試 | 8 個測試檔（含 BC-63 測試）改為匯入 `s3_components`。另有 6 個測試檔原本把 `ROOT` 寫死為開發者的家目錄，改為依 repo 位置計算；其中 2 個與前者重疊，4 個不在原方案列出的範圍內，屬於可攜性所需的修改。所有修改都不動任何斷言 |
| 新增測試 | `test_s3_debt_bc63.py`（3 項）、`test_s3_components_equivalence.py`（7 項） |

## 3. 驗收結果

| 項目 | 結果 |
| --- | --- |
| 完整回歸（開發環境，有保存資料） | **340/340 通過**，0 跳過（[regression.xml](regression.xml)）：原 330 項、BC-63 3 項、等價 7 項 |
| BC-63 測試在修正前的程式上 | 前 2 項以 `NameError` 失敗，確認測試抓得到缺陷 |
| 產生結果核對 | `derive.py --check`：8 個模組與題庫都與重新產生的內容相同；保留的每一段程式碼都與原檔的 AST 完全相同 |
| Prompt、規則、Schema、題庫 | 逐字相同；`Review` 等結構化輸出的 JSON Schema 完全相同 |
| 解析器輸出 | 所有保存財報上，新舊 `find_statements`、`read_contexts` 的結果完全相同 |
| **保存輸出等價**（LangGraph 等價測試） | SBUX、PEP、KO 共 5 組，以保存的 SEC 資料和模型回應重播，與保存的 E2E 輸出逐檔比對**完全相同**。比對內容包括財務數值、異常訊號、檢索候選、證據授權、最終回答與報告 |
| 歷史重播（`b1-integration/replay.py`，對照凍結提交 `1ef25b0` 的模組；輸出在 [replay-b1.json](replay-b1.json)，原檔未覆寫） | 138 筆紀錄：指標 0 筆改變、口徑 0 筆改變、BC-58 相同、對帳 10 份財報 0 份改變、路由 0 題新增 Sol 呼叫 |
| 語意實驗重新計分 | 與已提交結果相同 |
| 交付文件檢查 | `checked 9 files; 116 metrics; 29 claims` |
| **不依賴實驗目錄與家目錄** | 靜態掃描：71 個 runtime 檔案中，除了不會被執行的 `run_s3_full_selected_batch.main()`（舊批次入口，已在測試中列為例外並說明原因），沒有引用 `docs/` 或 `Path.home()`；換一個家目錄後仍可匯入；**只複製 `src/`、`scripts/`、`pyproject.toml`、完全沒有 `docs/` 的副本**可以匯入三個入口，`run_s3_one_click.py --help` 正常 |
| **乾淨環境 CI** | 從 bundle 建立新 repo，依 `requirements-ci.txt` 安裝，家目錄改到別處、不提供金鑰與保存資料：**293 passed, 47 skipped, 0 failed**；`ruff --select E9,F63,F7,F82` 全部通過；指紋與 `derive.py --check` 通過 |

**跳過數從 35 項變成 47 項的原因**：多出的 12 項過去透過寫死的家目錄路徑，讀到原本 repo 中的保存資料，所以在「乾淨環境」中也會執行。現在改為依 repo 位置讀取，沒有保存資料時就會正確跳過。

## 4. 對歷史資料的影響

| 項目 | 影響 |
| --- | --- |
| 實驗原檔與歷史重播 | 不變；7 個原始模組留在原位，歷史腳本照舊載入原檔 |
| 舊版快照 `scripts/*_before_*.py`、`run_s3_mvp_v1.py` | 不變；仍載入實驗原檔，只能在原開發環境執行，維持歷史原貌 |
| Notebook | 不受影響 |
| Benchmark、評分、Held-out | 不變。評分的 E2E 證據仍來自 `da2f8ed9`（MDLZ）與 `1c7a5f6b`（其他四家），Held-out 正式結果仍為 `bb9bd377` |

## 5. 未驗證與揭露事項

1. **`382dd147` 沒有新的 E2E**。依指示不呼叫付費 API，正確性來自：逐字複製與 AST 核對、5 組保存輸出等價重播、138 筆歷史重播。
2. **Linux 尚未實測**：乾淨環境 CI 只在 Windows 上執行。
3. 尚未經獨立覆核；差異覆核資料包見 `review-package-382dd147/`。
4. 既有限制維持不變：新路由沒有真實模型觸發證據；完整測試與重播的獨立重現仍待覆核者確認。
