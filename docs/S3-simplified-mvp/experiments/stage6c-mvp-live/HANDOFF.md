# Stage 6C｜S3 MVP 架構與交接

## 入口與回退

新版入口是 Repository 的 scripts/run_s3_mvp.py，接受已確認的 SEC filing identity、兩個報導日、兩個 FY 標籤及查核題。預設六道既有結構化題。舊 scripts/run_s3_full_selected_batch.py 與原有 S3 腳本保留，回退時直接使用原入口及原參數。新入口不改動 LangGraph、舊題庫、權重或快取。

以專案 Python 從 Repository 根目錄執行。先在 .env 設定 OPENAI_API_KEY、SEC_USER_AGENT；輸出目錄須是尚未使用的位置。

```powershell
.\.venv\Scripts\python.exe .\scripts\run_s3_mvp.py --ticker NVDA --cik 1045810 --accession 0001045810-25-000023 --stem nvda-20250126 --filed 2025-02-26 --current 2025-01-26 --prior 2024-01-28 --fy 2025 --prior-fy 2024 --questions Q_REV_001 Q_OCF_001 Q_INV_001 Q_OPM_001 --output .\nvda-s3-new-run
```

## 資料流

1. 下載同公司和同申報版本的 10-K、Company Facts；Parser 檢查封面公司、期間和報表。結構化列核對 iXBRL context、原表來源與完成比較所需的數值。R1 由 Python 計算，缺項在 Registry 保留。
2. 敘述向量使用現有 Vector Search 與去重，取 Top 15。Mini 使用 Span B 索引與引用欄位；B2 依 Mini 的已知口徑衝突或 unknown 觸發 Sol。
3. 保留客觀驗證和 Registry，未使用原關鍵字整段否決。Final Answer 的歸因資料只送保留的逐字 span、支持狀態、理由、限制和比較期間。缺口由 Registry 提供。沒有可用原因時直接輸出 Python 數值和缺口。
4. 保留原始模型回應、授權引用、SEC 檔案和費用計時，供人工覆核。

此入口沿用 Repository 中已驗證的來源擷取、數值 adapter、Span B Schema、語意覆核、B2 與提示檔案。上述實驗檔目前是 CLI 的執行依賴，打包 CLI 時須保留其路徑。實測輸出包含四題；CA／CL 和新公司不同會計口徑仍有待新增案例驗證。新入口要求申報及年度資訊，未增加股票代碼自動發現。營收 Top 15 漏證在本回合有實際事證；保留為後續改善，未改排序以配合 NVIDIA。詳見同目錄的 [驗收報告](README.zh-TW.md)。


## MVP v1 基準

目前版本已登記為 MVP v1。正式入口、舊回退入口與核心設定保留。後續優先改善 Retrieval Recall，分別檢查初始候選排序與重排流失。詳見 [檢索稽核及基準指紋](../stage6c-mvp-retrieval-audit/README.zh-TW.md)。


## One-click entry

Run scripts/run_s3_one_click.py with a ticker and an unused --output directory. The entry discovers two recent SEC 10-K filings and runs six fixed questions. Signal-driven selection and a unified report remain pending. See ../s3-prompt-regression/ONE_CLICK.zh-TW.md.


## Signal-driven entry update

The default one-click path now screens and selects questions, with a Python report and explicit unmapped-input gaps. See ../s3-mvp-delivery/README.zh-TW.md. Previous entry scripts remain as before-delivery backups.


## Coverage integration

Q_OCF_003 now verifies consolidated cash-flow reconciliation rows and preserves source anchors. Registry gaps carry implementation, data, evidence or evaluation categories; unmapped R3 is recorded. Coca-Cola live validation and rollback paths are documented in ../s3-question-coverage-integration/README.zh-TW.md. Backups are scripts/run_s3_mvp_before_coverage.py and scripts/s3_delivery_report_before_coverage.py.


## Six additional R1 mappings

NET, OPI, NPM, AR, CA_002 and CL_002 now use original iXBRL-linked two-period data. Fixed mode accepts these six. Coca-Cola offline R1 passed; R2 and cross-company verification remain pending. Rollback copies end in before_six_r1.py. See ../s3-six-r1-mapping/README.zh-TW.md.


## Concept review

Same-filing concept discovery creates pending_concept_mappings.json. Human decisions are recorded with review_concept_mapping.py and explicitly supplied by --concept-mappings. Candidates must pass original-statement validation again. See ../s3-concept-discovery/README.zh-TW.md. Backups use before_concept_discovery.


## Q_INT_001 R1 mapping

Interest expense R1 uses the Coca-Cola FY2024/FY2025 approved, source-bound InterestExpenseNonoperating candidates and revalidates the original statement. Cross-company concept reuse is not implied. See ../s3-six-r1-mapping/README.zh-TW.md.


## Q_DEBT_001 offline diagnosis

Coca-Cola long-term debt scope and USD 1,080M unresolved reconciliation are recorded in [the diagnosis](../ko-debt-diagnosis.md). R3 remains registered as not_implemented. BC-40 tracks the remaining mapping and reconciliation work.


## Long-term debt

Q_DEBT_001 uses source-bound label discovery when Company Facts has no mapped amount. Review the four pending candidates and finance lease scope before use. R3 surfaces the preliminary reconciliation gap. [Offline report](../s3-debt-implementation/README.zh-TW.md)


## Final acceptance preparation

See [acceptance matrix and baseline](../s3-final-acceptance-prep/README.zh-TW.md). Offline pytest: 145 passed. Conditional R3 follow-up is deferred. Formal semantic and end-to-end acceptance await confirmation.


## Formal acceptance plan

See [31-requirement matrix and USD 1.00 budget gate](../s3-final-acceptance-prep/FORMAL.zh-TW.md). CAT is the reserved holdout. Apple is the normal debt case; C is pending because the current R3 parser misses Apple's financing rows. KO approvals and deferred R3 follow-up stay separate. No release tag before acceptance.


## Formal acceptance outcome

Apple FY2025 original XBRL R3 verified, partial with +USD 467M. Formal acceptance blocked by CAT filing parser and KO FY2024 evidence used for FY2025. Budget ledger corrected with a metered SDK client and conservative carry-in. [Results](../s3-final-acceptance-prep/RESULTS.zh-TW.md).


BC-42 and BC-43 passed targeted replay and live rechecks. BC-44 blocks release: the CAT OCF answer mixes consolidated and Machinery, Power & Energy scopes. See the updated acceptance results.
