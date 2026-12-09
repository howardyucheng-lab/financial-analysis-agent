# S3 MVP v1｜Git Repository 檔案盤點與整理方案

2026-12-10，Claude 整理。這份文件只做盤點並提出方案，**沒有移動或刪除任何檔案**。

## 1. 盤點結果

分支 `s3/bc53-freeze` 追蹤 1,764 個檔案，約 83 MB（不含 Git 歷史）。分類依據是凍結指紋 `60da5a12` 的檔案清單與檔案路徑。

| 類別 | 檔案數 | 大小 | 內容 |
| --- | --- | --- | --- |
| **正式程式**（凍結 runtime） | 70 | 0.45 MB | `src/financial_analysis_agent/` 38 個、`scripts/` 23 個（含 `s3_workflow/`）、`docs/.../experiments/` 下 7 個模組、題庫 JSON、`pyproject.toml` |
| 非 runtime 的 `src/` | 25 | 0.31 MB | 全部是 `tools/graphify-out/` 的程式圖譜輸出與快取 |
| 非 runtime 的 `scripts/` | 15 | 0.16 MB | 舊版快照（`*_before_*.py`、`run_s3_mvp_v1.py`）、S2 實驗、示範腳本、`run01.txt` |
| **測試** | 52 | 0.19 MB | 51 個測試檔與 1 個 fixture；其中 35 項測試需要保存資料 |
| **歷史實驗**（文件、程式、結果） | 1,382 | 37.3 MB | `docs/S3-simplified-mvp/experiments/` 162 個實驗資料夾 |
| **已追蹤的 SEC 原始資料** | 61 | 41.7 MB | 各實驗 `sources/`、`front-half*/` 中的 10-K 轉檔，有多份重複，例如 ORCL、UNP 各 3 份 |
| 交付文件 | 14 | 0.40 MB | `mvp-v1-deliverables/` 01–09、`build.py`、核准與覆核文件 |
| 其他文件 | 41 | 0.81 MB | S1、S2 歷程、架構、治理、Web UI 介面 |
| Notebook | 92 | 1.50 MB | `agent_development/` 58 個、`financial_foundations/` 34 個 |
| 根目錄 | 12 | 0.07 MB | README、AGENTS、CLAUDE、CI、`.env.example`，以及 3 個一次性的批次腳本與 1 個重播 JSON |

**版本控制以外的資料**（已在 `.gitignore`）

| 項目 | 規模 | 內容 |
| --- | --- | --- |
| 保存資料 | 約 900 個檔案，52 MB | 各次 E2E 的 `live-*`、`raw/` 模型回應、執行帳本 |
| 覆核資料包 | 3 個 zip 約 175 MB，另有 2 個解壓或建置資料夾 | 第一輪、第二輪覆核的本機備份 |
| 根目錄的早期輸出 | 5 個資料夾，約 1.8 MB | `qca-*`、`s3-full-*`、`s3-req-live-*` |

**公開前的檢查**
- 追蹤的檔案中沒有 API key、`.env`、SEC 聯絡資訊，也沒有個人 email。
- 唯一含 `sk-proj-` 字樣的是 `build_package.py` 的偵測規則本身。
- `.env.example` 只有欄位名稱。

## 2. 結構上的主要問題

1. **正式程式依賴實驗資料夾**：runtime 會從 `docs/.../experiments/` 載入 7 個模組，例如 `stage7-costco-holdout/prototype.py`。只要搬動這些檔案，就會改變 runtime 指紋。
2. **實驗與 SEC 原始資料佔了 95% 的容量**，而且有重複的原始資料。
3. **舊版快照與正式程式放在一起**：`scripts/` 中有 15 個非 runtime 檔案，`src/` 中有 25 個工具快取檔案。
4. **測試依賴不在版本控制內的資料**：CI 中有 35 項會跳過。

## 3. 整理方案

**原則**
- **`s3-mvp-v1` tag 打在目前的結構上，不先搬動檔案**，讓凍結指紋、覆核資料包和所有文件連結都維持有效。
- 結構整理放在發版之後的 v1.1 進行。只要改到正式程式的路徑，就要重新凍結、重新跑回歸與重播，並揭露新舊 runtime 的差異。

| 類別 | 建議處理 | 時機 | 影響 runtime |
| --- | --- | --- | --- |
| 正式程式 | 把 70 個檔案整理成單一套件，例如 `src/s3/`：`scripts/` 的 S3 模組改為套件模組，實驗資料夾中的 7 個模組移入套件，題庫移到 `src/s3/data/` | v1.1 | **是**，需重新凍結 |
| 測試 | 需要保存資料的 35 項加上 `@pytest.mark.saved_data`，CI 預設排除；fixture 保持原位 | v1.1 | 否 |
| 歷史實驗 | 保留在原位，因為重播、評分與文件連結都依賴原路徑。正式程式移出之後，改為唯讀的歷史紀錄 | 不搬動 | 否 |
| 已追蹤的 SEC 原始資料 | v1 保留。若要縮小 repo，可以在新的公開 repo 中只放測試所需的最小 fixture；原 repo 不改寫歷史 | 公開時 | 否 |
| 保存資料 | 維持不進版本控制。以加密壓縮檔存放在私有位置（例如 Azure Blob），附 `MANIFEST.sha256`，供選用的 CI job 與覆核使用 | 發版後 | 否 |
| 非 runtime 的 `scripts/`、根目錄腳本 | 移到 `scripts/legacy/`，或只保留在歷史中；移動前要核對實驗文件中的引用 | v1.1 | 否 |
| `src/.../graphify-out/` | 從套件目錄移出，加入 `.gitignore`。2026-12-02 的盤點把它列為需要人工確認 | v1.1，需確認 | 否 |
| 覆核資料包、根目錄的早期輸出 | 維持本機備份，已在 `.gitignore` | 已完成 | 否 |

## 4. 公開 Portfolio 方案

**建議另開一個公開 repo**，不要直接公開這個開發 repo。原因：
- 這個 repo 有 83 MB 的實驗與重複原始資料，以及完整的開發過程紀錄。
- 公開 repo 應該讓讀者在幾分鐘內看懂成果。
- 開發 repo 維持私有，作為完整證據。

| 公開 repo 內容 | 來源 |
| --- | --- |
| 正式程式套件 | v1.1 整理後的 `src/s3/`；若在 v1.1 之前公開，就是 70 個 runtime 檔案 |
| 離線測試與最小 fixture | `tests/`（排除 `saved_data`）與少量 SEC 原始資料 |
| README | 09 Benchmark Summary、架構圖、Web UI 截圖，並附上限制與 Held-out 結果 |
| 評分與限制 | 交付文件 01–09。保留 Held-out 失敗紀錄、Regression Case、Final Composite Evaluation 與獨立覆核揭露 |
| CI | `ci.yml.proposed` 的離線 job |
| 不公開 | 保存資料、模型原始回應、帳本、覆核資料包、`.env` |

**需要您決定的事項**
1. 另開公開 repo，還是直接公開這個 repo。
2. `AGENTS.md`、`CLAUDE.md` 與 AI 協作紀錄是否要放進公開 repo。
3. 公開 repo 的時機：發版後立即公開（用目前的結構），或等 v1.1 整理完成後再公開。
