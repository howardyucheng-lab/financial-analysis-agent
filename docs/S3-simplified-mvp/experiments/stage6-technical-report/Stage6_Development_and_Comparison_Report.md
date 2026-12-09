# From Semantic Retrieval to Verified Financial Evidence: Architecture Development and Comparative Evaluation of a Financial Analysis AI Agent

*Stage 6A–6C Development History, Structured Retrieval Architecture, and A15 Baseline Comparison*

## 1｜Executive Summary

企業授信查核需要回答兩個問題：財務數值變動了多少，以及公司公開說明了什麼。相似度搜尋可以定位相關段落，但財務數字還需確保公司、申報版本、期間與科目範圍相符。本研究以 Starbucks、Apple、Walmart 的 FY2025 10-K 和六道固定問題，評估從單一檢索排序，演進到可追溯財務數值與語意證據各自處理的架構。

結案整合版的必要數值完整性從 4/18 提升至 18/18，完整回答從 2/18 提升至 11/18。允許明示 R2 缺口時，可靠答案從 4/18 提升至 18/18。這些數字來自最終主張覆核。模型 R1 評估 11/18 對 18/18，是另一項指標。收益主要出現在數值保留、輸入格式、口徑約束和最後組裝。整組比較無法將增益拆算成單一模型或檢索技術的貢獻。[結案統計](../s3-stage6c-integration/final/closeout.json)

| 驗證範圍 | 結論 |
|---|---|
| Fixed-Case Validation | 6B 固定三份申報，在 API 與停用 API 的備援各通過 18/18。63 筆期間值一致。 |
| End-to-End Evaluation | 6C 保存 36 份配對答案及覆核。離線數值組裝與 Walmart 定稿納入整合版評分。 |
| Generalization | Stage 7 數值 Holdout 通過。Costco 兩路各 6/6；整體 RAG 的跨公司問答尚未驗證。 |
| Production Readiness | Not Production Validated。尚未驗證正式部署與營運。 |

## 2｜Original Architecture：A15 Baseline

題庫為各題定義原始問句與 R1/R2。段落和表格列在索引裡各自有 Evidence ID，及可回查的來源 metadata。保存的原始問句向量與候選向量計算 cosine。Python 全域排序，按公司、accession、申報日及正規化文字去重，取 15 段。Starbucks 重用 1,185 段索引。Apple／Walmart 用同一實驗入口擷取敘述，但表格只來自 Stage 6B 已驗證列子集。[題庫](../../question-bank-s3-draft.json) · [檢索函式](../../../../src/financial_analysis_agent/agent/evidence.py) · [A15 設定](../s3-stage6c-integration/e2e/stage6c_retrieve.py)

```mermaid
flowchart LR
 F["10-K 敘述及表格"] --> C["Python 分段／列序列化"] --> I["索引"]
 Q["原始問句與 Requirements"] --> V["問句向量"] --> S["cosine 全域排序及去重"]
 I --> S
 S --> T["Top 15"] --> L["LLM 逐項評估"] --> K["Python 引用與缺口檢查"]
 T --> G["LLM 產生答案"]
 K --> G
 G --> Z["Python 檢查答案引用"]
```

這個 A15 對照臂沒有 Cross-Encoder。它是 Stage 5B 曾測試的因子與後來 Stage 6 語意支線的模型。A15 的逐項評估把候選 ID 映射為固定索引，對照 LLM 的結構化回傳再還原完整 ID。回答階段檢查引用是否在入選集合內。數值與敘述競爭同一批名額，兩期數值要靠入選文字帶齊。A15 並未另外取得整合版的 Python 數值上下文。對 Apple／Walmart 該批表格文字而言，來源已核對也不保證序列化保留所有期間。[indexed_classification](../../../../scripts/run_s3_full_selected_batch.py:43) · [Final Answer](../s3-stage6c-integration/final/stage6c_final.py)

## 3｜Problem Discovery

| 問題與環節 | 根因與實際證據 | 影響 | 處理及剩餘限制 |
|---|---|---|---|
| 比較期缺失，Serialization | Apple INV R1 的 t0025-r009、Walmart INV R1 的 t0052-r008 在實際 A15 payload 只有 FY2025，原表另有 FY2024 | 模型無法從該列核對兩期 | Adapter 按原表期間序列化。保留舊答案供比較 |
| 數值未進 Merger，Candidate Generation | Starbucks INV 的 t0025-r008 在 A15，Stage 6 原型沒有 INV Structured Track，Semantic Track 只含 Paragraph | R1 表格在 Top 15 前已流失 | 6A Guard，6C 使用 Verified 列保護 |
| 找到金額卻漏敘述，Ranking | Starbucks OCF R2 的 p0487 全域第 37，金額 t0026-r024 第 2，參見 BC-33 | 原答無法解釋變動 | 敘述支線與重排找回段落。效果不能推廣至所有題 |
| 混淆流動性，Parsing／Evaluation | Starbucks CA t0025-r015 與 CL r031–r034 序列化帶有不適用的流動前綴 | A15 將遞延所得稅、非流動長債等列為流動 | 通用原表邊界取到流動科目小計。未知表格仍可能無法定位 |
| 分部當合併，Scope | Apple REV 的 p0287 只談美洲，p0303 與 p0309 談產品或服務 | 不能單憑局部說明回答整體原因 | 保留局部背景及 R2 缺口 |
| 毛利／目標當實績，Generation | Apple OPM 的 p0315、p0318 談毛利率。Walmart OPM 的 p0371、p0382 談目標，p0426 談分部費用率 | 業務目標或其他口徑被讀成合併利益率原因 | 來源覆核，Walmart 定稿分列背景並保留缺口 |
| 現金流與期末餘額混用，Evaluation | Starbucks INV R2 誤用 p0487 現金流說明，BC-26。p0648 準備餘額亦非整體存貨原因，BC-27 | LLM 回 supported 也可能導致錯誤歸因 | 口徑檢查降為 unsupported。一般化原因判斷仍需覆核 |
| 指標與引用遺漏，Payload／Generation | Apple、Walmart OPM 只有分子與分母。Starbucks INV 已驗證兩期仍被最終答案漏寫。三次把 metric ID 當引用 | 評估低估 R1，或輸出不完整／引用不合法 | 傳入已驗證指標，由 Python 固定組裝。已知 metric ID 可經對照還原來源，未知引用仍拒絕 |

逐題的 `payload.passages`、`registry`、`final_answer` 保存在 [原始結果目錄索引](Stage6_Experiment_Traceability.md)。BC-30 記錄數值精度與固定組裝的早期案例。BC-32 記錄索引回傳完整性，不能以通過映射推論引文支持。

## 4｜Design Rationale

**Semantic Similarity ≠ Accounting Equivalence。** 表格標題、期末餘額和現金流調整可用相似詞描述，會計意義取決於原表與期間。R1 所需數值使用 Python 可重現的來源定位和選擇規則，才能核對單位、縮放與計算分母。

**Retrieval Success ≠ Evidence Sufficiency。** R2 多數要求管理階層的解釋，CA／CL R2 則是合併報表及日期。Embedding 和 Cross-Encoder 用於定位與排序原文，LLM 依題目提出支持程度。來源查核及口徑限制決定能否採納。找不到直接原文時，Unresolved 或明示缺口能保留已核對事實，避免為了完整而加入推測。

**Verified Evidence ≠ Correct Final Answer。** Candidate Merger 保護數值證據，評估 payload 傳遞期間、口徑和衍生指標，最後由 Python 放入可引用的數值。三者分別處理候選遺失、評估看不到數值與生成漏寫。同一組實驗的改進同時受這些變因影響。

## 5｜Development Timeline：Stage 6A → 6B → 6C

工作區的 main 尚無 commit，因此以保存的實驗、前後版本和開發日誌還原順序。Stage 5B 在 2026-12-02 的實驗鏈控制問句及模型兩個因子。OCF p0487 的 A/B/C/D 名次為 4/1/11/1；REV p0407 為 7/2/14/9；OPM p0399 為 5/3/4/1。OCF 使用既存 14 段，其他三題使用原 A15。支持採用原問句重排的決策，但沒有足夠跨題標註證明模型普遍優於 Embedding。[Stage 5B 結果](../s3-stage5b-controlled/result.json)

**6A Evidence Preservation。** 第一版 6C 前的 Stage 6 顯示 INV 從候選生成就遺失。6A 以人工核對的 Baseline IDs 優先保護、按 ID 去重、限制 15 位，記錄 overflow。六題保留 15 筆既有人工作業核對的列，沒有觸發真實超量案例。當時尚未具備 Python Verified 狀態，不能將 6B 的獨立驗證倒算成 6A 成果。[6A 結果](../s3-stage6a-protection/result.json)

**6B Structured Retrieval Prototype（開發日誌 2026-12-03）。** 通用映射指定 OCF 為 `NetCashProvidedByUsedInOperatingActivities`，存貨為 `InventoryNet`，利益為 `OperatingIncomeLoss`。總營收優先選 `Revenues`，也接受可唯一定位的標準營收概念。Walmart 同表另有 net sales，因此不能單靠其中一個字串採值。流動資產／負債從原表標題到 `AssetsCurrent`／`LiabilitiesCurrent` 小計，並要求組成可加總至小計。OPM 用同期間營業利益／營收，兩期比率差以百分點表示。[6B 原型](../s3-stage6b-cross-company/stage6b_prototype.py)

Company Facts 路徑比對 CIK、accession、10-K 及申報日，以及原始 iXBRL 的 period start/end、instant/duration、非維度 context、USD、scale 和可見儲存格。衝突或來源不足保留原因。Apple 單位宣告含每股與股數例外，Walmart 把單位放表內並將日期與年份分列。備援在隔離層正規化已印出的貨幣單位和日期，再走既有 Parser，仍對未改動的原表儲存格核對。停用 API 的首輪為 7/18，修正後為 18/18，和 API 路徑的 63 筆期間值一致。6B Merger 另以 16 筆必要列實測 overflow、Requirement 缺口及拒收 Unresolved。[6B 結果](../s3-stage6b-cross-company/result.json)

**6C Integration。** Adapter 為 Verified 財務列附加 R1、filing、原表引用和 Python 指標，Merger 保留該列後再用固定重排結果補位。離線回歸確認 18 題和 15 筆保護列。初輪配對中，AAPL、WMT 的 OPM 評估未讀到已算好的比例，整合版 R1 因此為 16/18。後續補完整報表名、指標、期間和來源，R1 達 18/18。原生成仍曾漏列 Starbucks 存貨兩期金額，因而另外執行 Python 固定答案組裝。[Adapter 回歸](../s3-stage6c-integration/regression.json) · [初輪](../s3-stage6c-integration/e2e/comparison.json) · [重評](../s3-stage6c-integration/final/comparison.json)

最終 runner 加入存貨口徑檢查。它依題目和引用文字區分現金流／營運資金與直接期末餘額解釋，有疑義就保留缺口。這是保守的題型限制，範圍小於通用會計分類器。結案逐項覆核之後再修 Walmart OPM 的口徑措辭。原始 17/18 可靠答案提升至 18/18，完整仍為 11/18。[評估程式](../s3-stage6c-integration/final/stage6c_final.py) · [離線組裝](../s3-stage6c-integration/final/assembly/result.json) · [結案版](../s3-stage6c-integration/final/closeout.json)

## 6｜Final Hybrid Architecture

```mermaid
flowchart LR
 Q["Question Bank"] --> A["6B 原表／iXBRL 與 Company Facts 核對，含 Parser 備援"]
 Q --> B["原問句向量、Paragraph 前 30、Cross-Encoder"]
 A --> P["Verified 列及 Python 指標"]
 P --> M["Merger 先保護數值，限制 15 段"]
 B --> M
 M --> L["LLM Requirement Evaluation"]
 P --> L
 L --> K["Python 口徑檢查及 Registry"]
 K --> G["LLM 回答、引用還原及攔截"]
 G --> D["離線固定組裝與人工覆核"]
 P --> D
```

| 模組 | 輸入到輸出 | 驗證與失敗處理 |
|---|---|---|
| 數值 | 10-K／Company Facts → 原表列、數值與 Python 衍生指標 | 驗證 context、單位及來源，不能確認則 Unresolved |
| 語意 | 原始題意及段落索引 → 前 30、重排分數及 Evidence ID | 分數只供排序。保留 accession 與來源 |
| Merger | Verified R1 與重排列表 → 入選池 | 先保護、ID 去重、容量不足回報 Overflow；不接受 Unresolved |
| 評估 | 題庫、入選 ID/原文及財務上下文 → 逐項狀態及引用 | Python 驗證引用及可執行口徑，保留 gaps |
| 答案 | 已驗證數值、保存生成主張與來源 → 結案答覆 | 指標引用還原原表。數字由離線程式固定組裝，語意主張另外覆核 |

Stage 6C 實驗以快照與重播串接，未把每一步發佈成正式 Graph。證據原表線索記在 6B 的 table/row、context ID、期間與連結。三張可單獨閱讀的圖見 [架構圖](Stage6_Architecture_Diagrams.md)。

## 7｜Experimental Design

固定三家公司 FY2025 申報及各自比較期。Starbucks 期間截至 2025-09-28／2024-09-29，Apple 為 2025-09-27／2024-09-28，Walmart 為 2025-01-31／2024-01-31。每家執行 OCF、REV、OPM、INV、CA、CL。每題一組 R1/R2，共 18 組配對。每一家公司兩臂共用文件、索引、原問句、模型選擇規則及回答提示，但選候選和財務上下文不同。A15 使用保存模型答案，整合版計入後續 Python 固定組裝及結案文字修訂。這衡量整套輸出流程，不能當作單模組消融。

6C 初輪的候選建置為 13 次 Embedding、104,438 tokens，逐項評估 36 次、86,680 tokens。後續配對回答批次另有評估及答案呼叫，三次答案重跑後保存用量合計 275,240 tokens。最後的數值組裝、來源覆核及定稿屬離線重播。沒有用這些量測推估正式環境成本或延遲。[初輪比較](../s3-stage6c-integration/e2e/comparison.json) · [後續評估](../s3-stage6c-integration/final/comparison.json)

評分接受與來源精度相符的四捨五入。R1 要求必要數值出現在答案。R2 Supported 要有範圍、期間相符的來源，Partial 代表只回答部分，Unsupported 代表候選無充分直接支持。Unresolved 是應保留的缺口。Not Verified 保留給尚未獨立核對或缺紀錄的結果。完整答案需要 R1/R2 都有足夠支持且無需改正的主張。可靠含缺口允許明示 R2 不足，但要求數值完整及無錯置主張。

## 8｜Quantitative Comparison

| 指標 | A15 | 整合版原 Claim Audit | 整合版結案 | 結案相對 A15 |
|---|---:|---:|---:|---:|
| R1 Supported，模型評估 | 11/18，61.1% | 18/18，100% | 18/18，100% | +38.9 pp |
| R2 Supported，獨立來源 | 10/18，55.6% | 11/18，61.1% | 11/18，61.1% | +5.6 pp |
| 必要數值完整 | 4/18，22.2% | 18/18，100% | 18/18，100% | +77.8 pp |
| 完整答案通過 | 2/18，11.1% | 11/18，61.1% | 11/18，61.1% | +50.0 pp |
| 可靠答案，允許明示缺口 | 4/18，22.2% | 17/18，94.4% | 18/18，100% | +77.8 pp |
| 答案含需更正主張 | 3/18，16.7% | 1/18，5.6% | 0/18，0% | −16.7 pp |

百分點由未四捨五入的分數計算。原表列出的 17/18 和 1/18 是定稿前的結果。結案檔只替換 Walmart Q_OPM 整合答案，故只影響可靠及更正兩項。R2 模型原判為 8/18 對 12/18，口徑檢查後為 8/18 對 11/18。這與獨立原表查核 10/18 對 11/18 是不同的評分欄位，尤其一筆日期或報表證據可由原表追溯，即使模型標 Partial。[初始主張](../s3-stage6c-integration/final/claim-audit/result.json) · [獨立 R2](../s3-stage6c-integration/final/source-review.json) · [結案](../s3-stage6c-integration/final/closeout.json)

| 分組 | 必要數值 A15 → 結案 | 完整答案 A15 → 結案 | 可靠含缺口 A15 → 結案 |
|---|---:|---:|---:|
| Apple（6） | 1→6 | 0→2 | 1→6 |
| Starbucks（6） | 2→6 | 1→5 | 2→6 |
| Walmart（6） | 1→6 | 1→4 | 1→6 |
| OCF（3） | 3→3 | 1→2 | 3→3 |
| REV（3） | 0→3 | 0→2 | 0→3 |
| OPM（3） | 1→3 | 1→1 | 1→3 |
| INV（3） | 0→3 | 0→0 | 0→3 |
| CA（3） | 0→3 | 0→3 | 0→3 |
| CL（3） | 0→3 | 0→3 | 0→3 |

## 9｜Qualitative Case Studies

| 案例 | 原始輸出 → 問題 → 根因 | 修正 → 新輸出 → 驗證 → 剩餘限制 |
|---|---|---|
| Starbucks INV | A15 把兩期餘額放在缺口欄，Stage 6 更曾漏掉 t0025-r008。模型誤用 p0487 | 保護表格並固定組裝。2024 USD 1,777.3M、2025 USD 2,185.6M、+22.97%。原表核對，p0487 攔為現金流口徑。期末原因仍未知 |
| Starbucks OCF | A15 有 t0026-r024 的兩期值，沒有第 37 名的 p0487 | 敘述支線找回 p0487，原文支持淨利下降、存貨增加與部分抵銷。回查完整段落，保留多個並列因素。無跨公司排序保證 |
| Starbucks CA／CL | A15 把 t0025-r015 遞延所得稅，以及 r031–r034 非流動負債等混入流動科目 | 原表 section、小計、期末日共同判斷。整合版 CA／CL 明細與總額均可追溯。原始快取錯置前綴仍留在歷史證據 |
| Apple／Walmart OPM | 僅提供合併營收及營業利益，評估為 Partial／Unsupported | 已算好的 Python 值進 payload。Apple 31.51%→31.97%，Walmart 4.1677%→4.3096%，均有兩項來源。數值通過不補足原因 |
| Walmart OPM R2 | A15 把 p0371、p0382 的經營目標寫成實際原因，早期整合版又同列不同毛利與費用範圍 | 定稿按毛利率與分部費用率分列背景。p0426 為分部費用率，原表兩期比率維持。定稿重新核對，R2 仍為部分／缺口 |
| Apple／Walmart INV | A15 模型實收敘述只含當期 t0025-r009／t0052-r008，兩期存在於完整原表 | Adapter 序列化兩期並核對來源。Walmart 54.892→56.435 十億美元。不能將先前錯誤歸因為模型漏讀已傳入的比較期 |
| Microsoft Holdout | 凍結後使用 FY2025 10-K，accession 0000950170-25-100235。API 路徑 CA 應收帳款列名中的備抵被識別成同期間額外 fact；Parser 原報表標題未匹配 | 按驗收保留 Unresolved。API 5/6，Parser 0/6。此為修正前的凍結基準，後續 Stage 7 回歸另列 |

來源依各案例的 Evidence ID 與 `payload.passages` 核對。[案例與引用索引](Stage6_Experiment_Traceability.md)

### Stage 7 後續驗證與結案

Microsoft 修正金額欄選取、中間小計與 Parser 表頭辨識後，兩路各 6/6，原三家公司兩路各 18/18。再凍結規則並用未參與開發的 Costco FY2025 10-K 測試，Company Facts 和純 Parser 各 6/6，19 筆不重複期間值與原表引用一致。這組測試涵蓋結構化 R1，Costco 尚無 A15／Hybrid 最終答案對照。[Costco Holdout](../stage7-costco-holdout/README.zh-TW.md)

## 10｜Limitations and Threats to Validity

- **Internal Validity。** 比較兩套最終輸出流程，整合版額外使用已驗證財務上下文及離線組裝，無法把總改善單獨歸因於 Cross-Encoder 或 Structured Retrieval。部分結果來自保存回應，Claim Audit 包含人工題組判準。對模型的精確服務快照與獨立覆核者一致度缺少驗證紀錄。
- **External Validity。** 樣本只有開發時已知的三家公司，Apple、Walmart 索引表格為已核對子集。Microsoft 顯示未知格式的失敗，現有案例不代表跨行業、其他年度或其他會計準則的效能。
- **Operational Limitations。** 正式 Graph、端到端監控與部署、負載下的延遲、成本、快取更新、來源不一致與失敗重試皆需獨立驗收。LLM Supported 是評估輸出，不能視為原文覆核。

## 11｜Conclusion and Development Decisions

**Validated。** 固定案例的數值來源選擇、R1 Python 組裝、15 筆保護證據、Overflow 和 Claim Audit 皆有可重播證據。**Partially Validated。** R2 直接支持達 11/18，七題明示缺口。**Not Generalized。** 未知公司 Fact Selection 和 HTML Parsing 仍有已知失敗。**Not Production Validated。** 尚無部署驗收。

保留 Hybrid 設計與隔離原型。凍結此輪 Canonical Mapping、Cross-Encoder、Merger、題庫及已評分對照資料。若要推進，優先修通用原表標籤與數值欄位辨識，並以新的未知公司驗證。固定案例的結案狀態為 **Fixed-Case Integration Validated**，Stage 7 數值泛化已通過一份新增申報，跨公司完整問答及正式部署仍未驗證。[交接](Stage6_Handoff_and_Open_Issues.md) · [可追溯索引](Stage6_Experiment_Traceability.md)
