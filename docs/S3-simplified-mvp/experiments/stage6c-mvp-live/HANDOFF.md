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

BC-44: automatic section_path is available. Fixed CAT replay still authorized the MP&E passage for consolidated OCF. Acceptance remains blocked. See [metadata replay](../bc44-cat-scope-diagnosis/README.zh-TW.md).

BC-44: the isolated two-sentence scope prompt did not fix CAT consolidated evidence authorization. Existing production prompt retained. [Control results](../bc44-scope-alignment/README.zh-TW.md).

BC-44: CAT targeted E2E passed with source-defined scope authorization. General recognition remains unverified. See ../bc44-cat-scope-diagnosis/SCOPE-AUTHORIZATION.zh-TW.md.

## JNJ 現金流量表離線驗證

2026-12-07。JNJ FY2025 10-K 原表將營業及投資小計與融資小計分列在 HTML 表格 82 和 84，中間是頁尾。S3 共用原表定位在缺少完整單表時，以現金流量表標題、下一張含 iXBRL 數值的表上融資小計、以及涵蓋同一組 context 識別碼作為分頁條件。若有多組符合條件，維持原表定位未確認。後續金額驗證仍使用同一申報、合併年度 context、USD 和原表數值。

以 [保存的 SEC 輸入](../mvp-cross-company-holdout-preflight/holdout-source-cache.zip) 和 [離線重播入口](../mvp-cross-company-holdout-preflight/offline_screen.py) 重播 JNJ 與 PEP。JNJ Q_OCF_001 的數值 R1 通過，原表列證據為 `0000200406-26-000016-t0082-r023`。兩期對同一份申報驗證為 FY2024 USD 24,266M（f-388）、FY2025 USD 24,530M（f-387）。正式篩選的原表核對也接納兩筆金額。JNJ 仍為 2 項未觸發、11 項 unavailable、0 題自動選出，營收仍有資料缺口。PEP 保留五題及兩項 unavailable 的利息保障訊號。

完整 pytest 共 177 項通過。新增 SEC、Embedding、模型呼叫均為 0。此次覆蓋可確認的分頁格式；R2 檢索與主張引用仍待驗收。正式驗收前須為待驗版本重新凍結指紋，保留歷史驗收基準及輸出供比對。

## JNJ 營收 R1 與自動選題離線驗證

2026-12-07。JNJ 的合併損益表有營收、所得稅和歸母淨利，但沒有標記 `OperatingIncomeLoss`。共用原表定位在缺少既有候選時，允許具備這三項 iXBRL 科目及合併損益表標題的唯一候選。兩期營收沿用固定題已支援的 `RevenueFromContractWithCustomerExcludingAssessedTax`，逐筆與同一份申報的 Company Facts 比對。Q_REV_001 的數值 R1 通過：FY2024 USD 88,821M（f-161），FY2025 USD 94,193M（f-160）。營業利益率 R1 維持未確認。訊號篩選的營收 Concept 對應尚未變更。

兩期歸母淨利也恢復原表核對。離線篩選觸發現金轉換惡化，JNJ 由 0 題變為 Q_NET_001、Q_OCF_001、Q_OCF_003 三題。Q_OCF_003 的正式調節函式仍回 data_unavailable：現金流表起點用 `NetIncomeLoss`，現行函式要求 `ProfitLoss`。須先確認起點的會計口徑與調節列精確加總。PEP 的五題控制結果一致。完整 pytest 177 項通過；新增 API 呼叫 0 次。
## Step 6｜PEP／JNJ 財務數據缺失

2026-12-07。以 Step 5 凍結程式和保存財報、Company Facts 離線重播，PEP 6／13、JNJ 5／13 訊號可計算。PEP 營業現金流在分頁標題定位被排除，隔離指定原表後兩期各項原驗證皆確認。JNJ 營收固定題數值可用，異常訊號入口仍未涵蓋其 Concept。其餘限制包含 PEP 較廣的應收款口徑、兩家流動長債附註定位與 PEP 附註維度、JNJ 利息 Concept 與列名，以及 JNJ 合併營業利益來源不足。BC-46 仍排除 PEP 的淨利息及其他項目。正式版本未修改，個別修正待專案開發者確認。[診斷與 13 項訊號](../step6-financial-data-diagnosis/RESULTS.zh-TW.md)。
## 正式候選版準備｜PEP 分頁定位及 JNJ 營收

2026-12-07。PEP 分頁現金流量表的標題辨識允許跳過至多三行符合格式的公司、年度或單位說明，仍要求合併標題、唯一候選及續頁 context 相容。JNJ 兩期營收沿用固定題既有的 `RevenueFromContractWithCustomerExcludingAssessedTax`。只有既有匯入及人工核准都未提供營收時，才從唯一通過數值 R1 的合併損益表列補入兩期均與同一申報 Company Facts 一致的數值，再走原表核對。沒有按公司硬編碼，也未向共用 SEC 匯入器新增全域映射。歷史 Step 5 指紋保留為比較基準；候選版尚待重新凍結。
離線正式入口回歸確認 PEP FY2024／FY2025 OCF 為 USD 12,507M／12,087M（f-232／f-231），可計算訊號由 6／13 增至 9／13，維持五題。JNJ 營收為 USD 88,821M／94,193M（f-161／f-160），可計算訊號由 5／13 增至 8／13，維持三題。兩家公司現金流對長債惡化仍缺流動長債，PEP BC-46 防護仍生效。完整 pytest 181 項通過，新增 API 呼叫 0 次。
## LangGraph 正式入口

2026-12-08。正式一鍵入口以既有申報選取邏輯派送 \`scripts/run_s3_graph.py\`。Company Graph 管理原表驗證、選題、按需建索引與逐題執行，Question Subgraph 管理 R1、檢索、模型分流、授權、Registry 及組答。既有 \`scripts/run_s3_mvp.py\` 仍可循序執行同一套共用階段，供驗收比對。原 Markdown 報告與獨立 Composer 都會輸出。歷史 PEP／KO／Starbucks 驗收快照保持原樣，新的 Graph 驗收使用獨立資料目錄。[執行順序、State、節點及回歸結果](../langgraph-modular-integration/README.zh-TW.md)
## LangGraph 最終 E2E 驗收

2026-12-08。以凍結遷移版指紋 c4c4a25b7e438fb04585260265fe427e3294978724340914c0f471538bf246b3，Starbucks FY2025 正式一鍵 source replay 一次完成 11 題。22／22 原表事實、13／13 訊號與選題一致，索引一次、30 次 API、成本估 USD 0.11023359。Graph 最終只生成一個獲授權的 OPI 數值主張，三筆引用核對通過。OPM 因 Sol 摘錄省略合併範圍句而被 Scope 拒絕，記為 BC-51，其他既有限制維持。未改正式程式或重跑，正式凍結待專案開發者確認。[遷移前後驗收報告](../sbux-final-langgraph-e2e/RESULTS.zh-TW.md)
## Composer 使用者版呈現

2026-12-08。Composer v2 改為摘要先行、財務指標表格、授權輸出與待覆核卡片，技術狀態置底。以最新 Starbucks Graph 及遷移前 CLI 各 11 題保存結果重製，原值、Registry、授權與缺口一致。Graph 的 OPM 仍呈現財務範圍待確認，CLI OPM 保留已回答。正式流程未改，零 API。下一階段另行進入 LangGraph E2E 與五公司驗收。[完整報告及對照](../investigation-report-presentation-v2/RESULTS.zh-TW.md)
## S3 核心結案｜三家未見公司正式驗收計畫

2026-12-08 定稿。驗收樣本調整為三家，依下列順序各執行一次。檢索 Repository 的 docs、scripts、tests 與 notebooks，未查到這三個 ticker 或公司全名曾作為歷史開發案例。未見範圍依可取得的 Repository 紀錄界定。選樣依產業與預期查核情境，實際財務數值、訊號及題數由原表及正式流程決定。

| 順序 | 公司／Ticker | 預先指定申報 | 納入目的 |
| --- | --- | --- | --- |
| 1 | Mondelēz International／MDLZ | FY2025 10-K，FY2024 比較期 | 消費品案例。檢查合併收入與地區業務說明的區隔、成本或存貨線索的會計口徑 |
| 2 | Union Pacific／UNP | FY2025 10-K，FY2024 比較期 | 鐵路運輸案例。檢查資本支出、營業現金流與債務證據各自適用的財務科目 |
| 3 | Oracle／ORCL | FY2025 10-K，FY2024 比較期 | 軟體及雲端案例。檢查非曆年財年、合併營收與產品／業務敘事範圍 |

### 凍結與執行

- 第一家開始前保存同一候選版的 LangGraph、Composer、Prompt、Schema、模型、題庫與財務映射指紋。PEP、KO、Starbucks、CAT、Apple 的已保存驗收作比較參考，三家公司間不更換版本。
- 取得 SEC 原始申報與 Company Facts 後先核對公司、accession、兩期截止日及來源雜湊。正式一鍵入口若會挑到其他年度，可用原入口搭配鎖定來源回應重播，並標記 source replay。首次來源核對與執行資料一併留存。
- 每家公司用正式一鍵及自動選題執行一次。驗收判準在模型結果前固定，人工參考不進模型。正式流程自行決定是否進入敘事及組答。若只選出客觀題或未生成主張，敘事相關分母為 N/A，仍保留該公司的完整執行紀錄。
- 五家計畫的範圍改為此三家，無自動替補。執行前另核對獨立帳本餘額及逐次預留，由專案開發者確認新一輪的總上限與各公司上限。此定稿未啟動 E2E 或付費呼叫。

### 通過與停止條件

| 驗收項目 | 通過或阻礙的判定 |
| --- | --- |
| 已驗證財務及訊號 | 原表數值、單位、期間與口徑一致，可計算訊號依正式公式及門檻重算一致，選題可追溯。重大錯誤為阻礙。 |
| 授權主張與引用 | 已輸出的因果主張逐條核對原文、期間、科目及合併／部門範圍。錯誤授權、無支持的因果主張或缺口被隱藏為阻礙。 |
| 人工覆核與已知限制 | 可回查被拒證據、原因與覆核事項。合理排除、明示的 unavailable、Partial 或證據不足可列為 MVP 限制。 |
| 統一 Evaluation Scorecard | 依 AGENTS.md 保存每家公司與三家公司彙總。列出資料、訊號、檢索、分類、授權、成本與延遲，分開顯示自動因果解釋覆蓋和人工覆核線索覆蓋。缺少 Ground Truth、敘事題或生成主張時，相關指標標示 N/A／provisional 並交代分母。 |

重大異常、版本漂移或預算閘門拒絕時停止，保留已完成的資料與根因，等確認後再處理。沒有重大阻礙且專案開發者接受已知限制，才正式結束 S3 核心開發。
2026-12-09：MDLZ、UNP、ORCL 的 FY2025 accession 已鎖定，最小 Golden Case 共 36 筆來源事實、三組正反證據與各家五項訊號預期已保存。判準待專案開發者人工覆核，未執行 E2E。[Golden Case 預檢](../three-company-golden-preflight/RESULTS.zh-TW.md)

後續 MDLZ 已完成一次正式 Source Replay E2E，BC-53 另已完成離線修正及回歸。最新狀態與雙代理分工見 [S3 目前交接](../../S3-HANDOFF.zh-TW.md)。
