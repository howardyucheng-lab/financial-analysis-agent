# S3｜Codex 與 Claude 開發交接

更新日期 2026-12-10。S3 是 Human-in-the-loop 財務查核輔助工具。第一版涵蓋財務數值核對、異常訊號、自動選題、證據授權與報告。Guide Mode 與 Azure 部署排除在範圍外。共同規範見 [AGENTS.md](../../AGENTS.md)。

## 目前狀態（2026-12-12）

接手時先讀本節。下方「目前基準與驗收狀態」起的各節是截至 2026-12-10 的歷史紀錄；其中的下一步、分支與 HEAD 已經過時，但技術邊界與驗收紀律仍適用。

- **核心 runtime：** 凍結於 `382dd147`，不修改 `scripts/`、`src/`、`pyproject.toml`、歷史 Benchmark 與原始實驗紀錄。
- **Repo：** 產品名稱 FINAI（app V1.0.3），app freeze `1b6e45d81e1d`，工作分支 `deploy/docker-v1.0`。實際 HEAD 與工作樹以 `git status`、`git log` 為準。
- **線上部署：** Azure Container Apps（Japan East）執行 V1.0.3（FINAI，映像 `1b897c9497ec`，2026-12-14 部署），Live 為開啟狀態，單次上限 USD 0.50（每日 1.00、每月 5.00）。映像套件已公開，不需拉取 token。退回用映像 `0107367d7888`（V1.0.3，預設 MSFT）。
  - 網址：https://s3-workbench.icystone-9425405e.japaneast.azurecontainerapps.io/
  - [驗收與搬遷紀錄](../zh-TW/deploy/azure/V1.0.2-ACCEPTANCE.zh-TW.md)
- **Cached Demo：** 10 筆皆保留；預設開啟 SBUX FY2025（2026-12-14 線上 Live 結果，看過輸出後選定，開發公司）；選單顯示 SBUX、MSFT、NVDA、MDLZ 與 SHW、VZ 原始 Held-out 結果，其餘 4 筆在「Archived」勾選框下。
- **待辦：**
  - 2026-12-25 請專案開發者決定是否刪除 East Asia 的 `rg-s3-workbench`（原始 `/data` 備份）。
  - 確認 Azure 費用與 Azure for Students 額度、到期日。
  - V1.1 Backlog：BC-64、BC-65、核心問題 C1–C3、PDF 匯出、Node.js 警告。
- **相關文件：** [README](../zh-TW/README.zh-TW.md)、[架構](../architecture.md)、[訊號與問題對照](../signals-and-questions.md)、[AI 協作開發紀錄](../ai-assisted-development-log.md)（英文）。

## 目前基準與驗收狀態（歷史，截至 2026-12-10）

**2026-12-09 前一凍結版（Held-out 正式結果）：runtime SHA-256 `bb9bd377b6bc84b09aea63fd577341f23f29ae49578e8c2ff08c7faca17fef0f`（BC-57＋BC-58，專案開發者核准，freeze commit `b381786`）**。五家 E2E（MDLZ、UNP、ORCL 為 Development，SHW、VZ 為 Held-out）已完成，USD 0.1428。人工核准結果如下：
- Development：有效回答 5/5（完整 3/5、部分 2/5），錯誤授權 0。
- Held-out：有效回答 0/4，錯誤授權 1（BC-61，會計口徑）。
- 數值：已取得數值正確率 54/54，判準數值取得率 54/58，錯誤數值 0。

**2026-12-09 最終候選 runtime：`da2f8ed9b0980d095fac3b3305e991722c4775ad60d5615ee79754a6c145ce20`（freeze `1ef25b0`）** ＝ `bb9bd377` ＋ BC-61（會計口徑否決，`6064825`）＋ BC-62（財務指標否決，`47d2864`）。完整回歸 299/299。
- BC-61：`1c7a5f6b`（freeze `e33cb5d`）五家 E2E，USD 0.1652，[結果](experiments/bc61-final-e2e/RESULTS.zh-TW.md)。VZ 改為正確拒答（Regression Case，原始 Held-out 結果保留）。
- BC-62：方案 A 已核准並實作。只重跑 MDLZ：第 1 次預留上限不足而中止（USD 0.0841，[紀錄](experiments/bc62-mdlz-e2e/RESULTS.zh-TW.md)），第 2 次完成（USD 0.0874，[結果](experiments/bc62-mdlz-e2e-attempt2/RESULTS.zh-TW.md)）。否決由離線重播驗證，E2E 未觸發。
- 最終評分 [mvp-final-scores.json](experiments/scoring-framework/mvp-final-scores.json)（**Human-approved 2026-12-09**，經[人工覆核表](experiments/scoring-framework/FINAL-REVIEW-SHEET.zh-TW.md)確認，[核准紀錄](experiments/scoring-framework/mvp-final-approval.json)；E3 一併核准）：Development 有效回答 5/5（完整 3/5），錯誤授權 0；原子主張 29/29（要求口徑與指標 29/29）；數值 54/54、取得 54/58、錯誤 0。Held-out 正式結果維持 `bb9bd377`（0/4，錯誤授權 1）。
- 九份交付文件與 `04-benchmark.json` 已更新為最終 runtime。另有給非技術讀者的[專案成果報告](mvp-v1-deliverables/PROJECT-IMPACT-REPORT.zh-TW.md)（不影響 Benchmark 文件）。[Exit Criteria](mvp-v1-deliverables/EXIT-CRITERIA.zh-TW.md) 11/11 通過（評分已核准）。
- 新增已知限制：Non-GAAP Disclosure Limitation（答案未保證標示非 GAAP 指標；不改分、不另開開發任務）。
- **獨立覆核後續與最終凍結（2026-12-09）**：反例 BC-57、61、62 都已重現（[評估](experiments/independent-review-followup/ASSESSMENT.zh-TW.md)）。經 [Sol 語意覆核實驗](experiments/semantic-adjudication-pilot/RESULTS.zh-TW.md) 後，核准並整合 B1 架構與 BC-57 修正（[整合結果](experiments/b1-integration/RESULTS.zh-TW.md)）：回歸 330/330，137 筆紀錄重播 0 改變。MDLZ 營收題 E2E 通過（USD 0.0108，錯誤授權 0，新路由未觸發，[結果](experiments/b1-mdlz-revenue-e2e/RESULTS.zh-TW.md)）。
  **已凍結 runtime `60da5a12f7f534aa136e7280cc7840e3f7115d58cc46eabb5ad36508a4cf4375`**（[freeze.json](experiments/b1-integration/freeze.json)），核心架構開發結束。Benchmark 與評分的證據仍來自 `da2f8ed9`／`1c7a5f6b`，Held-out 正式結果仍為 `bb9bd377`。2026-12-10 差異覆核**有條件通過**（[06](mvp-v1-deliverables/06-HUMAN-REVIEW-RECORD.zh-TW.md)）；收尾已完成，等待發版確認（合併 main、`s3-mvp-v1` tag）。保留的限制：完整 330 項測試與歷史重播尚未獨立重現；新路由沒有真實模型觸發證據。**2026-12-10 發版候選 runtime `382dd147be40aea6b12dbafcf078cda55cb877286516a778385f50423bfba366`**：`60da5a12`＋BC-63（`s3_debt.py` 補上匯入）＋已核准的最小重構（正式程式改由 `scripts/s3_components/` 提供，不再依賴實驗目錄與家目錄）。回歸 340/340，SBUX/PEP/KO 保存輸出等價，138 筆重播 0 改變，乾淨環境 CI（Windows、換家目錄）293 通過／47 跳過／0 失敗（[驗收結果](experiments/s3-components-refactor/RESULTS.zh-TW.md)）。第三輪獨立差異覆核**有條件通過**（完整回歸與重播未獨立重現；CI 提案已補 `fetch-depth: 0`），收尾完成。**2026-12-10 正式發版**：凍結 `382dd147`（[freeze.json](experiments/s3-components-refactor/freeze.json)），main 快進合併，tag `s3-mvp-v1`（[Release Summary](release-v1/RELEASE-SUMMARY.zh-TW.md)、[發版檢查清單](release-v1/RELEASE-CHECKLIST.zh-TW.md)、[資料包](review-package-382dd147/README-REVIEW.zh-TW.md)）。[檔案保留清單](release-v1/FILE-RETENTION-PLAN.zh-TW.md)仍待確認，未刪除或搬移任何檔案。發版準備：[CI 方案](release-v1/CI-PLAN.zh-TW.md)、[repo 盤點與整理方案](release-v1/REPOSITORY-INVENTORY.zh-TW.md)。下一階段：Streamlit＋Azure Container Apps 產品化，介面見 [WEB-UI-INTERFACE](WEB-UI-INTERFACE.zh-TW.md)。
- **下一步**：在 `feature/web-ui` 分支進行 Streamlit 產品化。[V1 方案](productization/STREAMLIT-V1-PLAN.zh-TW.md)已核准（第 6 節決策已定）；[UI/UX 設計方案](productization/UI-UX-DESIGN.zh-TW.md)依專案開發者指示進入實作。**M1 已完成（2026-12-10，離線驗收，未經獨立覆核）**：Overview、Investigation、Cached Demo、啟動指紋核對，程式在 `app/`，測試在 `tests/app/`（[M1 結果](productization/M1-RESULTS.zh-TW.md)）。M1 已條件式核准。**M2 已完成（2026-12-10，離線驗收，未經獨立覆核）**：M2 前 6 項補充確認（7 份保存結果含原始 Held-out、離線段落全文、統一環境 `.venv-app`、實際 Streamlit 截圖、metadata 對照表、敏感資訊規則），以及 Review Center、Approval Gate、SQLite、Audit Trail、下載（[M2 結果](productization/M2-RESULTS.zh-TW.md)）。M2 已核准（2026-12-10）。**M3 已完成（2026-12-10，離線、MOCK 引擎，未經獨立覆核）**：受控 Live Analysis（每次 USD 0.20 硬性上限、每日預算、重複與並行控制、狀態處理）、Demo／Live 與覆核者隔離、Azure 身分介面、實際瀏覽器下載測試、Windows／Linux CI 設定（Linux 未實際執行）（[M3 結果](productization/M3-RESULTS.zh-TW.md)）。M3 有條件核准（Linux CI 實測待驗收）。**M4 第 1 次（2026-12-10）**：ORCL 真實引擎成功，但 FY2026 選出 0 題，模型請求 0 次，成本 USD 0，付費路徑與 Live Review 未驗證（[M4 結果](experiments/m4-live-orcl/RESULTS.zh-TW.md)）。**M4 第 2 次（2026-12-10）達成**：SBUX FY2026 真實 API，12 次請求，USD 0.01127（上限 0.20），成本重算一致，Live Review 核准、audit chain 通過、3 種下載都已驗證；0 題報告核准已實作；`main` CI 修正為 `204ea26`（未推送）。**UI/UX Refinement Phase 1–3 已完成（2026-12-10，離線與 MOCK，未經獨立覆核）**：Evidence Decision Trace、Human-supplied Evidence 預留區塊、歷史年報選擇、藍色標頭與版面調整；完整回歸 479 passed（[結果](productization/ui-refinement/RESULTS.zh-TW.md)）。Direct Answer 與一致性修正已完成（核心問題 C1–C3 待決策，[結果](productization/ui-refinement/direct-answer/RESULTS.zh-TW.md)）。**V1.0 應用範圍已凍結（2026-12-10）**：app 指紋 `e28996c0836c`，凍結於 commit `c30fc36`，加入 MSFT（預設）與 NVDA 為主要 Cached Demo（[結果](productization/demo-msft-nvda/RESULTS.zh-TW.md)），Markdown 報告為 V1.0 格式，完整回歸 512 passed（[發版準備](release-app-v1/RELEASE-PREP.zh-TW.md)）。待決策：推送、合併 main 與 tag、metadata 確認、Linux CI、C1–C3、推送授權、[推送計畫](productization/PUSH-PLAN.zh-TW.md)、[metadata 確認表](productization/METADATA-CONFIRMATION.zh-TW.md)。M4 完成後依序為 UI/UX Refinement、最終回歸測試、Docker、CI/CD、Azure Deployment。V1 包含 Human Approval Gate 與 Audit Trail；Guide Mode 留到 V2。正式 CI 啟用時必須實際確認 Windows 與 Linux Runner 都通過。尚未合併、尚未建立 Tag。核心 Agent 功能不再擴充，不再開啟其他優化實驗。

**前一版**：runtime SHA-256 `ac22c7802be3cf6a4e77a2445e7b73c8a80771291b2684faa571c4b687b0e7c9`（BC-56，專案開發者同意）**，取代 `ddeed15d…`，差異只有 `scripts/s3_scope.py` 的公司層級 MD&A 章節授權。完整 pytest 228 項通過。三家正式 E2E 都已完成：判準事實各 12/12、訊號各 5/5，敘事回答 3/8，合計 USD 0.1192。人工評分已完成：數值 13/13，引用 5/5 主張，錯誤授權 0，敘事覆蓋 ✓2／△1／✗5（[Scorecard](experiments/three-company-bc56-e2e/SCORECARD.zh-TW.md)）。`ac22c780…` 保留為修正前的穩定基準，暫不合併 main、暫不建立 Tag。已完成兩項診斷：UNP Q_OCF_003 的起點列限定為 ProfitLoss，修正後經離線模擬殘差為 0；MDLZ Q_OPI_001 的原因段落被橋接表與引言拆開。兩項都只提出方案，尚未修改。UNP p0212 列為 Known Limitation，淨利類題目維持不作答。專案開發者已核准最終計畫，Held-out 公司選定 SHW、VZ。BC-57（`3eba249`）、BC-58（`91799a8`）已提交，完整回歸 246/246；SHW、VZ 判準已核准並凍結（[approval.json](experiments/held-out-shw-vz/approval.json)）。下一步：階段 C 評分框架。待辦依[最終計畫](MVP-FINAL-PLAN.zh-TW.md)進行。[診斷](experiments/post-ac22c780-diagnosis/RESULTS.zh-TW.md)[三家 E2E](experiments/three-company-bc56-e2e/RESULTS.zh-TW.md)

**2026-12-09 三家正式 E2E 已完成**：MDLZ、UNP、ORCL 都在凍結版 `ddeed15d…` 上完成，判準事實各 12/12、訊號各 5/5，題目全部 completed，合計 USD 0.1026。待辦：回答內容的人工判讀與 Scorecard，以及 `s3-mvp-v1` Tag。（[三家 E2E](experiments/three-company-frozen-e2e/RESULTS.zh-TW.md)）

**目前凍結版為 runtime SHA-256 `ddeed15dfcf3ca2d49253c409972cefc3515fa1ffbc3c772cf203d049ca9e4ad`（2026-12-09，專案開發者同意）**，MDLZ、UNP、ORCL 三家正式驗收統一使用此版。它取代含 BC-53 的 `db64f0fd…`，差異只有 `scripts/s3_concept_discovery.py`：營收同值等義 Concept 自動採用（BC-55）。驗證範圍為離線：完整 pytest 212 項通過；UNP、MDLZ、SBUX、PEP 的前半段 A/B 重播結果完全相同；ORCL 兩期營收自動採用，選題不變。由 Claude 實作與檢查，未經獨立覆核，尚未執行正式 E2E。[BC-55 驗證](experiments/bc55-equivalent-concepts/RESULTS.zh-TW.md) · [凍結指紋](experiments/bc55-equivalent-concepts/candidate-fingerprint.json)

前一版：含 BC-53 的候選版已於 2026-12-09 經 Claude 兩輪唯讀覆核，並由專案開發者同意凍結。凍結範圍為離線驗證，尚未執行正式 E2E。凍結指紋為 runtime SHA-256 `db64f0fd29ce1b56c9c26222d80ac681adbf58a582ea098480b16a9ed59d64c2`，相對 MDLZ 已驗收候選版只改原表解析檔。快照可由保存的 runtime 原始碼逐檔重建；舊候選版解析檔僅有雜湊，無法逐位元還原。[複核紀錄](experiments/bc53-current-subtotal-boundaries/RESULTS.zh-TW.md) · [凍結指紋](experiments/bc53-current-subtotal-boundaries/reviewed-candidate-fingerprint.json)

| 基準 | 已驗證範圍 |
| --- | --- |
| MDLZ 正式 E2E | 候選版 runtime SHA-256 `280762435cce43d48aa87f690f81b2ee3e81665d9af20022dc20f77825a3893a`。鎖定 FY2025 accession `0001628280-26-005345`，用保存 SEC 來源經正式 LangGraph 一鍵入口執行一次。16/16 財務事實核對一致，訊號 10/13 可計算，7 題完成，原因解釋 1/5，觀察到 0 筆未授權因果主張。CA／CL 組成在當次 E2E 尚有 BC-53 缺口。[正式驗收與 Scorecard](experiments/mdlz-holdout-e2e/RESULTS.zh-TW.md) · [指紋](experiments/mdlz-holdout-e2e/candidate-fingerprint.json) |
| 目前凍結版（BC-53＋BC-55） | runtime SHA-256 `ddeed15dfcf3ca2d49253c409972cefc3515fa1ffbc3c772cf203d049ca9e4ad`，僅經離線驗證。包含 BC-53 流動科目區塊與 BC-55 營收等義 Concept 自動採用。完整 pytest 212 項通過；ORCL 草案事實 12/12、訊號 5/5。尚待正式 E2E。[BC-55 驗證](experiments/bc55-equivalent-concepts/RESULTS.zh-TW.md) · [凍結指紋](experiments/bc55-equivalent-concepts/candidate-fingerprint.json) |
| 前一凍結版（BC-53） | runtime SHA-256 `db64f0fd29ce1b56c9c26222d80ac681adbf58a582ea098480b16a9ed59d64c2`，僅經離線驗證。修正後以合併資產負債表大標與唯一流動小計界定組成，夾入任何有文字的分組列時保留缺口。MDLZ 流動資產 5 筆合計 USD 12,951 million，流動負債 6 筆合計 USD 21,864 million；兩題以保存候選重播 Question Subgraph，Composer 均為 Answered。Starbucks／PEP 保存結果一致，完整 pytest 207 項通過。已由 `ddeed15d…` 取代。[離線報告及測試紀錄](experiments/bc53-current-subtotal-boundaries/RESULTS.zh-TW.md) · [凍結指紋](experiments/bc53-current-subtotal-boundaries/reviewed-candidate-fingerprint.json) |
| UNP／ORCL | 已有 FY2025 accession 與最小 Golden Case。已補齊 Company Facts 與 FY2024 10-K，並離線重播正式前半段：UNP 選出 5 題、ORCL 選出 2 題。ORCL 兩期營收在 `ddeed15d…` 由 BC-55 自動採用，不需核可檔。正式 E2E 尚未執行，人工判準與執行授權仍須確認。Golden Case 僅供驗收評分。[三家公司預檢](experiments/three-company-golden-preflight/RESULTS.zh-TW.md) · [離線預檢與重播](experiments/unp-orcl-offline-preflight/RESULTS.zh-TW.md) |

交接時 Git HEAD 為 `b8b13a6`，工作樹已有多項修改及未追蹤資料。HEAD 無法單獨重建目前工作樹或已驗收候選版。接手先執行 `git rev-parse --show-toplevel`、`git status --short` 並檢查任務相關差異。若 Claude 使用獨立 checkout，先確認取得相同的目標檔案及保存產物；由專案開發者決定何時建立可移交的 commit。

## 實作定位

| 任務 | 從這裡開始 |
| --- | --- |
| 正式一鍵入口、離線等價基線 | [One-click](../../scripts/run_s3_one_click.py)、[Graph 入口](../../scripts/run_s3_graph.py)、[循序 CLI 與共用階段](../../scripts/run_s3_mvp.py) |
| Company Graph、Question Subgraph、狀態與路由 | [Company](../../scripts/s3_workflow/company.py)、[Question](../../scripts/s3_workflow/question.py)、[State](../../scripts/s3_workflow/state.py)、[Routing](../../scripts/s3_workflow/routing.py)、[流程圖與節點對照](experiments/langgraph-modular-integration/README.zh-TW.md) |
| BC-53 原表區塊與回歸 | [結構化原表解析](experiments/stage7-costco-holdout/prototype.py)、[BC-53 測試](../../tests/test_s3_current_subtotal_boundaries.py) |
| 財務範圍、勾稽、報告 | [Scope](../../scripts/s3_scope.py)、[Reconciliation](../../scripts/s3_reconciliation.py)、[Report Composer](../../scripts/s3_report_composer.py) |
| 已知限制與實驗決策 | [Bad Cases](../zh-TW/docs/S3-simplified-mvp/bad-cases/bad-cases.zh-TW.md)、[S3 實驗索引](experiments/README.zh-TW.md)、[開發紀錄](development-log.md) |

## 分工與下一個決策（歷史，截至 2026-12-10）

1. BC-53 已覆核並凍結，commit `6182636` 位於分支 `s3/bc53-freeze`，尚未併入 `main`。RESULTS 與 Bad Case 已改寫重複小計及非流動科目的說明。指紋另有換行正規化雜湊，可在 `core.autocrlf` 不同的環境驗證。根目錄兩個誤放檔案已移除：紀錄已併入 [AI 協作開發紀錄](../ai-assisted-development-log.md)，診斷程式保留在 `qca-classification-root-cause-2026-12-02`。
2. 每項任務先指定一位實作者與一位覆核者。回報觸及檔案、實際測試、未驗證範圍與待決事項。若需同時修改，先劃分檔案或使用獨立 worktree，並明確交付目前基準。保留既有變更與原始驗收產物。
3. **版本一致性決定（2026-12-09，專案開發者選定方案 A）**：三家驗收統一使用同一凍結版。MDLZ 舊候選版 `280762…` 的 E2E 保留為歷史比較，不計入三家彙總。MDLZ 改以最終凍結版重跑一次，再依序執行 UNP、ORCL。執行順序如下：
   - 先完成 UNP、ORCL 的 Golden 核准與離線預檢。
   - 預檢若需修正程式，修正後重新凍結，三家都改用新版本。
   - 任何付費執行仍須專案開發者另行授權總額與各家上限。

   專案開發者另需決定各家的授權金額。付費執行由單一負責人確認本次授權、保守估算與當下帳本餘額。獨立 E2E 帳本總上限 USD 2.00，MDLZ 單輪 USD 0.50 授權只適用已完成該輪。[E2E 帳本](experiments/pep-one-click-candidate-acceptance/e2e-budget.sqlite) · [MDLZ 執行紀錄](experiments/mdlz-holdout-e2e/execution.json) · [預算閘門](../../scripts/s3_acceptance_budget.py)
4. 沿用目前正式 R1／R2 分流、Dense Top 15、Mini、條件式 Sol、Python Authorization 與 Composer。Scope Override、Dynamic Scope Dictionary、Hybrid Retrieval 與分析型表格自動授權的歷史產物維持實驗用途。報告沿用 AGENTS.md 的 Evaluation Scorecard，保留分子、分母、適用範圍、provisional 與 N/A。
