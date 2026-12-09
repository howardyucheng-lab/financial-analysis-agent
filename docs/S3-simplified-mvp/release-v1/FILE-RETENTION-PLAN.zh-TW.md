# S3 MVP v1｜檔案保留與整理清單（待確認）

2026-12-10，Claude 整理。依據是 [Repository 盤點](REPOSITORY-INVENTORY.zh-TW.md)。**只是清單，沒有執行任何刪除或搬移。**

**整理原則**
- 有學習、面試展示、實驗重現或技術決策價值的開發紀錄，**一律保留**，不因為不屬於正式 runtime 就刪除。
- Git 對內容相同的檔案只儲存一份。repo 內重複的 SEC 原始資料約 15 MB，刪除副本並不會縮小 repo，反而會讓引用它的實驗腳本失效，所以**不列為刪除項目**。
- 搬移有引用的檔案前，要先核對 Markdown 連結、腳本路徑與指紋清單。

## 1. 正式系統必要檔案

| 目錄或檔案群組 | 檔案數 | 保留理由 | 依賴關係 | 移除風險 |
| --- | --- | --- | --- | --- |
| `src/financial_analysis_agent/`（graphify-out 除外） | 38 | SEC 下載、財務篩選、訊號、表格擷取、摘要組裝 | 被 `scripts/` 的 runtime 匯入；以 `pip install -e .` 安裝 | 系統無法執行 |
| `scripts/` 的 S3 runtime 模組：`run_s3_one_click.py`、`run_s3_graph.py`、`run_s3_mvp.py`、`s3_*.py`、`s3_workflow/`、`run_investigation.py`、`run_s3_full_selected_batch.py`、`fiscal_metadata.py`、`review_concept_mapping.py` | 23 | 一鍵入口、LangGraph 流程、授權與否決規則、對帳、報告 | 彼此以 `sys.path` 匯入；`run_s3_mvp.py` 載入下一列的 7 個實驗模組 | 系統無法執行 |
| 被 runtime 載入的 7 個實驗模組（見[重構方案](REFACTOR-PROPOSAL.zh-TW.md)） | 7 | 目前屬於正式程式 | 以檔案路徑載入；其中 1 個依賴家目錄路徑 | 搬移就會改變指紋；方案核准後改由 `scripts/s3_components/` 提供，原檔仍保留作為歷史 |
| `docs/S3-simplified-mvp/question-bank-s3-draft.json` | 1 | 正式題庫 | `run_s3_mvp.py` 讀取；在指紋內 | 題目無法選取 |
| `pyproject.toml`、`.env.example`、`.gitignore` | 3 | 安裝設定、環境變數範本、機密排除規則 | CI 與部署使用 | 無法安裝；可能誤提交機密 |
| `docs/S3-simplified-mvp/experiments/b1-integration/candidate-fingerprint.json`、`freeze.json`、`fingerprint.py` | 3 | 凍結版本的依據 | 驗證工具與 CI 指紋步驟讀取 | 無法證明部署的是凍結版本 |

## 2. 測試及評估必要檔案

| 目錄或檔案群組 | 檔案數 | 保留理由 | 依賴關係 | 移除風險 |
| --- | --- | --- | --- | --- |
| `tests/`、`tests/fixtures/` | 52（加上新的 BC-63 測試） | 330 項回歸；離線 CI 可執行 295 項 | 35 項需要保存資料；8 個測試檔以路徑載入實驗模組 | 失去回歸防線 |
| `experiments/scoring-framework/` | 17 | 評分方法、Human-approved 評分、核准紀錄 | 交付文件 01–09 由 `build.py` 從這裡產生 | 評分無法追溯 |
| `mvp-v1-deliverables/`（01–09、`04-benchmark.json`、`build.py`、核准與覆核文件） | 14 | 正式成果、限制、人工核准紀錄 | `build.py --check` 核對 116 個數字、29 條主張 | 成果無法驗證 |
| 評分證據 E2E：`final-e2e/`（Held-out `bb9bd377`）、`bc61-final-e2e/`、`bc62-mdlz-e2e/`、`bc62-mdlz-e2e-attempt2/`、`held-out-shw-vz/`、`final-e2e-preregistration/` | 約 100 | Benchmark 與 Held-out 的正式證據，包括失敗紀錄與 Regression Case | 評分檔引用這些輸出 | 正式結果無法重現，違反保留 Held-out 的要求 |
| 驗收與重播：`b1-integration/`、`b1-mdlz-revenue-e2e/`、`bc57`／`bc58`／`bc61`／`bc62` 的方案與重播、`semantic-adjudication-pilot/`、`independent-review-followup/` | 約 50 | 最後一輪修正的驗收證據 | 重播需要保存資料 | 修正無法再驗證 |
| `review-package-60da5a12/` 與 `release-v1/` | 約 10 | 覆核工具、CI 方案、發版文件 | 驗證工具會被 CI 使用 | 覆核無法重現 |
| 其他實驗的 `sources/` SEC 原始資料（已追蹤，41.7 MB） | 61 | 離線測試與重播的輸入；SEC 公開資料 | 測試與 replay 腳本以固定路徑讀取 | 測試跳過或失敗；這些財報日後不一定還能重新下載到相同版本 |

## 3. 技術文件

| 檔案 | 保留理由 | 依賴關係 | 移除風險 |
| --- | --- | --- | --- |
| `README.md`、`README.zh-TW.md`、`PROJECT_GUIDE.zh-TW.md` | 專案入口 | 公開 repo 的首頁 | 讀者無法入門 |
| `docs/architecture.md`、`docs/governance.md`、`docs/requirements.md`、`docs/roadmap.md`、`docs/SEC_INGESTION.md`、`docs/TOOLS_GUIDE.zh-TW.md`、`docs/agent-state.zh-TW.md` | 架構、治理、需求、SEC 資料取得 | 部分內容可能已過時，公開前要核對 | 失去設計說明 |
| `docs/S3-simplified-mvp/S3-HANDOFF.zh-TW.md`、`WEB-UI-INTERFACE.zh-TW.md`、`development-log.md` | 目前狀態、產品化介面、開發日誌 | 交接入口；`CLAUDE.md` 引用 handoff | 後續開發失去入口 |
| `AGENTS.md`、`CLAUDE.md`、`docs/development-collaboration.md`、`docs/ai-assisted-development-log.md` | AI 協作規範與紀錄，具面試展示價值 | `CLAUDE.md` 引用 `AGENTS.md` 與 handoff | 失去協作規範；是否公開需由您決定 |

## 4. 需要封存的歷史開發紀錄

**全部保留在 Git 中**，因為它們有學習、面試展示、實驗重現與技術決策價值。「封存」指的是在索引中標成歷史紀錄、不再修改，而不是移出或刪除。

| 目錄或檔案群組 | 規模 | 價值 | 依賴關係 | 處理建議 |
| --- | --- | --- | --- | --- |
| `docs/S1-early-development/`、`docs/S2-multi-stage-rag/` | 8 個檔案 | S1→S2→S3 的策略演進與放棄理由；面試時可以說明「為什麼簡化」 | 無 | 保留原位 |
| `notebooks/agent_development/`（57 個 notebook） | 1.5 MB | 從 Agent state 到 RAG、Rerank、S3 的逐步學習紀錄 | `run_s3_full_selected_batch.main` 讀取 `sbux_2025_embeddings.npz`（不在版本控制內） | 保留；公開時精選 |
| `notebooks/financial_foundations/`（34 個 notebook） | — | 財務篩選工具的開發過程 | 對應 `src/.../tools/` | 保留；公開時精選 |
| 其餘約 140 個實驗資料夾：stage6／6b／6c 系列、BC-28～BC-56、檢索比較（`final-retrieval-ablation*`、`s3-retrieval-*`、`s3-stage5-crossencoder*`、`r2-*`）、Sol 範圍覆寫、Hybrid scope、問題選取 | 約 1,200 個檔案 | 每項技術決策的實驗依據，例如為什麼用 Dense Top 15、為什麼不用 Cross-encoder、為什麼 Python 授權。**Retrieval Strategy 之後的改進需要這些基準** | 很多實驗腳本以固定路徑互相引用；`experiments/README.zh-TW.md` 是索引 | 保留原位；README 中標示「歷史，唯讀」 |
| `docs/S3-simplified-mvp/experiments-archive/` | `manifest.json` 與 9 個資料夾（不在版本控制內） | 2026-12-02 清理時封存的中間產物 | `manifest.json` | 維持現狀 |
| `docs/S3-simplified-mvp/bad-cases/`、`docs/bad-case-log.zh-TW.md`、`golden-case-starbucks*` | 4 個檔案 | 失敗案例與 Golden case，具面試展示價值 | 被實驗引用 | 保留 |
| `scripts/` 的舊版快照：`*_before_*.py`（6 個）、`run_s3_mvp_v1.py` | 7 個檔案 | 各階段 runtime 的原貌，舊實驗以它們作為對照 | 實驗重播會載入 | 保留；v1.1 可以移到 `scripts/legacy/`，但要同時改引用 |
| `scripts/` 的其他腳本：`s2_attribution_experiment.py`、`compare_filing_demo.py`、`run_s3_selected_batch.py`、`show_agent_state.py`、`run01.txt` | 5 個檔案 | S2 實驗、示範與手動執行紀錄 | `run01.txt` 的用途需要您確認 | 保留 |
| 根目錄的一次性腳本：`finalize_s3_requirement_batch.py`、`reproduce_qca_missing_ids.py`、`run_with_evidence.ps1`、`s3-upstream-batch-replay.json` | 4 個檔案 | QCA 診斷與早期批次的重現 | 會讀取根目錄的 `qca-*`、`s3-*-20261202/` | 保留；v1.1 可移入對應實驗資料夾，並同時改路徑 |

## 5. 適合移出 Git、獨立保存的資料

這些資料**目前已經不在 Git 中**，需要的是正式的保存位置。

| 資料 | 規模 | 保留理由 | 依賴關係 | 建議保存方式 | 風險 |
| --- | --- | --- | --- | --- | --- |
| 保存資料：各次 E2E 的 `live-*`、`raw/` 模型回應、`*.sqlite` 帳本 | 約 900 個檔案，52 MB | 評分、重播、35 項測試與覆核的證據；**模型輸出無法重新產生** | 交付文件、重播、覆核資料包 | 加密壓縮後存放在私有 Azure Blob（或私有 GitHub Release），附 `MANIFEST.sha256`，至少兩份備份 | 只有本機一份；遺失就無法重現評分 |
| 覆核資料包 zip：`S3_MVP_V1_FINAL_INDEPENDENT_REVIEW.zip`、`S3_60DA5A12_DIFF_REVIEW.zip`、`S3_independent_review.zip` | 約 175 MB | 兩輪覆核實際使用的版本 | 06 覆核紀錄 | 與保存資料放在同一個私有位置 | 同上 |
| 根目錄的早期輸出：`qca-diagnosis-*`、`qca-repeat-diagnosis-*`、`s3-full-indexed-20261202/`、`s3-full-live-20261202/`、`s3-req-live-20261202/` | 1.8 MB | QCA 診斷與早期全量執行的輸出 | 被 4 個實驗腳本與 2 個根目錄腳本引用 | 一起放進保存資料壓縮檔 | 刪除後這些診斷無法重現 |
| `notebooks/agent_development/sbux_2025_embeddings.npz` | — | Notebook 與早期批次的向量快取 | `run_s3_full_selected_batch.main` | 一起放進保存資料壓縮檔 | 重新產生需要付費的 embedding API |

## 6. 可安全刪除的暫存及重複檔案

只列出可以重新產生、且沒有任何引用的項目。

| 項目 | 規模 | 理由 | 依賴關係 | 風險 |
| --- | --- | --- | --- | --- |
| `__pycache__/`（48 個）、`.pytest_cache/`、`.ruff_cache/` | 約 2 MB | 執行時自動產生；已在 `.gitignore` | 無 | 無 |
| `S3_60DA5A12_DIFF_REVIEW/` 資料夾 | 485 MB | 打包的中間資料夾；同目錄的 zip 內容完全相同 | 無 | 無（保留 zip 即可） |
| `S3_MVP_V1_FINAL_INDEPENDENT_REVIEW/` 資料夾 | 228 MB | 第一輪資料包的解壓縮資料夾；zip 保留相同內容 | 無 | 無（保留 zip 即可） |
| `src/financial_analysis_agent/tools/graphify-out/cache/`（已追蹤，17 個檔案） | 小 | Graphify 工具快取，可以重新產生 | 只有 `docs/roadmap.md` 提到 Graphify | 低；`GRAPH_REPORT.md`、`graph.json` 建議移到 `docs/` 保留，2026-12-02 盤點把它列為需要人工確認 |
| scratchpad 的驗證環境（不在 repo 內） | — | 本次乾淨環境驗證用 | 無 | 無 |

**不列為刪除的項目**：`unp-orcl-offline-preflight/` 的 `front-half/`、`front-half-bc55/` 副本，以及 PEP 診斷副本等重複內容。原因：
- Git 只儲存一份，刪除副本不會縮小 repo。
- `run_front_half.py` 等腳本以固定路徑讀取這些副本。

## 7. 適合公開至 GitHub Portfolio 的檔案

建議另開一個公開 repo，從本 repo 選取以下內容。

| 類別 | 檔案 | 理由 | 注意事項 |
| --- | --- | --- | --- |
| 程式 | 正式 runtime（重構後為 `src/`、`scripts/` 的 S3 模組與 `scripts/s3_components/`）、`pyproject.toml`、`.env.example` | 展示架構與實作 | 先完成重構，避免公開 repo 帶著實驗目錄與家目錄路徑 |
| 測試與 CI | `tests/`（排除需要保存資料的 35 項，或加上跳過標記）、最小的 SEC fixture、離線 CI workflow | 證明可以重現 | fixture 只放測試需要的財報 |
| 成果 | `mvp-v1-deliverables/` 01–09 | 有分子、分母與限制的 benchmark | 保留 Held-out 失敗紀錄、Regression Case、Final Composite Evaluation、覆核揭露 |
| 設計文件 | 架構、Web UI 介面、精選的 Bad cases 與 Golden case、S1→S3 演進摘要 | 面試可以說明技術決策 | 公開前核對內容是否過時 |
| 精選實驗 | 3–5 個代表性實驗的 `RESULTS` 文件，例如語意覆核實驗、BC-61 會計口徑、檢索消融 | 展示實驗方法：先鎖定 Golden、預先登記、揭露負面結果 | 只放結果文件，不放原始模型輸出 |
| 精選 Notebook | 5–8 個代表性 notebook | 展示學習過程 | 清除輸出中的金鑰或個人路徑（目前掃描沒有發現金鑰） |
| **不公開** | 保存資料、模型原始回應、帳本、覆核資料包、`.env`、完整的實驗資料夾 | 體積大、價值主要在內部證據 | — |

**需要您確認的事項**
1. 第 6 節可以刪除的項目：是否刪除兩個資料夾（保留 zip）和本機快取？
2. `graphify-out/` 的處理方式。
3. `scripts/run01.txt` 的用途。
4. 第 5 節的私有保存位置（Azure Blob 或其他）。
5. 第 7 節的公開範圍，以及 `AGENTS.md`、`CLAUDE.md` 是否公開。
