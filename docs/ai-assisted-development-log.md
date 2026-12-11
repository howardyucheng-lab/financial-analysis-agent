# AI-Assisted Development Log / AI 協作開發紀錄

本文件記錄 Financial Analysis Agent 開發過程中由 AI 協助完成的工作，以及專案開發者保留的決策、
理解與驗證責任。目的不是隱藏 AI 使用，而是呈現如何有意識地運用 AI 加速開發，同時維持成果可信度。

## 紀錄原則

- 只記錄已實際完成的工作，不記錄尚未發生的計畫。
- 區分「AI 產出」、「專案開發者決策」與「驗證方式」。
- 不把 AI 產出的程式或分析直接視為正確結果。
- 核心財務邏輯必須能由專案開發者解釋，並以測試或人工核對驗證。
- 若簡報提及 AI 協作，內容必須與本文件一致。
- AI 協作不等於 AI 自主決策；最終範圍與採用與否由專案開發者決定。

## 使用AI說明

> 我將 AI 當成開發協作者，用於建立初步骨架、整理文件與加速重複性實作；業務問題、範圍、
> 人機責任與採用決策由我確認。所有核心財務邏輯與資料結果仍需要測試、來源核對及人工覆核。

## 已完成的 AI 協作項目

### AI-001：建立初始專案骨架

| 欄位 | 紀錄 |
|---|---|
| 狀態 | 已完成 |
| AI 協助 | 建立 Python `src` 結構、基本領域模型、Tool 介面、測試、設定檔與 GitHub Actions CI |
| 專案開發者角色 | 決定專案方向、要求漸進式開發、限制不得提前完成核心財務 Tools |
| 驗證 | 4 個基礎測試通過，Ruff 檢查通過 |
| 限制 | 現有骨架是暫定技術結構，仍需依確認後的 MVP 調整 |
| 面試揭露 | AI-assisted project scaffolding, reviewed and validated by the Project Developer |

### AI-002：建立初步專案文件

| 欄位 | 紀錄 |
|---|---|
| 狀態 | 持續修訂中 |
| AI 協助 | 起草 README、需求、架構、治理、Roadmap 與專案導覽 |
| 專案開發者角色 | 修正開發順序，要求先定義業務問題，並將主要情境聚焦在公開財報的授信盡職調查 |
| 驗證 | 由專案開發者逐段確認定位與開發順序；文件需隨後續決策更新 |
| 限制 | 不宣稱文件代表銀行正式流程或法律／監理意見 |
| 面試揭露 | AI-assisted documentation with human-defined scope and iterative review |

### AI-003：協助整理階段簡報內容與 Canva Prompt

| 欄位 | 紀錄 |
|---|---|
| 狀態 | 持續進行中 |
| AI 協助 | 將已確認的業務問題、流程與責任分工整理成投影片結構及 Canva Prompt |
| 專案開發者角色 | 決定主要使用者、分析重點、投影片語言、風格及最終採用內容 |
| 驗證 | 每張投影片完整確認後才寫入 Prompt 紀錄 |
| 限制 | Canva 的實際輸出仍需人工檢查文字、版面與是否過度宣稱 |
| 面試揭露 | AI-assisted slide structuring and prompt drafting, with human content approval |

### AI-004：MVP 候選公司與資料可行性檢查

| 欄位 | 紀錄 |
|---|---|
| 狀態 | 已完成 |
| AI 協助 | 使用 SEC 官方 Company Facts 與 Form 10-K，比較 Apple、Walmart、Nike 與 Starbucks 的三年科目完整度、標籤一致性、財務變化及證據可取得性 |
| 專案開發者角色 | 確認第一版使用美國市場與 SEC EDGAR，並採用 Starbucks 作為 MVP 主案例 |
| 驗證 | 核對 Starbucks 2023–2025 年營收、營業利益、淨利、營業現金流、應收帳款、存貨、流動資產負債、債務、利息與資本支出等官方資料 |
| 限制 | 此檢查證明資料可用性，不代表已完成正式資料匯入程式或財務分析 |
| 面試揭露 | AI-assisted data-source feasibility research using official SEC filings; final case selection approved by the Project Developer |

### AI-005：SEC 官方財務資料匯入

| 欄位 | 紀錄 |
|---|---|
| 狀態 | 已完成第一版（2026-11-10） |
| 為何交由 AI | 專案開發者明確指定由 AI 負責資料匯入，以加快 Agent MVP 開發 |
| AI 實際完成 | 實作股票代碼對應 CIK、取得 SEC Company Facts、選擇 10-K 年度數字、保存期間／單位／申報編號／日期／來源，並撰寫測試及使用說明 |
| 專案開發者保留的決策 | 選定美國市場、SEC 官方來源、Starbucks 2023–2025 案例與盈餘品質審核目標；後續需理解並審查選值規則 |
| 驗證 | 7 項測試通過；實際取得 33 筆年度科目數據，抽查營收、淨利及存貨與標準案例一致 |
| 已知限制 | 第一版的 US-GAAP 科目映射以 Starbucks 案例為範圍；其他公司可能需要新增標籤映射與會計年度規則；尚未實作財務比率或 Agent |
| 相關檔案 | `src/financial_analysis_agent/ingestion/sec.py`、`tests/test_sec_ingestion.py`、`docs/SEC_INGESTION.md` |
| 面試揭露 | AI implemented the SEC ingestion adapter; the Project Developer selected scope and validates source facts and selection rules |

### AI-006：建立並整理正式財務 Tool

| 欄位 | 紀錄 |
|---|---|
| 狀態 | 已完成第一個指標（2026-11-12） |
| 專案開發者實際完成 | 在 Notebook 親自建立營收成長率公式與零基期處理，並通過四個測試 |
| AI 協助 | 審查程式、指出不可達的殘留程式碼、整理成型別明確的 `.py` Tool、建立正式單元測試並更新 Notebook 示範 |
| 驗證 | Starbucks 2025 年營收成長率為 2.79%；專案共 11 項測試通過，Ruff 檢查通過 |
| 相關檔案 | `notebooks/financial_foundations/02_financial_metrics.ipynb`、`src/financial_analysis_agent/tools/metrics.py`、`tests/test_metrics.py` |
| 面試揭露 | The Project Developer wrote and validated the first metric in a notebook; AI assisted with code review, packaging, and automated tests |

## 後續新增格式

### AI-026：現金流訊號的計算依據

- 專案開發者在 Notebook 31 整理三條現金流訊號的中間數字、門檻與來源；第三題參考 AI 提供的範例。
- AI 審查並整理 `tools/cash_flow_details.py`，以既有篩檢結果補充比率、方向性規則及原始數值，並新增測試。
- Starbucks 2024–2025 現金轉換比率約為 1.62 與 2.56，三條特定規則皆未觸發；100 項測試與 Ruff 通過。
- 目前為獨立函式，尚未接到 13 條統一入口或 Agent Tool；報導期間與申報版本仍需上游檢查。


### AI-025：財務篩檢 Tool 接口

- 專案開發者在 Notebook 30 建立資料完整、部分缺漏和輸入錯誤的回傳格式；第一項與第三項參考 AI 提供的範例。
- AI 審查並整理成 `tools/screening_tool.py`，新增完整、全數缺漏、年份錯誤及非預期錯誤的接口測試。
- 此接口接收已選定的財務資料，不負責 SEC 匯入、文件檢索或 Agent 決策；`ok` 表示篩檢規則均可判斷，不表示企業財務健康。


### AI-024：部分資料匯入與缺漏訊號銜接

- AI 實作 `annual_facts_partial()`，保留可用資料及逐科目缺漏原因，維持 `annual_facts()` 嚴格介面相容。
- 補充缺少科目、缺少年份、資料歧義、格式錯誤與合成匯入到篩檢的測試；歧義與請求錯誤仍中止。
- 資料選值仍以期末曆年而非完整會計年度對照，逐科目選值可能跨申報版本；不能假設缺漏等於未揭露。


### AI-023：SEC 匯入選值規則補強

- AI 複查並補強年度流量與期末餘額的期間類型，將截止日前有提供的 10-K/A 事實納入選擇，並避免同日不同申報被任意選取。
- 補充合成測試：更正申報及截止日、缺少期間起點、餘額誤帶期間，以及同日不同申報。
- 目前 `years` 仍依期末日期的曆年選擇，逐科目選最新申報可能混合申報版本，不代表完整重編；缺少科目仍中止匯入。


### AI-022：完整篩檢結果組裝

- 專案開發者在 Notebook 25 合併五組訊號、分類狀態、檢查來源，並完成資料缺漏模擬；部分題目參考 AI 範例。
- AI 整理 `tools/screening.py`，補充跨組公司與期末日期一致性檢查及合成資料測試。
- Starbucks 2024–2025 SEC 案例為 7 觸發、6 未觸發；移除 2024 現金流後 3 條無法判斷。84 項測試通過。
- 此入口接受上游已選定的資料，不驗證 SEC 歷史資料的所有版本、原始會計語意或 filing 選擇，仍需獨立複查。


### AI-021：債務支應訊號整合

- 專案開發者在 Notebook 24 完成三項訊號的資料選取、比率計算、狀態與來源整理，並修正變數名稱。
- AI 審查並整理成 `tools/debt_screening.py`，加入缺漏、重複、公司、單位、年度期間、期末日期及非有限值檢查與測試。
- Starbucks 2024–2025 SEC 案例確認低利息保障未觸發、兩項惡化觸發；80 項測試與 Ruff 通過。
- 指標使用營業利益與特定長期債務，非完整授信分析或契約償債比率；上游申報版本選擇仍需獨立複查。


### AI-020：流動性訊號整合

- 專案開發者在 Notebook 23 完成流動比率水準與跨期惡化的計算、狀態及來源整理。
- AI 審查並整理成 `tools/liquidity_screening.py`，加入缺漏、重複、單位、公司、期末日期及非有限數字處理與測試。
- Starbucks 2024–2025 官方資料驗證低流動比率觸發、年度惡化未觸發；73 項測試與 Ruff 通過。
- 上游匯入的期間與申報版本選擇仍需獨立複查；結果供人工調查，不構成授信決策。


### AI-019：營運資金訊號整合

- 專案開發者在 Notebook 22 完成應收帳款與存貨成長訊號的資料選取、計算、狀態及來源整理。
- AI 審查並整理成 `tools/working_capital_screening.py`，加入缺漏、重複、公司、單位與報導期間檢查及正式測試。
- Starbucks 2024–2025 SEC 案例確認應收帳款未觸發、存貨觸發，各保留四筆來源；66 項測試和 Ruff 通過。
- 輸入仍依賴 SEC 匯入元件選妥正確年度和申報版本，並不構成最終信用風險判斷。


### AI-018：現金轉換訊號整合

- 專案開發者於 Notebook 21 完成三項訊號整合、來源紀錄與狀態判斷；第三題參考 AI 範例，並補上異常輸入測試。
- AI 將 Notebook 建立的內容整理成 `tools/cash_flow_screening.py`，加入資料缺漏、單位、公司識別碼及期間一致性檢查與正式測試。
- 已使用 2024–2025 Starbucks SEC 資料確認三項訊號皆未觸發；專案 63 項測試及 Ruff 檢查通過。
- 此整合期待已由 SEC 匯入元件選妥年度及申報版本，並非完整 13 條篩檢或 Agent。


### AI-017：獲利能力訊號整合

- 專案開發者在 Notebook 20 撰寫三項訊號與來源紀錄，並修正淨利科目及補充中間值驗證；訊號結構參考 AI 範例。
- AI 將三項規則組裝為正式函式，新增缺漏、重複、幣別、期末日期與零營收測試。
- 目前僅整合三條規則，輸入仍依賴 SEC 匯入元件的期間與版本選擇；尚未完成全部 13 條或 Agent。


### AI-016：財務數據來源追溯函式

- 專案開發者在 Notebook 19 建立唯一資料查找、來源紀錄及兩個訊號輸入來源，並補上申報日期與網址測試；第三項使用了 AI 提供的範例。
- AI 提供第三題範例、審查結果，將查找與來源紀錄函式整理成正式程式，並加入缺漏及重複資料測試。
- 正式程式 `tools/provenance.py` 僅處理個別資料查找與來源欄位；完整訊號組裝及財報文字定位仍待實作。


### AI-015：債務支應候選訊號正式化

- 專案開發者在 Notebook 17 完成三條債務支應訊號，處理非正基期與浮點門檻，並通過 Starbucks 案例測試。
- AI 審查後將相同的相對下降邏輯整理為共用輔助函式，補充缺漏、非有限值、負數與邊界的正式測試。
- 利息保障採營業利益／利息費用的簡化公式；現金流／債務僅涵蓋指定長期債務，不能替代契約條件或完整授信評估。


### AI-014：流動性候選訊號正式化

- 專案開發者完成流動比率低於一與流動比率惡化函式，依討論修正無法計算及浮點數邊界處理。
- AI 審查並整理為正式函式，補充非有限值及 Starbucks 實例測試。
- 門檻屬於專案篩檢假設；比率低於一不代表無法清償。


### AI-013：現金轉換候選訊號正式化

- 專案開發者在 Notebook 建立現金轉換偏弱、轉換比率惡化及淨利與現金流背離的訊號，並修正零淨利處理與背離方向。
- AI 審查並整理成正式函式，加入非有限數值、門檻邊界、資料缺漏及 Starbucks 未觸發情境測試。
- 門檻為專案假設，尚需更多公司與資料情境驗證；無法判斷時回傳 None。


### AI-012：三項候選訊號正式化

- 專案開發者在 Notebook 13 建立淨利率下降、營收與獲利背離、應收帳款相對營收成長的篩檢邏輯。
- AI 審查並整理為正式函式，補上缺漏、非正基期及門檻邊界測試。
- 門檻為專案假設；正式使用前仍需擴大測試，無法判斷時回傳 None。


### AI-011：前兩項候選訊號正式化

- 專案開發者在 Notebook 12 撰寫營業利益率下降與存貨成長超過營收的篩檢計算並通過案例測試。
- AI 將規則整理為 `tools/signals.py`，加入缺漏及非正基期處理、浮點邊界容差與正式測試。
- 專案測試 38 項通過，Ruff 通過。門檻為專案假設，尚需更多案例驗證，不能視為授信結論。


### AI-010：償債能力指標批次整理

- 專案開發者在 Notebook 完成流動比率、利息保障倍數及營業現金流／特定債務三項函式及測試。
- AI 審查公式、負數與非正分母處理，將專案開發者邏輯整理為正式函式並加入單元測試。
- 現金流／債務分母僅包含資料中指定的流動及非流動長期債務，不代表全部義務。


### AI-009：營運資金指標批次整理

- 專案開發者在 Notebook 完成應收帳款／營收及存貨／營收函式，並執行測試與三年比較。
- AI 審查計算、零分母與結果，整理正式函式及測試，並移除回傳後不可執行的佔位錯誤。
- 這些比率是期末餘額相對全年營收的篩檢訊號，不能直接認定應收品質或存貨滯銷。


### AI-008：現金轉換指標批次整理

- 專案開發者在 Notebook 完成現金轉換比率與淨利、營業現金流差額函式，以及測試。
- AI 審查公式與邊界條件，移除回傳後不可達的佔位錯誤，整理為正式函式並新增測試。
- 現金轉換比率在淨利為零或負數時回傳 None；差額不是標準化應計比率。


### AI-007：獲利能力指標批次整理

- 專案開發者完成營業利益率、淨利率函式及 Notebook 測試，三年結果與標準案例一致。
- AI 審查並移除 `return` 後不可達的 `raise`，將函式整理至 `tools/metrics.py` 並新增批次單元測試。
- 公式與零分母處理由專案開發者撰寫；AI 負責正式化與測試整理。


每一項由 AI 實作的新任務，都應新增一筆：

```text
編號與任務名稱：
完成日期：
開發階段：
為何交由 AI 協助：
AI 實際完成內容：
專案開發者保留的決策與實作：
修改或拒絕了哪些 AI 建議：
如何驗證結果：
已知限制：
相關檔案或 commit：
簡報揭露方式：
```

## 待未來實際完成後才可紀錄的項目

以下僅是可能的任務，現在不視為已完成：

- 其他市場或公司適用的通用資料匯入程式。
- 財報 PDF 資料擷取。
- SQL schema 或資料清理腳本。
- RAG 文件切割與檢索。
- LangGraph 工作流。
- Streamlit UI。
- Azure 部署設定。
- Evaluation 資料集與評估程式。

### AI 協作：訊號詳細資訊整合

- 專案開發者在 Notebook 32 建立依名稱合併訊號的邏輯，檢查狀態及來源，並測試來源不一致的情況。
- AI 將 Notebook 建立的內容整理為可重用函式與測試，增加缺失資訊及重複名稱檢查，並以深層複製避免輸入和輸出互相影響。
- 驗證：執行專案測試與程式碼風格檢查。
- 限制：來源清單比較對順序敏感；來源相同不能證明整體資料快照、申報文件版本或資料截止時間一致。目前只有三個現金流訊號具有此格式的詳細資訊；函式尚未接入工具介面。
- 相關檔案：`tools/attach_details.py`、`tests/test_attach_details.py`、`notebooks/financial_foundations/32_attach_signal_details.ipynb`。


### AI 協作：補齊其他十個訊號的判斷細節

- 專案開發者建立並驗證三個現金流訊號後，授權 AI 直接整理其他十個訊號。
- AI 依現有篩選規則新增各訊號的規則、計算值與整合函式，並撰寫正常、缺失及空資料測試；專案開發者保留財務解讀、後續架構與開發方向的決策。
- 驗證：專案測試與 Ruff 檢查通過。門檻為專案篩選假設，非信用評等或真實授信政策。
- 限制：目前仍有重複計算；新函式是獨立入口，未改變原有 Tool 介面。來源與缺失紀錄有助追溯，但不保證申報版本或整體資料快照一致。
- 相關檔案：`tools/signal_details.py`、`tests/test_signal_details.py`。
- 簡報可揭露：AI 協助批次整理訊號與測試；專案開發者先建立三個訊號、確認範圍並負責後續審查。簡報 prompt 待內容確認時再更新。


### AI 協作：確認 Agent 開發合作方式（2026-11-17）

- 專案開發者確認：新概念先在英文 Notebook 原型實作，理解後共同設計並在 `.py` 參與真實 Agent 核心實作；不能僅由 AI 整理正式架構。
- AI 整理中英對照合作文件，更新 Roadmap 與架構文件的開發方式；候選模組結構仍待共同設計，未因此建立 Agent 模組。
- 每批以 2–4 個相關任務為原則，重要介面與新語法先解釋；Reflect 直接提供英文參考答案。明確委派的 AI 工作持續記錄實際分工及驗證。
- 驗證方式：檢查修改內容與文件連結；此次為文件更新，未新增功能或執行 Agent 評估。

### OpenAI API node preparation (2026-11-19)

- Project Developer selected OpenAI API. AI installed langchain-openai and python-dotenv, recorded development dependencies, added blank environment settings, and prepared Notebook 05 with core implementation tasks for the Project Developer.
- Offline checks: imports, model constructor configuration and pip dependency consistency passed. No model request was sent, and no API response or evaluation result is claimed.
- The Project Developer configures the local key and implements the state, prompt, node and graph. The notebook includes an explicit paid-call gate, output limit and disabled automatic retries; these do not guarantee a monthly spending cap.

### AI 協作：OpenAI 節點原型

- 專案開發者：選擇 OpenAI API、在本機設定金鑰、完成 Notebook 05 的 State、提示詞、節點與接線，並親自執行模型請求。
- AI 協助：建立 Notebook 骨架，提供程式範例，協助診斷 TypedDict 欄位宣告問題並檢查儲存結果。
- 驗證與進度：單次模型執行成功，輸入 71、輸出 17 tokens，基本輸出檢查通過。

### AI 協作：正式 Graph 與財務篩選

- 專案開發者：在 Notebook 與正式 Python 模組實作 State、需求檢查、SEC 匯入交接、資料檢查和財務篩選接線。
- AI 協助：提供原型、骨架和參考程式，協助修正舊建圖呼叫、欄位名稱、重複節點註冊與篩選節點漏回傳 State 更新，並建立、更新離線 Graph 測試。
- 驗證與進度：使用 FakeClient 驗證輸入正規化、匯入交接、缺項與分流。接上篩選時執行完整測試套件，114 項通過。正式 Graph 目前執行到財務篩選。

### AI 協作：State 輸出與開發文件

- 專案開發者：指定應保留的欄位和逐步輸出方式，確認文件用於開發參照。
- AI 協助：更新 Notion 架構筆記，建立 State 參考文件及逐節點輸出完整 State 的 Python 程式。
- 驗證與進度：用模擬資料確認輸出依序為 5、6、7、8、9 個頂層欄位。

### AI 協作：模型輸入與調查計畫格式

- 專案開發者：完成 Notebook 09，把所有訊號及資料限制整理成模型輸入。
- AI 協助：提供欄位設計和參考解答，重跑驗證，另準備 Notebook 10 的結構化輸出與訊號名稱驗證案例。
- 驗證與進度：Notebook 09 已通過離線驗證。Notebook 10 已建骨架，正式 Graph 的 LLM 規劃節點待整合。

### AI 協作：Graphify 與 Evaluation

- 專案開發者：確認先在既有財務工具試用 Graphify，並確認五項 Evaluation 指標。
- AI 協助：建立本機程式關係圖譜，查核兩個函式的關係，並將 Precision、Recall、Leakage、Overkill 與 Human Review Quality 寫入 Roadmap。
- 驗證與進度：圖譜已核對導航案例。Evaluation 目前有 Starbucks 參考資料與評估設計。


### AI 協作：結構化調查計畫與規劃模組

- 專案開發者完成 Notebook 10 的調查計畫欄位與訊號名稱核對，並把 Notebook 09 和 10 的邏輯整合至正式 `agent/planner.py`。
- AI 建立 Notebook 與模組骨架，說明 Pydantic 驗證、訊號名稱的比對規則，以及可替換的計畫產生器介面。
- 驗證：重跑 Notebook 10。以模擬產生器呼叫正式規劃模組，確認三種訊號狀態傳入、合法及空計畫可回傳、未知訊號名稱會被拒絕。
- 目前進度：規劃模組已可獨立執行，正式 Graph 接線與真實模型呼叫待整合。


### AI collaboration: Planner integration

- The Project Developer added the investigation plan State field and wired the optional Planner path.
- AI corrected the indentation of the Planner registration and edges and extended the offline Graph tests with a nonempty simulated plan.
- Verification: 115 tests passed. The Graph stores the simulated plan and skips planning when scope or data checks block the request.


### AI collaboration: OpenAI structured investigation plan

- Project Developer implemented the messages and OpenAI generator in Notebook 11 and saved a structured plan with two simulated-data investigation items.
- AI prepared the notebook scaffold and explained schema enforcement, exact signal-name validation, and token usage metadata.
- The saved output contains the expected signal identifiers. Token counts are absent from the saved output, and the paid-call switch is off.

### AI 協作：真實 SEC 資料的調查規劃驗證

- 專案開發者要求先以真實財務數據執行 Agent，停在提出調查問題的階段。
- AI 使用現有 Graph、SEC 匯入程式與 Notebook 12 的 OpenAI 產生器，執行一次 Starbucks 2024–2025、申報截止日 2025-11-14 的驗證。
- 結果：取得 22 筆科目、缺項 0；13 個訊號中 7 個觸發、6 個未觸發。模型提出獲利能力與存貨兩項調查問題，引用的訊號名稱通過現有驗證。模型使用輸入 1,391、輸出 197，共 1,588 tokens。
- 限制：本次驗證停在調查規劃，尚未檢索或驗證解釋原因的文件證據。SEC 會計年度與申報版本的既有選值限制仍適用。


### AI collaboration: Reusable investigation runner

- The Project Developer requested a standalone script for running the real-data planning workflow.
- AI implemented `scripts/run_investigation.py` using the existing SEC client, Graph, and validated plan schema. The script loads local settings and prints signal counts, token usage, and the investigation plan.
- Offline verification used stubbed SEC and OpenAI responses. The normal path printed the plan and usage, and a blocked request skipped both external calls.


### AI collaboration: Three-question investigation limit

- The Project Developer chose a maximum of three questions and set the Planner schema limit.
- AI aligned the standalone runner prompt with the schema and checked the resulting validation.
- Offline verification accepted zero through three items and rejected four. All six Graph tests passed.


### AI collaboration: Filing search prototype and Python tool

- The Project Developer implemented eligibility filtering and keyword search in Notebook 14, verified the flow with Starbucks filing excerpts in Notebook 15, and assembled the reusable Python tool in `tools/filing_search.py`.
- AI prepared the notebook and module scaffolds, checked the SEC filing date and excerpt locators, and performed offline verification of the Python interface.
- Verification: both Starbucks queries retained the section, printed page and URL. An earlier cutoff, a different ticker and an empty query returned no results. The verified search corpus consists of three selected excerpts.


### AI collaboration: Cached filing embedding retrieval

- The Project Developer implemented ranking and scope filtering in Notebooks 17 and 18, saved the filing vectors, and ran the embedding requests.
- AI prepared the notebook scaffolds, corrected inline HTML spacing in the extraction example, added long-block splitting, and verified the saved cache and row alignment offline.
- The labor passage ranked first in the Notebook 17 embedding run. Notebook 18 reused 1,094 saved passage vectors and embedded only the new question, using 13 tokens. The passage reporting FY2025 restructuring and impairment charges ranked fourth.


### AI collaboration: Evidence-grounded answer prototype

- The Project Developer assembled the evidence payload, wrote the synthesis prompt and ran Notebook 19 with five previously retrieved passages.
- AI prepared the notebook and citation validation, reran the offline checks, and reviewed the six saved claims against the cited filing passages.
- All citation IDs were valid. Review found a scope error in the USD 137 million claim and a cash-flow reconciliation figure framed too broadly as a restructuring charge. The FY2025 reported total and the plan estimates were kept separate.


### AI collaboration: Evidence prompt revision

- The Project Developer updated the evidence prompt and reran Notebook 19 with the same question and five filing passages.
- AI reran the offline checks and compared the saved answer with the cited passages. The new answer separates the USD 137 million from the Q4 plan and preserves the USD 713.2 million as a cash-flow reconciliation change.
- Remaining review issue: the plan estimate and earlier incurred charges share one claim labeled estimate. Classify these separately when presenting the result.


### AI collaboration: Retrieval-to-answer integration prototype

- The Project Developer implemented the Notebook 20 handoff and ran a live query over the saved Starbucks FY2025 passage vectors.
- AI prepared the integration notebook and verified the offline handoff, filing cutoff, and saved citations against the retrieved passages.
- The saved run used 20 tokens for the query embedding and retrieved the FY2025 restructuring total passage in second place. Both reported claims cite passages in that run's top five. Chat model token usage was not captured.


### AI collaboration: Reusable evidence workflow module

- The Project Developer moved the validated retrieval, payload and citation logic from Notebook 20 into the formal evidence module.
- AI prepared the module scaffold and changed the Notebook 20 integration check to import the formal implementation.
- Offline verification used the saved filing vectors, retrieved five passages, validated the cited ID and confirmed the cutoff prevents model calls.


### AI collaboration: Optional RAG execution in the investigation runner

- The Project Developer implemented the evidence answer node and selected the first planned question as the initial integration scope.
- AI wired the optional Graph branch and bound the saved filing vectors, question embedding, and structured answer generator to the CLI runner.
- Offline verification combined the actual saved Starbucks cache with simulated SEC and OpenAI responses. The evidence run ranked five passages, validated the cited ID and printed the answer. The default CLI path still stopped at planning. All 115 project tests passed.


### AI collaboration: Evidence-based liquidity language and multi-item design

- The Project Developer approved a staged improvement covering cautious liquidity wording, separate handling of each planned investigation, and records of all changes.
- AI updated the runner's Planner instructions to frame low current ratio as an observation and request supporting context. This prompt change is pending a live model comparison.
- Next: prototype per-item retrieval in a notebook, test isolated failures and bounded requests, then integrate after the Project Developer reviews the design. Evaluation will separately examine unnecessary escalation and missed material risks.


### AI collaboration: Per-item investigation prototype

- The Project Developer implemented the per-item investigation prototype and drafted a liquidity evidence question in Notebook 21.
- AI prepared the prototype scaffold and reviewed the data flow and the saved implementation.
- Offline verification passed for three items, an isolated synthetic ValueError and an empty plan. Production integration and treatment of real provider errors remain to be designed.


### AI collaboration: Multi-question investigation integration

- The Project Developer updated the evidence node to process each planned item and modified the runner to display each question, answer and source.
- AI reviewed the integration and verified ordered output with three simulated results, empty results and the planning-only path.
- Six existing Graph tests passed. Per-item production error isolation and a real multi-question API run remain to be completed.


### AI collaboration: Citation error isolation

- The Project Developer implemented CitationMismatchError, per-item handling, and runner output for failed investigations.
- AI reviewed the implementation and verified a success-error-success sequence, unknown citation rejection, and propagation of an unrelated ValueError with offline stand-ins.
- Six existing Graph tests passed. The verification used simulated responses; no API request was sent.


### AI collaboration: Investigation direction knowledge base draft

- The Project Developer requested a reusable investigation direction list for the 13 financial screening signals and a future review process for analyst suggestions in Guide Mode.
- AI drafted the direction list, evidence pointers, uncertainty safeguards, and a proposed human review workflow. The draft is a reference document; integration, validation, and automatic learning are not implemented.


### AI collaboration: Knowledge-guided follow-up experiment

- The Project Developer requested a trial using the investigation knowledge base in the second search. AI prepared Notebook 26 using the existing inventory example and ran one paid planner and embedding comparison.
- The reference passage ranked 33 and 29 for the previous queries and 20 and 27 for the knowledge-guided queries; none reached top five. The prompt also changed, so this is not a controlled knowledge-only comparison. Production integration and wider evaluation remain open.


### AI collaboration: Focused evidence-need retrieval trial

- The Project Developer requested a test of one query per evidence need. AI created and executed Notebook 27 using the existing Starbucks case and filing embedding cache.
- The manually drafted cash-flow query ranked reference p0487 second; the prior combined query ranked it 27th. The trial used 66 embedding tokens. One reference passage and manually written queries do not establish a general solution or automated planning.


### AI collaboration: Retrieval reranking experiment

- The Project Developer requested a larger candidate set and reranking test. AI created and ran Notebook 28 against the saved Starbucks filing using the previous broad inventory query and a specific cash-flow evidence need.
- The reference p0487 moved from retrieval rank 27 to rerank rank 1 among 30 candidates. The model also selected headings and noisy source text; general quality remains unverified. Usage: 14 embedding tokens and 3,799 LLM tokens (3,557 input, 242 output). No production integration.


### AI collaboration: Knowledge-based evidence gap prototype

- The Project Developer requested split directions for all 13 signals and model assessment of first-round evidence before follow-up search. AI created a draft JSON knowledge base with 41 directions and Notebook 29; the production Graph remains unchanged.
- One paid trial replayed five previously retrieved SBUX passages. The model selected two searches, deferred the missing cash-flow direction under the limit, and retrieved p0487 fifth for the cause query. It also classified valuation changes as adequate from reserve balances even though its own reason said write-down expense was not quantified; this needs human review. Usage: 1,854 LLM tokens and 48 embedding tokens.


### AI collaboration: First-round retrieval, reranking, and knowledge gap review

- The Project Developer requested first-round top 30 retrieval, reranking against the original question, and knowledge-base assessment using the top 15 passages. AI prepared and ran Notebook 30; no second-round retrieval or production Graph change was made.
- In one SBUX case, p0487 moved from rank 6 to rank 1. The model assessed inventory cause and cash-flow directions as adequate, proposed searches for valuation policy and valuation changes, and deferred inventory composition. Some selected passages are tangential; classifications require human review.
- Usage: 12 embedding tokens; reranker 3,146 LLM tokens; assessment 3,711 LLM tokens. One case is insufficient to establish general quality.


### AI collaboration: Same-query reranking comparison

- The Project Developer requested use of the original rank-27 search query. AI ran Notebook 31 with the exact Notebook 28 embedding query and its cash-flow reranking evidence need, then assessed the top 15 against the knowledge base.
- The reference ranked 27 before reranking and 1 after. The reranking evidence need was manually specified; selection of 15 instead of up to five changes the experiment. The model again treated inventory reserve balances as sufficient to answer the combined write-down/reserve-change need, requiring review. Usage: 14 embedding tokens and 6,733 LLM tokens.


### AI collaboration: Original-question first-round experiment

- The Project Developer requested the exact original first-round inventory question with top-30 retrieval, top-15 reranking, and knowledge-gap assessment. AI created and executed Notebook 32, using the existing scoped SBUX cache. No follow-up search was executed and the production Graph was not changed.
- The original top five matched the saved first-round run. The evaluation reference p0487 ranked 11 before reranking and 1 afterwards. The model marked cash-flow evidence adequate and valuation changes partial, while proposing two follow-up searches and deferring inventory composition. Its additional suggestion to review later filings is outside the fixed 2025-11-14 cutoff unless explicitly changed.
- Usage: 40 embedding tokens; reranking 4,656 LLM tokens; knowledge assessment 3,755 LLM tokens. Results require source review and wider evaluation.


### AI collaboration: Compare raw and reranked evidence sets

- The Project Developer approved comparing raw top 15 and reranked top 15 for the same original SBUX query and scoped candidate set. AI created and executed Notebook 33, reusing the previous saved reranking output and running separate knowledge-gap assessments.
- The groups shared eight passages; p0487 appeared in both (rank 11 raw, rank 1 reranked). The model rated the inventory-cause direction partial for raw and adequate for reranked, despite citing shared passages; this alone does not establish the cause of the difference. Source context and repeated evaluation remain necessary.
- Incremental usage: 40 embedding tokens; raw assessment 4,214 LLM tokens; reranked assessment 3,705 LLM tokens (including 2,944 cached input tokens). The prior rerank consumed 4,656 LLM tokens; no new rerank call was made.


### AI collaboration: S1 evidence trace to preliminary answer

- The Project Developer requested an end-to-end trial tracing p0487. AI created Notebook 34, replayed Notebook 33 raw-group assessment, reproduced the first-round search, searched the two saved follow-up queries, merged by ID and generated a preliminary answer. The production Graph was not changed.
- p0487 appeared at first-round rank 11, was cited by the saved gap assessment, found again in one follow-up, included in the 12 selected passages, and cited by the answer. The merged set contained 22 unique passages. The answer-ID validation only verifies known citations, not entailment.
- The answer used general risk passages to suggest a case-specific supply-timing explanation and made an overly broad statement about what the filing did not state. Some search hits were headings and irrelevant text. Treat as unresolved answer-quality defects. Usage: 40 first-round and 48 follow-up embedding tokens; answer 2,420 LLM tokens, excluding the previously run saved assessment.


### AI collaboration: S1 final evidence budget trial

- At the Project Developer's request, AI replayed the 22 saved candidates and tested a five-passage budget with Notebook 35. Four passages went to the answer, which cited p0487. No new embedding requests were needed. Selection used 4,197 tokens and the answer used 1,572.
- The run exposed overconfident coverage labels, unresolved issues classified as reported claims, and omission of the available operating cash-flow link. The outputs were retained for evaluation.


### AI collaboration: Check answer coverage by direction

- The Project Developer approved a replay using the same 22 candidates and a five-passage cap. AI built and ran Notebook 36 with passage-to-direction labels and a required answer row for each priority direction.
- Two passages were selected. The answer cited p0487 for the cash-flow link and left current-period write-down recognition open. Manual review found an overstated direct link from reserve policy to current-period valuation changes and an answered composition row with unresolved aspects. Usage: 4,212 selection tokens, 1,521 answer tokens, and no new embedding tokens.


### AI collaboration: S1 first-round limit of 30

- AI ran the requested top-30 unreranked trial with the original question, gap assessment, two follow-ups and a five-passage answer cap. The gap review used 7,770 tokens versus 4,214 for the prior raw top 15. The two embedding calls used 87 tokens.
- Original selection validation rejected the outputs. A diagnostic replay removed invalid excerpt links and retained three passages. The first diagnostic answer failed the direct-citation check. A clarified retry passed, with only p0487 and p0648 cited. Some failed calls did not record usage.


### AI collaboration: S1 top-15 subquestion trial

- At the Project Developer's request, AI replayed the raw top 15 and prior gap review, added model-driven splitting, searched two child targets and produced a diagnostic four-passage answer. Six candidate subquestions were saved in Notebook 38 for review.
- The cause query found no new passages. The valuation query added two candidates, neither cited. Validation required retries and numbered excerpts for diagnostic selection. Total observed use was 28,054 LLM tokens including retries and 14 embedding tokens.


### 2026-11-28｜S1 拆題後逐題核對首輪證據

[Notebook 39](../notebooks/agent_development/39_s1_review_before_followup.ipynb) 沿用 Starbucks 案的首輪 15 段和 Notebook 38 的六個子題。下表以最終即時測試及人工核對原文為依據。離線重播驗證了分流規則。

| 驗收條件 | 結果 | 依據 |
| --- | --- | --- |
| 逐題核對首輪證據，再選最多兩條補查 | 達成 | 六題均有評估。補查選了當期準備變動或跌價，以及備貨、供應時點或銷售速度。採購時點與備貨策略子題因額度暫緩。 |
| 首輪已有直接證據的子題不再補查 | 達成 | 首輪 `p0487` 已提供管理階層對存貨增加的說明。Notebook 38 曾重查此子題，Notebook 39 跳過。 |
| 準確區分準備餘額、準備覆蓋程度與當期準備變動或跌價 | 部分達成 | 最終模型把當期準備變動或跌價保留為缺口，但把「期末餘額與準備覆蓋程度」整題判為充分。引用的 `p0648` 只提供期末餘額，人工覆核判為部分支持。 |
| 第二輪取得足以補上缺口的證據 | 未達成 | 合併後共 22 段，較首輪增加 7 段。人工核對新增段落，兩個補查子題都未取得直接證據。 |
| 最終五段選證、回答與跨案例表現 | 未驗證 | 本輪止於候選合併，驗證範圍為單一 Starbucks 案例。 |

本輪總結：達成「先核對再補查」，並避免重查本案一個已回答的子題。證據充分性判斷仍有高估，兩個補查缺口均未補足。


### 2026-11-28｜存貨訊號標準問題庫

[問題庫 JSON](investigation-directions.json) 與 [中文說明](investigation-directions.zh-TW.md) 更新 `inventory_outgrows_revenue`。存貨增長原因、現金流影響及當期存貨跌價是必查題，並記錄建議證據與分析類別。期末準備餘額比較沿用 `inv_valuation_changes`，列為補充方向，與當期跌價 `inv_write_down` 分開。

| 驗收條件 | 結果 | 依據 |
| --- | --- | --- |
| 訊號觸發時按 Signal ID 取得三道必查題 | 達成 | 離線以合成財務資料跑既有存貨篩檢，再直接查 JSON，取得 `inv_cause`、`inv_cash_flow`、`inv_write_down`。三題均有題文、分析類別及建議證據。 |
| 未觸發及資料不足均不載入必查題 | 達成 | 離線未觸發案例取得零題。移除 2025 年存貨數值後，取得零題並保留 `2025:inventory` 缺項。 |
| 原有資料相容及變更範圍 | 達成 | JSON 全庫問題 ID 唯一，其他訊號條目與更新前一致。S1 Notebook 39 離線重播與既有 115 項測試通過。 |
| 正式 Planner 自動載入必查題並執行 RAG | 未驗證 | 此次驗收涵蓋問題庫與離線查表。 |


### 2026-11-28｜補充問題原型

Notebook 40 使用模擬輸出驗證三道必查題。空輸出、完全重複的題目及模擬生成失敗時，三題均保留，完全重複的補充題被移除。語意相似但文字不同的重複題仍需辨識。即時 LLM 生成、公司背景輸入與正式 Planner 接入尚未驗證。


### 2026-11-28｜Starbucks 補充問題即時測試

使用 Starbucks 2025 存貨成長 22.97%、營收成長 2.79%、咖啡零售背景及三道必查題，呼叫 `gpt-5.4-mini` 產生最多三道補充題。模型提出存貨增加的具體因素、是否刻意提高備貨，以及存貨組成、準備與周轉的變化。用量 267 tokens。

驗收結果為部分達成。三題涵蓋備貨與組成等可調查方向，第一題與必查題「管理階層如何解釋存貨增加」高度重疊，第二題與第一題也有重疊。第三題合併存貨組成、準備與周轉，可能需要不同證據。此測試僅檢查提問內容，尚未檢索財報或驗證問題能否獲得答案。Notebook 40 的精確文字去重不能處理上述語意重複。


### 2026-11-28｜補充問題的產業關聯提示

更新 Notebook 40 的提示，要求依企業背景及產業特性，提出與財務訊號有明確關聯的補充問題。以同一 Starbucks 2025 案即時測試，三道必查題均保留，模型提出生咖啡豆採購、咖啡豆存貨類別及採購承諾等方向，使用 435 tokens。

驗收結果部分達成。補充題已出現與咖啡零售相關的具體方向，但三題各自合併多種事項，且存貨增加原因與必查題仍有重疊。咖啡豆採購等均為待核實假設，此次未檢索財報或驗證提問能否得到答案。單次輸出尚不足以判定穩定改善。


### 2026-11-28｜必查題與產業補充題合併

更新 Notebook 40，模型以必查題 ID 標記相關補充題，程式保留原題、ID、必查標記並附加產業問題。離線案例驗證合併、獨立題、未知 ID 與生成失敗時的必查題保留。Starbucks 即時重跑使用 502 tokens，將咖啡零售存貨類別及採購因素附加至 `inv_cause`，三道必查題完整保留，另保留兩道獨立題。

驗收部分達成。合併結果保留必查範圍，模型產出的附加題仍混合存貨類別、需求、採購和供應等多種證據需求，兩道獨立題也各含多項內容。相關性判斷依賴模型，尚未驗證誤分類或語意重複是否可靠處理。尚未接上檢索與正式 Planner。


### 2026-11-28｜五組存貨問題首輪檢索

使用 Notebook 40 的五組固定問題，各以向量檢索取五段不重複結果，限定 Starbucks 及 2025-11-14 申報截止日。合併後 24 段，查詢 embedding 使用 142 tokens。[Notebook 41](../notebooks/agent_development/41_inventory_question_retrieval.ipynb) 保存排名及原文。

| 問題 | 結果 | 人工核對首輪證據 |
| --- | --- | --- |
| `inv_cause` | 部分回答 | `p0487` 指出存貨增加主要由生豆與烘焙咖啡帶動，主要與咖啡價格偏高有關。採購時點、需求組合及供應中斷是否造成增加仍待確認。 |
| `inv_cash_flow` | 已回答 | `p0487` 將 4.512 億美元存貨淨增加列為營業現金流下降的因素之一，並列有其他因素。 |
| `inv_write_down` | 資訊不足 | 前五段未直接說明是否認列存貨跌價。`p0531` 與 `p0656` 的其他資產減損不能直接當成存貨跌價。 |
| `supplement_1` | 資訊不足 | `p0408` 等段落說明同店銷售或交易量變化，未將其連結到存貨增加，也未提供各地點存貨水準。 |
| `supplement_2` | 資訊不足 | `p0648` 提到耗損準備政策和期末準備餘額，未提供存貨周轉、庫存天數或耗損趨勢。 |

驗收結果部分達成。五題均有獨立排名及人工判斷，已找到存貨原因與現金流的直接證據。當期跌價和兩道補充題的前五段仍不足，複合問題仍有未解部分。以上僅代表所取段落的覆蓋，尚未執行後續補查或最終答案生成。


### 2026-11-28｜存貨問題拆解與補查

使用 Notebook 41 的 24 段首輪候選，人工拆解缺口並選兩條補查。優先查當期存貨跌價與咖啡存貨採購時點或備貨策略。配送中心或門市存貨、銷售去化或季節性備貨、周轉或庫存天數及耗損趨勢因額度暫緩。現金流影響由首輪 `p0487` 支持，未重查。[Notebook 42](../notebooks/agent_development/42_inventory_gap_followup.ipynb) 保存查詢、排名、原文與評估。

結果部分達成。兩條查詢各取五段，合併後由 24 段增至 31 段，新增七段，使用 31 embedding tokens。人工核對後，新增段落沒有直接回答當期存貨跌價或採購時點與備貨策略，兩項仍為資訊不足。跌價查詢包含重組及租賃退出成本，不能歸類為存貨跌價。拆題及優先次序由人工決定，尚未驗證自動分流、最終五段選證或回答。

**補查優先依據**：原始問題直接涉及跌價風險、刻意備貨及供應鏈時點。首輪證據未直接證明當期是否認列存貨跌價，也未釐清採購時點或備貨策略，因此兩項使用本次兩條補查額度。其餘缺口在額度限制下暫緩並保留紀錄。此順序是針對本案的人工判斷，尚未比較其他排序的證據覆蓋效果。

**拆題依據**：

- `inv_write_down` 已是當期是否認列的具體問題，需要當期認列或明確未認列的揭露，故保留原題。
- `inv_cause` 將採購時點或備貨策略與已揭露的咖啡價格因素區分。首輪 `p0487` 支持價格及存貨類別說明，無法單獨證明採購時點或刻意備貨。
- `supplement_1` 將存貨所在位置與銷售去化或季節性備貨分開，因位置餘額與增加原因需要不同證據；同店銷售變化也不能直接證明存貨位置或存貨去化。
- `supplement_2` 將周轉率或庫存天數與耗損趨勢分開，因兩者衡量不同事項，需要不同揭露；`p0648` 的準備政策不能證明上述趨勢。

本次為人工拆解。上述缺口內的事項若需要不同證據，仍可能需要進一步拆分。


### 2026-11-28｜按當期盈餘品質篩選補查缺口

沿用 Notebook 41 的 24 段首輪候選，人工以當期費用及存貨評價的直接關聯排序，兩條補查分別針對當期存貨跌價認列，以及銷售去化放緩或過時風險。備貨、採購時點、存貨位置、周轉及耗損趨勢本輪列為資訊不足、低優先度，未補查。選擇依據是首輪未建立它們對當期盈餘品質的直接關聯，並非認定其沒有影響。

結果部分達成。合併後 31 段，其中七段為新增。兩個補查目標均未取得直接證據，維持資訊不足。第一條查詢與 Notebook 42 相同，第二條合併銷售去化與過時兩種缺口，未獨立測試各自證據。這次使用 34 embedding tokens，排序與判斷由人工執行，未驗證自動分流。詳見 [Notebook 43](../notebooks/agent_development/43_earnings_quality_followup.ipynb)。


### 2026-11-28｜最終五段選證與逐題回答對照

Notebook 44 使用 Notebook 41 的原始五題及 Notebook 43 合併後 31 段候選，模型選五段並逐題作答。選中 `p0487`、`p0239`、`p0155`、`p0648`、`p0192`，選證 4,381 tokens，作答 1,662 tokens。

驗收部分達成。與 Golden Case 的存貨證據比對，模型選入 `p0487`、`p0648`，正確交代咖啡價格因素、存貨對現金流的影響，並將當期存貨跌價留待確認。現金流答案使用「部分原因」以保留其他因素。

仍有結果落差：選證理由把 `p0487` 的存貨因素誇大成整體現金流下降的主要原因，並將一般風險及產品背景與當期原因相連。`supplement_2` 將準備政策及餘額視為部分回答，但它們未直接回答周轉、庫存天數或耗損趨勢，人工判斷應為資訊不足。最終答案未交代存貨及營收成長率。引用 ID 驗證只檢查來源存在，不驗證語意支持。這是單次模型測試。


### 2026-11-28｜存貨回答帶入 Python 財務數值

Notebook 45 重用 Notebook 44 的五題與同五段證據，將本地 Golden Case 的 2024–2025 存貨及營收原始數值輸入既有 Python 篩檢程式，計算成長率及差距，再連同期間及來源交給回答模型。本次未重新下載 SEC Company Facts。

驗收部分達成。模型正確呈現存貨成長 22.97%、營收成長 2.79%、差距 20.19 個百分點，並正確將周轉與耗損趨勢題列為資訊不足。仍有兩項狀態錯誤：存貨原因題尚有未解部分卻標為已回答；當期跌價只有準備政策背景卻標為部分回答，人工判斷應分別為部分回答及資訊不足。`p0155` 只描述產品與供應商，不能支持本期存貨增加原因。測試重用五段，但提示與輸出格式也有改動，不能單獨歸因於加入財務數值。模型使用 2,294 tokens。


### 2026-11-28｜Notebook 46 證據評估與狀態修正

固定 Notebook 45 五題、五段證據及 Python 財務數值，未新增檢索。LLM 拆出六項需求、逐項分類五段證據，Python 依必要項目彙整狀態，另一模型呼叫核對主張與引用。[Notebook 46](../notebooks/agent_development/46_evidence_evaluation.ipynb) 保存逐項結果及驗證。

驗收部分達成。依本案人工核對的五題狀態，Notebook 45 為 3/5，Notebook 46 為 5/5。存貨原因為部分回答，當期跌價為資訊不足，現金流及兩道補充題保留人工預期狀態。四組主張與引用經模型獨立核對，2/4 通過；`p0155` 不支持本期存貨增加，現金流主張引用 `p0487` 卻遺漏淨利下降的因素，也被拒絕。通過引用核對的主張才列入候選，現金流敘述仍需修正及重新驗證。

仍有落差：六個需求包含複合事項，模型把所有未解缺口都標成盈餘品質相關，其中採購時點與存貨位置的理由偏間接，需人工判斷是否為直接關聯。狀態正確不代表主張正確。本次完成的四次呼叫合計 11,570 tokens，含一次逐項評估重試；更早一次探索呼叫未保存用量，故完整探索成本不可得。財務數值來自 Notebook 45 的本地 Golden Case 重算，未重新下載 SEC 資料。


### 2026-11-28｜盈餘品質分析收尾與開發總結

固定 Notebook 46 的五題、五段與財務數值，人工拆解必要需求並修正兩句主張。Notebook 47 的獨立 LLM 引用核對 2/2 支持，Python 彙整五題狀態與人工標準 5/5，提供各題缺口與人工查核方向。此結果依人工需求及標註，僅為單一 Starbucks 案例。未擴大檢索或新增自主補查。模型核引用使用 939 tokens。系統整合、跨公司驗證、LLM 語意核對可靠性仍待完成。原 S1 交接整合至 [RAG Investigation 開發總結](RAG_Investigation_development_summary.md)。

收尾後驗證：專案測試 115 項通過；Notebook 47 的狀態彙整及未通過引用時降為資訊不足的離線檢查通過。開發總結包含指定 12 個章節，舊交接內容保留於附錄，搜尋未發現舊路徑引用。


### 2026-11-28｜開發總結閱讀版整理

依使用者要求精簡 RAG 開發總結，聚焦問題發現、主要解法、測試進展及設計取捨。保留關鍵數據、固定案例限制、正式系統與 Notebook 的實作邊界，以及可追溯的 Notebook 和完整開發紀錄入口。此為文件整理，未變更模型或程式行為。


### 2026-11-28｜補充三階段策略比較

依使用者要求，在開發總結加入原始向量加 LLM 重排、S1 原始策略，以及標準必查題加 LLM 產業補充題的並列比較。每階段記錄流程、Starbucks 案結果、未解問題及推進原因。比較明確區分 Notebook 33 的同查詢對照與 Notebook 41 的不同查詢，未將不同名次解讀為同一查詢的排名變化。


### 2026-11-28｜審查策略推進是否解決原問題

逐項對照重排、S1 與標準必查題加產業補充題的實驗紀錄，修正開發總結：S1 只部分驗證核心證據進入答案，一般風險誤用仍未解；必查題在存貨原型部分達成，尚未接入正式 Planner；產業補充題階段仍有選證與引用問題，後續 Notebook 47 僅在人工介入的固定案例完成部分改善。未將不同查詢排名視為同一查詢改善。


### 2026-11-28｜13 個財務訊號問題庫整理

將原有 13 個訊號方向補為 42 筆結構化問題，其中 28 筆標為必查草稿、14 筆為補充草稿。每筆保留既有 Question ID，並加入題文、分析類別、建議證據、三種回答判準及人工查核方向。同步中文說明與跨訊號可能共用證據的方向。

驗收結果部分達成。離線使用既有財務篩檢程式確認 13 個 Signal ID 全數對應，42 個 Question ID 唯一，每個訊號至少一題必查草稿，中文表格均包含對應題目。Notebook 39 離線重播通過，既有 115 項測試通過。新增必查標記及問題範圍由 AI 依草稿與本階段目標整理，仍需查核人員審閱；回答判準為共用原則，複合題需要逐事項判斷。尚未驗證跨公司案例、完整性及正式 Planner 自動載入或跨訊號自動去重。


### 2026-11-28｜Agent 問題庫英文整理

將 `investigation-directions.json` 的 42 筆問題、建議證據、證據需求、回答判準及人工查核方向改為英文，移除 JSON 內的中文題文欄位。中文知識庫繼續保留各題的中文說明。保留 13 個 Signal ID、42 個 Question ID、28 個必查標記及待審閱狀態。

驗收達成。離線確認英文 JSON 格式、欄位、ID、標記及中文文件的題號對應；Notebook 40 的存貨合併與失敗回復離線重播通過，既有 115 項測試通過。英文內容仍為待查核人員審閱的草稿，正式 Planner 載入與跨公司效果尚未驗證。


### 2026-11-28｜必查問題可選接入與手動練習交接

AI 在使用者提出手動練習前，已修改 `planner.py`、`graph.py` 和執行腳本，加入以 `--question-bank` 明確指定草稿知識庫的可選路徑。觸發訊號載入必查題、保留 Question ID 及建議證據，資料不足訊號記錄缺項。LLM 補充題失敗時保留必查題並標示失敗；僅去除文字完全重複的補充題。未指定問題庫時沿用既有呼叫。

離線驗收部分達成：多訊號、資料缺失、補充題失敗及重複測試通過，合成 Graph 測試確認存貨必查題抵達 RAG，完整測試 119 項通過。題庫仍為待審閱草稿，語意重複、真實 API 及大量問題的檢索成本尚未驗證；Ruff 對涉及檔案報出現有及新增格式問題，尚未整理。此變更由 AI 實作，專案開發者尚未參與核心程式練習。依使用者後續要求，後續手動練習交由專案開發者，AI 協助解說、審查與除錯。


### 2026-11-28 | Mandatory question integration review

- Expected: preserve mandatory questions for triggered signals, record unavailable inputs, retain mandatory questions when supplemental generation fails, and preserve the existing path when no question bank is supplied.
- Observed: offline project test suite passed all 119 collected tests; four tests in test_mandatory_questions.py cover mandatory inventory questions, missing signals, duplicate text, simulated generator failure and Graph routing with fake dependencies. The optional no-bank branch is present in planner.py. The question bank contains 13 signals, 42 questions and 28 mandatory draft questions.
- Evidence: python -m pytest -q -p no:cacheprovider passed; Ruff --no-cache on the four integration files reported 15 issues, including duplicate/unused imports and formatting. No project code was changed in this review.
- Remaining gaps: real API and filing retrieval, interpretation of evidence and per-question answer status, semantic duplication, behavior when no signals trigger, malformed question-bank data, and cost at scale have not been established by this review. Broad Exception handling can classify programming or validation errors as supplemental generation failure; inspect and decide scope with the Project Developer. All question-bank entries remain pending reviewer approval.


### 2026-11-29 | Review of planner failure-stage changes

- Expected: keep mandatory questions for generation or validation failure and return the corresponding failure stage; preserve completed behavior on success.
- Observed: offline simulated generation and validation failures both preserved three inventory mandatory questions and returned failed, but neither included supplement_failure_stage. Success returned completed and preserved the three questions. The implementation assigns failure_stage locally but does not add it to result.
- Evidence: three direct plan_investigation calls using the existing test fixture and simulated generators. No real API was invoked. The Project Developer's core changes were left untouched for their review.


### 2026-11-29 | Planner failure-stage field verification

- Expected: retain the three mandatory inventory questions, distinguish generation and validation failures, and keep success completed.
- Observed: offline simulated generation failure returned generation, validation failure returned validation, and success returned completed without a failure-stage field; all three retained the three mandatory items.
- Evidence: three direct plan_investigation calls with existing test fixtures and simulated generators. Real API errors and the scope of broad Exception handling remain unverified. The Project Developer added the result field.


### 2026-11-29 | Industry context input notebook scaffold

- Expected: provide an offline, English notebook for the Project Developer to assemble a simulated mandatory-question payload with company context and evidence.
- Observed: Notebook 48 contains two TODOs and structural assertions; notebook JSON was verified. The exercises and actual model behavior remain unverified until completed. No API calls or production integration were performed.


### 2026-11-29 | Industry-context input review

- Expected: the Project Developer assembles an offline synthetic payload with a question, company context and evidence.
- Observed: Notebook 48 has the required fields and saved assertion output reports Input structure verified. This review inspected the saved notebook output and did not rerun a model or call an API.
- Remaining: actual source verification, answer behavior and Graph integration remain untested.


### 2026-11-29 | Industry-context messages review

- Expected: compose system instructions and a human message containing the question, synthetic company context and evidence as JSON.
- Observed: Notebook 48 saved output contains both messages and all payload fields. Evidence and context are distinguished in the prompt.
- Evidence: reviewed the saved notebook source and output; no model or API call was made. Model behavior and integration remain unverified.


### 2026-11-29 | Optional company context payload verification

- Expected: preserve the existing question and evidence payload by default, and include company context with its source when provided.
- Observed: both offline assertions passed against the Project Developer's build_evidence_payload implementation in agent/evidence.py. Evidence remains limited to its id and text fields.
- Evidence: two direct calls through the project virtual environment using synthetic inputs. The run_rag forwarding path and model behavior remain outside this check.


### 2026-11-29 | RAG company context forwarding review

- Expected: pass optional company context with its source to the answer generator and preserve existing payload, retrieval query and return shape when the option is omitted.
- Observed: both simulated run_rag calls passed direct assertions on the received payload, original embedding query and returned cited answer. The new argument is optional but also accepts positional use.
- Evidence: offline run using one synthetic passage and test functions in the project virtual environment. Formal runner integration and live answer behavior remain unverified.


### 2026-11-29 | RAG runner context forwarding

- Expected: the three-argument runner forwards configured company context or None to run_rag.
- Observed: both offline cases passed with a synthetic cache and mocked model clients and run_rag. No API calls were made. The CLI caller still omits context.


### 2026-11-29 | CLI integration for company context

- Expected: read sourced company context from UTF-8 JSON, forward it to the existing RAG runner, and keep filing evidence as the basis for period claims.
- Observed: offline CLI checks passed for context supplied, context omitted, invalid JSON, and invalid objects. The full suite passed with 119 tests. The answer prompt now identifies the role of sourced industry context.
- Evidence: mocked CLI runner and local pytest execution without API calls. Live integration and answer behavior with verified company profiles remain unverified.


### 2026-11-30 | Company context end-to-end offline verification

- Expected: CLI context and source reach the answer model alongside filing evidence for mandatory questions.
- Observed: all three inventory mandatory answer calls received the configured context, source, and synthetic filing passage.
- Evidence: real CLI, Graph and RAG runner with project screening fixtures, a temporary NPZ and mock SEC, embedding and answer clients. End-to-end wiring passed offline. Live answer quality with sourced company context remains unverified.


### 2026-11-30 | Starbucks sourced context live answer

- Expected: a mandatory inventory cash-flow answer uses sourced business background as context and accurately preserves the filing's attribution.
- Observed: one live runner call retrieved and cited p0487 for the reported figures and coffee inventory driver. It omitted the earnings decline and described inventory as the primary reason for the entire cash-flow change. The answer did not explicitly attribute or distinguish the supplied business context. Partially met.
- Evidence: FY2025 Starbucks Form 10-K Item 1 business context, cached SBUX filing, inv_cash_flow question, cutoff 2025-11-14. Usage: 12 embedding tokens and 908 answer tokens. Isolated runner test; no context-free control or full live CLI run.


### 2026-11-30 | Fixed-passage company-context comparison

- Expected: compare one mandatory cash-flow question with exactly the same complete p0487 passage and prompt, varying only the supplied sourced business context.
- Evidence: two live model requests, no retrieval or embedding calls. One passage was chosen to isolate answer behavior rather than test retrieval. Human review of attribution remains required.

```json
{
  "model": "gpt-5.4-mini",
  "question": "How did inventory changes affect operating cash flow during the period?",
  "evidence": [
    {
      "id": "0000829224-25-000114-p0487",
      "text": "Cash provided by operating activities was $4.7 billion for fiscal 2025, compared to $6.1 billion for fiscal 2024. The change was primarily due to the decrease in net earnings of $1.9 billion and a net increase of $451.2 million in inventories, which was primarily driven by green and roasted coffee, largely due to elevated coffee prices. These impacts were partially offset by a net increase of $713.2 million in loss on disposal, impairment, and accelerated amortization of assets primarily driven by restructuring costs as part of the “Back to Starbucks” strategy and a net increase in accounts payable, primarily due to payment timing."
    }
  ],
  "context": {
    "industry": "Specialty coffee retail and roasting",
    "description": "Starbucks purchases and roasts coffee for sale through its coffeehouses and other channels.",
    "source": "Starbucks FY2025 Form 10-K, Part I Item 1 Business: https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm"
  },
  "results": [
    {
      "group": "without_context",
      "usage": {
        "input_tokens": 560,
        "output_tokens": 84,
        "total_tokens": 644,
        "input_token_details": {
          "audio": 0,
          "cache_read": 0
        },
        "output_token_details": {
          "audio": 0,
          "reasoning": 0
        }
      },
      "answer": {
        "claims": [
          {
            "kind": "reported",
            "claim": "For fiscal 2025, operating cash flow was reduced by a net increase in inventories of $451.2 million, which the company says was primarily driven by green and roasted coffee and largely due to elevated coffee prices.",
            "evidence_ids": [
              "0000829224-25-000114-p0487"
            ]
          }
        ],
        "open_questions": []
      }
    },
    {
      "group": "with_context",
      "usage": {
        "input_tokens": 646,
        "output_tokens": 112,
        "total_tokens": 758,
        "input_token_details": {
          "audio": 0,
          "cache_read": 0
        },
        "output_token_details": {
          "audio": 0,
          "reasoning": 0
        }
      },
      "answer": {
        "claims": [
          {
            "kind": "reported",
            "claim": "For fiscal 2025, inventory changes reduced operating cash flow by contributing to a net increase in inventories of $451.2 million.",
            "evidence_ids": [
              "0000829224-25-000114-p0487"
            ]
          },
          {
            "kind": "reported",
            "claim": "Management said the inventory increase was primarily driven by green and roasted coffee, largely due to elevated coffee prices.",
            "evidence_ids": [
              "0000829224-25-000114-p0487"
            ]
          }
        ],
        "open_questions": []
      }
    }
  ]
}
```

Review outcome: both answers attributed the inventory movement to operating cash flow without calling inventory the sole or primary cause of the entire decline. Neither explicitly incorporated business context beyond facts already in p0487. Tokens were 644 without context and 758 with context. Context benefit remains unverified in this one-passage, one-pair experiment; no repeat runs or context-dependent question were evaluated.

### 2026-11-30 | Attribution prompt two-question test

- Expected: with the same p0487 passage, a contributor question states inventory as one contributor; an overall-change question includes the net earnings decline, inventory increase, and disclosed offsets.
- Observed: overall-change answer preserved the net earnings decline, inventory increase, and offsetting factors. The contributor answer still called inventory a primary driver of the year-over-year change, exceeding the question's narrower scope and the passage's multi-factor attribution. Partial pass.
- Evidence: two live structured-output calls using the same single p0487 passage and updated EVIDENCE_PROMPT. Usage was 763 tokens and 849 tokens. Single pair; no repeatability claim.


### 2026-11-30 | Evidence-status aggregation notebook review

- Expected: validate per-requirement review rows, aggregate only required requirements, and reject malformed inputs.
- Observed: Notebook 49 executes successfully. The sample aggregates to inv_cause=partial, inv_cash_flow=answered, inv_write_down=insufficient. Boundary checks cover unknown question IDs, duplicate requirement IDs, unknown statuses, supported status without evidence, and a question without required requirements.
- Evidence: executed all completed code cells offline from the saved notebook. Formal Graph integration and real LLM-generated requirement reviews remain unverified.


### 2026-11-30 | Inventory example status-aggregation replay

- Expected: apply the Notebook 49 deterministic aggregation to requirement reviews based on the prior SBUX inventory example.
- Observed: p0487-backed cause/cash-flow/category requirements and p0648-backed valuation-policy requirement were marked supported. Stocking strategy, current-period write-down/valuation movement, and inventory timing were marked missing. Aggregated outputs were cause=partial, cash flow=answered, write-down=insufficient, valuation policy=answered, valuation changes=insufficient, composition=partial.
- Evidence: offline replay of Notebook 49 aggregation functions with manually assigned statuses and previously reviewed passage IDs. This checks aggregation only. It does not re-evaluate whether the passages semantically support those statuses or call an LLM.


### 2026-11-30 | Attribution review input check

- Expected: build two unlabeled relationships with p0487 text and allow an empty citation list for an unestablished relationship.
- Observed: all saved code cells executed offline and the two review pairs contain only outcome and factor. Validator rejects the intended empty citation list: evidence_ids must be a nonempty list.
- No model was called. The prompt and validator still disagree on the no-support case if it was rejected.


### 2026-11-30 | Live attribution scope review

- Expected: distinguish inventory as one cash-flow contributor, coffee inventories as the primary inventory driver, and deliberate stocking as unsupported for p0487.
- Observed: one live structured call returned all three expected scopes, preserved the input pairs, cited p0487 for the first two, and returned an empty citation list for the third. Independent ID and pair checks passed. Usage: 819 tokens.
- The edited notebook validator now accepts an empty citation list for an unestablished relationship, but its known-evidence-ID loop is missing. The existing unknown-ID check requires restoring the loop. This run used a standalone runner reading Notebook 50, and did not exercise final answer generation.


### 2026-11-30 | Attribution handoff check

Offline notebook checks passed for invalid scope, unknown citation ID, and empty citations on an unestablished relationship. A single live conclusion call used p0487 and the three previously reviewed scopes. Output and usage: {"answer": "- **Operating cash flow declined in fiscal 2025** partly due to a **net increase in inventories**. The filing says cash provided by operating activities fell to **$4.7 billion from $6.1 billion**, and the change was **primarily due** to lower net earnings and a **net increase of $451.2 million in inventories**.  \n  **Citation:** paragraph ID **0000829224-25-000114-p0487**\n\n- **Inventories increased in fiscal 2025** primarily because of **green and roasted coffee**. The evidence states the inventory increase was **primarily driven by green and roasted coffee, largely due to elevated coffee prices**.  \n  **Citation:** paragraph ID **0000829224-25-000114-p0487**\n\n- The evidence does **not establish deliberate stocking** as the cause of the inventory increase. It only attributes the increase to green and roasted coffee and elevated coffee prices.  \n  **Citation:** paragraph ID **0000829224-25-000114-p0487**", "usage": {"input_tokens": 401, "output_tokens": 219, "total_tokens": 620, "input_token_details": {"audio": 0, "cache_read": 0}, "output_token_details": {"audio": 0, "reasoning": 0}}}


### 2026-11-30 | Bad case organization

- Expected: group similar output-quality problems, document major RAG gaps and use Chinese for the case narrative.
- Observed: reorganized existing BC-01 through BC-16, retained existing identifiers and preventive labels, and added BC-17 through BC-20 for context, risk attribution, write-down evidence and status consistency. Content was condensed; detailed experiment outputs remain in the referenced notebooks and prior collaboration log.
- Evidence: UTF-8 file readback and case-ID checks. No model or API validation was run.


### 2026-11-30 | BC-16 grouped attribution prompt

- Expected: classify an individual factor in a jointly primary group as one_of_multiple_factors, and keep a primary driver associated with its own outcome.
- Observed: three independent p0487 reviews produced the expected two scopes. An additional end-to-end call also produced those scopes and a conclusion describing inventory as one contributor. All calls used the same p0487 case; other examples and production Graph integration remain unverified.
- Evidence: Notebook 50 review prompt updated, three live review calls (836, 840, 834 tokens) plus a review and answer call (840 and 539 tokens). The standalone validation did not save outputs to the notebook.


### 2026-11-30 | Financial number provenance requirement

- Expected: record the Project Developer requirement that all three financial fact types retain traceable sources.
- Observed: requirements.md now specifies source and verification metadata for structured, disclosed and derived facts, including both operating modes.
- Evidence: documentation update. Data models, source validation and end-to-end enforcement remain to be implemented and verified.


### 2026-11-30 | Traceable financial value foundation

- Expected: retain structured fact sources, register disclosed amounts as pending review, and calculate a traceable two-period change.
- Observed: offline synthetic checks passed for stable structured records, pending disclosed data, a calculated change with both input IDs, and rejection of reversed periods. The calculation deliberately supports only comparable annual flows.
- Evidence: direct Python calls using synthetic FinancialFact inputs. The source-selected label does not certify accounting correctness; the disclosed candidate has not been checked against its passage. The module is not yet connected to the Graph or final answer, and no number-claim verification is implemented.


### 2026-11-30 | Financial provenance RAG handoff

- Expected: pass imported facts with identifiers, sources and a deterministic cash-flow change to the answer generator, and retain these records in the result.
- Observed: the formal runner receives the context, returns the source records and marks numeric verification pending. Offline checks passed for two-period calculation and missing input; the existing suite passed 119 tests.
- Evidence: synthetic data and local tests; no live API. The model still returns free-text claims, and the new marker does not validate individual numbers. Disclosed figures cannot yet be verified or promoted into the answer. End-to-end numeric enforcement and Starbucks live demonstration remain unverified.


### 2026-11-30 | MVP comparison scope decision

- Expected: record the Project Developer decision to treat 10-K figures as already checked in the first version and defer detailed automated period, unit and accounting-meaning validation.
- Observed: roadmap records the decision, source preservation and intended comparison outcomes. This is a scope decision; the comparison flow is not yet implemented or verified.


### 2026-11-30 | Financial observation and filing comparison prototype

- Expected: compare the Python direction from the SBUX golden case against a real p0487 passage and two clearly synthetic opposite and absent examples, retaining passage ID and quote.
- Observed: one live run returned supports, possible_conflict and not_mentioned respectively. Three calls used 1,248 tokens total. Exact excerpt and passage ID were checked in Python.
- Evidence: scripts/compare_filing_demo.py and docs/financial-comparison-example.json. The original values came from the local golden case rather than a fresh SEC import. The model judges semantic agreement; one case is not evidence of reliability. This prototype is not connected to the Graph and does not verify accounting comparability.


### 2026-11-30 | Cash-flow observation and filing comparison

- Expected: the official RAG runner compares the Python-computed operating cash-flow direction against each retrieved passage, preserving the calculation ID, input fact IDs, passage ID and excerpt. Missing financial calculations should be unavailable.
- Observed: a structured model comparison is requested before answer generation and returned with pending human review. Offline synthetic checks covered support, missing calculation, rejection of an invented excerpt, and forwarding the result to the answer model. Existing suite passed 119 tests.
- Limitations: live Graph with this change, possible_conflict and not_mentioned model behavior in the integrated flow, and cross-company performance have not been verified. The comparison is currently limited to operating cash-flow direction. Model classification and final numeric claims remain pending review; ID and literal excerpt checks do not establish semantic correctness.


### 2026-11-30 | Attribution review in the formal RAG runner

- Expected: after retrieval, record each relevant factor, outcome, scope, source IDs, excerpt and reason; validate cited IDs and exact excerpts before sending the review to the answer model. Preserve uncertainty and require human review.
- Observed: offline synthetic checks passed for forwarding a joint-factor scope and rejecting unknown IDs, invented excerpts and unsupported relationships with citations. The existing suite passed 119 tests.
- Live runner: SBUX inventory cash-flow question retrieved p0487. The reviewer classified inventory as one of multiple factors and quoted the joint attribution. The answer described the inventory increase as contributing to the operating cash-flow decline. Usage: 12 embedding tokens, 813 attribution-review tokens, 1165 answer tokens.
- Limitations: this isolated runner call supplied no structured financial facts; financial comparison was unavailable and the numeric result remained pending review. The actual Graph with imported facts, unsupported/conflicting cases and cross-company stability remain unverified. ID and exact quote validation do not prove semantic support. Final free-text claims are not deterministically checked against reviewed scopes.


### 2026-11-30 | Claim and attribution review input

- Expected: validate claim attribution IDs and evidence links, then return each claim with the corresponding reviewed attribution records.
- Observed: synthetic single-attribution case passed. Unknown attribution IDs were rejected and editing returned nested evidence IDs did not mutate the input.
- Evidence: direct offline execution of the new Notebook 50 cell with its existing sample and synthetic invalid input. LLM semantic review and formal RAG integration remain unverified.


### 2026-11-30 | Claim scope consistency prototype

- Expected: compare each claim against its referenced attribution scope, distinguishing a one-factor claim from an unsupported sole-primary claim.
- Observed: one live model call returned consistent and inconsistent respectively, using 500 tokens. Python validates complete, distinct claim IDs and nonempty reasons.
- Evidence: Notebook 50 saved example; model execution used the same existing attribution. This does not verify the original scope or citation semantics and is not integrated with formal RAG. Only one pair of synthetic claims was tested.


### 2026-11-30 | Claim scope review integration

- Expected: assign stable per-run attribution IDs and independently review every generated claim against referenced attribution scopes, with failures exposed and uncertain or inconsistent claims marked for review.
- Observed: 119 existing tests passed. Offline synthetic checks flagged an overstated claim and rejected missing reviews and unknown IDs. In one live SBUX runner call, the reviewer classified the cash-flow claim as consistent with one_of_multiple_factors although it said one of the primary factors; conservative wording requires further review. Numeric verification remained pending.
- Evidence: live cached filing runner used 12 embedding, 846 attribution, 1201 answer and 589 claim-review tokens. Structured financial facts were not supplied. No full Graph or cross-company verification was performed. LLM classifications do not prove semantic accuracy.


### 2026-11-30 | Question-level evidence sufficiency integration

- Expected: pass each mandatory question's evidence guidance and answer criteria to RAG; assess coverage after retrieval; retain the resulting answer status and identified gap for answer generation.
- Observed: the formal runner now requests one whole-question assessment and Python maps supported, partial and missing to answered, partial and insufficient. Evidence IDs and required gaps are checked. Missing criteria or an assessment error are marked unavailable. All assessed results require human review.
- Evidence: offline synthetic checks covered the three status outcomes, unknown evidence IDs and absent criteria. The existing 119-test suite passed. No live model or actual 10-K end-to-end run was performed.
- Scope: question-bank evidence_requirements may list alternative sources rather than independent mandatory subrequirements, so they are passed as guidance and not combined as an AND checklist. The model evaluates the complete question as one unit; deterministic aggregation of individually reviewed subrequirements remains future work. Numeric verification remains pending.


### 2026-11-30 | Compound mandatory-question sufficiency evaluation

- Expected: complete direct evidence is supported, one answered component is partial, generic risk alone and unrelated text are missing.
- Observed: one live call per synthetic case returned supported, partial, partial and missing respectively. General liquidity risk was incorrectly treated as partial support without direct period-specific evidence.
- Evidence: formal runner question assessor, lc_financing question and four synthetic single-passage inputs. Usage was 496, 516, 498 and 479 tokens. These were direct assessor calls; no full Graph run or real filing validation was performed. BC-21 records the unresolved gap.


### 2026-11-30 | Full Starbucks Graph run

- Expected: import SBUX facts, plan mandatory questions, retrieve evidence per question, and return each question with citations and review statuses.
- Observed: execution reached multiple per-question retrieval, assessment and attribution calls but stopped inside answer_investigation. A structured attribution review exceeded its 900 output-token limit, raising LengthFinishReasonError. Completed per-question results were not returned by graph.invoke. The three inventory questions cannot be confirmed from this run.
- Evidence: docs/starbucks-graph-run-2026-11-30.log. At least 65,881 LLM tokens and 71 query embedding tokens are visible in the log; failed or otherwise unreported calls may add usage. No changes were made to the core flow during this run.
- Remaining: decide how to isolate per-question structured-output failures, retain successful results and validate end-to-end output. The financial numbers and evidence assessments still require review.


### 2026-11-30 | Isolate per-question model output limits

- Expected: a structured model response exceeding its output limit produces an error for that question, records the failing stage, and allows surrounding questions to complete.
- Observed: offline simulated success, attribution output-limit failure, success returned completed/error/completed in order. The failure included output_limit and attribution_review. Existing 119 tests passed.
- Evidence: direct synthetic execution of run_rag and answer_investigation, without API calls. Limits in financial comparison and answer generation have the same stage tagging, but a live rerun has not yet been performed. The question-level output does not retain intermediate evidence when that question fails. Other error classes are unchanged and may still interrupt execution.


### 2026-11-30 | Output-boundary case recorded

- Expected: document the output-limit failure and a reviewable boundary proposal.
- Observed: BC-22 records the known failure, offline isolation result, proposed three-item cap with explicit omissions and validation cases. The boundary has not been implemented or live-validated.


### 2026-11-30 | Attribution output boundary

- Expected: cap each attribution review at three items, expose omitted relevant topics and isolate malformed or length-limited responses per question.
- Observed: offline checks passed for zero and three items, rejection of four, omission notes and error isolation. The existing 119 tests passed. Three live single-pass reviews used 924, 737 and 550 tokens; both the real p0487 and a synthetic four-factor case reported an omitted factor. The empty-evidence example returned an unestablished relationship.
- Limitation: p0487 review labeled net earnings alone primary despite joint attribution, reopening BC-16. A cap does not guarantee a response fits 900 tokens, and no full Graph or cost comparison was run. Omission detection and semantic correctness remain model judgments requiring review.


### 2026-11-30 | Full Graph run after attribution boundary

- Expected: process all triggered mandatory questions, enforce the attribution boundary and preserve other question results when one question fails.
- Observed: the SBUX Graph returned with 22 imported facts, no missing facts, seven triggered signals, 19 questions and 17 per-question errors. Of the inventory questions, the management-explanation question produced an output; the inventory cash-flow and write-down questions failed validation. No output-limit failure was printed among the returned question errors. This is one live run and does not establish that future output cannot exceed the limit.
- Evidence: docs/starbucks-graph-bounded-run-2026-11-30.log. Logged calls show at least 166386 LLM tokens (including planner) and 320 embedding tokens; unreported failed calls may add usage. Causes included missing comparison rows, invalid exact excerpts, unknown passage IDs and a financial fact ID rejected as a passage citation.
- Remaining: 17 of 19 questions did not yield an answer, so the end-to-end output is not ready for demonstration. Preserve raw outputs and diagnose the validation contracts; do not claim the model findings or financial figures are verified. BC-16 attribution quality remains an evaluation case as requested.


### 2026-11-30 | Full Graph run analysis record

- Expected: record the bounded full-run outcomes, error categories, inventory questions, token usage and remaining evidence gaps.
- Observed: added a Chinese analysis document linked to the saved execution log. It records 19 questions, 17 errors and two answers, while distinguishing logged failures from their unverified causes.
- Evidence: counts and example outputs read from the saved run log. No code or model behavior was changed.


### 2026-11-30 | Resolve attribution sources by evidence ID

- Expected: attribution reviewer returns IDs and judgments while Python retrieves unmodified source records; reject unknown IDs.
- Observed: synthetic offline checks passed for source lookup, copy isolation and unknown-ID rejection. Existing 119 tests passed. One live isolated SBUX inventory write-down question returned insufficient evidence and completed without an attribution excerpt error. Usage was 15 embedding, 1359 question assessment, 1233 attribution review and 1756 answer tokens.
- Limitations: the live isolated call did not include structured financial facts, unlike the failed full Graph run. Seven-question improvement rate is unverified. The separate financial comparison still uses exact excerpts. Source ID validity does not establish semantic support.


### 2026-11-30 | Simplified MVP execution path

- Expected: with a question bank, retain triggered mandatory questions and answer from retrieved filings and Python financial context, including optional sourced company background. Keep experimental reviews available separately.
- Observed: the CLI skips supplemental question generation by default when a bank is supplied and turns off the additional model reviews unless --advanced-reviews is specified. Offline synthetic checks verified three inventory questions, a skipped supplement, and preservation of company context. The existing 119 tests passed.
- Evidence and limits: planner, Graph and CLI integration checked with fake dependencies. No live API or full end-to-end evaluation was run. Without a question bank the original LLM planner path remains. The question sufficiency status and semantic/numeric claim verification are not part of the simplified path, and figures remain pending review. The original advanced implementation remains available through the explicit flag.


### 2026-11-30 | S3 follow-up decision scaffold

- Expected: provide an English notebook for the Project Developer to implement the decision after an initial evidence assessment, using one follow-up query at most and two final explanation states.
- Observed: Notebook 51 contains synthetic inputs, validation and routing TODOs, and a verification cell. Notebook JSON was read back successfully. The Project Developer has not completed the functions; behavior, real model decisions and Graph integration remain unverified.
- Evidence: notebook structure check only. No model or API call was performed.


### 2026-11-30 | S3 follow-up routing verification

- Expected: route sufficient reviews to answer, partial reviews with a query to one follow-up, and partial reviews without a query to answer with a gap; reject invalid status and missing gap.
- Observed: all Notebook 51 code cells executed offline and the three routes and two boundary checks passed.
- Evidence and limitations: synthetic inputs only; the assessment model, search budget enforcement and production Graph integration remain unverified.


### 2026-11-30 | S3 first-round retrieval scaffold

- Expected: provide an English notebook for reusing the existing scope, ranking and deduplication functions to retrieve at most 15 first-round passages.
- Observed: Notebook 52 contains a retrieval function TODO, synthetic verification and an optional guarded embedding call using a predefined question and local filing cache. Notebook structure was read successfully.
- Limitations: the Project Developer has not implemented the function; behavior and the real filing output remain unverified. No API request was made.


### 2026-11-30 | S3 first-round retrieval review

- Expected: filter filing scope, rank all eligible passages, deduplicate to at most 15 and retain duplicate records without changing inputs.
- Observed: the Project Developer implemented the function. Synthetic notebook checks passed, and a company with no eligible passages raised ValueError.
- Evidence and limits: offline execution of Notebook 52 cells and a synthetic boundary case. The saved real-filing cell was disabled; real embeddings and Graph integration remain unverified.


### 2026-11-30 - S3 first-round saved output review

- Expected: the real filing retrieval returns at most 15 deduplicated passages, retaining passage IDs and source URLs.
- Actual: Notebook 52 saved output shows 15 passages and 12 embedding tokens; p0487 appears at rank 3. No notebook error output was saved.
- Evidence: notebooks/agent_development/52_s3_first_round_retrieval.ipynb, real-retrieval cell (execution 5).
- Remaining gap: retrieval ranking alone does not establish that a passage answers the question; evidence selection and answer sufficiency have not been verified by this check.


### 2026-12-01 | S3 question bank restructuring

- Expected: 13 signals with five focused draft questions each; preserve existing mandatory flags where IDs remain.
- Actual: 65 questions; 24 new IDs; 1 removed IDs: ['inv_valuation_policy']; 28 retained mandatory flags.
- Evidence: docs/investigation-directions.json and docs/investigation-directions.zh-TW.md, version 4.
- Remaining gap: reviewer approval, industry applicability, full semantic review, retrieval cost, historical question mapping and new supplemental coverage are not yet validated. Splits of mandatory compound questions do not automatically make new questions mandatory.


### 2026-12-01 | Question bank validation

- Expected: 13 signals, five unique questions per signal, and the existing mandatory-planner tests pass.
- Actual: 65 unique draft IDs across 13 signals, with at least two mandatory flags per signal; four mandatory-question tests passed.
- Evidence: JSON structural assertions and `python -m pytest tests/test_mandatory_questions.py -p no:cacheprovider -q`.
- Remaining gap: these checks do not establish accounting accuracy, question suitability, semantic uniqueness, coverage of split mandatory topics, or real retrieval quality.


### 2026-12-01 | Repository development instructions

- Expected: update AGENTS.md using the Project Developer's guidance while preserving existing acceptance-log requirements and strategy independence.
- Actual: updated the repository instructions and retained the original logging requirements; no source code or strategy implementation changed.
- Evidence: AGENTS.md and verification of its indexed paths.
- Remaining gap: future adherence to the instructions is not established by this documentation change.


### 2026-12-01 | S1 development report revision

- Expected: rewrite the cross-stage report around S1 problems, attempted solutions and observed limitations, and list S2 research issues separately.
- Actual: the report was revised using the existing S1 records; the original cross-stage report was preserved before replacement.
- Evidence: docs/RAG_Investigation_development_summary.md and docs/S1-early-development/RAG-development-summary-before-s1-rewrite.md.
- Remaining gap: this is a synthesis of recorded experiments, not a new experiment or proof that all original outputs were saved or results generalize.


### 2026-12-01 | S2 development report

- Expected: create a Chinese report summarizing S2 problems, improvements, actual results and unresolved gaps without replacing original experiment records.
- Actual: added the S2 report with links to existing notebooks, bad cases and saved Graph runs; the original log remains intact.
- Evidence: docs/S2-multi-stage-rag/S2-development-report.zh-TW.md.
- Remaining gap: report synthesis does not reproduce experiments, establish semantic correctness or confirm that every historical raw output is preserved.


### 2026-12-01 | Separate S2 attribution experiments from the formal RAG path

- Expected: retain an independently selectable S2 attribution and claim-scope review path, while the formal runner no longer calls or accepts those two review hooks. Preserve financial comparison and question sufficiency under the formal advanced flag.
- Actual: AI saved the original S2 evidence, Graph and runner under the experiment path; removed attribution and claim-scope execution from the formal evidence and runner; kept the other advanced callbacks and documented the flag change. The Project Developer authorized direct implementation.
- Evidence: 119 existing tests and three new isolation tests passed offline in a staging copy; synthetic tests exercised both review callbacks, result retention, formal isolation and Graph handler selection. See tests/test_s2_isolation.py and docs/S2-multi-stage-rag/attribution-experiment.zh-TW.md.
- Remaining gap: no live API or end-to-end real-filing run; the S2 snapshot shares nodes, planner, financial modules and dependencies. Prompt compliance and semantic/numeric accuracy remain pending human review. The formal --advanced-reviews flag no longer enables attribution or claim-scope review.


### 2026-12-01 | Installed S2 isolation verification

- Expected: installed repository retains S2 experiment entry, formal review isolation and passing tests.
- Actual: all 122 tests passed offline after installation; S2 experiment --help succeeded; formal evidence module and runner contain no attribution or claim-scope review hook names.
- Evidence: .venv Python pytest -p no:cacheprovider -q, experiment --help and source search.
- Remaining gap: no model, real filing or full live Graph call was performed; shared dependencies remain subject to future changes.


### 2026-12-01 | Shared-question bank initial design draft

- Expected: create a separate draft with centrally defined question IDs, mappings for the existing 13 signals, and distinction between direct and conditionally considered questions without changing the formal planner.
- Actual: AI drafted 17 shared questions and 13 signal mappings; references and exact signal names passed local structural checks. Low interest coverage has no drafted direct narrative question; triggers, applicability and historical question coverage remain pending review. The Project Developer directed the design and requested the draft.
- Evidence: docs/S3-simplified-mvp/question-bank-s3-draft.json and question-bank-s3-draft.zh-TW.md. Existing bank and production code were not changed.
- Remaining gap: no semantic, accounting, industry or real-case validation; no approval of mandatory scope, automatic conditional activation, complete legacy ID mapping or integration.


### 2026-12-01 | Inventory signal question mapping review

- Expected: record the Project Developer's confirmation of two direct and two conditional inventory signal question associations, without approving other signals or activating conditional questions.
- Actual: inventory mapping marked confirmed pending implementation; other mappings and question definitions remain draft. Chinese review note added.
- Evidence: docs/S3-simplified-mvp/question-bank-s3-draft.json and question-bank-s3-draft.zh-TW.md.
- Remaining gap: conditional activation, evidence interpretation, retrieval quality, other signals and production integration are unverified.


### 2026-12-01 | Shared-question selection prototype scaffold

- Expected: record the approved same-company, same-period ID-based question reuse rule and prepare an English notebook for Project Developer implementation.
- Actual: AI created Notebook 53 with sample data, an unfinished selection function, acceptance checks and reference reflection; existing Planner was inspected and rejects duplicate mandatory IDs rather than merging them. The Project Developer approved the proposed selection approach.
- Evidence: notebooks/agent_development/53_s3_shared_question_selection.ipynb and src/financial_analysis_agent/agent/planner.py.
- Remaining gap: implementation, boundary checks and production integration are not completed or verified; receivables mapping is an unapproved example, and conditional activation is excluded.


### 2026-12-01 | Shared-question selection review

- Expected: select direct questions for triggered signals, merge shared IDs without losing signal links, reject missing references, and preserve inputs.
- Actual: Project Developer implemented Notebook 53; saved cells replayed offline and all assertions passed. Additional empty list, duplicate signal and unavailable signal checks passed. AI converted three comments to English to follow notebook language preference.
- Evidence: notebooks/agent_development/53_s3_shared_question_selection.ipynb and offline replay.
- Remaining gap: only synthetic single-company-period inputs were checked; conditional activation, real question-bank mapping, reporting of unavailable signals and production integration remain unverified.


### 2026-12-01 | Unavailable signal notebook review

- Expected: return unavailable signal data with signal_id and missing keys, and pass the saved assertions.
- Actual: Project Developer's function finds the unavailable signal and its missing data but returns the key name instead of signal_id; the saved expected-output assertion fails. The empty-input assertion has not run after that failure.
- Evidence: notebooks/agent_development/53_s3_shared_question_selection.ipynb, saved execution cells and AssertionError.
- Remaining gap: key naming must be corrected and all assertions rerun; integration and real data remain unverified.


### 2026-12-01 | Unavailable signal fix verified

- Expected: retain unavailable signal IDs and missing data, including empty inputs.
- Actual: Project Developer changed the output key to signal_id; saved assertions and an additional two-signal synthetic case passed offline.
- Evidence: notebooks/agent_development/53_s3_shared_question_selection.ipynb and offline replay.
- Remaining gap: real screening integration and combined question-selection output remain unverified.


### 2026-12-01 | Combine direct questions and unavailable signals

- Expected: return selected direct questions and unavailable signal gaps together while excluding conditional questions and preserving source inputs.
- Actual: AI added a notebook wrapper using the Project Developer's existing two functions; an offline synthetic replay passed existing assertions, mixed-status, empty-input, conditional-exclusion and missing-list isolation checks.
- Evidence: notebooks/agent_development/53_s3_shared_question_selection.ipynb, combined selection section and offline replay.
- Remaining gap: real question-bank input, conditional activation, cross-company scoping and formal Planner integration are not validated. The new notebook cell has not been executed in the user's notebook session.


### 2026-12-01 | Load real draft question bank in prototype

- Expected: load the S3 draft JSON, use the Project Developer-confirmed inventory mapping and return its two direct questions without activating conditional ones.
- Actual: AI added an offline notebook cell and replayed the notebook against the local draft; it returned Q_INV_001 and Q_REV_001, with no unavailable signals.
- Evidence: notebooks/agent_development/53_s3_shared_question_selection.ipynb and docs/S3-simplified-mvp/question-bank-s3-draft.json.
- Remaining gap: individual question definitions and other mappings remain draft; conditional selection, real financial screening, retrieval and production integration were not tested. The new cell has not been executed in the Project Developer's session.


### 2026-12-01 | Signal mapping review gate prototype

- Expected: reject triggered signals with unknown or unconfirmed question mappings, accept the confirmed inventory mapping, and retain data gaps for unavailable signals even if their mapping is draft.
- Actual: AI added an offline notebook wrapper and replayed saved cells; all three cases passed using the local draft bank.
- Evidence: notebooks/agent_development/53_s3_shared_question_selection.ipynb; offline replay of the draft and confirmed mappings.
- Remaining gap: this validates mapping status only; individual question wording and the global bank remain draft. No production integration, real screening or retrieval was tested. The new notebook cell has not been run in the Project Developer's session.


### 2026-12-01 | Receivables mapping confirmation and shared-question check

- Expected: record the Project Developer's confirmation of receivables and revenue direct questions, then merge the shared revenue question for two confirmed signal mappings.
- Actual: mapping marked confirmed pending implementation; AI added a notebook example. Offline staged execution returned three unique questions, with Q_REV_001 linked to both inventory and receivables. The draft-rejection example now uses an unconfirmed operating-margin mapping.
- Evidence: docs/S3-simplified-mvp/question-bank-s3-draft.json, Chinese review note and notebooks/agent_development/53_s3_shared_question_selection.ipynb.
- Remaining gap: confirmed mappings do not approve the whole bank; real screening, filing search, cross-period scoping and production integration remain unverified. The new cell has not been run in the Project Developer's notebook session.

- Post-install check: all Notebook 53 code cells replayed offline using the updated local draft bank; confirmed/draft mapping and three-question shared-ID assertions passed. No model or filing retrieval was called.


### 2026-12-01 | Conditional-question proposal simulation

- Expected: demonstrate candidate proposals using synthetic source passages and hand-authored model stand-ins; reject unknown candidate IDs, unknown evidence IDs and proposals without evidence.
- Actual: AI created Notebook 54 and executed its cells offline; the supported and no-support examples behaved as expected and invalid references were rejected. A deliberately unrelated but valid evidence ID passed structural validation, demonstrating the semantic limitation.
- Evidence: notebooks/agent_development/54_s3_conditional_proposal_simulation.ipynb, offline synthetic replay. Project Developer requested AI-run simulation.
- Remaining gap: no LLM, actual filing, retrieval, real source verification or production integration was performed; syntactically valid IDs do not establish semantic support. Notebook output cells have not been run in the Project Developer's session.


### 2026-12-01 | Real cached filing passage manual handoff example

- Expected: demonstrate a traceable conditional-question proposal using an existing real filing paragraph without a model or new retrieval call.
- Actual: AI manually selected SBUX FY2025 p0487 from the local cache and manually proposed Q_OCF_002; the prototype accepted the known IDs and retained the cited filing source and pending-human-review status.
- Evidence: notebooks/agent_development/54_s3_conditional_proposal_simulation.ipynb and the local sbux_2025_embeddings.npz cache; offline replay.
- Remaining gap: the paragraph and proposal were handpicked; this is not an independent model decision, a retrieval test or a semantic validation. No API or live filing request was made, and the new cell was not executed in the Project Developer's session.


### 2026-12-01 | Conditional-question model trial on retrieved Starbucks passages

- Expected: retrieve up to 15 passages using the confirmed direct inventory question, then let the model evaluate both draft conditional questions without specifying a target passage or answer.
- Actual: AI ran one live embedding request and one structured model call. Q_OCF_002 was proposed citing p0487 (retrieval rank 4); Q_INV_002 was not proposed and cited p0648 and p0192. Query embedding used 13 tokens; model used 2324 input and 152 output tokens.
- Evidence: docs/S3-simplified-mvp/experiments/conditional-candidate-2026-12-01/ including full candidates, source records, input, model output and usage.
- Remaining gap: the proposed candidate directions were supplied by the draft bank, not independently discovered; p0192 is a truncated risk passage. The inventory write-down activation guidance references a concern while the model reason references recognized charges; this distinction and completeness remain unresolved. One company, one query and one run do not establish reliability. No second retrieval or full S3 Graph was executed.


### 2026-12-01 | Record S3 conditional-criteria discrepancy

- Expected: preserve the observed mismatch between inventory write-down activation guidance and the model's stated reason without claiming an unproven missed decision.
- Actual: AI recorded S3 BC-24 as pending confirmation, linked the experiment and cross-referenced existing BC-17 for truncated context. The Project Developer authorized direct recording of future relevant bad cases.
- Evidence: docs/S3-simplified-mvp/bad-cases/bad-cases.zh-TW.md and saved conditional-candidate experiment.
- Remaining gap: contextual source review, interpretation of the concern criterion and a reproducible evaluation are pending; no correction or live retest was performed.


### 2026-12-01｜S3 選題決策與 Bad Case 寫法

- **預期**：紀錄專案開發者確認的 S3 選題方向，以淺白文字更新 BC-24，並讓後續 Bad Case 沿用同樣寫法。
- **實際**：AI 在 AGENTS.md 加入淺白說明要求，更新 BC-24，記錄 Python 依已確認的訊號對應選題、取消該項 LLM 啟用判斷的設計決策，保留原始實驗與尚待確認的證據限制。
- **證據**：AGENTS.md、docs/S3-simplified-mvp/bad-cases/bad-cases.zh-TW.md，以及該案例連結的原始實驗紀錄。
- **未解落差**：這是設計與文件更新，尚未修改正式流程或驗證新策略；無法據此宣稱模型證據理解、跌價問題或段落上下文已修復。


### 2026-12-01 | Working-capital screening to shared-question prototype

- Expected: use the existing screening function on synthetic financial facts, merge shared questions for two confirmed triggered signals, and retain missing-data gaps without selecting questions for unavailable signals.
- Actual: AI added a Notebook 53 example and executed all cells offline in a staged copy. Both synthetic signals triggered, the revenue question was shared once, and the missing current receivables fact was retained as an unavailable signal.
- Evidence: notebooks/agent_development/53_s3_shared_question_selection.ipynb, synthetic screening integration section.
- Remaining gap: no real SEC ingestion, full 13-signal screening, retrieval, LLM or formal Planner integration was tested. The new cell has not been executed in the Project Developer's notebook session; question definitions remain draft.


### 2026-12-01｜確認其餘 11 個訊號題目對應

- **預期**：依專案開發者確認更新 13 個訊號對應；營收與獲利背離只選實際下降的獲利題，利息保障倍數偏低先呈現 Python 數值。
- **實際**：AI 記錄全部對應已確認。後兩項所需的選題及數值輸出尚未實作，因此 Notebook 原型遇到這兩個已觸發訊號會明確停止，不會錯選或把空問題當作完成。其他訊號依確認對應選題。
- **證據**：docs/S3-simplified-mvp/question-bank-s3-draft.json、中文說明及 Notebook 53；暫存副本中離線執行 Notebook 全部程式並通過相關斷言。
- **未解落差**：兩項規則尚待實作；題目文字、資料正確性、真實 SEC 資料及正式 Planner 整合尚未驗證。未採用 LLM 自動決定條件式問題；原有候選資料仍作歷史草稿。

- Post-install verification: 13 mappings are marked confirmed; all Notebook 53 code cells passed offline with the live draft bank, including the pending-rule safeguards. No API was called.


### 2026-12-01 | Signal-specific S3 selection notebook scaffold

- Expected: prepare an English notebook for the Project Developer to implement profit-divergence question selection and a traceable low-interest-coverage observation using existing screening and calculation tools.
- Actual: AI created Notebook 55 with two unfinished functions, synthetic scenarios, expected outputs and reference reflection. Its setup and three triggered divergence scenarios passed offline; no implementation assertions were run.
- Evidence: notebooks/agent_development/55_s3_signal_specific_rules.ipynb; offline synthetic setup replay.
- Remaining gap: both functions, failure boundaries, combined-selection integration, true financial facts and formal Graph remain unimplemented or unverified. No model or external data call was performed.


### 2026-12-01 | Signal-specific rule notebook review

- Expected: select revenue plus only declining profit measures; calculate low-interest coverage using current-year sources and preserve provenance.
- Actual: Project Developer completed both Notebook 55 functions. Offline replay passed three divergence cases and the 2.0 coverage example; missing, duplicate and non-triggered source cases were rejected, and source-copy isolation passed.
- Evidence: notebooks/agent_development/55_s3_signal_specific_rules.ipynb and offline synthetic boundary checks.
- Remaining gap: prototype assumes trusted existing screening output, has not been connected to shared selection or the formal Planner, and was not tested on real filings or all malformed numeric inputs.


### 2026-12-01 | Special-signal handoff scaffold

- Expected: prepare one consistent handoff for additional question IDs or traceable financial observations, reusing the Project Developer's two completed functions.
- Actual: AI added an English TODO and acceptance checks to Notebook 55; example syntax was checked offline. No handoff implementation was written or executed.
- Evidence: notebooks/agent_development/55_s3_signal_specific_rules.ipynb, section 3.
- Remaining gap: Project Developer implementation, tests, shared-selection merging, real data and production integration remain unverified.


### 2026-12-01 | Special-signal handoff review

- Expected: reuse existing functions to return selected question IDs for revenue-profit divergence and a financial observation for low interest coverage, rejecting unsupported and unavailable signals.
- Actual: Project Developer completed the wrapper; all Notebook 55 cells replayed offline, and unavailable-state checks for both signal types passed.
- Evidence: notebooks/agent_development/55_s3_signal_specific_rules.ipynb and offline synthetic replay.
- Remaining gap: handoff is not connected to the shared-selection workflow or production Planner; no real financial data, model or filing retrieval was tested.


### 2026-12-01 | S3 unified question-selection experiment

- Expected: combine notebook-tested direct selection and special-signal handoff for one scoped screening report, without changing production Planner or activating conditional questions.
- Actual: AI organized the Project Developer's Notebook 53 and 55 functions into an S3-only experimental module and added a controller. Seven offline synthetic tests passed in staging for shared questions, three divergence patterns, low coverage, missing data and selected invalid inputs.
- Evidence: src/financial_analysis_agent/agent/experiments/s3_question_selection.py, tests/test_s3_question_selection.py and docs/S3-simplified-mvp/selection-prototype.zh-TW.md.
- Remaining gap: real SEC data, real retrieval, malformed numeric inputs, all 13 signals in an integrated case and production Planner integration remain unverified. The bank wording is draft; source scope checks do not certify accounting correctness.

- Post-install check: all 129 repository tests passed offline, including seven new S3 selection cases. No model or external data call was made.


### 2026-12-01 | Starbucks saved facts to S3 question-selection replay

- Expected: screen 13 signals from saved traceable SBUX financial facts, select and deduplicate direct questions, and retain an unavailable signal when a fact is deliberately removed.
- Actual: AI replayed 22 saved 2024/2025 facts offline: seven signals triggered, six did not, and 11 unique questions were selected; the revenue question retained two signal links. Both profit measures declined and their questions were selected. Low interest coverage did not trigger. Removing 2025 inventory as a synthetic variation produced one unavailable signal and preserved the missing fact.
- Evidence: docs/S3-simplified-mvp/experiments/sbux-screen-selection-2026-12-01/ contains source input, results, scripts, draft bank and selection module snapshots.
- Remaining gap: source facts came from a previous saved log and were not independently rechecked against SEC; no live SEC, LLM, retrieval, true low-coverage triggered case, production Graph or cross-company verification was performed. The removed fact is simulated, not an actual missing SEC fact.


### 2026-12-01｜依訊號整理 Starbucks 選題報告

- **預期**：以七個觸發訊號為主，整理各自選出的問題，保留共用題的對應關係。
- **實際**：AI 依保存的篩選與選題 JSON 更新中文執行報告，核對七個訊號及 11 個不重複問題 ID。
- **證據**：docs/S3-simplified-mvp/experiments/sbux-screen-selection-2026-12-01/README.zh-TW.md 與同目錄結果 JSON。
- **未解落差**：本次僅整理既有結果，沒有重新檢索財報或驗證問題答案；中文為題意翻譯。


### 2026-12-01｜補充題庫與選題數量

- **預期**：在執行報告說明本次題庫數量、訊號與問題的關聯次數及去重結果。
- **實際**：AI 根據實驗保存的題庫快照及結果 JSON 核對 17 題、13 次關聯、去重後 11 題，並補入中文報告。
- **證據**：docs/S3-simplified-mvp/experiments/sbux-screen-selection-2026-12-01/ 下的 README、question-bank-snapshot.json 與 s3_real_screening_trial_result.json。
- **未解落差**：此項為既有資料的整理，沒有重新測試選題、財報檢索或模型回答。


### 2026-12-01｜S3 Q_INV_001 單題 RAG 實驗

- **預期**：以指定 Starbucks 2025 10-K、既有 Python 期末存貨與年增率，檢索最多 15 段、分類及選證，資料不足時補查最多一次，產生可追溯且不過度推論的回答。
- **實際**：AI 建立並執行英文 Notebook 56。第一輪 15 段、模型初始只分類 4 段且選入一個無關段落，程式擋下後分三批補分類並重新選證；第一輪回答引用背景段落而被擋下。一次補查取得 5 段；同一 p0487 從背景變成直接證據，最終回答通過結構檢查，但助理初步核對認為將現金流調整延伸為期末餘額原因不宜直接採用，仍待專案開發者覆核。僅提供政策背景的單次負向控制有保留缺口。
- **用量**：兩次 embedding 共 55 tokens；9 次 LLM 呼叫合計 9,230 input、1,518 output tokens，包含補分類、重新選證、回答及負向控制。
- **證據**：Notebook 56；docs/S3-simplified-mvp/experiments/q_inv_001_20261201T080722Z_e2efb1/ 的完整輸入、來源、原始輸出、用量、程式驗證及助理初步核對。S3 BC-25、BC-26 記錄問題。
- **未解落差**：這是單題單公司；完整 10-K 及來源數值尚未由專案開發者重新核對，不能判定公司未揭露、檢索漏找或模型漏判。分類語意、最終答案及財務數字尚未取得人工驗證；沒有修改正式 Graph 或題庫。

- 套用後檢查：Notebook 56 在預設不呼叫 API 的設定下可離線重跑；已保存的實驗結果確認首輪 15 段、補查一次及最終 3 段。此項僅驗證檔案與流程，未重新驗證模型語意。


### 2026-12-01｜Q_INV_001 直接證據精簡重測

- **預期**：沿用已保存 Top 15，不重新搜尋；模型只選直接解釋期末存貨餘額變動的證據，否則保留缺口。
- **實際**：AI 使用 gpt-5.4-mini 呼叫一次；模型未選任何直接證據，p0487 未被選中，程式輸出資訊不足，沒有另呼叫模型作答。input 2,207、output 92、共 2,299 tokens；新增 embedding 呼叫為零。
- **證據**：Notebook 57 與 docs/S3-simplified-mvp/experiments/qinv_direct_retest_20261201T082852Z_5bf15c/ 的輸入、模型原始回應及用量。
- **未解落差**：單次同一組段落，未重查完整 10-K 或驗證跨案例穩定性；不能證明無其他揭露或 BC-25、BC-26 已完全解決。正式 Graph 與題庫未變更。


### 2026-12-01｜存貨題離線上下文盤點

- **預期**：獨立盤點既有財報快取，尋找可供後續人工覆核的存貨變動相關段落，不改變原 Top 15 重測結果。
- **實際**：AI 以簡單關鍵字離線篩選 1,094 段符合文件範圍的快取，得到 6 段候選，包括 p0487 和 p0648；未呼叫模型。
- **證據**：docs/S3-simplified-mvp/experiments/qinv_direct_retest_20261201T082852Z_5bf15c/offline-context-scan.json 及同目錄報告。
- **未解落差**：關鍵字可能漏掉表格、同義詞及被拆分的上下文；未人工檢查完整原始 10-K，不能判斷是否未揭露或先前檢索漏找。


### 2026-12-01 | Q_INV_001 independent Golden Case rerun

- Expected: separate cash-flow inventory movement from period-end balance causation and search once more only if needed.
- Actual: AI checked the SEC filing before running the model. Top 15 included p0487 at rank 4. The model selected it as direct, skipped follow-up, and made a balance-sheet cause claim despite acknowledging the evidence gap. Golden Case failed; BC-26 reproduced.
- Evidence: docs/S3-simplified-mvp/experiments/qinv-golden-2026-12-01/ contains the reference, ranked passages and live outputs. Embedding 13 tokens; LLM 2,632 input and 174 output.
- Remaining gap: one company and question; this run did not exercise follow-up because of the incorrect initial selection.


### 2026-12-01 | Q_INV_001 source scope and answer consistency

- Expected: classify the verified cash-flow passage as context and suppress unsupported causal claims.
- Actual: AI updated Notebook 57 and replayed the saved Top 15. The model still proposed p0487 as direct; the Python source-scope rule excluded it. Final result insufficient, with no cause claims. One LLM call: 2,406 input and 68 output tokens; no embedding calls.
- Evidence: docs/S3-simplified-mvp/experiments/qinv-scope-fix-2026-12-01/.
- Remaining gap: the guard covers the explicitly reviewed passage. Model classification alone still failed BC-26.


### 2026-12-01 | S3 relevance classification replay

- Expected: classify every cached candidate and keep accounting scope distinct from causation.
- Actual: AI updated Notebook 57. All 15 IDs were returned in one call; p0487 was highly relevant with a cash-flow limitation. Python rendered sourced balances, reviewed disclosure and the open cause separately.
- Evidence: docs/S3-simplified-mvp/experiments/qinv-relevance-2026-12-01/. Same Top 15 comparison: prior 2,406 input / 68 output; now 2,345 input / 903 output.
- Remaining gap: single case; verified source scope and answer rendering are specific to this experiment.

- Answer output follow-up: joined relevance, reason and limitation from the saved classification by evidence ID. Offline replay verified field equality and preserved the unresolved cause. No API call.

- Documentation follow-up: consolidated BC-25 and BC-26 into case histories, retaining links to the initial failure, Golden Case, scope guard and relevance replay. Case-level retest passed; broader regression remains pending. BC-24 was retained.


BC-25 已移出 S3 Bad Case 清單。這是分類輸出漏段及格式檢查的執行問題，歸入開發日誌。保留原編號供歷史追溯。


### 2026-12-01 | Q_INV_001 offline relevance regression

- Expected: retain scoped cash-flow evidence, treat policy and reserves as context, and render a synthetic explicit ending-balance explanation with a citation.
- Actual: p0487 preserved all citation fields and the open cause. Saved p0648 was rated highly relevant, above the expected context. The answer cell could not render either p0648-only or synthetic direct evidence because it requires p0487.
- Evidence: docs/S3-simplified-mvp/experiments/qinv-relevance-regression-2026-12-01.json. Zero new API calls.
- Remaining gap: shared answer rendering and classification boundary need work before running Q_REV_001 through the same flow.


### 2026-12-01 | Dynamic evidence handoff regression

- Expected: render selected passages by ID with original text, source, relevance, reason, limitation and open questions. Verify the boundary between policy and current-period information.
- Actual: AI updated Notebook 57 and ran one classification call on saved candidates, followed by three offline answer replays. Cash-flow and synthetic explicit-cause cases passed. Policy-only rendering succeeded, but the model rated p0648 highly relevant rather than expected context. The raw classification was preserved.
- Evidence: docs/S3-simplified-mvp/experiments/qinv-handoff-2026-12-01/05_regression.json and 04_usage.json.
- Remaining gap: model ranking of period-specific reserve balances for a total inventory cause question. Q_REV_001 was held at the requested regression gate.

- Recorded BC-27 for the p0648 relevance boundary: dated reserve amounts were rated highly relevant to total inventory causation. The answer preserved the gap. Classification remains open.


### 2026-12-01 | Topic-first classification prompt

- Expected: p0648 context, p0487 highly relevant with cash-flow limitation.
- Actual: applied the Project Developer prompt in Notebook 57. One fixed Top 15 replay met both expectations. Usage 2,527 input, 811 output, 3,338 total.
- Evidence: docs/S3-simplified-mvp/experiments/qinv-topic-first-2026-12-01/.
- Remaining gap: cross-question classification and stability remain unverified.


### 2026-12-01 | BC-27 same passages, three questions

- Expected: relevance changes with the question about ending balance, reserve balances or operating cash flow.
- Actual: all six classifications matched expectations across three calls on two saved passages. Total 3,025 tokens.
- Evidence: docs/S3-simplified-mvp/experiments/qinv-same-passages-three-questions-2026-12-01/comparison.json.
- Remaining gap: broader companies and retrieval pools remain unverified.


### 2026-12-01 | Q_REV_001 cross-question replay

- Expected: retrieve and classify the revenue question, preserving consolidated versus segment scope.
- Actual: 15 passages classified, five rendered, and citation metadata verified. SEC MD&A confirms p0407 consolidated explanation; p0437 is international segment detail. Raw output retains the review gap and the separate source review records the verified explanation.
- Usage: 12 embedding tokens, 1,886 LLM input and 945 output.
- Evidence: docs/S3-simplified-mvp/experiments/qrev-cross-question-2026-12-01/.
- Remaining gap: one additional question at the same company; no autonomous semantic verification established.

- Added the previous prompt comparison and three-question replay to the Q_REV_001 report. Verified source links against saved experiment artifacts.

- Organized S3 experiment files: added an index, retained referenced files, and archived 29 intermediate artifacts with a manifest.

- Q_REV_001 reviewed answer replay: expected consolidated explanation with reviewed evidence and an explicit gap with segment evidence only. Both passed offline, including citation metadata equality. The explanation was supplied from the saved source review. No API calls or Graph changes. Evidence: qrev-cross-question-2026-12-01/10_reviewed_answer_replay.json.

- Reordered the S3 experiment report chronologically: prompt comparison, fixed-passage question changes, revenue cross-question test, and reviewed answer replay. Verified section order and local links.

- S3 two-question offline replay: both answers matched saved artifacts through the shared answer builder. Q_INV_001 retained its open cause, Q_REV_001 retained its reviewed consolidated explanation, and citations stayed scoped to their questions. Zero API calls. Saved under experiments/s3-two-question-replay-2026-12-01/.

- S3 live batch: both queries returned 15 classifications; inventory gap and previously reviewed consolidated revenue explanation were retained. Review reuse required matching source URL and exact passage text. Evidence and usage: experiments/s3-two-question-live-2026-12-01/batch-result.json.

- Added the offline and live two-question batch results to the chronological Chinese experiment report; verified source links and token totals.

- S3 batch error isolation: the updated batch loop recorded a simulated classification timeout on inventory while revenue completed, and rejected an incomplete revenue classification while retaining the completed inventory gap. Saved under experiments/s3-batch-error-isolation-2026-12-01/. Zero live API calls.

- S3 selected-question batch: replayed two questions from the saved screening-derived selection. Revenue retained two source signals and ran once; inventory retained its gap. An offline duplicate/error check passed. Evidence: experiments/s3-triggered-selection-replay/. Zero API calls; live integration remains pending.

- Added batch error isolation and screening-driven question replay to sections 7 and 8 of the chronological Chinese experiment report. Verified links and saved statuses.

- Live trigger-selected batch passed on saved Starbucks selection. Both 15-candidate classifications passed; revenue ran once with two signal links, and inventory retained its gap. 25 embedding and 6195 LLM tokens. See experiments/s3-triggered-selection-live/.

- S3 facts-to-answer pilot passed from saved facts through fresh screening, selection and live two-question RAG. Missing-inventory variant passed the offline selection gate. Initial entry failed before API calls due to a missing save binding, corrected before the successful run. Usage: 25 embedding and 6185 LLM tokens. Evidence: experiments/s3-facts-to-answer/.

- Four-question live replay: provenance and all classifications completed. Consolidated operating margin evidence matched SEC MD&A. Debt answer retained a gap; selected passages did not cover actual issuance or repayment. 52 embedding and 12,597 LLM tokens. Evidence: experiments/s3-four-question-live/.

- Recorded S3 BC-28: Q_DEBT_001 missed issuance and repayment lines in Top 15. Cache scan did not find matching labels or amounts; extraction or segmentation cause remains unverified. Linked the saved retrieval and source review.

- BC-28: AI added conservative HTML table row extraction to Notebook 17. SEC source validation matched six displayed issuance/repayment values and rejected a swapped period. 41 chunks, 81 tables pending; original cache reused, separate cache written. Q_DEBT_001 repayment rank 4 and issuance rank 5; 3,304 corpus plus 14 query embedding tokens. No LLM answer tested. See experiments/bc28-html-tables/.

- BC-28 answer replay: both verified table rows selected and cited. Python preserved a USD 7.9m unreconciled difference between carrying amount change and net cash flows. One classification call used 2,734 tokens. See experiments/bc28-answer-validation/.

- S3 debt summary trial: AI prepared and executed one summary call on saved evidence. Figures and USD 7.9m gap were preserved. Scope wording and calculation/gap references need improvement. Usage: 2193 input, 463 output. Evidence: experiments/bc28-summary-trial/.

- BC-29: AI added metric IDs, full scope labels and dual references to the S3 debt summary payload. First replay (3,134 tokens) omitted the net metric and failed validation. Second replay (3,246) passed all seven metric checks and filing references. Other questions remain untested. Evidence: experiments/bc29-summary-metrics/.

- 2026-12-02: Cleanup verification passed. All 129 offline tests passed; removed paths remain absent, both vector caches are present at their audited sizes, and all S3 experiment README links resolve. See docs/repository-cleanup.zh-TW.md.


### 2026-12-02 | BC-30 Python metric assembly

- Expected: Python remains authoritative for metric labels, values, units, periods and IDs; management explanations are separate evidence-linked items.
- Actual: added deterministic assembly and three saved-data regressions. Revenue preserves 2.79% alongside the separate reviewed approximately 3% filing statement; inventory keeps p0487's cash-flow limitation and unresolved cause; debt preserves seven metrics and cited financing rows. All three passed. Zero LLM/API calls.
- Evidence: docs/S3-simplified-mvp/experiments/bc30-summary-python-assembly/.
- Remaining gap: regression checks assembly and provenance wiring, not independently verified source facts or semantic correctness of the reviewed management explanation.
- （2026-12-09 自根目錄誤放紀錄併入，原文未改。）

### 2026-12-02｜上游觸發選題批次回放

- 預期：批次入口直接讀取 Python 篩選與選題結果，逐題回放保存的 RAG 結果；缺少歷史結果的題目明確標示待執行。
- 實際：7 個觸發訊號產生 11 道不重複問題；4 道有保存結果並完成回放，7 道標示待執行。共用營收題保留兩個來源訊號。
- 驗證：離線回放，0 API 呼叫。
- 限制：本次沒有為 7 道新題執行檢索與分類。結果存於 experiments/s3-upstream-selection-replay/。
- （2026-12-09 自根目錄誤放紀錄併入，原文未改。）

### 2026-12-02 | Focused development and offline checks

- Expected: document scoped reads, compact output, targeted tests and offline replay in the existing workflow.
- Actual: AI updated AGENTS.md and added an entry point to the S3 experiment README. Seven targeted selection tests and the existing two-question replay passed; both questions retained their signal links and statuses. Zero Agent API calls.
- Evidence: AGENTS.md, docs/S3-simplified-mvp/experiments/README.zh-TW.md, tests/test_s3_question_selection.py and the triggered-selection replay CLI.
- Remaining gap: Codex token savings have not been measured. Full CI remains in place.

- 2026-12-02 | Summary cross-question validation: AI built and validated both payloads offline, then ran one summary per question. Inventory passed; revenue failed three metric checks, using the filing rounded rate and omitting both balances. 3,167 LLM tokens, no embedding calls. See experiments/summary-cross-question-2026-12-02/ and BC-30.


### 2026-12-02 | Attach deterministic Summary to saved batch results

- Expected: append Python-owned financial metrics to each saved question result while keeping reviewed disclosures and unresolved items in separate fields.
- Actual: added a shared per-question assembly wrapper. Offline regression on saved Q_REV_001 and Q_INV_001 results preserved 2.79% versus the separate reviewed rounded disclosure, inventory balance values and p0487 limitation, and each question's unresolved items. Four targeted tests passed.
- Evidence: src/financial_analysis_agent/agent/experiments/s3_summary.py; tests/test_s3_summary_assembly.py; tests/test_s3_batch_summary_assembly.py.
- Remaining gap: Q_DEBT_001 was validated by the existing BC-30 metric regression, not this saved batch wrapper. No live Summary model call or text-generation integration was added.

- Extended deterministic BC-30 Summary Assembly regression to Q_DEBT_001. Four targeted tests pass; saved outputs contain 4 revenue, 3 inventory, and 7 debt metric records. No LLM call.


### 2026-12-02 | BC-30 Numerical Discrepancy Handling

- Expected: compare values only with complete source/scope/precision metadata; preserve Python metric as official; separate scope mismatches and retain unresolved differences.
- Actual: added a deterministic classifier for five outcomes and applied it to saved BC-30, Q_DEBT_001 and BC-26 cases. Results: rounding_difference, scope_mismatch, scope_mismatch. Four targeted tests passed; no LLM/API calls.
- Evidence: src/financial_analysis_agent/agent/experiments/s3_summary.py, tests/test_s3_numeric_discrepancy.py and docs/S3-simplified-mvp/experiments/bc30-summary-python-assembly/numeric-discrepancy-regression.json.
- Remaining gap: precision/scope metadata must be verified at extraction. Saved examples are not a full accounting reconciliation or cross-company evaluation.


### 2026-12-02 | BC-30 classification attached to Python Final Assembly

- Expected: make discrepancy classes and unconfirmed state part of final per-question output.
- Actual: Final Assembly now includes numeric_discrepancies and appends unresolved reasons. BC-30 rounded 2.79%/3% is emitted as rounding_difference with Python value retained; debt and inventory scope differences remain unconfirmed. Five numeric tests plus four summary assembly regressions passed. Zero LLM calls.
- Evidence: s3_summary.py, tests/test_s3_numeric_discrepancy.py, tests/test_s3_summary_assembly.py, tests/test_s3_batch_summary_assembly.py, experiment regression JSON.
- Remaining gap: precision, accounting-basis and source metadata are supplied by the application and require validation at ingestion; tests use saved cases.


### 2026-12-02 | Full selected S3 retrieval/classification batch

- Expected: execute every question selected from the 13-signal screening report, with one retrieval and classification per unique question; preserve per-question source-signal links.
- Actual: 7 signals triggered and produced 11 unique questions. All 11 retrieved and classified 15 candidates. Four initial structured responses omitted IDs; raw outputs were retained, missing IDs classified in bounded batches, then complete ID coverage was verified.
- Usage: 144 embedding tokens; 34,378 LLM tokens across 19 classification/recovery calls.
- Evidence: docs/S3-simplified-mvp/experiments/s3-full-live-2026-12-02/.
- Remaining gap: classification only. No 11-question Summary generation, human review, or full-filing completeness evaluation.


### 2026-12-02 | Adopt table-enriched Starbucks vector cache

- Expected: make the existing embedding cache include verified financial table chunks while preserving existing vectors and retaining the original file.
- Actual: replaced the canonical notebook cache with the table-enriched cache. Original 1,094 passages and vectors matched exactly; new cache has 1,135 aligned passages/vectors and the same embedding model. Original retained under experiments/bc28-html-tables.
- Evidence: cache hash and array-prefix comparisons; BC-28 retrieval ranked issuance and repayment table rows 5 and 4.
- Remaining gap: 81 tables remain pending review; only the Starbucks cache was updated. No other company cache or embedding pipeline behavior changed.

- BC-28 canonical table-cache rerun passed retrieval: issuance and repayment table rows ranked 5 and 4 in Q_DEBT_001 Top 15 and were marked highly relevant. Existing cache vectors were reused; query embedding 14 tokens and classifier 2,623 tokens. Summary validation remains separate.

- 2026-12-02: Rebuilt all 1,135 passage embeddings from SEC HTML with Notebook 17 preparation. 41 table rows, 81 tables pending review. 73,857 corpus and 14 query tokens. Debt repayment ranked 4 and issuance ranked 5. Separate cache and evidence under experiments/sbux-full-rebuild-2026-12-02/.

- 2026-12-02: Promoted the full Starbucks FY2025 re-embedding to the canonical Notebook 17 cache path. SHA-256 matched the rebuild artifact. Incremental cache retained under bc28-html-tables; no API calls made.


### 2026-12-02 | Requirement Evaluation batch integration

- Combined passage relevance and fixed per-requirement evaluation in one structured call in the S3 selected-question batch.
- Python validator registered missing/invalid rows and preserved non-supported requirements and Python scope constraints in unconfirmed. The final per-question output carries requirement results and gaps.
- Live 11-question batch: 7 classifications completed; 4 questions returned incomplete passage-ID classification and were recorded as errors with their requirements not_evaluated. Across 23 requirements: 6 supported, 3 partial, 6 unsupported, 8 not_evaluated. Two rows mechanically reached fully_answered based on model status and current Python constraints; this is not semantic ground-truth confirmation.
- 12 targeted offline tests passed. API batch used 31,185 LLM tokens. Full status is in the S3 experiment README and requirement-gap-registry-and-final-output.json.
- Remaining: improve structured-output completeness/recovery for the 4 failed questions, validate Python constraints for more question types, and independently review model judgments before treating fully_answered as substantively correct.


### 2026-12-02 | Record BC-31 and BC-32

- Recorded BC-31 after the full 11-question S3 batch. Evidence classifications included p0487 as highly relevant for ending inventory and p0399 for net margin although their scope may not match. Debt retrieval used the cache without later table chunks. One-company result remains under human review.

- Created BC-32 for incomplete per-passage classifications in Requirement Evaluation. Four question outputs were rejected by ID coverage validation; requirements remain not_evaluated and gaps are preserved. Cause undetermined.
- （2026-12-09 自根目錄誤放紀錄併入，原文未改。）

### 2026-12-02 | BC-32 root cause diagnosis

- Original response lacked finish metadata; cause remains undetermined. Three same-input contrasts returned all 15 IDs with finish_reason=stop.
- Tokens/latency: classification 2710 / 6.818s; full combined 3339 / 8.894s; compact combined 3171 / 6.899s.
- One run per variant; no broad reliability claim. See qca-classification-root-cause-2026-12-02.


### 2026-12-02 | BC-32 diagnostic metadata logging

- Added per-question structured-output diagnostics to the S3 batch runner: configured max output tokens, expected/returned IDs, omissions/duplicates, finish_reason, status, incomplete_details, raw output and usage.
- Syntax validation passed. No API request was made. Existing BC-32 root cause remains undetermined because the original response metadata was not saved.

- BC-32 reproduction: three identical-input combined Prompt/Schema runs returned 15/15 IDs and finish_reason=stop. Original failure metadata was absent, so root cause remains undetermined. Added report and preserved all responses.

- BC-32: indexed structured output and deterministic ID mapping in S3 batch. Four offline mappings and 24 invalid inputs checked; four fixed-input API replays returned 60/60 passages and 8/8 accepted requirements. 11,532 LLM tokens. See experiments/bc32-indexed-retest/.

- Reviewed the four BC-32 indexed replay citations offline. Revenue explanation supported within scope; current assets, interest expense and operating cash flow retain distinct evidence gaps. Zero API calls. See S3 experiments README.

- Audited BC-32 evidence gaps offline. Current-assets and interest-expense source tables are pending parsing; p0487 is indexed but absent from the saved cash-flow Top 15. Zero API calls. Details in the S3 experiments README.

- Validated table unit exception handling on original Starbucks HTML. 50 additional rows; current-assets 6/6 in Top 15 and interest-expense amounts rank 5 with the explanation still rank 1. 2,949 corpus and 26 query embedding tokens. Candidate cache saved under experiments/sbux-table-unit-retest/.

- Adopted the validated 1,185-passage Starbucks cache as the S3 default. All 1,135 original passages and vectors match exactly; 50 table rows were appended. Prior full rebuild remains archived. No API calls. New SHA-256: b1eef85be20a5702c193bc86fc1f26d443aeeaea5467f9e7932626ab90dee040.

- Recorded BC-33 for Q_OCF_001 retrieval coverage. The amount row ranked second, while the indexed management explanation p0487 was absent from the saved Top 15. Single-query ranking bias remains a hypothesis. Evidence links verified.

- Validated Q_CA_001 and Q_INT_001 using saved Top 15 after the table fix. All four requirements passed citation and scope checks, and final gap lists were empty. Two LLM calls, 5,983 tokens; no embedding calls. See experiments/table-requirement-validation/.

- BC-33 current-cache rank replay: original query, amount rank 2, narrative rank 37. Preserved complete ranking. No Requirement Evaluation call because the narrative missed Top 15.

- S3 retrieval A/C: reused baselines, compared expanded queries on the same 1,185-passage cache. Both covered 3/4 labeled requirements; interest amount improved from rank 5 to 2 while OCF explanation remained out of Top 15. Two API requests, 81 tokens.

- Compared requirement-aware RRF retrieval (B) with saved expanded queries (C). Both covered 3/4 labeled evidence requirements. p0487 missed both B candidate lists. B used two API requests and 112 tokens. See experiments/s3-retrieval-bc/.

- BC-32 full indexed batch retest: 11/11 questions completed, 165/165 passage indices mapped, 23/23 requirements evaluated. 17 supported, 4 partial, 2 unsupported; 6 questions retained gaps. 28,335 LLM and 144 embedding tokens. Original historical cause remains unknown.

### 2026-12-03｜Stage 6B 跨公司數值驗證原型

專案開發者授權解決跨公司財務數值驗證缺口。AI 實作隔離原型，並以三家公司固定 FY2025 財報及 SEC Company Facts 獨立於檢索順位核對原表。數值需求通過 18/18，Stage 6A 已知數值保留 15/15，實際 Merger 回報 Overflow 及未滿足需求。已測 Starbucks Parser fallback。其他申報版本、Apple 與 Walmart 的 Parser fallback 及語意解釋仍未驗證。[驗收報告](S3-simplified-mvp/experiments/s3-stage6b-cross-company/README.zh-TW.md)

補充驗收：停用 API 時 Starbucks 6/6、Apple 1/6、Walmart 0/6。跨公司 Parser fallback 尚未通過。

Stage 6B 備援重測：隔離版調整原表單位及日期表頭格式。三公司停用 API 後由 7/18 提升到 18/18，63 筆期間值與 API 路徑一致。[重測報告](S3-simplified-mvp/experiments/s3-stage6b-cross-company/README.zh-TW.md)

Stage 6C Step 2–3：依專案開發者授權，AI 實作隔離 Adapter 並重播數值與 Merger 驗收，18/18 數值案例及 15/15 保護列保留，Overflow／Unresolved 檢查通過。R2、跨公司 E2E 與 Holdout 待驗證。[驗收紀錄](S3-simplified-mvp/experiments/s3-stage6c-integration/README.zh-TW.md)

Stage 6C Step 4–6：完成固定三公司 36 組配對評估及 Microsoft Holdout，整體 Partial。數值保護達成，R2 與原版 Final Answer 對照尚未完成。Holdout API 5/6，Parser 0/6，保留原始失敗資料。[報告](S3-simplified-mvp/experiments/s3-stage6c-integration/e2e/README.zh-TW.md)

Stage 6C 最終驗收完成 18 題配對，判定 Partial。R1 評估 11/18 對 18/18，存貨口徑攔截通過，最終答案仍有數值遺漏與未覆核引用。[最終報告](S3-simplified-mvp/experiments/s3-stage6c-integration/final/README.zh-TW.md)

Stage 6C：Python 固定組裝數值離線重播 18/18 通過，Starbucks 存貨保留兩期金額、年增與 R2 缺口。剩餘主張未逐筆覆核。[重播報告](S3-simplified-mvp/experiments/s3-stage6c-integration/final/assembly/README.zh-TW.md)

Stage 6C：完成固定 18 題 R2 兩臂獨立來源核對，10/18 對 11/18。另記錄流動／非流動混用及策略目標誤當當期因素。整體 Partial。[原文覆核](S3-simplified-mvp/experiments/s3-stage6c-integration/final/source-review.zh-TW.md)

Stage 6C：逐項覆核 36 份答案，完整通過 A15 2/18、整合 11/18，保留缺口的可靠答案 4/18 對 17/18。更正 Walmart 存貨比較期未傳入的歸因。仍為 Partial。[覆核](S3-simplified-mvp/experiments/s3-stage6c-integration/final/claim-audit/README.zh-TW.md)

Stage 6C 結案：Walmart Q_OPM 口徑更正並重驗原引用與數值，可靠含缺口 18/18，完整答案 11/18。[交接](S3-simplified-mvp/experiments/s3-stage6c-integration/final/HANDOFF.zh-TW.md)

Microsoft 應收帳款列：AI 依授權修正隔離版 fact 選取，原三家 API 與 Parser 各 18/18，Microsoft 應收帳款已驗證。Q_CA 因中間小計重複納入而仍未通過。[驗收紀錄](S3-simplified-mvp/experiments/msft-fact-boundary/README.zh-TW.md)

Microsoft 流動資產小計：AI 依專案開發者授權修正隔離版加總、測試不相符小計及重跑四家公司。Microsoft API 6/6，原三家兩路各 18/18。[結果](S3-simplified-mvp/experiments/stage7-current-subtotal/README.zh-TW.md)

Microsoft Parser：AI 依授權修正隔離版的報表名稱與日期表頭。停用 API 後 Microsoft 6/6，原三家兩路各 18/18，兩路逐筆一致。[報告](S3-simplified-mvp/experiments/stage7-parser-statements/README.zh-TW.md)

Stage 7：依專案開發者指示固定解析規則後測 Costco。AI 使用 SEC 快照離線驗證，兩路各 6/6，19 筆期間值及引用一致；既有四家公司各路 24/24。[報告](S3-simplified-mvp/experiments/stage7-costco-holdout/README.zh-TW.md)

S3 存貨入口驗收：AI 建立選用的離線入口並完成 Starbucks 單題驗收。預期為兩期數值、原表引用及原因缺口均保留，實測達成。線上入口及其他 17 題尚未驗證。[報告](S3-simplified-mvp/experiments/s3-stage6c-integration/inventory-entry-pilot/README.zh-TW.md)

S3 入口驗收：AI 依指示執行 18/18 離線回歸、15/15 保護列一致與 Starbucks 存貨即時評估一題。兩期原表數值、引用及 R2 缺口符合預期。[驗收](S3-simplified-mvp/experiments/s3-stage6c-integration/entry-regression/README.zh-TW.md)

R2 配對評估：專案開發者提出比較兩種排序後的 Evaluator 輸出。AI 沿用五題保存候選執行 10 次，五題兩臂均 supported；Walmart REV 引用有差異。每臂一次，未獨立盲評。[結果](S3-simplified-mvp/experiments/r2-evaluator-comparison/README.zh-TW.md)

語意排序與最終答案比較：依專案開發者授權，AI 執行兩題、兩排序、每臂兩次，共 8 組評估及回答。Starbucks OCF 與 Walmart REV 的核心解釋均保留，Walmart 一次評估附帶背景引用。結果仍限小樣本。[報告](S3-simplified-mvp/experiments/ranking-answer-ab/README.zh-TW.md)

Walmart p0443 原文核對：AI 依授權確認營運資金段落將存貨及應收帳款增加與銷售成長聯繫，屬具體部分線索；現有 working-capital 關鍵字規則對整段排除過於保守。尚未修改或驗證規則。[核對](S3-simplified-mvp/experiments/wmt-inventory-p0443-review/README.zh-TW.md)

Stage 6C Claim Evaluator：AI 依授權擴充隔離版同次 Schema 並測四組固定輸入。4/4 Evaluator schema 解析，p0443 未保留 partial，unknown 期間無法通過 Guard；狀態不通過，禁止整合。[報告](S3-simplified-mvp/experiments/stage6c-claim-evaluator-integration/README.zh-TW.md)

Stage 6C Guard Ablation：AI 使用四組保存的原版 Evaluator 輸出離線比較 A/B/C。p0443 的 partial 被原 Guard 移除；停用 Guard 令 p0487 錯誤 supported 得以完整結案。C 保留待覆核約束，不宣稱語意已驗證。三項單元測試通過，新增模型呼叫 0。[報告](S3-simplified-mvp/experiments/stage6c-guard-ablation/README.md)

Stage 6C Structured Reasoning A/B：依授權在隔離 B 版新增會計對齊欄位，三題 Schema 3/3，惟 Walmart 抵銷方向、Starbucks 現金流 partial 與 R1 引用錯配仍有缺口；B 新增 4,789 tokens，未進正式整合。[實驗](S3-simplified-mvp/experiments/stage6c-structured-reasoning-ab/README.zh-TW.md)

Stage 6C：AI 依指示隔離測試 Requirement 證據綁定與 Python R1 原表引用。兩輪共六次、6,487 tokens。Walmart 重測保留 partial，Starbucks 現金流仍誤列 partial，暫不整合。[報告](S3-simplified-mvp/experiments/stage6c-requirement-evidence/README.zh-TW.md)

Stage 6C 來源口徑回歸：AI 驗證兩家公司不同科目名映射與四筆引文決策。Walmart partial 保留，Starbucks 現金流錯配攔截。來源標記為預先核對，尚未驗證自動辨識；新增呼叫 0。[紀錄](S3-simplified-mvp/experiments/stage6c-source-basis-replay/README.zh-TW.md)

Stage 6C 來源口徑盲測：AI 依授權測五題，口徑與原文一致 5/5，支持程度與引文充分性仍有落差。5 次、5,025 tokens，正式流程維持隔離。[報告](S3-simplified-mvp/experiments/stage6c-basis-recognition/README.zh-TW.md)

Stage 6C Evidence Span：AI 依授權只改隔離版摘錄提示。同五題重測，三個主要摘錄目標達成，角色誤判仍存在。新增 5 次、5,541 tokens。[實驗](S3-simplified-mvp/experiments/stage6c-span-test/README.zh-TW.md)

Stage 6C 支持角色：AI 依授權重跑五題，角色準確率仍 3/5，狀態引用一致性 3/5 到 5/5，Walmart 降級且 Starbucks 現金流仍誤列 partial。[報告](S3-simplified-mvp/experiments/stage6c-support-role/README.zh-TW.md)

Stage 6C Decision Tree：AI 依專案開發者指示執行隔離五題，實際通過 1/5，模型主要誤判 alignment，Costco 引文被拒。5 次、5,474 tokens，暫不替換 Guard。[結果](S3-simplified-mvp/experiments/stage6c-decision-tree/README.zh-TW.md)

Stage 6C 句子索引試驗：AI 依授權重跑同五題，5/5 逐字摘錄、三個重點片段完整，口徑辨識 4/5。五次、5,290 tokens。[報告](S3-simplified-mvp/experiments/stage6c-sentence-index/README.zh-TW.md)


2026-12-03 Stage 6C 擴大回歸與穩定性：專案開發者指定沿用既有 Prompt、Schema、Guard 與固定候選，由 AI 以兩模型各重測 18 題，另補足五組控制案例的三次重複。預期在固定輸入下改善原始支持判斷，同時維持完整輸出。實際 Mini 18/18、Sol 16/18 完成，兩次 Sol 回應達輸出上限；共同完成案例的 Requirement 狀態為 30/32 與 32/32。五個控制案例決策一致性為 3/5 與 4/5，Sol 仍有一次把現金流存貨變動列成期末存貨部分原因。新呼叫 56 次，牌價估算合計 USD 0.64093。原文標記仍屬暫定，未驗證最終回答，本輪暫不採用 Sol 為預設。[逐題結果與報告](S3-simplified-mvp/experiments/stage6c-expanded-model-ab/README.zh-TW.md)


2026-12-03 Stage 6C 輸出上限測試：專案開發者指定 AI 對 Starbucks 營業利益率與營收各重測一次，只將輸出上限由 2,600 提高至 5,200。預期消除截斷且保留正確引用。實際 2/2 正常結束、4/4 Requirement 與暫定來源覆核一致、17/17 引文通過原文和來源定位；既有 Guard 對營業利益率仍保留 unresolved。新增兩次呼叫，估算 USD 0.04738。未調整正式 S3。[報告](S3-simplified-mvp/experiments/stage6c-output-token-budget/README.zh-TW.md)


2026-12-04 Stage 6C 端到端回歸：專案開發者指定結束模型與 Token 上限實驗並保留 Mini 預設。AI 重播 18 題固定證據及 Mini Evaluator、既有 Guard 與 Registry，使用原 Prompt 新執行 18 次 Final Answer。R1 數值組裝 18/18，缺口保留 15/15，Guard 阻擋 8/11 個充分 R2，並有兩題合計三項生成主張待修正。新增 API 成本按牌價估算 USD 0.07802。原文覆核屬暫定，品質驗收部分通過，未改正式 S3。[報告與逐題結果](S3-simplified-mvp/experiments/stage6c-e2e-regression/README.zh-TW.md)


2026-12-04 Stage 6C Guard 覆蓋稽核：專案開發者指定離線檢查八題過度攔截。AI 以原始 10-K 核對 39 筆 CA／CL 列，另核對 Starbucks OPM 與 Walmart REV 原文。18 題隔離回歸恢復 8 題 Supported，三個存貨題仍保留缺口。Walmart OPM 的暫定 Partial 引用只有策略或其他財務口徑，保留 Unresolved。新增 API 呼叫為 0，未重跑 Final Answer。[報告與逐題結果](S3-simplified-mvp/experiments/stage6c-guard-coverage-audit/README.zh-TW.md)


2026-12-04 Stage 6C 證據授權：AI 依專案開發者指定，以離線來源覆核限定 Final Answer 證據。18/18 成功，保留 90 個 R1 指標與 7 個 Registry 缺口。Walmart OPM 原錯誤歸因未重現，Apple OPM 的引用角色與 Walmart OCF 的期間範圍仍待改善。18 次 API 估算 USD 0.04767。[報告](S3-simplified-mvp/experiments/stage6c-final-authorization/README.zh-TW.md)


2026-12-04 Stage 6C 自動語意覆核：AI 依授權測 12 題與 p0443 控制案例。Sol 原判 12/12 符合離線參考，Guard 後 11/12，Apple REV 的有效 Partial 被排除。六個 CA／CL 沿用 Python。13 次新呼叫估算 USD 0.09577。[報告](S3-simplified-mvp/experiments/stage6c-semantic-review/README.zh-TW.md)


2026-12-04 Stage 6C conditional escalation: offline replay of 12 saved cases, zero new API calls. Inventory mismatch triggered 2/12; pairing it with unknown basis triggered 5/12 and caught all three updated reference errors. [Report](S3-simplified-mvp/experiments/stage6c-router-replay/README.zh-TW.md)


2026-12-04 Router holdout: frozen triggers replayed on 12 cases, then tested on five Microsoft fixed cases. T3 selected 1/5 and raised accuracy from 3/5 to 4/5. Full escalation scored 3/5. Ten new API calls, estimated USD 0.03004. [Report](S3-simplified-mvp/experiments/stage6c-router-holdout/README.zh-TW.md)


2026-12-04 Stage 6C Final Answer refinement: AI ran only Apple OPM and Walmart OCF. Both passed the targeted checks and retained verified metrics and Registry gaps. Two new calls, estimated USD 0.00498450. [Report](S3-simplified-mvp/experiments/stage6c-final-output-refinement/README.zh-TW.md)


2026-12-04 Stage 6C MVP integration: AI replayed 23 archived cases with B2 and objective validation; eight Final Answer calls, estimated USD 0.02199. All 10 Registry gaps retained; R2 correct 22/23, false supported 0/10. Apple REV claim-level issues remain. [Report](S3-simplified-mvp/experiments/stage6c-mvp-integration/README.zh-TW.md)


2026-12-04 Stage 6C Apple REV evidence scope: isolated Mini retest, one new call estimated USD 0.002616. Regional scope, R1 metrics and R2 gap retained; p0203 excluded. BC-34 updated. [Report](S3-simplified-mvp/experiments/stage6c-evidence-scope/README.zh-TW.md)


2026-12-04 Stage 6C live integration: AI added the runnable S3 MVP entry and retained the legacy rollback entry. NVIDIA FY2025 live: four questions completed, B2 invoked Sol once, all numeric citations and gaps retained. Consolidated revenue driver present outside Top 15; partial acceptance. Estimated API USD 0.03765. [Validation and handoff](S3-simplified-mvp/experiments/stage6c-mvp-live/README.zh-TW.md)


2026-12-04 S3 MVP v1 baseline: AI recorded the version fingerprints and retrieval audit. NVIDIA p0387 reconstructed rank 110 with exact live Top-15 agreement; Walmart p0443 previously fell from paragraph rank 8 to Cross-Encoder rank 26. Retrieval unchanged. [Audit](S3-simplified-mvp/experiments/stage6c-mvp-retrieval-audit/README.zh-TW.md)


2026-12-05 S3 FY metadata: AI validated current and prior SEC annual cover tags for NVDA, MSFT, WMT, TGT and added FY provenance, mismatch detection, manual fallback, query and final context. NVIDIA query/final flow was tested offline. Full per-company financial period and retrieval regressions remain pending. [Report](S3-simplified-mvp/experiments/s3-fiscal-metadata/README.zh-TW.md)


2026-12-05 S3 hybrid retrieval: AI compared five fixed strategies on NVDA, WMT and a reserved MSFT case. Each retained only 1/2 reviewed direct passages and 0/1 partial. Precision unknown. No LLM calls; 170564 embedding tokens. Current retrieval retained. [Report](S3-simplified-mvp/experiments/s3-hybrid-retrieval-test/README.zh-TW.md)


2026-12-05 S3 evidence sufficiency: AI replayed Walmart partial and Starbucks supported controls, updated scoped gap wording, and ran three NVIDIA questions through the live S3 entry. Registry gaps and financial values retained; one Mini evaluation reason remains overbroad. Estimated API USD 0.01961. [Report](S3-simplified-mvp/experiments/s3-gap-validation/README.zh-TW.md)


2026-12-05 NVIDIA p0428 offline router diagnosis: AI replayed saved Mini output. The R2 link used net_sales despite describing segment operating income, so T2 and T3 did not trigger. p0428 entered authorization and Final Answer payload but was not cited. No API calls or code changes. [Report](S3-simplified-mvp/experiments/s3-p0428-router-diagnosis/README.zh-TW.md)


2026-12-05 S3 evaluator prompt consistency: four fixed inputs, four Mini calls, estimated USD 0.01488375. NVIDIA p0428 excluded from R2 authorization despite highly_relevant label; Apple partial and Starbucks OCF supported preserved. Isolated test only. [Report](S3-simplified-mvp/experiments/s3-evaluator-consistency/README.zh-TW.md)


2026-12-05 S3 prompt regression: 21 Mini calls with frozen candidates, six CA/CL objective cases excluded from model invocation. Microsoft OPM produced unsupported partial with wrong basis and failed to escalate; old prompt retained. USD 0.1149045 estimated. [Report](S3-simplified-mvp/experiments/s3-prompt-regression/README.zh-TW.md)


2026-12-05 S3 one-click validation: AI added ticker discovery and ran six fixed questions for NVDA FY2026 with the retained Mini prompt. All completed; four R2 gaps retained. API estimate USD 0.04344. Signal-driven selection, unified report, and full independent answer review remain pending. [Report](S3-simplified-mvp/experiments/s3-prompt-regression/ONE_CLICK.zh-TW.md)


2026-12-05 source basis comparison: AI tested five fixed cases across expanded basis and relation schemas. B routes two incompatible cases for review; C incorrectly treats three incompatible cases as partially aligned. Ten Mini calls estimated USD 0.05187525; no Sol calls. Neither accepted for integration. [Report](S3-simplified-mvp/experiments/s3-source-basis-comparison/README.zh-TW.md)


2026-12-05 S3 entailment: AI tested D1 and D2 on five fixed cases, ten Mini calls, estimated USD 0.05966175. Both retained false partials and produced non-verbatim OCF quotes, so this MVP optimization direction was stopped. [Report](S3-simplified-mvp/experiments/s3-entailment-test/README.zh-TW.md)


2026-12-05 S3 MVP delivery: AI integrated existing 13-signal screening, deduplicated question selection and Python report. Coca-Cola live weak-cash-conversion selected Q_OCF_003. Initial response confused OCF change with cash reconciliation; unmapped questions now retain a review gap and no causal conclusion. Second live run passed this check. Eight existing tests passed. [Report](S3-simplified-mvp/experiments/s3-mvp-delivery/README.zh-TW.md)


2026-12-05 S3 question coverage audit: AI reviewed 15 signal-triggerable questions and archived Coca-Cola filing. Six R1 adapters exist; nine questions have unmapped R1. Identified Q_DEBT_001 R3 omission and distinct consolidated versus parent-attributable net income. No API calls or production code changes. [Audit](S3-simplified-mvp/experiments/s3-question-coverage-audit/README.zh-TW.md)


2026-12-05 question coverage integration: AI verified Coca-Cola cash-flow reconciliation (ProfitLoss 13.137B to OCF 7.408B), 16 screening facts and explicit R3 gaps. KO live selected Q_OCF_003, both requirements supported by 11 original statement rows; 3 signals unavailable. Eight existing tests passed. [Report](S3-simplified-mvp/experiments/s3-question-coverage-integration/README.zh-TW.md)


2026-12-05 six R1 mappings: AI added NET, OPI, NPM, AR, CA_002 and CL_002 with original iXBRL anchors, explicit parent-attributable net income and three draft requirement definitions. Coca-Cola offline verified six R1 calculations and gaps; zero denominator and mismatched periods rejected. Eight existing tests passed, zero LLM calls. [Report](S3-simplified-mvp/experiments/s3-six-r1-mapping/README.zh-TW.md)


2026-12-06 KO interest diagnosis: AI confirmed Company Facts selects InterestExpense but the original income-statement row is InterestExpenseNonoperating, so exact-concept statement verification rejects both years. Added offline regression: one pass, one strict expected failure. No mapping or R1 changes. [Report](S3-simplified-mvp/experiments/ko-interest-statement-diagnosis/README.zh-TW.md)


2026-12-06 concept discovery: AI added source-bound pending review, explicit human decision records and original-statement revalidation. Coca-Cola two interest candidates remain pending. Test-only approval recovered both interest coverage signals; no real approvals, API calls or threshold changes. [Report](S3-simplified-mvp/experiments/s3-concept-discovery/README.zh-TW.md)


2026-12-06 Q_INT_001 R1: after project-developer approval, AI wired the approved concepts into the existing two-period mapper. Offline KO regression confirmed USD 1,656M to USD 1,654M, -USD 2M, -0.12077%, and both interest signals not_triggered. One pass, one expected failure for the unapproved original concept. No model/API calls. Coverage R1 14/15. [Report](S3-simplified-mvp/experiments/s3-six-r1-mapping/README.zh-TW.md)


2026-12-06: AI audited KO debt offline, confirmed R3 Registry coverage and documented BC-40. USD 1,080M unreconciled. [Diagnosis](S3-simplified-mvp/experiments/ko-debt-diagnosis.md)


2026-12-06 Q_DEBT_001: Added source-bound label discovery, recurring diagnostics and R1/R3 integration. Four KO candidates remain pending. Simulated approvals reproduced USD 1,080M residual; zero API calls. [Report](S3-simplified-mvp/experiments/s3-debt-implementation/README.zh-TW.md)


2026-12-06: AI checked the S3 implementation and open Bad Cases, recorded deferred R3 follow-up, ran 145 offline tests, and captured the code and artifact fingerprints. [Acceptance preparation](S3-simplified-mvp/experiments/s3-final-acceptance-prep/README.zh-TW.md)

2026-12-07：專案開發者指定 Hybrid Scope Discovery 使用 metadata-first 定位；AI 建立隔離 Scanner。預期找回 CAT 已核對定義並測試三層定位；實際 CAT Golden 1/1 找回，Apple、Walmart 缺人工核對 Golden，FilingSummary 僅完成模擬測試；pytest 3 passed，零 LLM 呼叫。原始結果、限制與待驗證項目見 [Scanner 紀錄](S3-simplified-mvp/experiments/hybrid-scope-extraction-2026-12-07/INGESTION-SCANNER.zh-TW.md)。

2026-12-07：專案開發者指定離線比較候選縮減；AI 重播三家公司保存候選，C 組 CAT 由 400 降至 125 且保留唯一已核對的 MP&E 定義，Apple／Walmart 無完整 Golden Set；既有 Scanner 表格與跨段上下文缺口仍未解決。五項離線測試通過，未呼叫 LLM。詳見 [候選縮減實驗](S3-simplified-mvp/experiments/hybrid-scope-extraction-2026-12-07/CANDIDATE-REDUCTION.zh-TW.md)。

2026-12-07：專案開發者指定補足 TextBlock 表格與上下文；AI 建立隔離原型並離線比較 B／C。預期保留段落、表格與 continuation，實際三家公司七項代表性原文 B／C 均找到，33 個表格事件進入待審；pytest 7 passed。真實跨段定義及獨立人工核准尚未完成，不能視為完整驗收。零 LLM 呼叫。[實驗紀錄](S3-simplified-mvp/experiments/hybrid-scope-extraction-2026-12-07/TEXTBLOCK-COMPLETENESS.zh-TW.md)。

2026-12-07：專案開發者指定準備 Sol 範圍辨識；AI 建立隔離 Context Builder、七項待人工核對清單與請求草稿。三項離線測試通過，未呼叫 LLM；o200k 代理估算三份輸入 USD 0.89298，超過現有共享預算剩餘，模型 tokenizer 映射與實際 API token 尚未確認。詳見 [準備紀錄](S3-simplified-mvp/experiments/hybrid-scope-extraction-2026-12-07/SCOPE-CONTEXT-PREPARATION.zh-TW.md)。

2026-12-07：專案開發者指定按需範圍辨識；AI 建立離線索引、既有規則預載與批次草稿。CAT MP&E 找到排除條款並跳過 Sol，但既有規則僅證明擷取，標為 provisional；虛構未知範圍保留缺口。模擬 Request 為 746 個 o200k 代理 tokens；3 項離線測試通過，零模型呼叫。語意檢索、正式持久化及人工驗證尚未完成。[原型紀錄](S3-simplified-mvp/experiments/hybrid-scope-extraction-2026-12-07/ON-DEMAND-SCOPE.zh-TW.md)。

2026-12-07：專案開發者要求接入範圍辨識；AI 建立隔離 Evaluator Adapter，CAT 保存輸出離線回放，4 項測試通過。Mini 原始 Schema 不含範圍名稱，語意備援與正式流程尚未串接；一次 Sol 實測因來源位置格式不符被 Validator 拒絕，未完成端到端整合。[結果](S3-simplified-mvp/experiments/hybrid-scope-extraction-2026-12-07/EVALUATOR-ON-DEMAND.zh-TW.md)。

2026-12-07：專案開發者要求完成 scope 資料流；AI 建立隔離 candidate_id 與 Schema 包裝，7 項測試通過、CAT 保存輸出回放排除 p0342 並保留 p0323，Sol 單題索引與引用匹配，狀態 unknown。正式 Mini、語意備援與端到端仍未串接，尚未完成驗收。[結果](S3-simplified-mvp/experiments/hybrid-scope-extraction-2026-12-07/SCOPE-FLOW-V3.zh-TW.md)。

2026-12-07：專案開發者要求收斂 S3 MVP，暫停進階 Scope 研發。AI 檢查正式授權與保存案例，正式專案 146 項離線測試及 5 項核心檢查通過；CAT、Apple、KO 含現行函式重算，Starbucks 僅檢查保存輸出。未呼叫 API 或修改正式程式；自動語意正確性與全部正式驗收仍待確認。[核心紀錄](S3-simplified-mvp/experiments/hybrid-scope-extraction-2026-12-07/MVP-CORE-REVIEW.zh-TW.md)、[Post-MVP 待辦](S3-simplified-mvp/experiments/hybrid-scope-extraction-2026-12-07/POST-MVP-SCOPE-BACKLOG.zh-TW.md)。

2026-12-07：專案開發者指定準備輕量 Scope Review；AI 檢查 Mini、B2、Sol 與授權介面，整理六個保存案例及預算估算。預期先建立經人工核對參考並準備樣本外比較；實際案例僅列出待人工核准預期，Apple／Microsoft 上下文與真正未參與 Scope 開發的樣本仍不足。未修改正式程式、未呼叫付費 API；[準備紀錄](S3-simplified-mvp/experiments/lightweight-scope-review-prep/README.zh-TW.md)。

2026-12-07：專案開發者要求有限 Scope Review；AI 整理六組原文與待核准預期、補保存檔 Parser 章節並提出 IBM 候選樣本外，獨立性仍待人工確認。隔離 USD 0.15 預算閘門兩項模擬測試通過，但尚未接入呼叫 runner。未呼叫 LLM；等待人工核准後才可執行。[核准前紀錄](S3-simplified-mvp/experiments/lightweight-scope-review-prep/LIMITED-VALIDATION-PREP.zh-TW.md)。

2026-12-07：專案開發者修訂 Scope 預期；AI 核對 SEC 來源、凍結含期間與上下文的 v2 輸入及獨立預期，建立使用固定索引與共享／單輪雙上限的隔離 runner。預期七組九筆候選保持可追溯；三項閘門及索引模擬測試通過。正式模型比較、人工對 v2 具體輸入核准和最終 Authorization 比較仍未完成，零 LLM 呼叫。[凍結說明](S3-simplified-mvp/experiments/lightweight-scope-review-prep/FROZEN-GOLDEN-REVIEW-v2.zh-TW.md)。

2026-12-07：專案開發者核准 v2，AI 執行一次 Sol Scope Review。預期保留已支持局部證據並降低錯誤授權；實際範圍分類 7/9 與預期一致，四筆可比較授權回放三策略均 0 誤授權、1 誤拒，未見改善。7 次呼叫依本地費率估算 USD 0.04006；A 僅為事後離線模擬、非正式 E2E。[測試紀錄](S3-simplified-mvp/experiments/lightweight-scope-review-prep/limited-scope-review-v2/RESULTS-v2.zh-TW.md)。

2026-12-07：專案開發者要求跨公司樣本外驗收；AI 先以保存 SEC 10-K 與 Company Facts 離線重用正式路徑，PEP 8/13、JNJ 2/13 訊號可計算。原表顯示 PEP 被使用的利息項目是淨利息及其他，會計等價性尚未證實，記入 BC-46 並暫停受影響題；模型與引用語意尚未測。專案開發者允許 JNJ 用固定題補測，但付費計畫仍待核准。[驗收準備](S3-simplified-mvp/experiments/mvp-cross-company-holdout-preflight/HOLDOUT-PREFLIGHT.zh-TW.md)。

2026-12-07：專案開發者有條件核准；AI 確認 PEP 原表淨利息及其他項目包含現金利率影響，與獨立利息費用不同，未修改映射。四家公司 unavailable 有 Concept、原表定位與別名不足等共同診斷；CAT 被拒證據存在 JSON 而報告未列，模擬局部段落夾帶合併字樣可重現 direct 風險，記入 BC-47／48。七題原表參考待人工核准，本輪未呼叫付費模型。[診斷](S3-simplified-mvp/experiments/mvp-cross-company-holdout-preflight/CONDITIONAL-ACCEPTANCE-DIAGNOSIS.zh-TW.md)、[七題核對](S3-simplified-mvp/experiments/mvp-cross-company-holdout-preflight/GOLDEN-REVIEW.zh-TW.md)。

2026-12-07：專案開發者核准七題參考與付費執行；AI 使用原 Mini／B2／授權與凍結 SEC 來源執行 PEP 五題及 JNJ 兩題，隔離層暫停 PEP 利息訊號。預期有引用的財務資訊或合理缺口；實際 14 個 Requirements 為 5 supported、1 partial、8 unsupported，五個語意 R2 未支持，未生成任何 LLM 財務原因主張。發現 PEP `p0276` 與 JNJ `p0224` 未進 Top 15、報告未列被拒證據及 PEP 章節錯誤繼承，維持問題待處理。Ledger 保守估算 USD 0.04281747；不是完整自動 E2E，Final Answer 語意正確率不可觀察。[驗收報告](S3-simplified-mvp/experiments/mvp-cross-company-holdout-preflight/ACCEPTANCE-REPORT.zh-TW.md)。

2026-12-07：專案開發者要求先修正利息費用口徑；AI 在現有原表驗證增加保守列名檢查，保留診斷及來源。預期 PEP 淨額不進入訊號、KO 獨立利息不退步；實際 PEP 兩項利息訊號 unavailable、Q_INT 未由其選出，KO 經核准回歸通過，正式 pytest 155 passed。合法但未識別的列名可能保守拒絕；先前驗收基準需更新。[修正紀錄](S3-simplified-mvp/experiments/mvp-cross-company-holdout-preflight/BC46-INTEREST-FIX.zh-TW.md)。

2026-12-07：專案開發者要求呈現未授權 Scope 證據；AI 在現有 Markdown 報告增加人工覆核區塊。預期不改 Final Answer 授權，並顯示原文、來源、章節和理由；CAT／PEP／JNJ 保存資料分別顯示 1／5／1 筆，原始證據與 Final Answer 輸入不變，正式 pytest 159 passed。先前 Accounting Basis／Period 等過濾未進 Scope 紀錄的候選尚未涵蓋。[修正紀錄](S3-simplified-mvp/experiments/mvp-cross-company-holdout-preflight/bc47-scope-review-report/BC47-REPORT-FIX.zh-TW.md)。

2026-12-07：專案開發者要求有限驗證 BC-48；AI 用模擬段落呼叫真實 Mini 與 Final Answer 各一次。Mini 提名 partial 且原授權放行，Final 未直接捏造合併因果，但 R2 過早 partial；新增保守的未知局部範圍檢查後，同一 Mini 輸出重播為未確認並留缺口，明示貢獻控制維持 partial。正式 pytest 167 passed；Ledger 估算 USD 0.00350775，真實公司跨寫法仍待驗證。[驗證紀錄](S3-simplified-mvp/experiments/mvp-cross-company-holdout-preflight/bc48-validation/BC48-VALIDATION.zh-TW.md)。

2026-12-07：專案開發者要求修正 BC-49；AI 以原財報可核對目錄錨點與縮排修正章節繼承。預期 PEP 兩個指定路徑正確且段落身分不變；實際 PEP 785 段、CAT 806、Apple 446、JNJ 817 的 ID／文字雜湊不變，CAT 與其他控制路徑未退步，九筆保存授權離線角色未變，正式 pytest 173 passed。PEP 484 筆 metadata 發生變化，未逐筆人工核對；舊快取需刷新 metadata。[修正紀錄](S3-simplified-mvp/experiments/mvp-cross-company-holdout-preflight/bc49-section-metadata/BC49-SECTION-FIX.zh-TW.md)。

2026-12-07：專案開發者要求接續 S3 MVP，優先重用保存輸入。AI 修正共用原表定位，使分頁的合併現金流量表能驗證營業現金流。預期 JNJ 兩期金額與錨點符合原表，且歧義時保留缺口。離線達成：Q_OCF_001 的結構化 R1 通過，FY2024 USD 24,266M（f-388）、FY2025 USD 24,530M（f-387），兩期同時通過正式篩選的原表核對。JNJ 仍為 2／13 訊號可計算、0 題自動選出。PEP 控制維持五題，兩項利息保障均 unavailable。新增的四項單元回歸涵蓋分頁、標題不符、context 不符及多組候選。新增 SEC、Embedding、模型呼叫皆為 0。營收 R1、現金流 R2、Final Answer 語意及正式驗收仍待驗證。[交接紀錄](S3-simplified-mvp/experiments/stage6c-mvp-live/HANDOFF.md#jnj-現金流量表離線驗證)。
2026-12-07：AI 接續用保存的 JNJ 10-K 與 Company Facts 補驗營收 R1。修正未列營業利益小計的合併損益表定位，Q_REV_001 兩期金額與原表錨點通過；營業利益率維持未確認。歸母淨利恢復驗證後，重新離線篩選得到三題。Q_OCF_003 的淨利起點仍待口徑核對，PEP 控制維持五題，pytest 177 項通過，新增 API 呼叫 0 次。[交接紀錄](S3-simplified-mvp/experiments/stage6c-mvp-live/HANDOFF.md#jnj-營收-r1-與自動選題離線驗證)。
2026-12-07：AI 核對 Final Answer 最小驗收案例。CAT Q_OCF_001 的保存真實結果有兩項主張，均引用合併段落 p0323；p0342 保留在拒絕紀錄中。以現行 Schema 和保存 payload 在本機攔截序列化請求，9,903 bytes、輸出上限 2,600 tokens，依既有閘門估算預留 USD 0.02224725。首次攔截未涵蓋 SDK 的 httpx2 傳輸，連線在 DNS 階段失敗；補正後成功攔截，兩次均沒有模型回應或用量。可讀的歷史 Ledger 快照不是目前共享餘額；未完成新一輪正式驗收。
2026-12-07：依專案開發者授權，AI 隔離回放 Scope Review 九筆及 BC-48 控制。Microsoft 一筆確認恢復有效合併營收證據，模擬 Scope 標記 llm_verified_scope；未發現新增錯誤授權，既有 Direct／Partial 及會計、期間、範圍防護維持。IBM 缺 Mini、BC-48 缺 Sol，完整模型配對不可驗證。19 項相關 pytest 通過，新增 API 0 次，費用 USD 0。正式流程尚未接入。[實驗結果](S3-simplified-mvp/experiments/sol-scope-override-offline/README.zh-TW.md)。
2026-12-07：依專案開發者要求，AI 從保存的 SEC 10-K 準備 Sol Scope Override 最終四筆案例，分開凍結模型輸入、人工判準與指紋。四筆以 Direct 探查既有 Python 均回辨識不足且未命中 BC-48；實際 Mini 提名仍待驗。唯讀核對共享預算剩 USD 0.23499113，四組模型估計 USD 0.0777，擬議本輪上限 USD 0.15。新增 API 0 次，模型驗證待人工確認。[凍結與預算](S3-simplified-mvp/experiments/sol-scope-override-final-validation/README.zh-TW.md)。
2026-12-07：專案開發者確認執行 Scope Override 最終四筆及 USD 0.50 次級上限。AI 依凍結輸入呼叫 Mini 四次、Sol 一次，Microsoft 真實模型配對恢復 Scope Direct。三筆負向均由前置關卡攔截，未新增錯誤授權，Sol 負向驗收不足；CAT 混合段落 Mini 理由曾誤稱有明示因果，Partial 保留拒絕。共享帳本用量估算 USD 0.012376，19 項相關 pytest 通過。正式授權及 Final Answer 未接入。[結果](S3-simplified-mvp/experiments/sol-scope-override-final-validation/RESULTS.zh-TW.md)。
2026-12-07：AI 對三筆既有 Scope 負向案例僅注入 Mini 連結角色 Partial → Direct。Cat Financial 仍由 unknown basis／T3 擋下；Microsoft 產品由真實 Sol Partial 擋下；Caterpillar 混合段落因真實 Sol Aligned 產生錯誤模擬授權，登記 BC-50 並停止。新增 2 次 Sol、0 次 Mini，帳本估 USD 0.012530。正式架構維持，未生成 Final Answer。[實驗](S3-simplified-mvp/experiments/sol-scope-override-fault-injection/RESULTS.zh-TW.md)。
2026-12-07：專案開發者決定結束 Sol Scope Override；三輪結果及 BC-50 作為不採用的架構紀錄。AI 凍結正式內容指紋、完整回歸 177 項通過，對 CAT 與 Apple 保存證據核對章節及原表後，各呼叫一次現行 Final Answer。CAT 合併 OCF Direct 與 Apple Americas Partial 的兩項模型主張通過逐句引用與口徑覆核，p0342 只在 CAT 人工覆核區，Apple 合併原因保留缺口。共享帳本估 USD 0.004614，新增 Embedding、Mini 評估、Sol 均為 0。Step 5 完成，Step 6 待確認。[驗收結果](S3-simplified-mvp/experiments/final-answer-step5/RESULTS.zh-TW.md)。
2026-12-07：專案開發者要求執行 S3 Step 6。AI 以保存 10-K 與 Company Facts 重播，查明 PEP OCF 卡在分頁標題定位（隔離提供原表時兩期驗證通過），JNJ 營收卡在訊號的 Concept Mapping。另核對應收款、流動長債附註、利息列名與營業利益缺項，保留會計口徑與來源限制。PEP 6／13、JNJ 5／13 訊號可運算；新增 API 0 次。Step 5 的 60 份雜湊與 177 項回歸紀錄一致，未實作修正。[逐科目根因與訊號依賴](S3-simplified-mvp/experiments/step6-financial-data-diagnosis/RESULTS.zh-TW.md)。
2026-12-07：專案開發者授權實作 S3 收尾的兩項最小修正。AI 在既有分頁定位中辨識現金流量表標題與表格間的公司、年度與單位行，並在 S3 篩選入口重用兩期均已通過同一申報 Company Facts 與合併原表驗證的標準營收 Concept。既有營收資料及人工核准紀錄優先，兩期資料再經原有原表驗證；CIK 沿用 SEC 的十位格式。以保存財報經正式 CLI 驗證至模型前的篩選與選題，新增 API 呼叫 0 次。尚未凍結新候選版本或執行付費 E2E。[交接](S3-simplified-mvp/experiments/stage6c-mvp-live/HANDOFF.md)。
2026-12-07：專案開發者授權以 USD 2.00 獨立 E2E 帳本、USD 0.50 單輪上限執行一次 PEP。AI 凍結候選指紋，181 項完整回歸通過，一鍵實跑 9／13 訊號可計算並完成五道自動題。原表數值與六筆拒絕紀錄核對，三道敘事題均無授權原因，未觸發 Final Answer，保留 p0276 檢索缺口及人工覆核項目。16 次 API、帳本估 USD 0.03000742，無重試，未啟動其他公司。[驗收報告](S3-simplified-mvp/experiments/pep-one-click-candidate-acceptance/RESULTS.zh-TW.md)。
2026-12-07：AI 核對與 PEP 相同的正式候選指紋，只執行一次 KO FY2025 一鍵驗收。KO 10／13 訊號可計算，僅自動選出 Python Q_OCF_003，11 列調節驗過 USD 7,408M。完成 PEP／KO 統一評估，PEP 暫定 Strict Recall 0／2、Inclusive 5／11，識別表格未入索引與已索引段落排名漏檢。KO 無敘事題，兩家公司本輪無模型主張。KO 8 次 Embedding 費用估 USD 0.00219252，未重跑或修改正式檢索。[統一評估](S3-simplified-mvp/experiments/ko-e2e-retrieval-evaluation/RESULTS.zh-TW.md)。
2026-12-07：AI 依凍結 PEP Ground Truth 與 CAT 正向控制完成最後一輪檢索診斷。固定深度 Dense＋BM25 RRF 的 PEP Inclusive Recall 由 5／11 降為 0／11，CAT p0323 由第 2 降至第 4；表格原型新增 PEP 第 14 表，已知索引覆蓋由 10／11 升至 11／11。保存資料缺相容段落及查詢向量，B／C 未產生可驗證排名。0 API 呼叫、USD 0，正式版維持 Dense，未整合。[消融報告](S3-simplified-mvp/experiments/final-retrieval-ablation/RESULTS.zh-TW.md)。
2026-12-08：專案開發者授權補驗 Retrieval B／C。AI 以正式 Embedding 重建保存 PEP／CAT 向量，四條 Dense Top 15 皆與歷史一致。B 使 PEP 第 14 表在營收題進第 10、取代一筆 Partial，PEP Strict Recall 0／2 → 1／2，Inclusive 仍 5／11。A／C 退化，p0276 未進榜。完成 40 筆新候選獨立覆核，無新增正例；表格可回查原列欄但序列化不能當原文。14 次 Embedding、帳本估 USD 0.00240288，正式版未修改。[補驗報告](S3-simplified-mvp/experiments/final-retrieval-ablation-bc/RESULTS.zh-TW.md)。
2026-12-08：依專案開發者要求，AI 隔離重播分析型表格 R2 旁路。PEP 營收選入第 14 表 Total 並保留原有五筆 Partial，營業利益和歸母淨利未誤納。PEP、CAT、BC-33 Starbucks 共保留 75／75 原段落。原表逐字引用及 16 筆動態 Schema 通過，合成 Mini 提名仍由現行 Scope 判 unconfirmed，Final Answer 未開啟。PEP R1 離線重播一致、訊號快照未改，新增 API 0 次。建議暫緩付費模型驗證。[旁路 PoC](S3-simplified-mvp/experiments/analytical-table-bypass-poc/RESULTS.zh-TW.md)。
2026-12-08：依專案開發者授權，AI 從保存 PEP 10-K 重驗分析型表格的合併範圍證據鏈。p0275 轉引、第 14 表 Total 與六部門、同章第 12 表及 R1 原表金額交叉核對通過。六部門列及無轉引 Total 的 7 項負向控制均拒絕。隔離證明只核對範圍，正式 Scope Gate 拒絕維持，新增 API 0 次，未整合。[離線證據鏈](S3-simplified-mvp/experiments/analytical-table-scope-proof/RESULTS.zh-TW.md)。
2026-12-08：依專案開發者授權，AI 隔離重播分析表格範圍證明交接。由原始保存資料重建證明一致，18 項案例符合預期。PEP Total 的 GAAP 2% 觀察值可驗，錯列、錯期、有機欄冒充 GAAP、因果未支持均留拒絕或缺口。保留歷史 75／75 段落與 PEP R1；BC-47／48 相關 12 項 pytest 通過，新增 API 0，正式 Scope 未接入。[交接驗證](S3-simplified-mvp/experiments/analytical-table-scope-handoff/RESULTS.zh-TW.md)。
2026-12-08：依專案開發者授權，AI 以保存 15 段加一筆展平原表進行 PEP 一次隔離 Mini 驗證。Mini 判第 14 表 highly_relevant／Partial，逐字引用整表，未將合併主張綁到 Total 的 GAAP 列欄，現行 Scope 回 unconfirmed。沒有呼叫 Sol 或組答，正式指紋一致。獨立帳本估 USD 0.00664725。[驗證報告](S3-simplified-mvp/experiments/analytical-table-mini-validation/RESULTS.zh-TW.md)。
2026-12-08：AI 依專案開發者指示完成唯一一次列級 Mini 對照。保留原 15 段、模型、Prompt、Schema。欄頭＋Total 使引文精確落到原列，Mini 仍評 Context／Partial，既有候選門檻排除，未形成可驗證合併原因。一次 Mini 帳本估 USD 0.00629925，無 Sol、Final Answer 或重試。依停止條件建議暫停自動授權，保留原表人工覆核。[結果](S3-simplified-mvp/experiments/analytical-table-mini-total-validation/RESULTS.zh-TW.md)。
2026-12-08：依專案開發者確認，AI 使用保存 SEC 原文完成 Starbucks FY2025 單次一鍵 source replay 回歸。22／22 篩選事實、13／13 訊號通過核對，自動選出 11 題。兩次 Final Answer 共三項主張、五筆引用通過原文核對，另留 OCF／利息範圍拒絕及營收排名缺口。31 次 API 費用估 USD 0.11408709，60 份正式檔案指紋一致，未重跑。 [驗收報告](S3-simplified-mvp/experiments/sbux-source-replay-e2e/RESULTS.zh-TW.md)。
2026-12-08：依專案開發者要求，補上 Starbucks 報告正文的九題 Strict／Inclusive 檢索表、宏／微平均與 N/A 依據，並將 Evaluation Scorecard 納入 AGENTS.md 的 S3 驗收與比較報告規範。沿用保存輸出，新增 API 0 次。
2026-12-08：依專案開發者授權，AI 實作獨立純 Python Investigation Report Composer v1。保存來源重播五家 19／19 題均出獨立 JSON／Markdown，5／5 授權主張、2／2 勾稽與 45／45 覆核來源均可核對，未新增因果主張。完整 pytest 187 項通過，正式核心 60 份雜湊一致，API 0 次，未執行新 E2E。[驗收與完整報告](S3-simplified-mvp/experiments/investigation-report-composer-v1/RESULTS.zh-TW.md)。
2026-12-08：依專案開發者授權，AI 將 S3 正式一鍵入口遷移至 compiled Company Graph 與逐題 Question Subgraph。共用階段供循序 CLI 及 Graph 使用，公式、Prompt、Schema 與證據規則維持。Starbucks／PEP／KO 17 題及無訊號、資料缺失兩組離線驗收等價；單次文件索引、路由、Composer 及原報告核對通過。完整 pytest 192 項，新增 API 0 次、舊帳本未寫入，未執行付費 E2E。[Graph、節點及驗證](S3-simplified-mvp/experiments/langgraph-modular-integration/README.zh-TW.md)。
2026-12-08：依專案開發者授權，AI 以鎖定 Starbucks SEC 快照完成一次正式 LangGraph E2E。遷移前後 22／22 財務事實、13／13 訊號、11 題選題與已知檢索 Recall 一致，財報索引一次。OPM 的新 Sol 引文省略合併範圍，原 Gate 拒絕已知有效證據，差分重播重現並記 BC-51。一項新主張與三筆引用通過，Composer 完成。30 次 API、USD 0.11023359，指紋一致，未修正或重跑。[驗收](S3-simplified-mvp/experiments/sbux-final-langgraph-e2e/RESULTS.zh-TW.md)。
2026-12-08：依專案開發者授權，AI 改善 Composer 使用者版摘要、原表數值格式、證據去重和拒絕理由。Starbucks 最新 Graph 及遷移前 CLI 共 22 題保存結果逐題核對，保留全部原始查核狀態及授權。OCF p0327 合併一張卡，DEBT 保留 USD 7.90 million 差額及其他缺口。正式判定、檢索、Prompt 與 Graph 未改，新增 API 0 次。[報告比較](S3-simplified-mvp/experiments/investigation-report-presentation-v2/RESULTS.zh-TW.md)。
2026-12-08：依專案開發者要求，AI 唯讀分析 Starbucks Graph Q_REV_001 保存 15 筆與 Mini 輸出，確認合併變動事實與部門原因被整體高估為 Supported。三筆均由現行 Scope 拒絕，無 Final Answer，登記 BC-52／P2，待五家未見公司驗收。Composer 現有區分足以呈現，未改程式，API 0 次。[診斷](S3-simplified-mvp/experiments/q-rev-mini-support-diagnosis/RESULTS.zh-TW.md)。
2026-12-08：依專案開發者授權，AI 固定七項原文定義與九項授權控制，獨立比較 Glossary／Scanner／Vector。向量找回 CAT p0414（第 15），Mini 未提名；兩筆經核對的提案均為既有 Scanner 可發現，對所有目標候選未通過完整適用性。授權 1 TP、0 FP、6 TN、2 FN 兩組一致。一次查詢 Embedding、一次 Mini，估 USD 0.00505359，未修改正式流程並依條件結束。[報告](S3-simplified-mvp/experiments/dynamic-scope-two-stage/RESULTS.zh-TW.md)。
2026-12-09：專案開發者確認 Golden 判準並只核准 MDLZ 單輪 USD 0.50。AI 凍結判準及候選版，正式一鍵 Graph source replay 一次完成 7 題，16／16 原表篩選事實，10／13 訊號可計算，4／4 主張和 7／7 引用核對通過。CA／CL 留原表組成缺口並登記 BC-53。成本估 USD 0.09157681，未重跑及未啟動 UNP／ORCL。[驗收](S3-simplified-mvp/experiments/mdlz-holdout-e2e/RESULTS.zh-TW.md)。

2026-12-09：Codex 以原表大標及唯一流動小計補足 BC-53。Claude 獨立覆核找到非首欄分組可被略過；專案開發者確認後，Codex 增加整列空白檢查與正反測試。MDLZ 兩道客觀題的下游重播均達 Answered。已保存待複核 runtime 指紋與原始碼；新增 API 成本 USD 0，未執行新 E2E。[驗證紀錄](S3-simplified-mvp/experiments/bc53-current-subtotal-boundaries/RESULTS.zh-TW.md)。

2026-12-09：Claude 第二輪唯讀覆核 BC-53，結果達成：
- 跨欄、`<th>`、只有 `$` 的列及空白分隔列，離線反例行為均符合預期。
- 在封鎖 API 的條件下重跑 MDLZ 客觀題重播，結果與保存產物逐字相同。
- 67 個 runtime 檔案、壓縮快照及樹雜湊逐一吻合。

專案開發者同意凍結 runtime SHA-256 `db64f0fd…` 並指派 Claude 執行。Claude 只更新指紋狀態、記錄驗收產物雜湊及同步交接文件；runtime 檔案未變動，正式 E2E 未驗證，API 0 次。[凍結指紋](S3-simplified-mvp/experiments/bc53-current-subtotal-boundaries/reviewed-candidate-fingerprint.json)。

2026-12-09：依專案開發者要求，Claude 完成 BC-53 收尾，結果為達成：
- 指紋新增 67 個換行正規化雜湊及其樹雜湊 `8c593f08…`。這些雜湊已逐檔與 Git blob 核對一致，凍結識別 `db64f0fd…` 不變。
- RESULTS 與 Bad Case 改寫了重複小計及非流動科目的說明。
- 經專案開發者同意，根目錄 `ai-assisted-development-log.md` 的 2026-12-02 紀錄已原文併入本檔，之後移除該檔。根目錄 `diagnose_qca_output.py` 與實驗目錄副本逐位元組相同，也已移除。

runtime 未變動，API 0 次。

2026-12-09：Codex 暫時無法使用，依專案開發者指示由 Claude 接手 UNP、ORCL 預檢，結果為部分達成：
- 經專案開發者同意，下載兩家的 SEC Company Facts、submissions 及 FY2024 10-K，記錄網址與雜湊；User-Agent 未寫入檔案。
- 以凍結版 `db64f0fd…` 離線重播正式前半段，模型與 Embedding 呼叫 0 次。UNP 全部達成：事實 12/12、訊號 5/5、選出 5 題，BC-54 判定為不影響正式路徑。ORCL 部分達成：營收 Concept 不同，兩期候選待人工核可（BC-55），3 項訊號 unavailable，選題不受影響。
- 修正 Codex 報告的「12/12」說法，並把 BC-54 移到 BC-53 之後。

同一位 AI 實作，未經獨立覆核。[結果](S3-simplified-mvp/experiments/unp-orcl-offline-preflight/RESULTS.zh-TW.md)。

2026-12-09：專案開發者先核可 ORCL 兩筆營收候選，接著採用 BC-55 營收同值等義 Concept 自動採用並重新凍結為 `ddeed15d…`。結果為達成：
- 實作、A/B 重播與凍結由另一個 Claude 工作階段完成：完整 pytest 212 項通過；UNP、MDLZ、SBUX、PEP 前半段結果完全相同；ORCL 兩期營收自動採用。
- 本工作階段核對指紋、確認 runtime 檔案一致，並同步交接、紀錄、索引與 Bad Case。另外停止一個寫入同一路徑的重複回歸，以免覆寫已記錄雜湊的 regression.xml。

API 0 次，未經獨立覆核。[驗證](S3-simplified-mvp/experiments/bc55-equivalent-concepts/RESULTS.zh-TW.md)。

2026-12-09：經專案開發者核准，Claude 以共用執行程式在凍結版 `ddeed15d…` 上依序完成 MDLZ、UNP、ORCL 正式 E2E。三家都 completed，判準事實與訊號全部一致，合計 USD 0.1026。結果為部分達成：回答內容尚待人工評分，也未經獨立覆核。[結果](S3-simplified-mvp/experiments/three-company-frozen-e2e/RESULTS.zh-TW.md)。

2026-12-09：Claude 從保存的三家 E2E 輸出離線補齊 Evaluation Scorecard，並逐題追查敘事題沒有回答的原因。找到授權規則漏判（BC-56），並更正敘事題數為 2/8。結果為部分達成：主張正確率待人工評分，檢索樣本小，也未經獨立覆核。[Scorecard](S3-simplified-mvp/experiments/three-company-frozen-e2e/SCORECARD.zh-TW.md)

2026-12-09：Claude 依專案開發者指示實作 BC-56，在 `s3_scope.py` 加入公司層級 MD&A 章節授權，並建立正反例離線重播：8/8 改善，錯誤授權 0/14。專案開發者選擇以付費重錄 SBUX（USD 0.13）處理重播測試，之後同意凍結 `ac22c780…` 並重跑三家（USD 0.1192）。敘事回答 2/8→3/8，數值與訊號全對。結果為部分達成：判準由實作者自標，未經獨立覆核，人工評分未完成。[結果](S3-simplified-mvp/experiments/three-company-bc56-e2e/RESULTS.zh-TW.md)

2026-12-09：專案開發者完成三家 E2E 人工評分，結果為達成：錯誤授權 0，有主張的題目引用全部正確。敘事覆蓋仍是 MVP 限制。Claude 將評分寫入 Scorecard，並追查 UNP Q_OCF_001 的 △，原因是 p0212 被 BC-56 標題清單擋下。Claude 另建立獨立覆核資料包（112 個檔案，附 MANIFEST 雜湊），未呼叫 API。[Scorecard](S3-simplified-mvp/experiments/three-company-bc56-e2e/SCORECARD.zh-TW.md)

2026-12-09：Claude 將人工評分與覆核紀錄補入獨立覆核資料包並重新打包（117 個檔案，MANIFEST 驗證通過）。另外離線診斷 UNP Q_OCF_003 與 MDLZ Q_OPI_001 並提出最小方案，未修改 runtime，API 0 次。結果為達成（診斷），修正未實作。[診斷](S3-simplified-mvp/experiments/post-ac22c780-diagnosis/RESULTS.zh-TW.md)

2026-12-10：依專案開發者指示「開始 M1」，Claude 在 `feature/web-ui` 實作 Streamlit Workbench 的 M1（Overview、Investigation、Cached Demo、啟動指紋核對、Fluent-inspired 淺色主題）。結果為達成（離線）：AC1–AC5 與設計文件 12.6、12.7、9.4 的自動測試全部通過，新增 53 項測試，不需要 API key；runtime 維持 `382dd147`，`scripts/`、`src/` 無差異。Cached Demo 只打包 UI 讀取的檔案（約 1.6 MB），移除 `settings.json` 的本機路徑。部分達成：截圖只在內建瀏覽器檢視，未保存。未經獨立覆核，API 0 次。[M1 結果](S3-simplified-mvp/productization/M1-RESULTS.zh-TW.md)

2026-12-10：專案開發者條件式核准 M1，並要求先完成 6 項補充確認再做 M2。Claude 依指示進行，結果為達成（離線）：
- 補充確認：
  - Cached Demo 改為 7 份可分別選擇的保存結果，加入 SHW、VZ 的原始 Held-out（`bb9bd377`），原始內容不改。
  - 引用段落改為可離線閱讀全文，SEC 連結保留為第二種方式。
  - 建立統一環境 `.venv-app`，核心測試與 AppTest 在同一環境執行。
  - 用 Playwright 驅動本機 Edge，保存 13 張實際 Streamlit 截圖。
  - 產生 metadata 完整對照表（待確認）。
  - 整理 8 條敏感資訊規則與測試結果。
- M2 交付：
  - Review Center：逐題決策、Reviewer Notes、Report Approval Gate。
  - SQLite 只能追加的儲存。
  - 有雜湊鏈與 SQLite 錨點的 Audit Trail。
  - Reports 與三種下載。
- AC6–AC10 新增 30 項測試，全部通過；完整測試在統一環境通過。
- runtime 維持 `382dd147`（`fingerprint.py --check` ok），`scripts/`、`src/`、`pyproject.toml` 與實驗紀錄無差異。

限制：
- 未在 CI（Linux、Python 3.11）實際執行測試。
- 互動式 AppTest 不含頁首（Streamlit 測試工具限制）。
- 瀏覽器中未實際點擊下載按鈕。

未經獨立覆核，API 0 次。M2 完成後停止，等待核准再進入 M3。[M2 結果](S3-simplified-mvp/productization/M2-RESULTS.zh-TW.md)

2026-12-10：專案開發者核准 M2 功能並要求進入 M3（metadata 仍待獨立確認）。Claude 依 9 項要求實作受控 Live Analysis，結果為離線達成：
- Live 以獨立程序執行凍結的 one-click 引擎，沿用引擎自己的支出閘門，每次硬性上限 USD 0.20；預估成本（USD 0.001–0.087，只供參考）與硬性上限在介面上分開顯示。
- 執行前檢查：Live 開關、runtime、操作員存取碼、同時只能一個執行、10 分鐘內不可重複送出、每日預算。
- 狀態：執行中、成功、失敗、逾時（停止整個程序樹）、因預算停止、中斷。
- Cached Demo 與 Live 的結果、執行紀錄與覆核資料分開；覆核資料以覆核者工作區隔離；Azure Easy Auth 只保留介面。
- MOCK 引擎通過真實的支出閘門並封鎖網路，API 0 次。
- 補上 M2 的實際瀏覽器下載測試（Playwright 與 Edge）。
- 新增 Windows／Linux CI workflow。
- Audit Trail 一律稱為 tamper-evident；自填名稱標示為未驗證。

完整測試 461 項通過（核心 340、app 121），0 略過；ruff、demo-data、fingerprint（`382dd147`）都通過；`scripts/`、`src/`、`pyproject.toml` 與實驗紀錄無差異。保存 10 張 M3 實際畫面。

部分達成：Linux CI 未實際執行（沒有 remote 或 WSL），Azure 介面未驗證，真正的 Live（付費 API）未執行。未經獨立覆核。M3 完成後停止，等待核准再進入 M4。[M3 結果](S3-simplified-mvp/productization/M3-RESULTS.zh-TW.md)

2026-12-10：專案開發者有條件核准 M3（Linux CI 實測保留為待驗收項目），並核准 M4。Claude 完成推送前準備與 M4 第 1 次執行：
- 推送準備（尚未推送）：
  - 掃描全部 Git 歷史 2,156 個 blob，沒有找到任何 `.env` 真實值、真實金鑰或個人 email；提交者只有 Claude 與 Codex 的本機身分。
  - 異常：42 個歷史實驗紀錄含本機使用者資料夾路徑，屬原始紀錄，不修改，待決策。
  - `ci.yml` 改為只跑 Python 3.11 核心測試，移除全庫 lint（凍結 runtime 有 6,617 個歷史問題）。本機以 Python 3.11 模擬，核心 340 項通過。
  - 推送計畫見 [PUSH-PLAN](S3-simplified-mvp/productization/PUSH-PLAN.zh-TW.md)。
- Metadata 確認表見 [METADATA-CONFIRMATION](S3-simplified-mvp/productization/METADATA-CONFIRMATION.zh-TW.md)，與 JSON 逐字比對一致。
- M4 第 1 次（ORCL、真實引擎，透過 Workbench 與 Edge 執行）：成功，69 秒，模型請求 0 次，實際成本 USD 0.0000。原因已查證：SEC 最新的是 FY2026 10-K，13 個訊號都沒觸發，所以選出 0 題，不是閘門被繞過。
- 執行中發現並修正 2 個 Live 顯示錯誤（來源標籤、成本秒數），已加回歸測試；app 測試 121 項通過；fingerprint `382dd147` ok。

結果為部分達成：付費 API 路徑與 Live Review 流程都沒有被驗證到（0 題）。第 2 次執行待專案開發者決定，尚未執行。未經獨立覆核。[M4 結果](S3-simplified-mvp/experiments/m4-live-orcl/RESULTS.zh-TW.md)

2026-12-10：專案開發者核准 M4 第 2 次（SBUX、最新年報、自動選題；維持每次 USD 0.20、總額 USD 0.40），以及 0 題報告核准、`.claude/` 忽略和 `main` 的 CI 修正。Claude 完成以下工作：
- `main` 提交 `204ea26`：只帶入 `ci.yml` 與 `.gitignore`，沒有合併 Workbench。`feature/web-ui` 也已忽略 `.claude/`。尚未推送。
- 0 題報告核准：須勾選確認聲明，無法計算的訊號要逐項勾選已知悉，並寫入 audit；畫面與報告分開列出未觸發和無法計算。app 測試 126 項通過。
- 免費篩選（USD 0）：SBUX FY2026 選出 5 題，其中 3 題是 RAG 題。
- 付費執行：成功，引擎 44 秒，模型請求 12 次，實際成本 USD 0.01127487。ledger 12 筆以 usage 重算後全部一致，M4 累計 USD 0.01127。
- Live Review：5 題與報告都已核准，audit hash chain 通過，3 種下載都已驗證。
- fingerprint `382dd147` ok；`scripts/`、`src/`、`pyproject.toml` 無差異。
- 歷史年度指定記為後續功能。

結果為達成（真實 API）。觀察：3 題 RAG 題都沒有已授權的說明，屬引擎判斷，本次不處理。OpenAI 實際帳單待專案開發者自行核對。未經獨立覆核。M4 完成，停止，等待 UI/UX Refinement 指示。[M4 結果](S3-simplified-mvp/experiments/m4-live-orcl/RESULTS.zh-TW.md)

2026-12-10：專案開發者要求不必手動輸入 PowerShell 指令。Claude 新增啟動器：
- `Start S3 Workbench (Live).cmd` 與 `app/tools/start_live.ps1`：第一次啟動時詢問存取碼，只把 SHA-256 存到 `.s3-live-code.sha256`（已加入 git 忽略），之後直接開啟真實引擎的 Live Analysis，網址為 http://localhost:8501。
- 桌面捷徑「S3 Workbench (Live)」。
- 已用測試碼和 8599 port 驗證可以啟動（health 200），之後已關閉。

達成（離線啟動驗證，未做付費執行）。

2026-12-10：專案開發者核准 M4，並指示依序完成 UI/UX Refinement Phase 1–3。Claude 完成以下工作：
- **Phase 1**（`4534b87`）
  - Evidence Decision Trace：6 個階段，題目層級與證據層級，7 種狀態，內容只讀既有紀錄，不推論、不用 LLM。
  - Human-supplied Evidence：預留區塊，全部停用。
  - 歷史年報選擇：最新年報或指定年度，使用既有 graph 入口；真實執行結束後核對公司、年度與 accession。
- **Phase 2**
  - 預期：藍色標頭（#0078D4）、更緊湊的版面、題目導覽、分頁式 trace。
  - 實際：已完成。驗收時發現 2 個版面問題並已修正：壓縮間距後文字蓋到下方元件（專案開發者指出）；兩列圖表的長條擠在一起。
- **Phase 3**
  - 完整離線回歸 479 passed；app 139 passed；fingerprint `382dd147` ok；`scripts/`、`src/`、`pyproject.toml` 無差異；demo 資料 up to date。
  - Edge 瀏覽器驗收（MOCK）：四個頁面都已驗收，Cached Demo 與 M4 真實 SBUX 結果的副本都已檢查。覆核、audit chain 與 3 種下載通過；AI JSON 與保存檔逐位元相同。指定 SBUX FY2025 的 MOCK 執行參數正確。

結果為達成（離線與 MOCK）。指定年度的真實 API 執行未驗證。未呼叫付費 API，未推送，未經獨立覆核。[結果](S3-simplified-mvp/productization/ui-refinement/RESULTS.zh-TW.md)

2026-12-10：專案開發者原則上核准 Direct Answer，並要求先解決一致性問題。Claude 完成以下工作，只改顯示層：
- 新增 `app/s3_ui/answer.py` 與 `pages/answer_view.py`：每題先給直接回答，以固定模板組成，內容只來自保存結果。數字為引擎原值，原因句為引擎已授權的主張，缺口取自紀錄的要求狀態與原因。引擎狀態不變。
- VZ Q_CA_001：查證原始輸出，畫面上的 5 列都經過逐列驗證。R1 partial 是因為有 3 列無法驗證，名稱只存在原因文字中。R2 依引擎規則需要 R1 通過才成立，原紀錄只是通用 RAG 文字。畫面已分開列出已驗證的列、無法驗證的列，以及未確認的檢查。
- MDLZ Q_OPI_001：部分回答的缺口改為逐字引用引擎的 `open_questions`，示意圖原本的錯誤對應已修正。
- 客觀題（CA、CL、OCF_003）改用財務驗證文字，不再使用 RAG 拒答文字。修正變動題的指標比對錯誤（OPM 誤用營收 YoY、NPM 混入營收）。
- 全題檢查：保存的 31 題（9 種題目）中，引擎層級不一致 2 題，都是 VZ CA。另 8 種題目沒有保存輸出，只用合成資料測試。
- 核心問題 C1–C3 已記錄，待核准，未修改。
- 測試：新增 13 項，修改 1 項既有斷言（刻意的行為變更）。完整回歸 492 passed，app 152 passed。fingerprint `382dd147` ok，`scripts/`、`src/`、`pyproject.toml` 無差異。

結果為部分達成：顯示層一致性已達成，核心的 3 個問題待決策。未呼叫 API，未推送，未經獨立覆核。[結果](S3-simplified-mvp/productization/ui-refinement/direct-answer/RESULTS.zh-TW.md)

2026-12-10：專案開發者指示 V1.0 以 Markdown 作為報告格式（PDF 與報告視覺設計延後），完成後凍結應用範圍並進行發版準備。Claude 完成以下工作：
- 新增 `app/s3_ui/report_md.py`，`export.markdown_report` 改為三段：
  - 覆核狀態。
  - Review edition：與頁面使用同一個 `answer.build()` 的 Direct Answer，加上數字與來源、授權說明、evidence assessment、決定與備註、限制、audit 資訊。
  - 原始 AI 報告附錄，逐位元不變。
  - AI JSON 不變；review package 內含同一份報告。
- 測試：新增 16 項；完整離線回歸 508 passed。
- 實際瀏覽器（MOCK）：四個頁面、Demo 與 M4 Live 副本的核准與下載都通過，package 內報告與單獨下載的報告只差 audit 事件數。
- 應用範圍凍結：`9d2ef7cea150`，128 個檔案，凍結於 commit `478f0e3`。核心 `382dd147` ok。受保護路徑相對 M4 無差異。敏感資訊掃描的 3 個命中都是誤報。

結果為達成（離線與 MOCK）。未呼叫 API，未推送、未合併、未建立 tag，未經獨立覆核。[發版準備](S3-simplified-mvp/release-app-v1/RELEASE-PREP.zh-TW.md)

2026-12-10：專案開發者要求把 MSFT、NVDA 加為主要 Cached Demo，付費執行前先做免費篩選。Claude 以 M4 的 `screen_free.py`（凍結引擎，花費上限 1 nanodollar）執行，兩家都是 0 calls、USD 0。
- MSFT FY2026：觸發 1 項訊號，選出 Q_INV_001、Q_REV_001。
- NVDA FY2026：觸發 3 項訊號，選出 Q_OPM_001、Q_INV_001、Q_REV_001、Q_CA_002、Q_CL_002。
- 預估合計 USD 0.07～0.13。

結果為達成（篩選）。付費執行待授權。[篩選紀錄](S3-simplified-mvp/productization/demo-msft-nvda/SCREENING.zh-TW.md)

2026-12-10：專案開發者核准 MSFT、NVDA 付費執行。Claude 透過 `live_entry.py` one-click 執行（凍結核心 382dd147，每次上限 USD 0.20），兩家共 27 次呼叫、USD 0.052964，選題與免費篩選相同。
- 結果：7 題的 R1 都是 supported、R2 都是 unsupported，沒有 Answered，原樣保存。
- Cached Demo：MSFT（預設）與 NVDA 排在選單最前面，role 為 `primary_demo`；原本 7 筆內容不變。
- 驗證：完整離線回歸 512 passed；Edge 實際瀏覽器確認預設、選單順序與 5 個頁面；新增檔案的敏感資訊掃描 0 個命中。
- 應用凍結重新產生：`e28996c0836c`，153 個檔案，凍結於 commit `c30fc36`。

結果為達成。未推送。[結果](S3-simplified-mvp/productization/demo-msft-nvda/RESULTS.zh-TW.md)

2026-12-10：依專案開發者指示，登記 Post-Freeze Bad Case **BC-64**（XBRL 利息費用 Concept 對照）。MSFT、NVDA 使用 `InterestExpenseNonoperating`，同類案例為 Coca-Cola BC-39。狀態：Open／Deferred to V1.1。
- 登記位置：`bad-cases.zh-TW.md` 新增「V1.0 凍結後發現」一節，與凍結前的 Bad Case 分開；`07-KNOWN-LIMITATIONS` 新增一行。
- 只修改文件，未修改程式，未呼叫 API。

結果為達成。

2026-12-10：推送前的 Repository Scope 與 Deployment Inventory，只讀取資料。Claude 以 `git ls-files` 分類 2,123 個已追蹤檔案（約 107 MB）。
- 確認 `.env`、`.venv*`、`var/`、`*.sqlite`、`live-*/`、`.claude/launch.json` 都已忽略，追蹤數為 0。
- 補掃 `df4bfe5` 之後的 176 個 blob：沒有 API key 或 SEC User-Agent 的值，只有不屬於秘密的模型名稱。
- 列出 Docker 所需的約 220 個檔案。

未刪除、移動或改寫任何檔案，未推送。結果為達成。[盤點](S3-simplified-mvp/release-app-v1/REPOSITORY-SCOPE.zh-TW.md)

2026-12-10：專案開發者核准 Repository Scope，並接受 42 個含本機路徑的歷史紀錄維持原樣（僅限 Private Repository）。
- 所有既有文件維持原本的語言；英文標準化延後到未來的公開 portfolio repository。
- 保留所有已追蹤檔案與 Git 歷史。
- 凍結的核心與應用不變；Post-Freeze Bad Case 延後到 V1.1。
- 取得網址後，依 PUSH-PLAN 推送並驗證 Windows 與 Linux CI；CI 完成後停止，合併 main 前需再取得核准。

目前等待 repository 網址，尚未推送。

2026-12-10：首次推送到 Private Repository，`ci.yml` Linux 通過，`app-ci.yml` 兩個平台在測試前就失敗。
- Linux：`ubuntu-latest` 已是 26.04，固定的 Playwright 1.55 不支援。
- Windows：`build_demo_data --check` 需要被 git 忽略的原始輸出。

經專案開發者核准，只修改 `app-ci.yml`：Linux 固定為 `ubuntu-24.04`，Demo 檢查改為 `app_freeze.py --check`。核心與應用不變。

2026-12-10：重新執行 CI（`0b6814e`）。
- `ci.yml`（Linux）通過。
- `app-ci.yml`（ubuntu-24.04、windows-latest）通過：runtime fingerprint、應用凍結檢查、lint、pytest 全部成功。
- 依賴被 git 忽略的保存資料的測試在 CI 上會 skip。Linux 的進度列顯示約 50 個 skip；精確的 passed／skipped 數字因為 GitHub 的 log 檢視器沒有讀到，列為未驗證。

結果為達成（CI 綠燈）。尚未合併 main，等待核准。

2026-12-10：依專案開發者指示進行 Docker 化（屬於 V1.0 產品化）。從 `1a55b80` 建立 `deploy/docker-v1.0` 分支，新增：
- `Dockerfile`：非 root 使用者、HEALTHCHECK、`/data` volume。
- `.dockerignore`：白名單，221 個檔案、3.14 MB。
- `deploy/requirements-runtime.txt`、`deploy/container_check.py`、`.github/workflows/docker.yml`。

驗證：
- 白名單模擬在本機通過（runtime ok、Demo 頁面正常、資料持久化）。
- 本機沒有 Docker，`docker build` 尚未執行，列為未驗證。

凍結的核心與應用都沒有變動。結果為部分達成。[Docker 文件](../deploy/DOCKER.zh-TW.md)

2026-12-10：經專案開發者核准，推送 `deploy/docker-v1.0`。GitHub Actions 的 Docker 驗收（ubuntu-24.04）通過：
- build 成功，image 662 MB，以非 root 使用者執行。
- 健康檢查變成 healthy。
- container 內確認凍結核心、9 筆 Demo（預設 MSFT）、四個頁面都正常。
- image 內沒有秘密或開發用檔案。
- 刪除 container 後，用同一個 volume 新建，覆核決定與 audit 紀錄都還在。

結果為達成（在 CI 上執行，不是本機）。

2026-12-10：準備 Azure 部署計畫（`deploy/azure/`），尚未建立任何資源。
- 架構：Container Apps（Consumption，0～1 replica）＋ GHCR ＋ Azure Files（`nobrl`）＋ Log Analytics（設上限）＋ budget。
- 預估每月費用 USD 0.2～4。
- 本機沒有 Azure CLI。部署指令已寫好，尚未執行，等待核准。

2026-12-10：Azure 唯讀檢查（Azure CLI 2.94.1），沒有建立或變更任何資源。
- 允許的區域：eastasia、centralindia、malaysiawest、uaenorth、japaneast。Southeast Asia 不允許，改用 East Asia。
- Spending limit 開啟；本月費用 0。
- 3 個 resource provider 尚未註冊；Container Apps 環境配額顯示 0，原因未確定。
- NTU tenant 不允許使用者註冊 app，所以存取控制改用 IP 白名單。
- 已依結果更新計畫 v2。結果為部分達成：配額與 budget 建立仍未確認。

2026-12-11：經專案開發者核准，註冊 Microsoft.App、Microsoft.OperationalInsights、Microsoft.Storage 三個 provider（全部 Registered）。
- 重新讀取配額：East Asia 和 Japan East 的 ManagedEnvironmentCount 都是 0／1，可以建立 1 個環境。
- 沒有建立任何資源。結果為達成。

2026-12-11：依專案開發者的要求，提出 Public Demo ＋ 密碼保護 Live 存取模型（`deploy/azure/ACCESS-MODEL-PLAN.zh-TW.md`），尚未實作。
- 發現 `review.py` 使用 SQLite WAL，不適合放在 Azure Files（SMB）上。
- Container app 尚未建立。
- 結果為未驗證（提案階段）。

2026-12-11：經專案開發者核准（「核准，實作並凍結 V1.0.1」），實作 Public Demo ＋ 密碼保護 Live 存取模型。
- 新增 `app/s3_ui/access.py`。
- 修改 review.py、live_runner.py、shell.py、pages/live.py：
  - `S3_REVIEW_WRITES=session`：訪客的覆核寫入放在各 session 的暫存沙盒，不進 var。
  - PBKDF2 密碼在伺服器端解鎖 session（`S3_ACCESS_TTL_S`），每個 IP 錯 5 次、全部合計錯 30 次（15 分鐘內）就鎖定。
  - 解鎖後的寫入存到 var/uat。
  - Live 在後端要求 session 已解鎖。
  - 每月上限 `S3_LIVE_MONTHLY_USD`（預設 5）。
  - `S3_SQLITE_JOURNAL`（部署設為 DELETE）。
- 未設定這些環境變數時，行為與 V1.0 相同。
- 驗證：新增 15 個測試；完整離線回歸 527 passed；ruff 通過。
- 應用凍結 V1.0.1：app tree `ed668cbf377b`（154 個檔案），前一版是 e28996c0836c。核心 `382dd147` ok。
- `create_app.ps1` 移除 IP 白名單，改設定公開模式的環境變數。
- 結果為達成（離線）。Docker 與雲端驗收待執行。

2026-12-11：依專案開發者要求，登錄 BC-65（合併營收問題檢索到產品層級證據，MSFT FY2026 LinkedIn）。
- 寫入 bad-cases 的 Post-Freeze 章節，並在 07-KNOWN-LIMITATIONS 加一行。
- 只有文件，不修改程式；部署流程不中斷。
- 結果為達成。

2026-12-11：Azure 公開 Demo 部署與雲端驗收（East Asia，V1.0.1，Live 關閉），紀錄在 `deploy/azure/CLOUD-ACCEPTANCE.zh-TW.md`。
- 公開 HTTPS 與健康檢查 200。
- 頁首顯示 382dd147 verified，預設 MSFT。
- container_check 在雲端通過。
- 訪客寫入只進 session 沙盒。
- Azure Files 持久化：重啟後資料仍在；DELETE journal 生效。
- Budget USD 10 已建立（改用 REST）。
- 縮到 0 的測試在背景執行中，結果另行補記。
- 結果為大致達成。

2026-12-11：補記縮到 0 的驗收。
- 補上 HTTP scale rule，`create_app.ps1` 一併更新。
- 專案開發者關閉所有分頁後，Replicas 在 04:35 UTC 降到 0。
- 冷啟動 36.7 秒，回應 200。
- 開著的分頁會讓 replica 一直運作，已記錄為成本風險。
- 結果為達成。

2026-12-11：經專案開發者核准（「核准，合併到 main 並打 v1.0.1 tag」），完成合併與標記。
- 以 `--no-ff` 將 `deploy/docker-v1.0`（3b2c571）合併到 main，產生 `38dfc24`；合併後的 tree 與 deploy 分支相同。
- app freeze ed668cbf377b ok；核心 382dd147 ok。
- 建立 annotated tag `s3-workbench-v1.0.1`，指向 38dfc24。
- 已推送 main 和 tag。`s3-mvp-v1` 與 `s3-workbench-v1.0` 不變。
- 結果為達成。CI 結果待讀取。

2026-12-11：讀取 main（38dfc24，tag s3-workbench-v1.0.1）的 GitHub Actions 結果：
- CI #16 通過。
- Workbench CI #14（ubuntu-24.04 與 windows）通過。
- Docker 與 GHCR workflow 只在 deploy/** 執行，所以 main 上沒有這兩項。
- 結果為達成。

2026-12-11：Live（mock）雲端安全與成本控制驗收，經專案開發者核准，沒有付費 API 呼叫。
- L1～L8 全部通過：未解鎖會被拒絕、解鎖後可執行、一次只能一個、重複請求被擋、UAT 寫入隔離、session 過期、每月上限、猜錯次數鎖定、沒有秘密外露。
- 密碼由專案開發者以 `set_access_password.ps1` 存成 secret，沒有經過 Claude。
- 驗收後 Live 恢復關閉，各項設定回到預設（revision 0000007）。
- 記錄了 3 個限制：mock 費用會記入帳本、Live 歷史對訪客可見、依 IP 鎖定。
- 結果為達成。

2026-12-11：依專案開發者要求，提出 Profile ＋ 六位數 PIN 存取模型（`deploy/azure/PROFILE-PIN-PLAN.zh-TW.md`），尚未實作。
- 發現目前 Live 歷史對所有訪客可見，也能用 `?live=<run_id>` 直接開啟。
- 合併到 main 的動作被專案開發者中斷，尚未合併；中斷前只執行了唯讀的 git 指令。
- 結果為未驗證（提案階段）。

2026-12-11：依專案開發者指示，取消 Profile ＋ PIN。
- 撤回：本機 commit f5178cc 已用 git revert 撤回（315ff3e）。這個版本從未推送或部署，所以沒有影響任何資料。
- 改為 V1.0.2：只把 Live 操作者名稱從所有前端輸出中移除，後端的 status.json 與 audit 仍保留名稱。
- 測試：533 個全部通過；核心不變；本機驗收達成。
- 雲端：經專案開發者核准推送並部署，結果見後續紀錄。
- 紀錄檔：deploy/azure/V1.0.2-ACCEPTANCE.zh-TW.md。

2026-12-11：V1.0.2 部署到 Azure（revision 0000008，image 0600a2a43f25），經專案開發者核准。
- 雲端以訪客身分開啟 Live 執行：看得到結果，看不到操作者名稱（畫面文字與 HTML 都沒有）。
- 後端 status.json 仍保留 operator。
- Live 維持關閉。
- 結果為達成。

2026-12-11：V1.0.2 合併到 main 並打 tag，經專案開發者核准。
- 先確認 f6bc958 的 4 個 workflow（GHCR #9、Docker acceptance #11、CI #21、Workbench CI #19）都通過；0600a2a 的 4 個 workflow 也都通過。
- 以 --no-ff 合併，main = 499fa8d。tag s3-workbench-v1.0.2 指向 499fa8d。
- 合併後，app freeze f025897932ec 與核心 382dd147 的檢查都通過。
- 結果為達成。main 的 CI 結果另外記錄。

2026-12-11：main（499fa8d）的 CI：CI #23 通過，Workbench CI #21 通過。結果為達成。

2026-12-11：在雲端開啟真正的 Live engine，並跑 ORCL 驗收，經專案開發者核准。
- 結果：Succeeded，68 秒，0 次模型呼叫，USD 0。ORCL 沒有觸發調查問題，所以 OpenAI 呼叫路徑尚未實際驗證。
- log 中沒有 key。Live 維持開啟（revision 0000010）。
- 結果為部分達成（SEC 讀取與執行流程達成；OpenAI 呼叫未驗證）。

2026-12-11：MSFT 真實 Live 驗收失敗。
- 原因：OpenAI 回傳 403「Country, region, or territory not supported」；East Asia（香港）不在 OpenAI 支援地區內。
- 費用：結算 USD 0；有 USD 0.0017 標示為 reserved in flight。
- 結果為未達成。需要專案開發者決定是否遷移到支援的地區。

2026-12-11：搬遷到 Japan East，並完成 MSFT 真實 Live 驗收，經專案開發者核准。
- 訂閱只能有 1 個 environment，所以先刪除 East Asia 的 app 和 environment；/data 已完整複製（59 個檔案）。
- 處理了 3 個問題：CLI 刪除逾時、configure 腳本變數名稱大小寫衝突、首個 revision 啟動失敗。
- MSFT：Succeeded，10 次模型呼叫，USD 0.0106，log 中沒有 403、key 或 hash。
- 新網址是 icystone-9425405e.japaneast。Live 為開啟狀態。
- 結果為達成。East Asia 的 storage 和 Log Analytics 尚未刪除。

2026-12-11：依專案開發者指示，合併到 main，並保留 East Asia 資源。
- 把 Japan East 部署腳本與真實 Live 驗收紀錄以 --no-ff 合併到 main，main = b1daeb4。合併後 app freeze f025897932ec 與核心 382dd147 的檢查都通過。程式碼沒有變更，所以沒有新增 tag。
- 依專案開發者決定，East Asia 的 rg-s3-workbench（sts3wbpgo9ih 原始 /data 備份、law-s3-workbench）保留兩週，到 2026-12-25 再請專案開發者決定是否刪除。

2026-12-11：main（b1daeb4）的 CI：CI #29 通過，Workbench CI #27 通過。結果為達成。
