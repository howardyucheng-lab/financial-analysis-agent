# 離線 2×2 授權重放結果（A0／F0／A1／F1）

日期：2026-12-15。凍結：`FREEZE.json`（計畫與重放程式在讀取任何結果前凍結）。

- 付費 API 呼叫：0。正式引擎、解析器、提示都沒有修改，沒有部署，也沒有讀取 held-out 的 9 家公司。
- 判定由 Claude 完成，待開發者覆核。**通過以下門檻不足以作為部署依據。**

## 1. 重放範圍與保真度（R0）

| 項目 | 筆數 |
|---|---|
| 保存的紀錄中，有候選段落和 Mini 輸出的 | 154 |
| 已重放 | 144 |
| 　其中與保存結果逐筆一致（R0 通過） | **127**，包含主要資料 42/42 |
| 　不一致（舊版引擎產生的紀錄，見第 1.1 節） | 17 |
| 無法重放（第 1.2 節） | 10 |

### 1.1 R0 不一致的 17 筆

這些紀錄是由舊版引擎產生的。之後的修正（BC-61 會計口徑否決、BC-62 指標否決等）改變了結果，所以現行引擎無法重現保存的決定。依規則，它們**不列入候選規則的主要評估**。我仍把它們當作對照組，比較「現行引擎」與「候選規則」：

- 17 筆中，候選規則都沒有改變現行引擎的任何決定（`control-results.json`）。
- 兩個歷史錯誤授權對照組就在其中：

| 對照組 | 保存結果（舊引擎） | 現行規則 | 候選規則 |
|---|---|---|---|
| BC-61 VZ p0263（淨利口徑） | direct／explicit_consolidated（錯誤授權） | 拒絕／`unconfirmed_accounting_basis` | 拒絕（未改變） |
| BC-62 MDLZ p0349（指標） | partial／explicit_consolidated（錯誤授權） | 拒絕／`financial_metric_mismatch` | 拒絕（未改變） |

### 1.2 無法重放的 10 筆（逐筆列出，沒有排除）

| 紀錄 | 原因 |
|---|---|
| final-answer-step5 的 AAPL Q_REV_001、CAT Q_OCF_001 | 沒有保存財報 HTML |
| m4-live-orcl 的 var-rehearsal SBUX Q_NET_001、Q_OCF_001 | 執行資料夾缺少 settings.json 或 structured.json |
| s3-mvp-delivery 的 live-first、live-verified Q_OCF_003 | Q_OCF_003 走客觀核對路徑，不經範圍授權，重放程式沒有處理這條路徑 |
| stage6c-mvp-live 的 nvda-live 4 題 | 舊格式，沒有 `fiscal_metadata` |

### 1.3 其他對照組

| 案例 | 能否重放 | 結果 |
|---|---|---|
| BC-60 VZ p0224（偽陰性） | 可以（`final-e2e`、`bc61-final-e2e`） | A0、A1 都拒絕。VZ 路徑沒有 Item 7，而且 Sol 沒有執行，所以候選規則無法補救 |
| BC-56 已知限制 UNP p0212（偽陰性） | 可以（`final-e2e`、`three-company-bc56-e2e`） | A0、A1 都拒絕。Sol 沒有執行，引文也沒有寫出 2025 |
| BC-75 SHW（錯誤授權風險） | 沒有保存的引擎紀錄，只能做規則層級測試 | 見第 4 節 |
| BC-50 CAT p0322（故障注入） | **不相容**：沒有保存引擎紀錄和 HTML，Sol 輸出是 scope-override 格式，沒有 basis 和 target_basis 欄位 | 以假設路徑做規則層級探測：現行規則以 `company_level_section` 授權，候選規則不會參與 |
| V1.1 semantic shadow 案例（H32 等 50 個 held-out 與 30 個 dev 案例） | **不相容**：Sol 和 Mini 用的是 shadow 實驗的提示和輸出格式，不是引擎的格式 | 以注入方式改測同一類錯誤，見第 3 節 |

## 2. 2×2 結果：改變的授權決定

R0 通過的 127 筆中，候選規則共評估了 44 次 `unconfirmed_financial_scope`，只改變其中 5 個決定，全部在主要資料中。**既有授權 100% 不變。**

| 組別 | 決定 | 原拒絕理由 | 證據原文要點 | Mini | Sol（support／basis／target_basis／period） | 硬衝突檢查 | 新決定 | 正確性 |
|---|---|---|---|---|---|---|---|---|
| A1、F1 | CF Q_INT_001 p0430 | unconfirmed（標題是 CF 頁首） | "Interest expense was $155 million in 2025 compared to $121 million in 2024. The increase of $34 million was due primarily to …" | direct | direct／consolidated_interest_expense／相同／true | 6/6 通過 | **direct** | ✓ 合併利息費用的原因 |
| A1 | DVN Q_NET_001 p0289 | unconfirmed（標題層級遺失） | "From 2024 to 2025, realized prices contributed to an approximately $1.3 billion decrease in earnings …" | partial | partial／consolidated_net_income_before_NCI／相同／true | 6/6；其後的口徑否決也通過 | **partial** | ✓ 淨利的一個驅動因素；p0286 的引言說明 earnings 指 net earnings |
| F1 | DVN Q_NET_001 p0287 | 同上 | "From 2024 to 2025, the change in volumes contributed to a $1.4 billion increase in earnings …" | partial | partial／同上 | 6/6；口徑否決通過 | **partial** | ✓ 同上 |
| F1 | RTX Q_OPI_001 p0305 | unconfirmed（引文含 "segments"） | "The increase in Operating profit of $2.8 billion in 2025 compared to 2024 was primarily driven by …" | direct | direct／consolidated_operating_income／相同／true | 6/6 通過 | **direct** | ✓ 合併營業利益的完整說明 |

| | A0 → A1 | F0 → F1 |
|---|---|---|
| 補救的證據件數 | 2 | 3 |
| 補救的題數 | 2（CF 利息、DVN 淨利） | 3（CF 利息、DVN 淨利、RTX 營業利益） |
| 新增錯誤授權 | 0 | 0 |
| 引文逐字 | 2/2 | 3/3 |

- 4 個不同段落都在預測名單內。重放前寫下的預測（第 2.3 節）與結果完全一致。
- 補救的題目以前都是「授權偽陰性」棄答。被授權只代表證據可用，最終回答是否正確，要靠端到端驗證確認。
- DVN 淨利的「earnings」被解讀為淨利，這一點請開發者特別覆核。

### 2.1 仍未補救的偽陰性（主要資料）

| 段落 | 原因 |
|---|---|
| CF p0410（營收，Direct） | Sol 沒有執行（只有 Mini） |
| RTX p0422、p0423（營業現金流） | Sol 沒有執行 |
| DVN p0281（營業現金流） | Sol 沒有執行。這段本來就只是背景，拒絕的結果正確 |

這些都要等解析器修正，或另外決定是否送交 Sol（會增加 LLM 呼叫）。

### 2.2 分部標題防護攔下的有效證據

- **0 件**。這項防護攔下的有 MDLZ p0365（AMEA > Europe）和 PEP p0304（Asia Pacific Foods），兩者都是分部或地區證據，不能說明合併指標。
- 這兩件也同時沒有通過其他條件，分部標題防護都不是唯一的拒絕原因。

## 3. 硬衝突注入（`injection-results.json`）

從 RTX p0305 這個真實的補救案例出發，一次只改一項事實。17 項中 16 項符合預期，1 項不適用：

| 注入 | 預期 | 結果 |
|---|---|---|
| 原樣（對照） | 授權 | 授權 ✓ |
| 引文中一個數字被改 | 拒絕 | 拒絕（引文逐字） ✓ |
| 段落文字與財報不符 | 拒絕 | 拒絕（來源身分） ✓ |
| 段落 ID 不在財報中 | 拒絕 | 拒絕（例外，引擎會把這題標為評估失敗） ✓ |
| **真實的 Sol 期間錯誤**：p0306（2024 對 2023），Sol 給 `period_matches: true` | 拒絕 | 拒絕（沒有提到目標年度；只有前一年度） ✓ |
| Sol 的 period_matches 為 false、support 為 none、basis 是分部、target_basis 不是合併或是 unknown、Sol 沒有執行 | 拒絕 | 全部拒絕 ✓ |
| Mini 沒有提名 | 拒絕 | 拒絕 ✓ |
| 段落不在 MD&A | 拒絕 | 拒絕 ✓ |
| 最深標題是 iXBRL 分部成員（Collins Aerospace） | 拒絕 | 拒絕 ✓ |
| 路徑只有不可靠的「SEGMENT REVIEW」（不是分部成員） | 授權 | 授權 ✓（不可靠的章節資料不會造成否決） |
| Mini partial、Sol direct | 授權為 partial | partial ✓ |
| V1.1 H32 類型：RTX p0317「…includes the following:」，引言本身沒有說明原因，兩個模型都提名 | — | **不適用**：**現行規則**已經以 `company_level_section` 授權，候選規則根本不會參與 |

指標否決（BC-62）、口徑否決（BC-61）、現金流方向衝突在授權角色決定之後才執行，所以不在這裡注入，而是由第 1.1 節的真實紀錄驗證。

## 4. 必須明白說明的風險：BC-75

- **BC-75 只用第一句時**（與 Bad Case 紀錄相同）：現行規則就會以 `company_level_section` 授權。這是**既有的**錯誤授權風險，候選規則不會參與，不會讓它更好，也不會更糟。
- **BC-75 用完整段落時**：段落中出現 "United States"、"region"，現行規則拒絕為 `unconfirmed_financial_scope`，所以候選規則會參與。
  - SHW 沒有保存的 Mini／Sol 輸出，無法知道模型實際會怎麼判斷。
  - 如果**兩個模型都錯判**為合併口徑，候選規則**會授權**。最深標題是「RESULTS OF OPERATIONS」，不是分部成員，所以分部標題防護擋不下來；引文的主詞「Paint Stores Group」雖然是 iXBRL 分部成員，但候選規則不檢查引文主詞。
- 結論：在這類情況下，語意條件是唯一的防線。這符合「語意一致只是必要條件」的定位，但也表示候選規則有**殘餘風險**：它取決於模型不犯錯。
- 若把「引文提到 iXBRL 分部成員名稱」也當成硬衝突，會連帶拒絕有效證據。例如 RTX p0305 提到「Raytheon Contract Termination」，而 Raytheon 是分部成員名稱。所以我沒有修改已凍結的規則，只在這裡記錄這個取捨。

## 5. 驗收標準

| 代號 | 標準 | 結果 |
|---|---|---|
| R0 | 基準重放逐筆一致 | 主要資料 42/42；全部 127/144，不一致的 17 筆是舊版引擎紀錄，已列出 |
| P1 | 新增錯誤授權 = 0 | **通過**：5/5 判定正確 |
| P2 | 歷史錯誤授權對照維持拒絕 | **可重放的 2 件（BC-61、BC-62）通過**。BC-50 不相容，無法驗證 |
| P3 | BC-75 不比現行更糟 | **有條件**：第一句的情況不變；完整段落的情況，只有在兩個模型都錯判時才會更糟，而且缺少實際模型輸出可以驗證 |
| P4 | 既有授權不變 | **通過**（127 筆，以及 17 筆舊紀錄的現行結果） |
| P5 | 引文 100% 逐字，並提到目標年度 | **通過**（5/5） |
| E1 | 至少 1 件真正有效的補救 | **通過**：4 個段落、3 題 |

## 6. 解析器問題（與授權規則分開記錄，本輪不修改）

| 問題 | 影響的證據 | 說明 |
|---|---|---|
| CF：每頁頂端重複的公司名稱被當成章節標題 | p0410、p0430 | 覆蓋了真正的「Consolidated Results of Operations」；斜體小標題「Net Sales」「Interest Expense」也沒有被辨識。如果路徑正確，現行規則就會以 `explicit_consolidated` 授權 |
| DVN：標題層級遺失 | p0287、p0289 | 「Production Volumes」「Realized Prices」被放在與「Results of Operations」同層 |
| RTX：章節錯置 | p0422、p0423（以及 2025 年的 Raytheon 段落） | 流動性和現金流段落被放在 SEGMENT REVIEW 之下，2025 年的 Raytheon 說明被放在「2024 Compared with 2023」之下 |
| MSI：BC-76 | （本輪資料未涉及） | 「Item 7:」冒號 |

建議另立解析器的章節資料調查，並為 CF 頁首和 DVN 層級遺失各登記一個 Bad Case。

## 7. 結論與下一步建議

- 候選規則達到了預先寫下的預期：補救 3 題、4 個有效段落，沒有新增錯誤授權，既有授權都不變。
- 但效果有限，而且有殘餘風險：
  - 只有 Sol 有執行的題目才能補救；
  - BC-75 這類情況要靠模型不犯錯；
  - V1.1 的 H32 類型引言問題，在現行規則下本來就存在。
- **不建議據此直接部署。**若要繼續，下一步是付費的端到端驗證，用來確認補救的證據能不能轉成正確、有依據的回答，並在相同條件下觀察 BC-75 類型的風險。這需要另外提出計畫並取得核准。
