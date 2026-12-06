# 專案檔案導覽

這份文件是給剛開始閱讀本專案的人使用的。你不需要一次看懂所有檔案；每次開發新功能時，
再理解當下需要修改的部分即可。

## 目前先記住三件事

1. `README` 說明這個專案要解決什麼問題。
2. `src` 放真正執行的 Python 程式。
3. `tests` 用來確認程式的行為符合預期。

## 資料夾結構

```text
financial-analysis-agent/
│
├─ .github/
│  └─ workflows/
│     └─ ci.yml
│
├─ docs/
│  ├─ requirements.md
│  ├─ architecture.md
│  ├─ ai-assisted-development-log.md
│  ├─ governance.md
│  └─ roadmap.md
│
├─ src/
│  └─ financial_analysis_agent/
│     ├─ __init__.py
│     ├─ service.py
│     ├─ domain/
│     │  ├─ __init__.py
│     │  └─ models.py
│     └─ tools/
│        ├─ __init__.py
│        └─ base.py
│
├─ tests/
│  ├─ test_models.py
│  └─ test_service.py
│
├─ .env.example
├─ .gitignore
├─ pyproject.toml
├─ README.md
├─ README.zh-TW.md
└─ PROJECT_GUIDE.zh-TW.md
```

本機還會看到 `.git`、`.venv`、`.pytest_cache` 和 `.ruff_cache`。它們是 Git、Python
虛擬環境或檢查工具自動產生的資料，不需要逐一閱讀，也不會上傳到 GitHub。

## 最重要的檔案

### `README.md`

英文版專案首頁。未來別人在 GitHub 第一次看到專案時，通常會先讀這份文件。

目前需要知道：專案目標、MVP 範圍，以及如何安裝和執行測試。

### `README.zh-TW.md`

繁體中文版專案說明，方便你理解英文 README 的內容。

### `docs/roadmap.md`

開發順序。它把大型目標拆成比較小的里程碑，避免一次加入財報匯入、RAG、LangGraph、
Streamlit 和 Azure 等所有功能。

業務問題與人機分工已有初步規劃；目前正在整合財務篩檢結果、計算依據與 Agent Tool 接口。
Agent 尚未實作，後續開發按 `docs/roadmap.md` 中的章節逐步推進。

### `src/financial_analysis_agent/domain/models.py`

定義系統中資料的固定格式。目前包含：

- `AnalysisRequest`：使用者想分析哪家公司、哪個檔案及哪種分析。
- `Evidence`：分析結果所依據的來源位置。
- `AnalysisResult`：分析完成後的摘要、指標、證據及警告。

可以把它想成填寫資料時使用的表格格式。現在不需要熟悉 `dataclass` 的所有語法，
只要知道這個檔案負責規定資料應該包含哪些欄位。

### `src/financial_analysis_agent/tools/base.py`

定義財務分析 Tool 應遵守的共同介面。未來不論是差異分析或盈餘品質分析，都會接收
`AnalysisRequest`，並回傳 `AnalysisResult`。

目前的 `PendingAnalysisTool` 故意沒有分析功能。呼叫它時會出現清楚的
`NotImplementedError`，提醒我們真正的 Tool 尚未開始實作。

### `src/financial_analysis_agent/service.py`

負責把分析要求交給 Tool，再把 Tool 的結果傳回去。它目前沒有計算財務數字。

```text
AnalysisRequest
       ↓
AnalysisService
       ↓
AnalysisTool
       ↓
AnalysisResult
```

未來 Streamlit 或 API 不需要知道 Tool 內部怎麼計算，只要透過 Service 使用它。

### `tests/test_models.py`

測試資料格式的基本規則，例如公司識別碼不能是空白。它是在檢查資料能不能安全地進入系統，
不是在測試財務分析。

### `tests/test_service.py`

確認 Service 會正確呼叫 Tool，也確認尚未完成的 Tool 不會假裝產生分析結果。

## Pydantic 在專案中的用途

Pydantic 是 Python 的資料驗證套件。專案用它描述 LLM 回傳的資料格式，讓後續程式能以一致的欄位讀取調查計畫與證據回答。

### 一、調查計畫的格式

`src/financial_analysis_agent/agent/planner.py` 中，`InvestigationItem` 定義每個調查事項的 `question`、`signal_names` 和 `reason`。`InvestigationPlan` 將事項放進 `items` 清單，並以 `Field(max_length=3)` 限制最多三題。空清單可表示本次沒有提出調查事項。

例如：

```python
from pydantic import BaseModel, Field


class InvestigationItem(BaseModel):
    question: str = Field(min_length=1)
    signal_names: list[str] = Field(min_length=1)
    reason: str = Field(min_length=1)
```

`BaseModel` 提供資料驗證的方法；`Field(min_length=1)` 要求字串至少有一個字元，或清單至少有一個元素。若資料不符合格式，Pydantic 會回報 `ValidationError`。

### 二、證據回答的格式

`src/financial_analysis_agent/agent/evidence.py` 的 `EvidenceClaim` 描述單項主張，包括 `kind`、`claim` 和 `evidence_ids`。`kind` 使用 `Literal["reported", "estimate"]` 限定為已揭露事項或估計。上層 `EvidenceAnswer` 包含 `claims` 與 `open_questions` 清單。

### 三、常見操作

- `InvestigationPlan.model_validate(raw)`：依照定義檢查輸入資料，通過後取得 Pydantic 物件。
- `plan.items`：讀取物件中的調查事項。
- `plan.model_dump()`：將物件轉成 Python 字典，方便存入 State。
- 模型使用結構化輸出時，可將 `InvestigationPlan` 或 `EvidenceAnswer` 作為回傳格式。仍需處理模型解析失敗的情況。

### 四、驗證範圍

Pydantic 檢查資料欄位、型別和宣告的限制。Planner 的 `validate_plan()` 另外核對訊號名稱是否出現在本次輸入。證據流程的 `check_citation_ids()` 核對引用 ID 是否在這次找回的段落中。財報原文是否支持模型的說法，仍需人工覆核及 Evaluation。

目前專案的 `pyproject.toml` 沒有直接列出 `pydantic`，開發環境透過其他依賴取得；若後續作為正式執行依賴，應在套件設定中明確宣告並驗證版本相容性。

## 設定與自動化檔案

### `pyproject.toml`

Python 專案的設定中心，記錄：

- 專案名稱與 Python 版本；
- 需要安裝的套件；
- pytest 測試設定；
- Ruff 程式檢查設定；
- Python 套件要從哪個資料夾建立。

現在不需要背語法。未來第一次增加正式套件時，再回來學習如何修改它。

### `.gitignore`

告訴 Git 哪些本機檔案不應上傳，例如 `.venv`、快取、測試報告及含有密鑰的 `.env`。

### `.env.example`

環境變數範例。未來需要 API Key 或 Azure 設定時，專案開發者會將它複製成 `.env`，再填入
自己的資料。`.env.example` 只能放欄位名稱與安全範例，不能放真實密鑰。

### `.github/workflows/ci.yml`

當程式上傳到 GitHub 時，自動建立 Python 環境、安裝專案、執行 Ruff 及測試。
這可以避免只有自己的電腦能正常執行。

## 規劃文件

### `docs/requirements.md`

說明目標使用者、MVP 要做什麼、不做什麼，以及完成時如何驗收。

### `docs/architecture.md`

說明資料如何流過系統，以及 domain、tools、service 和未來元件各自負責什麼。

### `docs/ai-assisted-development-log.md`

記錄哪些工作由 AI 協助完成、哪些決策由你負責，以及成果如何被測試或人工核對。後續簡報對 AI 協作的
說明必須與這份紀錄一致，避免隱藏 AI 使用或誇大自己與 AI 的貢獻。

### `docs/governance.md`

記錄錯誤計算、AI 幻覺、資料外洩、來源不明及過度自動化等風險，以及預計使用的控制方式。
它是工程上的風險提醒，不是法律或監理意見。

## 現在需要理解到什麼程度？

| 項目 | 現在需要理解的程度 |
|---|---|
| README | 知道專案目標與 MVP 範圍 |
| `src` | 知道真正的 Python 程式放在這裡 |
| `tests` | 知道測試會檢查程式是否符合預期 |
| `models.py` | 知道它定義資料格式，不必背語法 |
| `tools/base.py` | 知道真正的財務功能之後會放在 Tool |
| `service.py` | 知道它負責把要求交給 Tool |
| `pyproject.toml` | 知道它管理 Python 專案與套件即可 |
| GitHub Actions | 暫時知道它會自動執行檢查即可 |
| LangGraph、RAG、Azure | 現階段完全不需要學 |

## 下一步閱讀順序

目前建議依序查看：

1. `docs/roadmap.md` 的章節規劃與目前進度；
2. 當前的英文 Notebook，以及它使用的正式函式；
3. Starbucks golden case 的輸入、預期結果與來源；
4. 確認 Tool 的輸出、例外及待驗證限制；
5. 進入 Agent 時，先討論業務、架構、商業價值和風險，再安排分批實作與驗證。

既有財務功能已開始實作；Agent、文件檢索及 UI 仍待規劃與開發。

## Notebook 原型與驗證慣例

後續凡是需要逐步說明、人工核對或協助理解的程式，都優先建立英文 `.ipynb` Notebook。

Notebook 負責：

- 說明這一步要解決的問題；
- 顯示可以修改的輸入；
- 分格執行程式；
- 在程式格下方呈現中間結果；
- 解釋重要欄位、公式、例外情況與來源；
- 讓專案開發者親自修改及觀察結果。

正式且可重複使用的程式仍放在 `src/financial_analysis_agent`。Notebook 會呼叫這些正式程式，
而不是在 Notebook 中複製另一套核心邏輯。如此既能保留清楚的原型驗證流程，也能讓測試、Agent 與未來 UI
共用同一份正式程式。

Notebook 的可見內容以英文撰寫；對話中的概念說明與補充說明可使用繁體中文。

安排實作任務前先說明會用到的既有程式：包含誰撰寫、用途、必要輸入、實際回傳格式、重要字典欄位、
缺漏與錯誤行為，以及正式程式的檔案位置。提供小型範例或檢視輸出的方式，不假設專案開發者知道 AI 寫過的細節；
這些說明不應直接代寫專案開發者需要親自實作的核心步驟。

## 批次開發與審查原則

後續規劃任務時，先判斷多個項目是否共用相同資料、公式型態、例外處理與測試方式。若共用脈絡，
優先放在同一批 Notebook 原型實作中，由專案開發者一次完成，再由 AI 一次進行程式審查、整理 `.py`、補充正式測試
及更新紀錄。這能減少重複讀檔、背景說明、環境設定與來回訊息。

建議批次大小通常為 2 至 4 個相關項目。例如：

- 獲利能力：營收成長率、營業利益率、淨利率；
- 現金轉換：營業現金流／淨利、淨利－營業現金流；
- 營運資金：應收帳款／營收、存貨／營收；
- 償債能力：流動比率、利息保障倍數、營業現金流／有息債務。

若任務風險較高、前後依賴尚未驗證、錯誤難以定位，或需要先確認一項結果才能決定下一步，則縮小批次，
避免一次引入過多變因。Agent、RAG 與 LangGraph 階段也沿用此判斷方式，而非固定一次只做一項或一次做完全部。

## Agent 階段的分階段開發

Agent 原型、文件證據、Evaluation 與 UI 各是獨立章節，不是一章只用一份 Notebook。依概念、風險及
實作進度拆成多份英文 Notebook；編號不預設固定，正式程式依需要整理為 `.py`。

每章在實作前一起討論業務流程、使用者與責任、商業價值及衡量方式、架構選擇、資料與安全風險；
涉及金融業時查核適用的最新官方來源及專案開發者指定的金管會 AI 指引，引用確切頁碼，分清指引原文、
法律／監理要求、專案工程建議與尚未驗證的假設。指引不能單獨證明合規。

每個主要階段整理兩張面試及開發用投影片，整頁內容由專案開發者確認後，再保存 Canva Prompt；實際
AI 協作與人工撰寫、決策及驗證如實記錄在 `docs/ai-assisted-development-log.md`。
