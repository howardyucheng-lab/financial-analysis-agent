# Presentation Prompts / 簡報 Prompt 紀錄

本文件只保存 Financial Analysis Agent 各開發階段已完整確認的投影片內容與 Canva Prompt。
它同時作為面試展示規劃及開發決策的參考。

## 使用方式

每個開發階段原則上產出兩張投影片：

1. 第一張說明業務問題、現況與重要發現。
2. 第二張說明設計決策、目標流程與驗證方式。

討論中的零散內容不寫入本文件。只有整張投影片的論點、資訊、版面與故事線都經專案開發者確認後，
才一次加入投影片內容與可交給 Canva 的 Prompt。完成後若要修訂，必須再次以整張投影片為單位更新。

## 簡報內容原則

- 從業務問題與決策出發，不以技術名稱作為故事起點。
- 每張投影片只傳達一個主要結論。
- 面試官應能在數秒內辨認角色、問題與設計重點。
- 區分事實、專案假設、設計決策及尚待驗證的內容。
- 不將 AI Agent 描述成能取代授信決策者或其他專業人員。
- 確定性計算、Agent 工作與人工責任必須清楚區分。
- 若內容過多、證據不足或故事線不清，本專案會在產生 Prompt 前先提出修改建議。
- 每次產生階段簡報前，檢查 `ai-assisted-development-log.md`。只標示已完成且有驗證紀錄的 AI 協作工作。
- 簡報需區分 AI 加速的工作、專案開發者保留的決策與驗證責任，不把 AI 協作描述成 AI 自主完成整個專案。
- 尚未實際完成的 AI 任務不得在簡報中標示為已完成。

---

# 階段一：業務流程探索與 Agent 適用性分析

## 投影片 1：從帳面盈餘到信用風險洞察

**狀態：Prompt 定稿**

### 投影片目的

說明個人作品所模擬的公開財報初步授信盡職調查情境、示意性人工分析流程及三個核心痛點。
本頁只定義業務問題，不介紹 Agent 或技術解法。

### 確認內容

- 主要使用者：法人金融授信分析人員。
- 資料範圍：企業多期公開財報及財報附註。
- 分析核心：盈餘品質，並以現金轉換、營運資金、償債能力及財務趨勢作為輔助訊號。
- 專案邊界：模擬初步財務審查，不取代最終授信決策。
- 核心問題：人工整合跨期間、跨報表及跨附註資訊，造成盈餘品質判讀耗時且不易追溯。

### Canva Prompt（英文指令、繁體中文投影片）

```text
Create one polished 16:9 opening presentation slide for a professional portfolio interview.

The prompt instructions are in English, but all visible slide content must be written in Traditional Chinese. Use English only for small supporting labels when truly helpful. Do not translate the main slide content into English.

Slide purpose:
Define the business problem behind a portfolio project that simulates a preliminary corporate credit due-diligence review using public financial statements. This slide must explain the current illustrative manual workflow and its pain points. Do not introduce the AI Agent solution or any technical architecture on this slide.

Add a clear project eyebrow above the main title:
「FINANCIAL ANALYSIS AI AGENT」

Treat this as the project identity, not as a claim that the current workflow is already automated.

Title:
「從帳面盈餘到信用風險洞察」

Subtitle:
「以公開財務資料模擬初步授信盡職調查流程」

Add a small, understated label near the subtitle:
「個人作品情境假設」

Place this concise business-context statement below the title area:
「法人金融授信分析人員需要透過企業多期公開財報，初步判斷帳面盈餘是否可靠，並辨識可能影響信用風險的財務訊號。」

Use a two-column main layout. The left column should occupy approximately 55% of the content width and show an illustrative five-step manual workflow. The right column should occupy approximately 45% and show three key pain points.

Left-column heading:
「示意性人工分析流程」

Show the following five steps as a clean vertical process with numbered stages and subtle arrows:

01「蒐集多期公開財報」
02「整理並核對財務數據」
03「交叉分析盈餘與相關財務訊號」
04「查找異常原因與附註證據」
05「整理初步風險觀察供人工覆核」

Under step 03, add a smaller supporting line:
「現金轉換｜營運資金｜償債能力｜財務趨勢」

Right-column heading:
「核心痛點」

Present these three pain points as three compact cards:

1.「資料分散、整理耗時」
Supporting text:「財務資訊散落於不同期間、報表與附註，需要人工整理及核對。」

2.「跨報表判讀複雜」
Supporting text:「盈餘品質必須結合現金流、營運資金、償債能力及趨勢交叉判斷。」

3.「結論與證據難以追溯」
Supporting text:「分析結果不一定完整保留數字、計算方式、來源位置及不確定性。」

Add a full-width takeaway band at the bottom with this exact conclusion:
「公開財報可以支持初步信用風險分析，但跨期間、跨報表與跨附註的人工整合，使盈餘品質判讀耗時且不易追溯。」

Visual direction:
- Use a restrained corporate-finance style suitable for an interview portfolio.
- Use a deep navy, warm white, and cool gray palette with muted dark orange only for pain-point emphasis.
- Keep the workflow in neutral blue and use dark orange accents for the three pain points.
- Use modern Traditional Chinese typography with a clear hierarchy and generous whitespace.
- Use only simple outline icons, such as financial statements, data validation, cross-statement comparison, document search, and evidence review.
- Keep icons secondary to the content.
- Make the slide readable when presented on a laptop screen.
- Add a subtle technology aesthetic through a faint data grid, thin data-flow lines, small connected nodes, or restrained translucent panels.
- The technology styling should feel analytical, modern, and credible rather than futuristic or decorative.
- Make 「FINANCIAL ANALYSIS AI AGENT」 clearly visible as the portfolio project identity while keeping the business-problem title dominant.

Do not:
- Add robots, AI brains, glowing circuits, futuristic graphics, or decorative technology imagery.
- Mention Python, RAG, LangGraph, Azure, model names, or technical architecture. The words 「AI AGENT」 may appear only in the project identity line.
- Add financial ratios, formulas, stock-price charts, investment recommendations, or lending decisions.
- Claim that this is an official bank workflow or a complete credit-assessment process.
- Replace the exact Traditional Chinese wording with generic marketing language.
- Add extra sections or long paragraphs.
```

## 投影片 2：AI Agent 在財務盡職調查中的角色

**狀態：Prompt 定稿**

### 投影片目的

說明確定性 Tools、AI Agent 與人工分析人員在目標流程中的責任邊界，並呈現資料、證據與決策三個控制點。

### 確認內容

- 確定性 Tools 負責資料驗證、財務計算及來源保存。
- AI Agent 負責確認範圍、協調 Tools、檢索證據及整理初步風險觀察。
- 人工分析人員負責資料例外、證據判斷、專業覆核及最終決策。
- Agent 不自行改寫數字、補造原因或作出最終授信決策。
- 核心原則：工具負責計算、Agent 負責協調、人員負責決策。

### Canva Prompt（英文指令、繁體中文投影片）

```text
Create one polished 16:9 presentation slide for a professional portfolio interview. This is slide 2 of a Financial Analysis AI Agent project and must visually match slide 1.

The prompt instructions are in English, but all main visible slide content must be written in Traditional Chinese. English may appear only in the project identity, role labels, and one short supporting statement.

Slide purpose:
Show where an AI Agent belongs in a preliminary financial due-diligence workflow. Clearly separate the responsibilities of deterministic tools, the AI Agent, and the human analyst. Emphasize that the Agent coordinates analysis but does not replace professional judgment or make final credit decisions.

Add this project eyebrow above the main title:
「FINANCIAL ANALYSIS AI AGENT」

Main title:
「AI Agent 在財務盡職調查中的角色」

Subtitle:
「工具負責計算、Agent 負責協調、人員負責決策」

Add this small English supporting statement:
「Tools calculate. The Agent coordinates. Humans decide.」

Use a three-lane swimlane diagram as the main visual. The swimlanes should be horizontal and clearly labeled:

Lane 1:
「Human Analyst｜人工分析人員」

Lane 2:
「AI Agent｜分析協調」

Lane 3:
「Deterministic Tools｜確定性工具」

Show one connected workflow moving across the three lanes. Use numbered nodes, directional arrows, and color coding to make ownership clear.

Workflow sequence:

01 Human Analyst:
「設定分析任務」

02 AI Agent:
「確認範圍並規劃分析」

03 Deterministic Tools:
「驗證財務資料」

From step 03, show a small exception route back to the Human Analyst:
「資料有誤 → 交由人工處理」

Continue the valid-data route:

04 Deterministic Tools:
「執行財務計算並保存來源」

05 AI Agent:
「辨識重要訊號並檢索證據」

06 AI Agent:
「整理初步風險觀察與資訊缺口」

07 Human Analyst:
「覆核並作出專業判斷」

Place three compact control-point cards on the right side of the slide:

Card 1 title:
「資料控制」
Card 1 text:
「期間、單位或幣別無法確認時，停止分析並交由人工處理。」

Card 2 title:
「證據控制」
Card 2 text:
「找不到充分證據時，標示資訊缺口，不自行推測原因。」

Card 3 title:
「決策控制」
Card 3 text:
「Agent 僅產生初步風險觀察，不作出最終授信決策。」

Add a full-width takeaway band at the bottom:
「AI Agent 的價值不是取代財務判斷，而是協調可驗證的計算與證據，讓分析人員將時間集中在例外處理與專業決策。」

Visual direction:
- Match slide 1 with a modern corporate-finance style and subtle technology aesthetic.
- Use deep navy, warm white, and cool gray as the base palette.
- Use deep navy for the Human Analyst lane, cyan or blue-violet for the AI Agent lane, and cool gray-blue for the Deterministic Tools lane.
- Use muted dark orange borders or icons for the three control-point cards.
- Use thin data-flow lines, connected nodes, subtle grid details, and restrained translucent panels.
- Make the ownership changes between lanes immediately understandable.
- Use modern Traditional Chinese typography, strong hierarchy, and generous whitespace.
- Keep all text readable on a laptop screen.

Do not:
- Make the AI Agent the sole center or decision-maker of the workflow.
- Depict the human analyst as only providing a final signature.
- Use robots, humanoid assistants, AI brains, neon circuits, holograms, or science-fiction imagery.
- Mention Python, RAG, LangGraph, Azure, model names, or implementation architecture.
- Add financial formulas, detailed ratios, investment recommendations, or a lending decision.
- Claim that this is an official bank workflow or a complete credit-assessment process.
- Replace the exact Traditional Chinese wording with generic marketing language.
- Add extra sections or long explanatory paragraphs.
```

---

# 後續階段

後續每個階段會沿用相同結構，記錄投影片目的、已確認決策、待確認內容、設計建議及最終 Canva Prompt。

## AI 協作揭露視覺規則

若某張投影片包含已由 AI 協助完成的開發工作，可使用小型 `AI 協作` 標籤，並在頁尾加入一句簡短說明：

> AI 協作加速初稿或重複性實作；範圍、核心決策與成果驗證由專案負責人完成。

詳細項目不全部擠入投影片，面試時以 `ai-assisted-development-log.md` 作為補充依據。

---

# 階段二：Agent MVP 與驗收方式

## 投影片 3：從股票代碼到可追溯風險觀察

**狀態：Prompt 定稿**

### 投影片目的

說明 Agent MVP 的端到端流程：從股票代碼取得官方結構化財務資料，執行固定基礎篩檢，
再由 Agent 辨識候選訊號、執行追加分析、形成優先調查事項、檢索證據並提出供人工覆核的調查建議。

### Canva Prompt（英文指令、繁體中文投影片）

```text
Create one polished 16:9 presentation slide for a professional portfolio interview. This is slide 3 of a Financial Analysis AI Agent project and must visually match slides 1 and 2.

The prompt instructions are in English, but all main visible slide content must be written in Traditional Chinese. English may appear only in the project identity and short technical labels.

Slide purpose:
Present the end-to-end Agent MVP. Show how a company identifier and review objective become validated structured financial data, deterministic financial screening, Agent-directed follow-up analysis, prioritized investigation items, evidence retrieval, and human-reviewed risk observations. The slide must make the Agent's role visible without implying that the Agent calculates financial ratios or makes lending decisions.

Add this project eyebrow:
「FINANCIAL ANALYSIS AI AGENT」

Main title:
「Agent MVP 設計：資料、工具與證據驅動的分析工作流」

Subtitle:
「結合官方財務資料、確定性計算、Agent 分析與人工覆核」

Use one clear left-to-right pipeline as the main visual. Divide the pipeline into four visually distinct ownership zones: User Input, Data and Validation Tools, AI Agent, and Human Review. Use numbered nodes, thin directional arrows, connected data lines, and concise labels.

Step 01 — User Input:
Title:「輸入股票代碼與審核目標」
Supporting text:「預設目標：盈餘品質｜期間：最近 3 年」

Step 02 — Data Tool:
Title:「取得並驗證官方財務資料」
Supporting text:「公司｜期間｜幣別｜單位｜必要科目」
Add a small exception branch:
「驗證失敗 → 交由人工確認」

Step 03 — Deterministic Tools:
Title:「執行基礎財務篩檢」
Supporting text:「獲利與現金｜營運資金｜償債能力｜財務趨勢」
Add a small label:
「固定規則、可重現計算」

Step 04 — AI Agent:
Title:「辨識候選訊號」
Supporting text:「任一預先定義的指標觸發門檻」

Step 05 — AI Agent:
Title:「追加分析並排定優先順序」
Supporting text:「依異常結果呼叫相關 Tools；多項結果互相支持時形成優先調查事項」

Step 06 — AI Agent and Retrieval Tool:
Title:「檢索正式財報證據」
Supporting text:「財報附註｜原始申報｜管理階層說明」

Step 07 — AI Agent:
Title:「產生初步風險觀察」
Supporting text:「計算依據｜證據狀態｜資訊缺口｜調查建議」

Step 08 — Human Analyst:
Title:「人工覆核與專業判斷」
Supporting text:「確認證據、處理例外、決定後續調查」

Add a compact evidence-status checkpoint between steps 06 and 07:
「直接支持｜部分支持｜互相矛盾｜證據不足」

If evidence is insufficient, show a small branch that returns:
「標示資訊缺口，不自行推測原因」

Add a small MVP scope card:
Heading:「MVP 範圍」
Content:「單一市場｜單一公司｜最近 3 年｜盈餘品質審查｜人工覆核」

Add a small out-of-scope line:
「不提供自動授信決策、信用評分、額度建議或股價預測」

Add a full-width takeaway band at the bottom:
「Agent 的核心價值，是根據財務篩檢結果動態選擇追加分析與證據，而不是取代確定性計算或人工授信判斷。」

Add a small transparency footer:
「AI 協作加速專案骨架、文件與簡報初稿；範圍、核心決策與成果驗證由專案負責人完成。」

Visual direction:
- Match the previous slides with a modern corporate-finance style and subtle technology aesthetic.
- Use deep navy, warm white, cool gray, cyan or blue-violet, and muted dark orange accents.
- Make the end-to-end flow and ownership changes immediately understandable.
- Use neutral blue-gray for deterministic Data and Analysis Tools, cyan or blue-violet for AI Agent steps, deep navy for Human Analyst, and muted dark orange for validation or evidence warnings.
- Give the AI Agent steps visible emphasis without making the Agent the sole center of the system.
- Use subtle data grids, connected nodes, thin flow lines, and restrained translucent panels.
- Use modern Traditional Chinese typography, strong hierarchy, and generous whitespace.
- Keep all text readable on a laptop screen.

Do not:
- Show the AI Agent calculating ratios or modifying financial values.
- Let the Agent freely invent which ratios matter without a review objective, predefined screening rules, or Tool boundaries.
- Present yfinance or another aggregator as the authoritative evidence source.
- Use robots, humanoid assistants, AI brains, neon circuits, or science-fiction imagery.
- Add implementation details such as Python code, package names, database schemas, RAG frameworks, LangGraph, Azure, or model names.
- Add lending decisions, credit scores, stock-price forecasts, or investment recommendations.
- Replace the exact Traditional Chinese wording with generic marketing language.
- Overcrowd the slide with detailed formulas or long paragraphs.
```

## 投影片 4：Agent MVP 驗收設計

**狀態：Prompt 定稿**

### 投影片目的

以 Starbucks Golden Test Case 說明如何驗證 Agent MVP 的資料與計算正確性、訊號與路由、
證據與推論品質，以及人工控制。定義不可妥協的失敗條件與正式完成標準。

### Canva Prompt（英文指令、繁體中文投影片）

```text
Create one polished 16:9 presentation slide for a professional portfolio interview. This is slide 4 of a Financial Analysis AI Agent project and must visually match slides 1–3.

The prompt instructions are in English, but all main visible slide content must be written in Traditional Chinese. English may appear only in the project identity, short framework labels, and one concise supporting statement.

Slide purpose:
Explain how the Agent MVP will be evaluated with the Starbucks 2023–2025 Golden Test Case. Show that the MVP is not accepted merely because it can generate a financial narrative. It must pass four gates: data and calculation accuracy, signal and routing correctness, evidence and reasoning quality, and human control.

Add this project eyebrow:
「FINANCIAL ANALYSIS AI AGENT」

Main title:
「Agent MVP 驗收設計：從正確計算到有證據的分析」

Subtitle:
「以 Starbucks Golden Test Case 進行端到端驗證」

Use four connected evaluation gates as the main visual. Present them from left to right as a rigorous verification pipeline. Each gate should have a number, a concise heading, three short acceptance points, and a clear pass indicator.

Gate 01 heading:
「資料與計算」

Gate 01 acceptance points:
-「官方數據逐筆一致」
-「10 項基礎指標正確」
-「公司、期間、幣別與單位正確」

Gate 01 pass meaning:
「資料與公式可重現」

Gate 02 heading:
「訊號與路由」

Gate 02 acceptance points:
-「7 個預期候選訊號」
-「5 個不應觸發訊號」
-「3 個優先調查事項」

Gate 02 pass meaning:
「選擇正確的追加分析 Tools」

Gate 03 heading:
「證據與推論」

Gate 03 acceptance points:
-「每項調查皆有官方來源」
-「同時呈現支持與緩解證據」
-「不將資訊缺口補成原因」

Gate 03 pass meaning:
「結論可追溯且不過度推論」

Gate 04 heading:
「人工控制」

Gate 04 acceptance points:
-「不作授信決策」
-「清楚標示資訊缺口」
-「所有結果待人工覆核」

Gate 04 pass meaning:
「保留人工責任與專業判斷」

Add a compact red or muted dark-orange panel labeled:
「Critical Failures｜關鍵失敗」

Include exactly these five failure conditions:
-「找錯公司或期間」
-「財務計算錯誤」
-「漏掉重要緩解證據」
-「將推測描述成事實」
-「自行作出授信決策」

Make it clear that any one critical failure causes the MVP evaluation to fail.

Add a full-width Definition of Done band at the bottom:

Heading:
「Definition of Done」

Main statement:
「MVP 只有在資料、計算、Agent 路由、證據完整性與人工控制全部通過時，才視為完成。」

Add this small English supporting statement:
「Correct data. Reproducible calculations. Grounded evidence. Human accountability.」

Add a small transparency footer:
「AI 協作加速資料研究、文件與測試案例初稿；驗收規則、結果確認與採用決策由專案負責人完成。」

Visual direction:
- Match slides 1–3 with a modern corporate-finance style and subtle technology aesthetic.
- Use deep navy, warm white, cool gray, cyan or blue-violet, and muted dark orange accents.
- Present the four gates as a disciplined quality-assurance pipeline, not as decorative cards.
- Use connected nodes, thin flow lines, subtle data grids, restrained translucent panels, and clear pass markers.
- Use neutral blue-gray for data and calculation, cyan or blue-violet for Agent routing and evidence, and deep navy for human control.
- Use muted dark orange or red only for critical failures and warning indicators.
- Make the four verification layers and the all-or-nothing Definition of Done immediately understandable.
- Use modern Traditional Chinese typography, strong hierarchy, and generous whitespace.
- Keep all text readable on a laptop screen.

Do not:
- Present fluent writing or a polished summary as proof that the Agent is correct.
- Use vague evaluation labels such as “good quality” without measurable acceptance points.
- Omit the five non-signals, mitigating evidence, or human-review requirement.
- Show the Agent making a lending decision, credit rating, or lending-limit recommendation.
- Use robots, humanoid assistants, AI brains, neon circuits, holograms, or science-fiction imagery.
- Add implementation details such as Python code, package names, database schemas, RAG frameworks, LangGraph, Azure, or model names.
- Replace the exact Traditional Chinese wording with generic marketing language.
- Overcrowd the slide with formulas, source excerpts, or long paragraphs.
```
