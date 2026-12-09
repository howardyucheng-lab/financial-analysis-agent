# S3 MVP v1｜正式 runtime 脫離實驗目錄：最小重構方案（待核准）

2026-12-10，Claude 整理。**只是方案，尚未搬移任何模組。** 範圍只調整程式組織與依賴方向，不改變業務邏輯、Prompt、模型路由或檢索策略。

## 0. 結論

- **可以在產品化前完成，屬於低風險的最小重構**。預估約 1 個工作天，包含驗收。
- 正式程式實際用到的是 7 個模組中少數、邊界清楚的部分：
  - 3 個解析與組裝模組。
  - 1 組路由規則。
  - 2 組 Prompt 與 Schema。
  - 1 段最終回答規則文字。
- 這些部分之間沒有複雜耦合，不需要重新設計架構。
- **這次分析發現一個部署阻擋問題，讓重構從「整潔」變成「必要」**：
  - `stage6c-semantic-review/run.py` 在載入時執行 `sys.path.insert(Path.home()/"Desktop/financial-analysis-agent/...")`，再 `from replay import guard`。
  - 只要不在這台電腦、這個路徑上執行，正式程式在載入時就會失敗：`ModuleNotFoundError: No module named 'replay'`。
  - 實測：在乾淨的 repo 中把家目錄指到別處，**7 個測試檔在收集階段就出錯，整個 pytest 中斷**。
  - 第二輪覆核環境只跑通 41 項測試，很可能就是這個原因。
  - 之前的「乾淨環境」實測會通過，是因為家目錄仍指向原本的 repo。這是我先前驗證的盲點。
  - 影響：Docker 容器、GitHub Actions runner、Azure 上都無法執行。被匯入的 `stage6c-source-basis-replay/replay.py` **不在 runtime 指紋內**，所以指紋也沒有完整涵蓋實際執行的程式。

## 1. 七個模組的現況

正式程式在 `scripts/run_s3_mvp.py` 第 41–64 行，以 `importlib` 依檔案路徑載入這些模組。

| # | 位置（`experiments/` 下） | 行數 | 載入名稱 | 正式程式實際用到的部分 | 功能 | 上游依賴 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `stage7-costco-holdout/prototype.py` | 512 | `structured` | `QUESTIONS`、`evaluate`、`find_statements`、`normalized`、`read_contexts`、`run_company`、`table_rows` | iXBRL 解析：找出三大報表、讀取 context、逐列驗證數值 | `bs4`、`financial_analysis_agent.ingestion.filing_tables` |
| 2 | `s3-stage6c-integration/stage6c_adapter.py` | 114 | `adapter` | `adapt`、`numeric_summary` | 把驗證過的數值組成財務摘要 | `financial_analysis_agent.agent.experiments.s3_summary`（在 `src/`，已在指紋內）；以 `sys.path`（相對路徑 `parents[1]`）匯入 #3 的 `merge` |
| 3 | `s3-stage6b-cross-company/stage6b_prototype.py` | 342 | （由 #2 匯入） | `merge` | 合併表格列與排序後的證據 | `bs4`、`filing_tables` |
| 4 | `stage6c-router-holdout/frozen.py` | 66 | `router` | `flags`、`objective` | T1／T2／T3 路由旗標，決定是否送 Sol | 無；第 4 行有未使用的 `Path.home()` 變數 |
| 5 | `stage6c-model-ab/run.py` | 124 | `span` | `PROMPT`、`Link`、`PassageReview`、`RequirementEvaluation`、`unique_object`、`create_model`、`ConfigDict` | Mini 證據評估的 Prompt 與結構化輸出 Schema | 第 16–19 行以 `Path.home()` 路徑匯入 `scripts/run_s3_full_selected_batch.py`；目前能運作，只是因為 `run_s3_mvp` 已經先把 `scripts/` 加入路徑 |
| 6 | `stage6c-semantic-review/run.py` | 87 | `semantic` | `Review`、`Claim`、`prompt` | Sol 語意覆核的 Prompt 與 Schema | **第 9–12 行以 `Path.home()` 路徑匯入 `stage6c-source-basis-replay/replay.py` 的 `guard`。正式程式不使用 `guard`（只有實驗的 `main()` 用到），卻因此無法在其他機器載入** |
| 7 | `stage6c-final-output-refinement/run.py` | 91 | （不執行） | `rules` 字串 | 最終回答規則，以 AST 讀出字串後接進 `FINAL` prompt | 不執行；檔案本身也有 `Path.home()`，但不會被執行 |

**其他相關事項**
- 題庫 `docs/S3-simplified-mvp/question-bank-s3-draft.json` 由 `run_s3_mvp.py` 第 898、922 行讀取。它在指紋內，不在 `experiments/` 下，但也屬於 docs。
- `run_s3_mvp.py` 第 41–42 行和 `run_s3_one_click.py` 第 14–15 行：repo 內找不到 `docs/S3-simplified-mvp` 時，會改用 `Path.home()/"Desktop/financial-analysis-agent"`。

**下游（誰會載入這些檔案）**

| 使用者 | 數量 | 重構後 |
| --- | --- | --- |
| 正式 runtime：`run_s3_mvp.py` | 1 | 改為匯入正式模組 |
| 測試：以檔案路徑載入 #1 | 8 個測試檔（interest_expense_scope、ko_interest、bc61、bc57、current_subtotal、equivalent_concepts、split_cash_flow、toc_section_paths），另加新的 `test_s3_debt_bc63.py` | 改為匯入正式模組 |
| 舊版快照：`scripts/*_before_*.py`、`run_s3_mvp_v1.py` | 6 | **不改**，保留歷史原貌 |
| 歷史實驗與重播 | 約 40 個實驗腳本 | **不改**，原始模組留在原位 |
| Notebook | 0 | 不受影響 |

## 2. 方案：新增 `scripts/s3_components/` 套件

選擇放在 `scripts/` 而不是 `src/` 的原因：
- 正式程式目前分散在 `src/`（38 個檔案）與 `scripts/`（23 個檔案）。
- #5 依賴 `scripts/run_s3_full_selected_batch.py`；放進 `src/` 會讓套件反向依賴 scripts。
- `scripts/s3_workflow/` 已經是同樣形式的套件。
- 全面整併到 `src/` 留給 v1.1。

| 新檔案 | 來源 | 內容 |
| --- | --- | --- |
| `s3_components/verified_rows.py` | #1 | 逐字複製，只拿掉 `main()` 與 argparse 實驗入口 |
| `s3_components/table_merge.py` | #3 | 逐字複製，只拿掉 `main()` |
| `s3_components/numeric_assembly.py` | #2 | 逐字複製；`sys.path` 匯入改為 `from .table_merge import merge`；拿掉 `main()` |
| `s3_components/routing_rules.py` | #4 | 逐字複製 `flags`、`objective` 與規則表；拿掉未使用的 `Path.home()` 與 `main()` |
| `s3_components/evaluator_schema.py` | #5 | 逐字複製 `PROMPT` 與 Schema 定義；改成一般的 `from run_s3_full_selected_batch import ...`；拿掉呼叫 API 的實驗 `main()` |
| `s3_components/semantic_review.py` | #6 | 逐字複製 `Claim`、`Review`、`prompt`；拿掉 `replay.guard` 匯入與呼叫 API 的實驗 `main()` |
| `s3_components/final_rules.py` | #7 | `RULES = <與原檔相同的字串>` |
| `s3_components/data/question-bank-s3-draft.json` | 題庫 | 位元組相同的複本，正式程式改讀這份；docs 中的原檔保留 |

**需要修改的地方**

| 檔案 | 修改 |
| --- | --- |
| `scripts/run_s3_mvp.py` | 第 41–64 行：拿掉 `Path.home()` 後備與 `module()`、`literal()` 載入，改為 `from s3_components import ...`，`FINAL` 改用 `final_rules.RULES`。第 898、922 行改讀套件內題庫。變數名稱（`structured`、`adapter`、`router`、`span`、`semantic`）不變，其餘程式碼不動 |
| `scripts/run_s3_one_click.py` | 第 14–15 行：拿掉 `Path.home()` 後備 |
| 8 個測試檔與 `test_s3_debt_bc63.py` | 改為匯入 `s3_components.verified_rows` |
| `b1-integration/fingerprint.py` 的檔案清單 | 移除 7 個實驗檔，加入 8 個新檔 → 新的 runtime 指紋 |
| CI 方案 | 加入「換一個家目錄」的可攜性測試 |
| 設定 | `pyproject.toml`、`.env`、模型、Prompt 都不變 |

**新增的等價測試**（重構的主要防線）
1. 新舊模組的 Prompt、規則字串、題庫逐字相同；Pydantic Schema 的 JSON Schema 完全相同。
2. 對所有保存的財報，`verified_rows` 與原 `prototype.py` 的 `find_statements`、`read_contexts`、`evaluate`、`run_company` 輸出完全相同；`numeric_assembly` 也做同樣比較。
3. 路由規則對 90 筆保存的 Mini 紀錄算出相同的旗標。
4. **可攜性**：把家目錄設到別處、刪除 `docs/` 後，`import run_s3_mvp` 和完整的離線測試仍然通過。

## 3. 對歷史資料與環境的影響

| 項目 | 影響 |
| --- | --- |
| 歷史 Notebook | 無；沒有任何 Notebook 引用這 7 個模組 |
| 實驗重播 | 無；原始模組保留在原位，歷史重播照舊載入原檔。`b1-integration/replay.py` 載入 `run_s3_mvp`，重構後會改用新模組，可用來驗證等價 |
| Benchmark 與評分 | 無；評分檔、Held-out 結果、歷史指紋都不改。新指紋另外記錄，並註明與 `60da5a12` 只差程式位置、BC-63 修正與載入方式 |
| 舊版快照 | 無；6 個 `*_before_*` 腳本仍載入實驗原檔，在這台電腦上照舊可以執行 |
| 部署環境 | 改善：映像檔只需要 `src/`、`scripts/`、`pyproject.toml`，不需要 83 MB 的 `docs/`，也不依賴家目錄 |

## 4. 時間、風險與效益

**預估時間**

| 工作 | 時間 |
| --- | --- |
| 實作：複製模組、改匯入、改測試 | 2–3 小時 |
| 等價測試與可攜性測試 | 2–3 小時 |
| 驗收：完整回歸、歷史重播、新指紋、差異覆核資料包 | 3–4 小時 |
| **合計** | **約 1 個工作天** |

**風險與對策**

| 風險 | 對策 |
| --- | --- |
| 複製時遺漏或改到內容 | 逐字複製，只刪除實驗入口；以 AST 比較確認保留的函式與原檔相同；做等價測試 |
| 模組載入順序或全域狀態不同，例如 `importlib` 給的模組名稱 | 保留相同的變數名稱；以 LangGraph 等價測試比較 SBUX、PEP、KO 的完整輸出；用保存紀錄重播 |
| 隱藏依賴沒找全 | 可攜性測試：換家目錄並刪除 `docs/` 後執行完整測試 |
| 新指紋與評分的版本關係變得更複雜 | 在 freeze 紀錄中列出新舊檔案的對應與雜湊 |

**實際效益**
- **Docker**：沒有這次重構就無法容器化，因為家目錄不同就無法載入。重構後映像檔可以只包含程式，不帶實驗資料。
- **CI／CD**：GitHub runner 的家目錄不同，目前提出的 CI 會在收集階段失敗。重構後才能在 Windows 與 Linux 上離線執行。
- **可重現性**：指紋涵蓋實際執行的全部程式；覆核者可以在任何機器重現 330 項測試。
- **未來的 Retrieval Strategy 開發**：效益有限，要說清楚。
  - 檢索流程本身寫在 `run_s3_mvp.py` 內，這次不會拆出來。
  - 好處只在 Prompt、Schema、路由規則有了明確的模組與名稱；調整檢索時，不必再去實驗資料夾找正式程式。
  - 真正把檢索策略模組化，屬於 v1.1 的 `src/` 整併。

## 5. 不建議的替代方案

| 方案 | 內容 | 不建議的原因 |
| --- | --- | --- |
| A：只修路徑 | 在 `run_s3_mvp.py` 載入前，把 `ROOT/experiments/stage6c-source-basis-replay` 加進 `sys.path`（1 行） | 可以解除載入失敗，但正式程式仍依賴實驗目錄，容器仍要帶上 `docs/`；指紋仍漏掉 `replay.py`，除非也把它加入指紋 |
| C：全面整併到 `src/` | `scripts/` 的 S3 模組與 7 個模組全部改成 `src/` 套件 | 會改到幾乎所有 import 與測試，屬於 v1.1 的範圍 |

## 6. 核准後的驗收（第三階段）

1. 完整回歸：330 項加上 BC-63 的 3 項，再加上新的等價測試。
2. 歷史重播：`b1-integration/replay.py` 的指標、口徑、BC-58、對帳、路由都是 0 筆改變；語意實驗重新計分結果相同。
3. 保存輸出等價：LangGraph 等價測試（SBUX、PEP、KO），以及所有保存財報的解析與組裝輸出完全相同。
4. 確認正式 runtime 不再引用 `docs/`：靜態掃描，加上換家目錄並刪除 `docs/` 的測試。
5. 乾淨環境 CI：依 `requirements-ci.txt` 在全新環境執行，預期離線通過、保存資料相關測試跳過。
6. 建立新指紋與 freeze 紀錄，保留 `bb9bd377`、`1c7a5f6b`、`da2f8ed9`、`60da5a12` 的版本與評分對應。
7. 差異覆核資料包與發版檢查清單。

**需要您核准的事項**：採用方案 B（`scripts/s3_components/`），並同意新的 runtime 指紋取代 `60da5a12` 作為發版版本。
