# S3 runtime `60da5a12`｜差異覆核資料包

給獨立覆核者。本次只覆核**上一輪獨立覆核之後新增或修改的內容**，不重新審查整體架構。

- 覆核時**不需要 API key**，也**不呼叫任何付費 API**。請不要重新執行 E2E 或實驗。所有結論都能用保存的輸出離線核對。
- 安裝套件需要網路（PyPI）；也可以在另一台機器預先 `pip download`。
- 覆核範圍：分支 `s3/bc53-freeze`，`12d889f..HEAD`。`12d889f` 是上一輪覆核資料包的 HEAD。實際的 HEAD 寫在 `PACKAGE-INFO.txt`。
- 覆核對象：runtime `60da5a12f7f534aa136e7280cc7840e3f7115d58cc46eabb5ad36508a4cf4375`。它取代 `da2f8ed9`（凍結提交 `1ef25b0`）。
- 覆核結果請寫在 `docs/S3-simplified-mvp/mvp-v1-deliverables/06-HUMAN-REVIEW-RECORD.zh-TW.md` 的「獨立覆核」段落，或另附文件。

## 0. 本輪改了什麼

上一輪覆核提出三個反例，本輪針對這三個反例修正：
- **R1**：同一段同時寫歸母淨利和不分口徑的淨利。
- **R4**：引文寫出題目指標，但引言講的是另一個指標。
- **R5**：NCI 只出現在損益表。

修正前先做了一次小型語意覆核實驗，確定架構（B1）後才整合。整合方式如下：

| 情況 | 處理 |
| --- | --- |
| **F3**：引文寫出題目指標，但引言講的是另一個指標（R4） | Python 偵測後送 Sol。Sol 確認才保留 |
| **F1**：歸母淨利與不分口徑淨利同段，且損益表不是 `no_nci`（R1） | Python 偵測後送 Sol。Sol 確認才保留 |
| **F3b**：引言同時點名兩個指標，段落本身沒寫出題目指標 | Python 直接拒絕（`ambiguous_financial_metric`），不送 Sol |
| Sol 失敗、沒有判斷、basis 不符或為 unknown | 保守拒絕（`semantic_review_unconfirmed`） |
| 既有的確定性否決（指標、口徑、期間、範圍、OCF 方向） | Sol **不能**推翻 |
| **BC-57**：損益表口徑為 `nci_present`（R5） | 拒用 NetIncomeLoss fallback；損益表口徑改在對帳前讀取 |

完整說明見 `E/b1-integration/RESULTS.zh-TW.md`（`E` = `docs/S3-simplified-mvp/experiments`）。

## 1. 資料包內容

| 路徑 | 內容 |
| --- | --- |
| `s3-60da5a12.bundle` | Git bundle，含 `main` 與 `s3/bc53-freeze` 的完整歷史 |
| `diff/runtime-da2f8ed9-to-60da5a12.diff` | 6 個 runtime 檔案的程式差異（`1ef25b0..HEAD -- scripts`） |
| `diff/tests.diff` | 測試差異：新增 `test_s3_semantic_review_b1.py`、修改 BC-57 與 BC-62 測試 |
| `diff/deliverables-06-07.diff` | 交付文件 06、07 的差異 |
| `diff/commits.txt`、`diff/stat.txt` | 範圍內的提交清單與檔案統計 |
| `saved-data/` | 版本控制以外的保存資料，依 repo 內原路徑排列：各次 E2E 的 `live-*` 目錄（10-K 原檔、逐題輸出）、語意實驗的 `raw/` 模型回應、兩本執行帳本（`.sqlite`） |
| `requirements-lock.txt` | 開發環境的套件版本（Python 3.13） |
| `tools/verify_runtime.py` | 核對 runtime 指紋、與 `da2f8ed9` 的差異檔案集合、凍結紀錄 |
| `tools/verify_e2e.py` | 核對 MDLZ 營收題 E2E 的帳本、成本、授權、引文與數字 |
| `tools/same_json.py` | 比較重新產生的 JSON 與已提交版本（忽略格式與行尾） |
| `MANIFEST.sha256` | 資料包內每個檔案的 SHA-256 |

## 2. 環境準備

```powershell
git clone -b s3/bc53-freeze s3-60da5a12.bundle s3-review
Copy-Item -Recurse -Force saved-data\* s3-review\
cd s3-review
py -3.13 -m venv .venv
.venv\Scripts\python -m pip install -r ..\requirements-lock.txt
.venv\Scripts\python -m pip install -e . --no-deps
```

- 不需要 `.env`。測試、重播、評分與驗證工具都不讀 API key，也不連網。
- 以下指令都在 `s3-review` 根目錄執行；`<pkg>` 代表資料包資料夾。
- Windows 主控台若出現編碼錯誤，請先設定 `$env:PYTHONIOENCODING="utf-8"`。

## 3. 離線驗證步驟

| # | 指令 | 預期結果 |
| --- | --- | --- |
| 1 | `.venv\Scripts\python -m pytest` | **330 passed**（約 10–15 分鐘）。`pyproject.toml` 已設定 `-q`，請勿再加 `-q`，否則不會印出摘要行 |
| 2 | `.venv\Scripts\python -m pytest tests\test_s3_semantic_review_b1.py tests\test_s3_reconciliation_bc57.py tests\test_s3_metric_alignment_bc62.py tests\test_s3_accounting_basis_bc61.py` | 本輪相關測試全部通過（數秒） |
| 3 | `.venv\Scripts\python <pkg>\tools\verify_runtime.py` | `tree ok 60da5a12f7f5`；70 個檔案相符（`matched as` 會顯示依原始位元組、CRLF 或 LF 形式相符的檔案數，視 checkout 的行尾設定而定）；與 `da2f8ed9` 相比檔案集合相同、只改 6 個檔案；凍結紀錄相符；最後一行 `ALL OK`。`tests/test_s3_reconciliation_bc57.py` 在實作者的工作目錄是混合行尾，checkout 無法重現其位元組，工具會改為核對它與指紋提交 `f50ff87` 的內容相同，並在該行註明 |
| 4 | `.venv\Scripts\python docs\S3-simplified-mvp\experiments\b1-integration\replay.py`，接著 `.venv\Scripts\python <pkg>\tools\same_json.py docs/S3-simplified-mvp/experiments/b1-integration/replay.json` | 見下方說明 |
| 5 | `.venv\Scripts\python docs\S3-simplified-mvp\experiments\semantic-adjudication-pilot\score.py`，接著 `.venv\Scripts\python <pkg>\tools\same_json.py docs/S3-simplified-mvp/experiments/semantic-adjudication-pilot/results.json` | `SAME`：由保存的 48 筆模型回應重新計分，結果與已提交版本相同 |
| 6 | `.venv\Scripts\python <pkg>\tools\verify_e2e.py` | 全部 `ok`，最後一行 `ALL OK` |
| 7 | `.venv\Scripts\python docs\S3-simplified-mvp\mvp-v1-deliverables\build.py --check` | `checked 9 files; 116 metrics; 29 claims` |

**步驟 4 的說明**
- 重播會掃描所有保存的題目紀錄。凍結後才產生的 MDLZ 營收題 E2E 輸出（`b1-mdlz-revenue-e2e/live-MDLZ/Q_REV_001.json`）也會被納入，所以重新產生的 `replay.json` 會比已提交版本多 1 筆紀錄。`same_json.py` 因此會顯示 `DIFFERENT`。
- 打包前在乾淨環境實測的主控台輸出（已提交版本為 137 筆紀錄、74 筆授權項目、89 筆 Mini 紀錄）：
  ```
  138 records; 77 scope entries; 2 without filing
  metric checked 5 changed []
  basis checked 2 changed []
  expansion {'module_identical_to_freeze': True, 'replay_identical_to_committed_bc58': True, 'questions_with_expansion': 5}
  reconciliation 10 filings; changed [] fallback [('bc61-final-e2e/live-UNP', 'unknown'), ('s3-prompt-regression/one-click-live', 'unknown')]
  routing mini records 90 new Sol calls [] already Sol []
  ```
- 需要核對的是：各重播的 `changed` 都是空的，Sol 路由的新增呼叫是空的。多出的 1 筆紀錄、3 筆授權項目、1 筆 Mini 紀錄都來自那次 E2E。
- 步驟 4、5 會覆寫 repo 內已提交的檔案；核對後可用 `git checkout -- .` 還原。

## 4. 覆核檢查清單

| # | 檢查項目 | 位置 |
| --- | --- | --- |
| C1 | 三個反例都已處理：R4 → F3、R1 → F1、R5 → BC-57 | 測試 `test_f3_question_metric_named_under_other_lead_in_needs_semantic_review`、`test_f1_parent_with_unqualified_net_income_needs_semantic_review`、`test_reviewer_counterexample_nci_only_in_income_statement_is_refused` |
| C2 | **Sol 不能推翻確定性否決**：Sol 只能恢復 F1／F3 檢查前的角色，之後的否決照常生效 | `scripts/run_s3_mvp.py` 的 `semantic_gate` 與 `question_authorization`；測試 `test_sol_cannot_override_deterministic_metric_veto`、`..._basis_veto` |
| C3 | Sol 確認的條件夠嚴格：support 為 direct／partial、期間相符、basis 等於 Sol 自己的目標口徑且不是 unknown | `semantic_gate`；測試 `test_trigger_without_sol_confirmation_is_rejected`、`test_f1_without_sol_confirmation_is_rejected` |
| C4 | Sol 失敗時保守拒絕，整題 unresolved | 測試 `test_sol_failure_rejects_conservatively` |
| C5 | 原本就走 Sol 的題目沿用同一次呼叫；沒有觸發時不多呼叫 | `scripts/s3_workflow/routing.py` 的 `needs_sol`；測試 `test_existing_sol_route_is_reused_not_duplicated`、`test_no_trigger_no_extra_sol_call`、`test_graph_router_sends_semantic_risk_to_sol` |
| C6 | F3b 直接拒絕；調整後指標（如 Adjusted Operating Income）不構成歧義 | `scripts/s3_metric_alignment.py` 的 `metric_check`；測試 `test_f3b_...`、`test_adjusted_variant_...`、`test_multi_metric_lead_in_keeps_...` |
| C7 | BC-57：損益表口徑在對帳前讀取；`nci_present` 拒用 fallback；理由只寫實際檢查到的內容 | `scripts/s3_reconciliation.py`、`run_s3_mvp.py` 的 `company_validation`；`tests/test_s3_reconciliation_bc57.py` 新增 4 項 |
| C8 | 既有測試的修改都屬於已核准的行為變更，沒有藉改測試放寬條件 | `diff/tests.diff`：BC-62 多指標引言測試、BC-62 重播輔助函式、BC-57 理由字串 |
| C9 | 歷史重播：保存的 E2E 輸出在新 runtime 下授權、對帳數字、路由都沒有改變 | 步驟 4；`E/b1-integration/RESULTS.zh-TW.md` 第 4 節 |
| C10 | 語意實驗：Golden 在呼叫模型前鎖定；評分可重現 | 提交順序 `ecfde5d`（鎖定）→ `010fe8b`（runner）→ `b8d92df`（結果）；`golden-lock.json`；步驟 5 |
| C11 | MDLZ 營收題 E2E：核准與 runner 在執行前提交；成本在上限內；數字與引文正確；新路由沒有觸發，也沒有重跑 | 步驟 6；`E/b1-mdlz-revenue-e2e/RESULTS.zh-TW.md` |
| C12 | 歷史評分、Held-out 結果、版本對應與已知限制都保留，沒有被改寫 | `diff/stat.txt`：`scoring-framework/`、`final-e2e/`、`held-out-shw-vz/` 沒有變動；`diff/deliverables-06-07.diff` 只新增列 |

**請特別留意**
- 實驗與正式整合有一處差異（已揭露）：實驗中 R01、R03、R06 也送給 Sol；正式整合時它們屬於既有的確定性否決，直接拒絕。兩者結果相同。
- 新路由**沒有真實模型觸發的端到端證據**：只有 stub 測試與 48 次 Sol 實驗。這項限制保留在 07。
- 最終評分的 E2E 證據仍來自 `da2f8ed9`（MDLZ）與 `1c7a5f6b`（其他四家）；`60da5a12` 只以離線重播證明那些輸出不變。

## 5. 版本對應

| Runtime | 凍結提交 | 用途 |
| --- | --- | --- |
| `bb9bd377` | `b381786` | Held-out 正式結果（保留，不改寫） |
| `1c7a5f6b` | `e33cb5d` | Final Composite Evaluation 中 UNP、ORCL、SHW、VZ 的輸出 |
| `da2f8ed9` | `1ef25b0` | Final Composite Evaluation 中 MDLZ 的輸出 |
| `60da5a12` | `331364b`（`E/b1-integration/freeze.json`） | 發版凍結的程式；本次覆核對象 |

## 6. 覆核結論建議格式

- **通過**：C1–C12 沒有阻擋項，可以合併 main 並建立 `s3-mvp-v1` tag。
- **有條件通過**：列出非阻擋的問題，記入 07。
- **不通過**：列出阻擋項與可重現的反例（輸入、預期、實際）。

覆核者發現的問題、使用的環境，以及未能執行的步驟，請一併記錄。
