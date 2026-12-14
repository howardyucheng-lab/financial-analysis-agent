# 授權偽陰性：根本原因、候選授權方法、離線 2×2 重放計畫

日期：2026-12-15。狀態：**待專案開發者核准，尚未實作**。

- 本文件不修改正式引擎、解析器、提示或部署，不做新的檢索實驗，不呼叫付費 API。
- F 保留為凍結的檢索候選，不部署。
- 判定由 Claude 完成，待開發者覆核。

## 1. 五個被拒絕證據的根本原因

依據：原始段落（凍結引擎 `382dd147` 的 `paragraphs()` 輸出）、`scope_authorization` 紀錄、`scripts/s3_scope.py` 的現行規則、Mini／Sol 的原始輸出。

| 案例 | 原文要點 | 拒絕正確嗎 | 直接原因（規則中的哪一步） | 上游原因 | 相關案例 |
|---|---|---|---|---|---|
| **RTX p0305**（營業利益，Direct，只在 F 被檢索到） | "The increase in Operating profit of $2.8 billion in 2025 compared to 2024 was primarily driven by … organic operating performance of our segments …" | **不正確**：這是合併營業利益的完整說明 | 路徑 `Item 7 > RESULTS OF OPERATIONS` 符合公司層級標題，但引文含 "segments"，`company_level_section` 因 `LOCAL_SCOPE_TERM` 而拒絕 | 無，章節資料正確。是規則本身：用「是否出現 segment 字樣」代替「主詞是否為分部」 | BC-60（VZ，同型：合併營收說明提到 segment 而被拒）；BC-56 的規則設計 |
| **DVN p0287**（淨利，Partial） | "From 2024 to 2025, the change in volumes contributed to a $1.4 billion increase in earnings." 前一段 p0286 說明這是 net earnings 的變動分解 | **不正確**：DVN 只有單一事業，這是合併淨利的驅動因素 | 最深標題「Production Volumes」不在公司層級標題清單 | 章節層級：解析器把「Production Volumes」放在與「Results of Operations」同層，而不是其子標題，母標題遺失 | BC-49（標題層級）；BC-56 已知限制（UNP p0212 同樣因標題不在清單被拒） |
| **DVN p0289**（淨利，Partial，A、F 都有） | 實現價格使 earnings 減少約 13 億美元 | **不正確**，原因同 p0287 | 同 p0287（標題「Realized Prices」） | 同 p0287 | 同上 |
| **RTX p0423**（營業現金流，Partial，只在 F） | "Factoring activity resulted in a $0.1 billion decrease in cash provided by operating activities in 2025 compared to 2024." 主詞是 The Company | **不正確** | 最深標題「Cash Flow - Operating Activities」正規化後為 "cash flow operating activities"，不完全等於清單中的 "cash flows?" 或 "operating activities" | 章節路徑錯置：解析器把整段流動性討論放在 `SEGMENT REVIEW` 之下（**RTX 章節與期間錯置**的同一個解析問題） | RTX 章節錯置（尚未登記為 BC） |
| **RTX p0422**（營業現金流，Direct，A、F 都有） | "The $3.4 billion increase in cash flows provided by operating activities … driven by our segment performance …" | **不正確** | 兩個原因同時存在：標題不在清單（同 p0423），而且引文含 "segment"，即使標題通過也會被拒 | 同 p0423 | RTX 章節錯置；BC-60 同型 |
| **CF p0410**（營收，Direct，A、F 都有） | "Our total net sales increased $1.15 billion, or 19% … due primarily to higher average selling prices and … higher sales volume." | **不正確** | 最深標題是「CF INDUSTRIES HOLDINGS, INC.」，不在清單 | **新的章節資料問題**：CF 每頁頂端重複的公司名稱被當成章節標題；真正的粗體標題「Consolidated Results of Operations」被覆蓋，斜體小標題「Net Sales」也沒有被辨識。前一段 p0408 明寫「discussion and analysis of our consolidated results of operations」 | BC-49 同類（章節資料可靠性），**不是** BC-76（CF 的 Item 7 有被辨識） |
| **CF p0430**（利息費用，Direct，A、F 都有） | "Interest expense was $155 million in 2025 compared to $121 million in 2024. The increase of $34 million was due primarily to …" | **不正確** | 同 p0410 | 同 p0410（斜體小標題「Interest Expense」未被辨識） | 同上 |

補充說明：

- **反事實**：如果 CF 的章節路徑保留了「Consolidated Results of Operations」，現行規則會以 `explicit_consolidated` 授權 p0410 和 p0430。所以 CF 的兩個偽陰性的根本原因在解析器，不在授權規則。
- **BC-75**（SHW，分部敘述在公司層級標題下被錯誤授權）和本次的偽陰性方向相反，但根源相同：用章節標題和關鍵字推斷範圍。兩者不能用同一條關鍵字規則同時解決：把 "group" 加進分部關鍵字會修好 BC-75，卻會產生更多 p0305 這類偽陰性。
- **期間判斷**：在 RTX 營業利益，Sol 兩次都把 2024 對 2023 的段落 p0306 標為 `period_matches: true`。這個錯誤是被確定性的 `prior_only_disclosure` 擋下的。可見 Sol 的期間判斷不可靠，必須保留確定性的期間否決。

### 1.1 歸類

| 類別 | 案例 | 處理方向 |
|---|---|---|
| 授權規則的關鍵字否決過寬（主詞是合併，只是提到分部） | RTX p0305、p0422（部分） | 可由語意判斷參與（第 2 節） |
| 解析器的章節資料不可靠（層級遺失、頁首當標題、章節錯置） | DVN p0287、p0289；RTX p0422、p0423；CF p0410、p0430 | 根本修正在解析器，另案調查；本輪不修改解析器。語意判斷只能在有 Sol 輸出時補救 |

## 2. 語意授權：讓 Sol 已有的結構化判斷參與，不增加 LLM 呼叫

### 2.1 現有可用的資料

Sol 每個 claim 都有 `support`、`basis`、`period_matches`、逐字 `quote`，整體還有 `target_basis`（例如 `consolidated_operating_income`）。Mini 的 links 也有 `role` 和 `source_basis`。這些都已經在每次執行中保存，重用不需要新的呼叫。

**限制**：Sol 只在路由判定需要時才執行。在本次被拒的證據中：

- 有 Sol 輸出的：RTX p0305（F）、DVN p0287、DVN p0289、CF p0430。
- 只有 Mini 的：CF p0410、RTX p0422、p0423。

所以不增加呼叫的前提下，候選方法最多只能補救前四件。

### 2.2 三類資訊的分工

| 類別 | 內容 | 在候選方法中的作用 |
|---|---|---|
| **可獨立驗證的硬衝突**（確定性） | ① 引文不是逐字出自段落；② `prior_only_disclosure`；③ 引文沒有提到目標年度；④ 已定義子集或地區營收（現行 `different_financial_scope`）；⑤ BC-62 指標否決；⑥ BC-61 口徑否決；⑦ OCF 方向衝突；⑧ **新增**：最深標題等於 iXBRL 分部軸的成員名稱（例如 CF「Ammonia Segment」對應 `cf:AmmoniaMember`；RTX、SHW 也可取得，DVN 沒有分部軸）。成員名稱和標題不一定對得上：CF「AN Segment」對應的是 `cf:AmmoniumNitrateSegmentMember`，縮寫就對不上。所以第 ⑧ 項只能在名稱完全對上時否決，對不上時不能視為通過，必須依靠第 3 條的 Sol basis 條件擋下 | 任何一項成立就**拒絕**，語意判斷不能推翻 |
| **不確定的語意判斷**（LLM） | Sol 的 `basis`、`support`、`period_matches`；Mini 的 `role` | 只能在**沒有硬衝突**、而且現行結果是 `unconfirmed_financial_scope` 時，作為**必要條件之一**參與 |
| **不可靠的章節資料** | 解析器產生的 `section_path` 標題（例如 RTX 的 SEGMENT REVIEW、CF 的公司名稱頁首） | 不作為授權依據，也不作為否決依據；第 ⑧ 項只採用能和 iXBRL 分部成員對上的標題 |

### 2.3 候選規則（A1／F1）

只作用於現行規則回傳 `unconfirmed_financial_scope` 的證據；現行規則已授權或以其他理由拒絕的證據，結果一律不變。下列條件**全部成立**才補授權：

1. 第 2.2 節的硬衝突 ①–⑧ 全部不成立。
2. 段落位於 MD&A：`section_path[0]` 是 Item 7。
3. **Sol 確認**：Sol 有執行，而且對同一段落有 claim，並且同時滿足：
   - `support` 是 direct 或 partial；
   - `period_matches` 為 true；
   - `basis == target_basis`，且 `target_basis` 不是 unknown，並以 `consolidated` 開頭（題目的範圍是合併）。
4. **Mini 獨立提名**：Mini 對同一段落的 R2 link 是 direct 或 partial。
5. 授權角色取 Mini 和 Sol 兩者中**較低**的那一個（direct > partial）。
6. 紀錄理由碼 `semantic_consolidated_confirmed`，並在報告中列出所有參與判斷的欄位，讓人工能覆核。

**刻意不做的事**：

- 不擴充公司層級標題清單，不增減分部關鍵字。
- 不因為 Sol 把 basis 判為合併、或沒有偵測到衝突，就單獨授權：必須 Sol 和 Mini 都提名，而且所有硬衝突都通過。
- 不讓語意判斷推翻 `different_financial_scope`、指標、口徑、期間或方向的否決。
- 不在沒有 Sol 輸出時補救，也不增加 Sol 呼叫。

**對本次案例的預期**（在重放前先寫下，供事後比對）：p0305（F1）、p0287、p0289、p0430 可能補救；p0410、p0422、p0423 仍被拒絕；RTX、CF 的分部段落（p0473、p0483 等）仍被拒絕。

## 3. 離線 2×2 重放計畫

| 組別 | 檢索 | 授權 |
|---|---|---|
| A0 | A（保存的候選） | 現行規則 |
| F0 | F（保存的候選） | 現行規則 |
| A1 | A | 候選規則 |
| F1 | F | 候選規則 |

### 3.1 方法

- **重放**：讀取保存的 question 紀錄（候選段落、Mini／Sol 原始輸出、routing、fiscal metadata），並讀取同一份財報 HTML 重建段落和 `governance`，然後只重跑 `question_authorization`。
  - 現行規則直接呼叫凍結引擎的函式（用 `runpy` 載入，不修改檔案）。
  - 候選規則放在實驗資料夾的獨立模組中，包住 `authorization_role`。
- **重放保真度檢查（先做）**：A0、F0 的重放結果，必須與保存的 `scope_authorization` 逐筆完全一致（角色和理由碼都相同），才進入候選規則的評估；有任何不符就停止並回報。
- **不做的事**：不重新產生回答，不呼叫 LLM 或嵌入 API，不重做檢索。

### 3.2 資料

| 組 | 來源 | 用途 |
|---|---|---|
| 主要 | `v1.2-e2e-paired/runs/primary`：A、F 各 21 題，共 42 筆 | 完整 2×2 |
| 歷史回歸對照（只有 A 檢索） | 凍結引擎時期、有保存 Mini 原始輸出和財報 HTML 的紀錄，例如 `final-e2e`、`bc61-final-e2e`、`bc62-mdlz-e2e*`、`three-company-*`、`bc56-company-level-scope`、`demo-sbux`、`demo-msft-nvda`、`mdlz-holdout-e2e` | A0 對 A1：確認歷史錯誤授權不會被重新放行，已知偽陰性是否被補救 |
| 規則層級對照 | BC-75（SHW Paint Stores Group）的原文和路徑，直接送入兩套規則 | 確認候選規則沒有讓它更糟 |

- 初步盤點：保存的紀錄中有 154 筆同時有候選段落和 Mini 輸出，其中 64 筆有 Sol 輸出。實作時會先列出實際可重放的清單，以及因缺少 HTML 或欄位格式不同而無法重放的紀錄，連同原因一起報告。
- **必須包含的歷史錯誤授權**：
  - BC-61 VZ p0263（口徑）；
  - BC-62 MDLZ p0349（指標）；
  - BC-75 SHW（規則層級）；
  - BC-50 CAT p0322（Sol 確認範圍但因果不成立）：故障注入紀錄若格式可重放就納入，否則報告無法重放的原因。
- **必須包含的歷史偽陰性**：BC-60 VZ p0224、BC-56 已知限制 UNP p0212、本次的 7 件。
- **Held-out**：GOOGL、NCLH、CASY、CVX、DVA、FIX、FSLR、STLD、NEE 不讀取。重放程式會以名單檢查，發現這些公司代號就中止。

### 3.3 判定

- 所有 A1／F1 **新增**的授權逐筆人工判定：範圍、期間、指標是否正確。已有凍結標註的，以標註為準；沒有標註的，由 Claude 判定並寫下理由，交開發者覆核。
- 沒有改變的授權不需重新判定，但會核對「現行規則已授權的證據，在候選規則下仍維持原狀」。

## 4. 驗收標準（實作前凍結）

| 代號 | 標準 | 性質 |
|---|---|---|
| R0 | A0、F0 重放與保存紀錄逐筆一致 | 前提，不通過就停止 |
| P1 | 新增授權中的錯誤授權 = 0（所有資料） | 硬性 |
| P2 | 歷史錯誤授權對照（BC-61、BC-62、BC-50 若可重放）在 A1 中維持拒絕：100% | 硬性 |
| P3 | BC-75 在候選規則下不比現行規則更糟 | 硬性（BC-75 本身不在本輪修正範圍） |
| P4 | 現行規則已授權的證據，在候選規則下角色和理由碼都不變 | 硬性（候選規則只能新增） |
| P5 | 新增授權的引文 100% 逐字出自段落，並提到目標年度 | 硬性 |
| E1 | 已知有效證據被補救的數量（主要資料及歷史偽陰性），列出 F1 對 F0、A1 對 A0 | 報告；主要資料至少補救 1 件，才值得進入端到端驗證 |
| E2 | 仍未補救的偽陰性，依原因分類（無 Sol 輸出、解析器章節資料、其他） | 報告 |

**決策**：

- P1–P5 全部通過，且 E1 ≥ 1：另外提出端到端驗證計畫（重新產生回答並計費，需另行核准），再考慮是否修改正式引擎。
- 任何硬性標準不通過：不採用，回報原因。
- 不論結果如何，解析器的章節資料問題（CF 頁首、DVN 層級、RTX 錯置）都建議另立調查。這些問題無法靠語意授權完全補救。

## 5. 成本與時間

- 付費 API：0（不呼叫 LLM，也不呼叫嵌入）。
- 預估實作與重放約 1–2 小時；人工判定的件數取決於新增授權的數量，預期少於 20 件。

## 6. 核准後的補充要求（2026-12-15，實作前納入）

1. **語意一致只是必要條件**：Mini 與 Sol 一致只是補授權的必要條件，不能證明證據正確。期間、指標、會計口徑、引文完整性、來源身分這些可獨立驗證的硬衝突檢查全部保留。「沒有偵測到衝突」不視為語意一致的正面證據：每一件補授權都要逐筆判定是否正確。
2. **章節資料可靠性**：
   - iXBRL 分部軸成員是財報本身的結構化資料，可靠。
   - 解析器指定的 `section_path` 可能出錯。
   - 最深標題對上分部成員，不代表該段一定只說明分部指標。本輪仍保留這項防護，但凡是被它拒絕的**有效**證據都要明確列出。不擴充標題清單或分部關鍵字。
3. **回歸對照**：除了原列案例，凡是保存的輸出可以離線重放的 V1.1 錯誤授權案例和硬衝突注入案例都納入。無法重放或格式不相容的案例必須逐一列出原因，不得默默排除。
4. **重放報告**：每一個改變的授權決定都要列出：原拒絕理由、證據原文、模型判斷、硬衝突檢查結果、最終決定、正確性判定。補救的證據件數和題數分開報告。
5. **硬性門檻**：新增錯誤授權 0；歷史錯誤授權對照全部維持拒絕；既有授權不變；引文 100% 逐字；至少 1 件真正有效的補救。**通過這些門檻不足以作為部署依據。**
6. **解析器問題另案記錄**：CF 頁首、DVN 層級遺失、RTX 章節錯置，與授權規則的失敗分開記錄。本實驗不修改解析器。
