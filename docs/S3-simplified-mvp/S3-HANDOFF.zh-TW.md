# S3｜Codex 與 Claude 開發交接

更新日期 2026-12-09。S3 是 Human-in-the-loop 財務查核輔助工具。第一版涵蓋財務數值核對、異常訊號、自動選題、證據授權與報告。Guide Mode 與 Azure 部署排除在範圍外。共同規範見 [AGENTS.md](../../AGENTS.md)。

## 目前基準與驗收狀態

含 BC-53 的候選版已於 2026-12-09 經 Claude 兩輪唯讀覆核，並由專案開發者同意凍結。凍結範圍為離線驗證，尚未執行正式 E2E。凍結指紋為 runtime SHA-256 `db64f0fd29ce1b56c9c26222d80ac681adbf58a582ea098480b16a9ed59d64c2`，相對 MDLZ 已驗收候選版只改原表解析檔。快照可由保存的 runtime 原始碼逐檔重建；舊候選版解析檔僅有雜湊，無法逐位元還原。[複核紀錄](experiments/bc53-current-subtotal-boundaries/RESULTS.zh-TW.md) · [凍結指紋](experiments/bc53-current-subtotal-boundaries/reviewed-candidate-fingerprint.json)

| 基準 | 已驗證範圍 |
| --- | --- |
| MDLZ 正式 E2E | 候選版 runtime SHA-256 `280762435cce43d48aa87f690f81b2ee3e81665d9af20022dc20f77825a3893a`。鎖定 FY2025 accession `0001628280-26-005345`，用保存 SEC 來源經正式 LangGraph 一鍵入口執行一次。16/16 財務事實核對一致，訊號 10/13 可計算，7 題完成，原因解釋 1/5，觀察到 0 筆未授權因果主張。CA／CL 組成在當次 E2E 尚有 BC-53 缺口。[正式驗收與 Scorecard](experiments/mdlz-holdout-e2e/RESULTS.zh-TW.md) · [指紋](experiments/mdlz-holdout-e2e/candidate-fingerprint.json) |
| 含 BC-53 的凍結候選版 | runtime SHA-256 `db64f0fd29ce1b56c9c26222d80ac681adbf58a582ea098480b16a9ed59d64c2`，僅經離線驗證。修正後以合併資產負債表大標與唯一流動小計界定組成，夾入任何有文字的分組列時保留缺口。MDLZ 流動資產 5 筆合計 USD 12,951 million，流動負債 6 筆合計 USD 21,864 million；兩題以保存候選重播 Question Subgraph，Composer 均為 Answered。Starbucks／PEP 保存結果一致，完整 pytest 207 項通過。尚待正式 E2E。[離線報告及測試紀錄](experiments/bc53-current-subtotal-boundaries/RESULTS.zh-TW.md) · [凍結指紋](experiments/bc53-current-subtotal-boundaries/reviewed-candidate-fingerprint.json) |
| UNP／ORCL | 已有 FY2025 accession 與最小 Golden Case。正式 E2E 尚未執行，人工判準與執行授權仍須確認。Golden Case 僅供驗收評分。[三家公司預檢](experiments/three-company-golden-preflight/RESULTS.zh-TW.md) |

交接時 Git HEAD 為 `b8b13a6`，工作樹已有多項修改及未追蹤資料。HEAD 無法單獨重建目前工作樹或已驗收候選版。接手先執行 `git rev-parse --show-toplevel`、`git status --short` 並檢查任務相關差異。若 Claude 使用獨立 checkout，先確認取得相同的目標檔案及保存產物；由專案開發者決定何時建立可移交的 commit。

## 實作定位

| 任務 | 從這裡開始 |
| --- | --- |
| 正式一鍵入口、離線等價基線 | [One-click](../../scripts/run_s3_one_click.py)、[Graph 入口](../../scripts/run_s3_graph.py)、[循序 CLI 與共用階段](../../scripts/run_s3_mvp.py) |
| Company Graph、Question Subgraph、狀態與路由 | [Company](../../scripts/s3_workflow/company.py)、[Question](../../scripts/s3_workflow/question.py)、[State](../../scripts/s3_workflow/state.py)、[Routing](../../scripts/s3_workflow/routing.py)、[流程圖與節點對照](experiments/langgraph-modular-integration/README.zh-TW.md) |
| BC-53 原表區塊與回歸 | [結構化原表解析](experiments/stage7-costco-holdout/prototype.py)、[BC-53 測試](../../tests/test_s3_current_subtotal_boundaries.py) |
| 財務範圍、勾稽、報告 | [Scope](../../scripts/s3_scope.py)、[Reconciliation](../../scripts/s3_reconciliation.py)、[Report Composer](../../scripts/s3_report_composer.py) |
| 已知限制與實驗決策 | [Bad Cases](bad-cases/bad-cases.zh-TW.md)、[S3 實驗索引](experiments/README.zh-TW.md)、[開發紀錄](development-log.md) |

## 分工與下一個決策

1. BC-53 已覆核並凍結，commit `6182636` 位於分支 `s3/bc53-freeze`，尚未併入 `main`。RESULTS 與 Bad Case 已改寫重複小計及非流動科目的說明。指紋另有換行正規化雜湊，可在 `core.autocrlf` 不同的環境驗證。根目錄兩個誤放檔案已移除：紀錄已併入 [AI 協作開發紀錄](../ai-assisted-development-log.md)，診斷程式保留在 `qca-classification-root-cause-2026-12-02`。
2. 每項任務先指定一位實作者與一位覆核者。回報觸及檔案、實際測試、未驗證範圍與待決事項。若需同時修改，先劃分檔案或使用獨立 worktree，並明確交付目前基準。保留既有變更與原始驗收產物。
3. 專案開發者接著決定凍結候選版的下一家正式驗收對象及授權金額。付費執行由單一負責人確認本次授權、保守估算與當下帳本餘額。獨立 E2E 帳本總上限 USD 2.00，MDLZ 單輪 USD 0.50 授權只適用已完成該輪。[E2E 帳本](experiments/pep-one-click-candidate-acceptance/e2e-budget.sqlite) · [MDLZ 執行紀錄](experiments/mdlz-holdout-e2e/execution.json) · [預算閘門](../../scripts/s3_acceptance_budget.py)
4. 沿用目前正式 R1／R2 分流、Dense Top 15、Mini、條件式 Sol、Python Authorization 與 Composer。Scope Override、Dynamic Scope Dictionary、Hybrid Retrieval 與分析型表格自動授權的歷史產物維持實驗用途。報告沿用 AGENTS.md 的 Evaluation Scorecard，保留分子、分母、適用範圍、provisional 與 N/A。
