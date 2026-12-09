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
- **發版候選 `382dd147`（BC-63＋最小重構）尚未經獨立覆核**，差異覆核資料包見 [review-package-382dd147](../review-package-382dd147/README-REVIEW.zh-TW.md)。
