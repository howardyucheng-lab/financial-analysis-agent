# 06｜Human Review Record

| 日期 | 項目 | 決定 | 紀錄 |
| --- | --- | --- | --- |
| 2026-12-09 | ac22c780 人工評分 | 14 題逐題評分 | [human-scores.json](../experiments/three-company-bc56-e2e/human-scores.json) |
| 2026-12-09 | SHW、VZ Held-out 判準 | 核准並凍結 | [approval.json](../experiments/held-out-shw-vz/approval.json) |
| 2026-12-09 | 淨利類不作答 | 三題改評 N/A | [SCORING-CHANGELOG](../experiments/scoring-framework/SCORING-CHANGELOG.zh-TW.md) |
| 2026-12-09 | runtime `bb9bd377` 凍結與付費 E2E | 核准執行 | [candidate-fingerprint.json](../experiments/final-e2e/candidate-fingerprint.json) |
| 2026-12-09 | Exit Criteria 第 5 條 | 先接受 BC-61（Held-out 錯誤授權 1 次，已記錄、不修正）為已處理 | `a2dad86` |
| 2026-12-09 | Exit Criteria 第 5 條 | **撤回上一項決定**：BC-61 不視為已處理，列為凍結前必要修正。VZ 原始 Held-out 結果保留，修正後的 VZ 列為 Regression Case | [BC-61 方案](../experiments/bc61-accounting-basis/PROPOSAL.zh-TW.md) |
| 2026-12-09 | 最終評分核准包 | A、B 原則同意；VZ Q_NET_001 改評 ✗；C 同意；D1 選甲 | [HUMAN-APPROVAL](../experiments/scoring-framework/HUMAN-APPROVAL.zh-TW.md)、[approved-scores.json](../experiments/scoring-framework/approved-scores.json) |
| 2026-12-09 | BC-61 方案 | 核准；D-a 選甲；D-b 正確拒答、不計入覆蓋率；五家 E2E 上限 USD 0.30 | [BC61-APPROVAL](../experiments/scoring-framework/BC61-APPROVAL.zh-TW.md) |
| 2026-12-09 | E1（BC-62） | 判為錯誤授權（方法論 v1.2），`1c7a5f6b` Development 錯誤授權計 1 | [BC61-APPROVAL](../experiments/scoring-framework/BC61-APPROVAL.zh-TW.md) |
| 2026-12-09 | BC-62 方案 A | 核准；只重跑 MDLZ | [BC-62 方案](../experiments/bc62-metric-alignment/PROPOSAL.zh-TW.md) |
| 2026-12-09 | MDLZ 第 2 次 E2E | 核准，單次預留上限 USD 0.60；第 1 次中止紀錄保留 | [candidate-fingerprint.json](../experiments/bc62-mdlz-e2e-attempt2/candidate-fingerprint.json) |
| 2026-12-09 | 最終評分（`mvp-final-scores.json`）與 E3 | 核准：29/29、7/7、錯誤授權 0、✓3 △2；接受 Final Composite Evaluation；Organic Net Revenue 未標示非 GAAP 選甲（揭露限制，不改分）；E3 核准並保留 p0349 錯誤授權 | [覆核表](../experiments/scoring-framework/FINAL-REVIEW-SHEET.zh-TW.md)、[mvp-final-approval.json](../experiments/scoring-framework/mvp-final-approval.json) |
| 2026-12-09 | 獨立覆核後續 | BC-61、BC-62 的純 Python 修正暫緩，先做 Sol 語意覆核實驗；BC-57 依 Python 方案修正 | [評估](../experiments/independent-review-followup/ASSESSMENT.zh-TW.md) |
| 2026-12-09 | Sol 語意覆核實驗 | 核准（USD 1.50 上限、獨立帳本）；S05 改判拒絕；Golden 在執行前鎖定 | [實驗結果](../experiments/semantic-adjudication-pilot/RESULTS.zh-TW.md) |
| 2026-12-09 | B1 架構整合與 BC-57 修正 | 核准：沿用既有 Sol prompt，不採用 B2；F1、F3 交由 Sol；F3b 直接拒絕；Sol 不得推翻確定性否決 | [整合結果](../experiments/b1-integration/RESULTS.zh-TW.md) |
| 2026-12-09 | MDLZ 營收題 E2E 與凍結 | 核准單次 E2E（上限 USD 0.30），通過後凍結 `60da5a12`。E2E 完成、錯誤授權 0、USD 0.0108、新路由未觸發 | [E2E 結果](../experiments/b1-mdlz-revenue-e2e/RESULTS.zh-TW.md)、[freeze.json](../experiments/b1-integration/freeze.json) |
| 2026-12-10 | `60da5a12` 差異覆核結果 | 有條件通過，沒有阻擋項。收尾：修正語意實驗評分的跨平台行尾驗證；記錄覆核環境限制；保留既有 benchmark、Held-out 與版本對應限制 | [差異覆核資料包](../review-package-60da5a12/README-REVIEW.zh-TW.md) |
| 2026-12-10 | BC-63 與最小重構 | 先修正 BC-63；核准最小重構：正式程式改由 `scripts/s3_components/` 提供，不再依賴實驗目錄與家目錄，不改業務邏輯、Prompt、模型路由與檢索策略。發版候選 runtime 為 `382dd147`，發版前需再次確認 | [方案](../release-v1/REFACTOR-PROPOSAL.zh-TW.md)、[驗收結果](../experiments/s3-components-refactor/RESULTS.zh-TW.md) |
| 2026-12-10 | **正式發版核准** | 第三輪差異覆核（有條件通過）的收尾完成後核准發版：凍結 runtime `382dd147`、`s3/bc53-freeze` 快進合併至 main、建立 annotated tag `s3-mvp-v1`。保留獨立覆核的驗證限制：完整回歸、重播與保存輸出等價只有開發者實測，不屬於獨立驗證；本次發版不代表已完成 Linux CI 驗收。不修改核心邏輯、不新增實驗、不呼叫付費 API、不刪除歷史檔案 | [freeze.json](../experiments/s3-components-refactor/freeze.json)、[Release Summary](../release-v1/RELEASE-SUMMARY.zh-TW.md) |

## 獨立覆核

- **第一輪（HEAD `12d889f`，離線，ChatGPT）**：結論為「不是無條件通過」。
  - BC-57、BC-61、BC-62 各有反例，Claude 全部重現成立；保存輸出中都沒有實際發生。
  - BC-58 與凍結檢查通過。
  - 覆核環境缺少依賴，無法自行重跑 pytest。
  - 處理方式：B1 架構與 BC-57 修正，凍結為 `60da5a12`（[評估](../experiments/independent-review-followup/ASSESSMENT.zh-TW.md)）。
- **第二輪：`60da5a12` 差異覆核（2026-12-10，離線）**：結論為**有條件通過**，核心程式沒有新的阻擋項。
  - 範圍只限上一輪之後新增或修改的內容（[資料包說明](../review-package-60da5a12/README-REVIEW.zh-TW.md)），沒有重新審查整體架構。
  - 已核對：資料包完整性、runtime 指紋、6 個 runtime 檔案的差異、MDLZ 營收題 E2E 的保存結果、語意實驗重新計分、交付文件檢查。
  - **覆核環境的限制**：缺少 `langchain_openai`、`langgraph`、`openai` 等依賴，只成功執行部分測試（41 項通過）。**完整 330 項測試與歷史重播都還沒有獨立重現**；目前只有 Claude 在乾淨環境中的實測（330 通過、重播 0 筆改變）。
  - 條件一：語意實驗的 `score.py` 以 Windows 行尾鎖定 Golden 雜湊，在 LF 的 checkout 會驗證失敗。已改為先統一成 CRLF 再計算雜湊；Golden 標籤、鎖定檔、歷史評分與 runtime 都沒有修改。竄改 Golden 時仍會驗證失敗。
  - 評分本身（01–05、08、09）沒有被重新獨立評分，維持 Human-approved。
- **第三輪：`382dd147` 差異覆核（2026-12-10，離線，覆核 HEAD `f7c3e23`，Linux、Python 3.13.5）**：結論為**有條件通過**，核心程式沒有新的阻擋項，不需要重新開發分析邏輯。範圍只限 BC-63 與最小重構（[資料包說明](../review-package-382dd147/README-REVIEW.zh-TW.md)）。
  - **獨立驗證通過**（覆核者在自己的環境實際執行）：
    - 資料包 MANIFEST 908 筆 SHA-256 全部相符。
    - 從 bundle 獨立 clone：`fingerprint.py --check` 通過（71 個檔案，`382dd147be40`）；`derive.py --check` 通過（8 個模組與題庫，含 AST 比對）。
    - BC-63 的差異只有新增 `InvalidOperation` import；3 項新測試獨立執行 3/3 通過（未重跑「修正前會失敗」的負向驗證）。
    - `run_s3_mvp.py` 的匯入方式、`FINAL` 組成與題庫讀取方式的差異符合方案；`run_s3_one_click.py` 移除家目錄後備。靜態掃描指紋內 Python 的直接本地匯入，沒有發現未列入指紋的目標（不等於證明了所有動態依賴）。
    - 舊批次入口 `run_s3_full_selected_batch.main()` 的家目錄路徑受 `__main__` 保護，`evaluator_schema.py` 只匯入三個符號；不要求修改這個歷史入口。
    - 語意實驗重新計分：相同（48 次呼叫、歷史成本 USD 0.2673258、B1／B2 每輪 15/15），沒有新的模型呼叫。
    - `build.py --check`：9 個檔案、116 個數字、29 條主張（這是產物一致性，不是獨立的語意評分）。
    - `331364b..HEAD` 沒有變動評分框架、Held-out、最終 E2E、歷史凍結紀錄或 Benchmark 檔案；既有測試的差異沒有刪改任何斷言。
  - **只有開發者（Claude）的實測結果**，覆核者沒有獨立重跑：
    - 完整回歸 340/340（`regression.xml` 是實作者的紀錄）。
    - 138 筆歷史重播 0 筆改變。
    - LangGraph 保存輸出等價測試（SBUX、PEP、KO 共 5 組）與保存財報上的新舊解析器比對。
    - 只含 `src/`、`scripts/` 的副本可以匯入三個入口。
    - Windows 乾淨環境 CI（換家目錄）：293 通過、47 跳過、0 失敗；lint 通過。
  - **因環境依賴限制未能獨立重現**：
    - 覆核環境的套件索引沒有提供 `requirements-ci.txt` 指定的版本，安裝失敗，缺少 `langchain_openai`、`langgraph` 等依賴。
    - 沒有保存資料、換家目錄的部分 pytest：244 通過、33 跳過、2 失敗（缺 `langchain_openai`）、9 個收集錯誤（缺依賴）。這些失敗來自依賴缺少，不是程式缺陷，但**這不是 Linux CI 驗收**。
    - 有保存資料的完整執行逾時，沒有完成。
  - 條件（P2）：CI 提案的 `actions/checkout` 預設淺層 checkout，`fingerprint.py --check` 需要讀取凍結提交 `331364b`，會以 git exit 128 失敗。覆核者以 `git clone --depth 1` 重現，Claude 也在本機重現。已在 [ci.yml.proposed](../release-v1/ci.yml.proposed) 加上 `fetch-depth: 0`；runtime 沒有修改。
  - 文件確認：`PROJECT-IMPACT-REPORT.zh-TW.md` 刪除的附錄 B、C（14 行）是專案開發者在工作樹中的修改。Claude 列出刪除內容後，開發者回覆「提交刪除」，提交為 `f6a652a`。
  - **正式 CI 啟用時，必須實際確認 Windows 與 Linux Runner 都通過**，才能宣稱 CI 驗收完成。
