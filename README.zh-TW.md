# FINAI

**AI 財務盡職調查工作台（AI-Powered Financial Due Diligence Workbench）**

財務分析的核心挑戰，在於如何從大量繁複的財務數據與文字揭露中，有效率地提取具有決策價值的洞察。

FINAI 旨在協助分析師完成初步財務分析與盡職調查。它透過標準化的財務篩選規則，識別盈餘品質、獲利能力、現金流、流動性及償債能力等值得關注的財務訊號，並從企業年度申報文件（10-K）中檢索與評估管理階層的相關說明，建立財務數據與文字揭露之間的關聯。當申報文件無法充分支持某項解釋時，系統會明確標示資訊缺口，而不是自行推論補寫。

系統結合確定性財務計算、檢索增強生成（RAG）、受控的 LLM 工作流程與人工覆核機制，將複雜的財務資訊轉化為具有證據基礎、可追溯的調查發現，旨在提升分析效率與一致性，讓分析師更專注於關鍵財務議題與專業判斷。

[![Workbench CI](https://github.com/howardyucheng-lab/financial-analysis-agent/actions/workflows/app-ci.yml/badge.svg?branch=main)](https://github.com/howardyucheng-lab/financial-analysis-agent/actions/workflows/app-ci.yml)
[![CI](https://github.com/howardyucheng-lab/financial-analysis-agent/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/howardyucheng-lab/financial-analysis-agent/actions/workflows/ci.yml)
![Python 3.13](https://img.shields.io/badge/Python-3.13-3776AB)
![LangGraph](https://img.shields.io/badge/LangGraph-1.2-1C3C3C)
![Streamlit](https://img.shields.io/badge/Streamlit-1.45-FF4B4B)
![Azure Container Apps](https://img.shields.io/badge/Azure-Container%20Apps-0078D4)

**[線上 Demo](https://s3-workbench.icystone-9425405e.japaneast.azurecontainerapps.io/)** · [架構](docs/architecture.md) · [評估](docs/S3-simplified-mvp/mvp-v1-deliverables/01-FINAL-SCORECARD.zh-TW.md) · [文件索引](docs/README.md) · [English](README.md)

> **部署狀態：** 在 Azure Container Apps（Japan East）上運行，內部版本為 S3 Workbench V1.0.2。FINAI 是作品集 MVP，不是正式的銀行或合規系統，也不提供投資建議。

<p align="center">
  <img src="docs/S3-simplified-mvp/productization/screenshots/finai-v1.0.3/00-hero-investigation-MDLZ-Q_OPI_001-annotated.png" alt="FINAI Investigation 畫面：Mondelez 營業利益的已驗證數字、已授權證據與資訊缺口" width="760">
  <br><sub>Mondelez（MDLZ）Investigation 畫面，營業利益 FY2024 → FY2025。<a href="docs/S3-simplified-mvp/productization/screenshots/finai-v1.0.3/02-investigation-MDLZ-Q_OPI_001-annotated.png">完整頁面</a> · <a href="docs/S3-simplified-mvp/productization/screenshots/finai-v1.0.3/00-hero-investigation-MDLZ-Q_OPI_001.png">無標註版</a></sub>
</p>

① 固定的篩選規則標出「營收與獲利背離」，並連到來源數據。
② 營業利益的數字與變動由 Python 計算。
③ 唯一通過授權的管理層說明，附來源連結。
④ 系統直接寫明資訊缺口，而不是自行補寫。
⑤ 結果是「Partially answered（部分回答）」，等待分析師覆核。

<sub>外框顏色：<b>藍</b>＝確定性處理 · <b>橘</b>＝檢索／LLM · <b>灰虛線</b>＝資訊缺口 · <b>綠</b>＝人工。截圖中的標註文字為英文。</sub>

### 專案重點

| 重點 | 依據 |
| --- | --- |
| **13** 個規則式財務篩選訊號 | 目前版本 |
| 預期的 58 個財務數值取得 **54** 個，54 個全部正確 | 歷史評估，5 家公司，較早的 runtime |
| **533** 個離線軟體測試通過 | 目前版本驗證（V1.0.2） |
| 人在迴路（human-in-the-loop）的調查覆核與報告核准 | 目前版本 |
| 部署在 Azure Container Apps 上線運行 | 目前版本 |

歷史評估與目前版本驗證衡量的是不同的東西，兩者都不是系統的整體準確率（[詳細說明](#7-評估與驗證)）。

---

## 1. 商業問題與價值主張

對年報做第一輪財務審閱，工作重複、耗時，而且難以稽核：

- **重複的資料工作。** 分析師要為每家公司、每個期間收集報表資料，重新計算毛利率、成長率和各項比率。
- **人工判斷異常。** 哪些變動夠異常、值得調查，取決於個人判斷，標準也不一致。
- **文件很長。** 管理層對某項變動的說明，可能出現在一份 100 頁 10-K 的任何地方：MD&A、部門討論或附註。
- **口徑不一致。** 文字說明經常講的是某個部門、調整後（non-GAAP）數字或不同期間，而不是正在審閱的合併報表指標。
- **無法追溯的 AI 摘要。** 沒有來源、只是讀起來通順的一般性摘要，在盡職調查中無法依賴。
- **責任歸屬。** 結論必須由分析師負責，而不是工具。

### FINAI 如何改變工作流程

| 傳統財務調查 | FINAI 輔助的調查 |
| --- | --- |
| 人工收集財務報表資料 | 自動擷取 SEC 申報文件與 XBRL 資料 |
| 重新計算財務比率與期間變動 | 確定性財務篩選 |
| 人工找出財務異常 | 規則式財務訊號偵測 |
| 判斷哪些財務變動需要調查 | 由訊號驅動的調查問題 |
| 翻閱冗長的年報與揭露 | 針對性的證據檢索 |
| 將管理層說明與財務數字交叉比對 | 結構化的證據評估與授權檢查 |
| 撰寫並覆核調查發現 | 可追溯的調查發現，經人工覆核與核准 |

### 預期的商業效益

- **作業效率：** 減少重複的資料收集、計算與文件搜尋，讓分析師專注於調查與判斷。
- **分析一致性：** 每家公司都套用相同的篩選規則、調查問題與證據評估步驟。
- **證據可追溯：** 每個數字和每段已授權的說明都連回 SEC 申報文件的來源，覆核者可以檢查每項發現的依據。
- **AI 風險管理：** 確定性計算、證據授權、明確的「證據不足」狀態以及範本式報告，限制了沒有依據的說明。
- **人工問責：** 由分析師覆核證據、處理未解問題並核准調查發現。

這些效益是從系統設計推論而來，**尚未**經過衡量。商業效率（分析師時間、生產力、投資報酬率）尚未進行量化評估。

## 2. 目標使用者與適用範圍

**預期使用者**
- 進行初步財務盡職調查的信用分析師
- 進行初步財務調查的股票分析師
- 財務盡職調查與審閱團隊
- 需要結構化調查路徑的資淺分析師

**適用範圍。** FINAI 支援對美國上市公司年度 10-K 申報做第一輪財務篩選和以證據為基礎的調查，比較最近兩個會計年度。

它**不能**取代完整的財務盡職調查、授信核准、投資決策、會計判斷或專業審閱。

## 3. 產品 Demo 與財務調查範例

**線上 Demo：** https://s3-workbench.icystone-9425405e.japaneast.azurecontainerapps.io/

| 模式 | 存取方式 | 可以做什麼 |
| --- | --- | --- |
| **Cached Demo** | 公開 | 瀏覽已存分析。選單列出 MSFT、NVDA、MDLZ，以及 SHW、VZ 的原始 held-out 結果；勾選 **Archived** 後才會出現開發用與重跑結果（UNP、ORCL、SHW、VZ）。不會呼叫模型。 |
| **Live Analysis** | 共用密碼 | 針對某個 ticker 開始新的分析，有支出上限。過去的 Live 執行紀錄所有人都看得到，但不顯示操作者名稱。 |

應用在閒置時會縮減到零個容器，所以一段時間沒人使用後，第一次請求可能需要約一分鐘來啟動容器。

### 使用流程

| 步驟 | 頁面 | 用途 |
| --- | --- | --- |
| 1 | **Overview** | 申報文件、關鍵數字和 13 個篩選訊號，顯示哪些被標記以及原因。 |
| 2 | **Investigation** | 每個問題的觸發訊號、已驗證數字、已授權證據、候選段落和已記錄的資訊缺口。**Evidence Decision Trace** 分頁依據已存的執行紀錄，顯示每個檢索、LLM 和 Python 階段。 |
| 3 | **Review Center** | 分析師對每個問題的決定（Approve、Reject、Further Investigation Required）、備註、報告核准關卡和稽核紀錄。 |
| 4 | **Reports** | AI 結果與人工核准並列，可下載 Markdown、JSON 和覆核資料包。 |

#### Evidence Decision Trace：一個答案是怎麼得出的

<p align="center">
  <img src="docs/S3-simplified-mvp/productization/screenshots/finai-v1.0.3/03-trace-MDLZ-Q_OPI_001-annotated.png" alt="MDLZ 營業利益問題的 Evidence Decision Trace" width="760">
</p>

① 六個階段，全部讀自已存的執行紀錄，不推論也不生成理由。② LLM 初步判斷（MINI）認為證據只有部分支持。③ 因為某個候選來源的會計口徑未知，Python 路由把問題交給第二層覆核。④ 第二層 LLM 覆核（SOL）發現多數段落只陳述了下滑，並沒有解釋原因。⑤ Python 授權檢查剩下那段的口徑。⑥ 最終決定：R2 部分支持。⑦ 每個段落在各階段的判定。

#### 其他頁面（點擊放大）

<table>
  <tr>
    <th width="33%">Overview</th>
    <th width="33%">Review Center</th>
    <th width="33%">Reports</th>
  </tr>
  <tr valign="top">
    <td><a href="docs/S3-simplified-mvp/productization/screenshots/finai-v1.0.3/01-overview-MDLZ-da2f8ed9-annotated.png"><img src="docs/S3-simplified-mvp/productization/screenshots/finai-v1.0.3/01-overview-MDLZ-da2f8ed9-annotated.png" alt="Overview 頁面" width="260"></a></td>
    <td><a href="docs/S3-simplified-mvp/productization/screenshots/finai-v1.0.3/10-review-center-approved-annotated.png"><img src="docs/S3-simplified-mvp/productization/screenshots/finai-v1.0.3/10-review-center-approved-annotated.png" alt="Review Center 頁面" width="260"></a></td>
    <td><a href="docs/S3-simplified-mvp/productization/screenshots/finai-v1.0.3/11-reports-approved-annotated.png"><img src="docs/S3-simplified-mvp/productization/screenshots/finai-v1.0.3/11-reports-approved-annotated.png" alt="Reports 頁面" width="260"></a></td>
  </tr>
  <tr valign="top">
    <td><sub>MDLZ：13 個訊號中有 4 個被標記。<br>① 關鍵數字，各自連到 iXBRL 資料<br>② 執行狀態、模型成本與 AI 回答狀態<br>③ 13 個訊號的規則、觀察值與結果</sub></td>
    <td><sub>核准後的 ORCL demo。<br>① 每個問題一個決定<br>② AI 結果唯讀顯示<br>③ 決定表單；Reject 必須填寫備註<br>④ 報告核准關卡<br>⑤ 可偵測竄改的稽核紀錄</sub></td>
    <td><sub>核准後的 ORCL demo。<br>① AI 分析結果<br>② 人工核准<br>③ Markdown、JSON 與覆核資料包下載<br>④ 所有已存的執行紀錄，包括原始的 held-out 結果</sub></td>
  </tr>
</table>

<sub>外框顏色：<b>藍</b>＝確定性處理 · <b>橘</b>＝檢索／LLM · <b>灰虛線</b>＝資訊缺口 · <b>綠</b>＝人工。截圖於 2026-12-11 從 FINAI 品牌介面（app V1.0.3）在本機以 Cached Demo 拍攝，沒有呼叫模型。外框與標籤是在截圖用的瀏覽器中加上的，不是 app 的一部分。「Analyst A」是自行輸入的測試覆核者名稱。無標註的版本放在<a href="docs/S3-simplified-mvp/productization/screenshots/finai-v1.0.3/">同一個資料夾</a>。</sub>

### 範例：Mondelez International（MDLZ），FY2024 → FY2025

範例取自已快取的開發執行 `MDLZ-da2f8ed9`，問題 `Q_OPI_001`，記錄的結果原樣呈現。

| 階段 | 結果 |
| --- | --- |
| **1. 偵測到訊號** | *營收與獲利背離*：營收成長 5.8%（USD 36,441M → 38,537M），營業利益與淨利卻下降。 |
| **2. 已驗證數字** | 營業利益從 USD 6,345M 降到 USD 3,548M，變動 **USD −2,797M（−44.1%）**。營業利益率從 17.4% 降到 9.2%。每個數值都連到 10-K 中的 iXBRL 資料。 |
| **3. 調查問題** | 「管理層如何說明本期營業利益的變動？」要求：R1 驗證兩期數字；R2 找出管理層對*合併*營業利益變動的說明，並區分只屬於個別部門的因素。 |
| **4. 檢索到的揭露** | 檢索到 17 個段落，包括 MD&A 的 *Consolidated Results of Operations* 一節。 |
| **5. 授權結果** | R1 **支持**。R2 **部分支持**：授權了一個段落，說明匯率相關項目使營業利益*增加*了 USD 94M。LLM 初步判斷認為另外兩段 MD&A 段落也支持，但 Python 路由把問題交給第二層 LLM 覆核（SOL），SOL 認為這兩段只陳述了下滑，沒有解釋原因。 |
| **6. 剩餘缺口** | 這 USD 94M 是**抵銷因素**，是抵消下滑的正向貢獻，不是下滑的原因。已授權的證據無法說明 USD 2,797M 減少的主要原因。 |
| **7. 分析師覆核** | 另外三段關於下滑的 MD&A 段落（例如原料成本和按市價計值的影響）會標示為*候選證據，未授權*，各階段的判斷可在 Evidence Decision Trace 中查看。由分析師決定這些段落是否足以支持結論。 |

**為什麼是「部分回答」，而不是完整答案。** 這些候選段落確實在討論下滑，但第二層覆核不認為它們是管理層對合併數字變動的說明，因此沒有送進授權步驟。FINAI 因此不會用它們寫出一個聽起來完整的解釋，而是呈現已驗證的數字、唯一已授權的事實，以及明確的資訊缺口。分析師可以清楚看到哪些有依據、哪些仍待確認。

## 4. 核心功能

| 功能 | 說明 | 處理方式 |
| --- | --- | --- |
| 財務資料擷取 | SEC EDGAR 10-K 申報文件與 XBRL company facts，附會計期間資訊 | 確定性 |
| 財務篩選 | 13 個訊號，涵蓋獲利能力、營收與獲利背離、現金轉換、營運資金、流動性和利息保障倍數。每個訊號的結果是*標記*、*未標記*或*無法計算* | 確定性 |
| 問題選擇 | 被標記的訊號對應到固定題庫中的問題 | 確定性 |
| 證據檢索 | 以 embedding 為申報文件段落排序 | 檢索 |
| 證據評估 | 逐項要求判斷：*支持*、*部分支持*或*不支持* | LLM |
| 證據授權 | 段落進入報告前，先檢查引用 ID、財務口徑、會計基礎與指標 | 對 LLM 輸出做確定性檢查 |
| 最終回答與報告 | 有已授權的說明時，LLM 只根據已授權證據撰寫簡短主張，並檢查引用 ID。接著以固定範本，把已驗證數字和這些主張組成直接回答與報告 | 受限的 LLM，接著確定性處理 |
| 人工覆核 | 逐題決定、備註、報告核准關卡與稽核紀錄 | 人工 |
| 受控的 Live 分析 | 以密碼控管的執行，有支出上限，一次只跑一個 | 營運控管 |

**13 個篩選訊號。** 每個訊號都由 Python 根據目標年度與前一年度的已驗證數字計算：

- **獲利能力：** 營業利益率惡化（≤ −2.0 pp）；淨利率惡化（≤ −2.0 pp）；營收與獲利背離（營收成長，但營業利益或淨利下降）。
- **現金流：** 現金轉換偏弱（營業現金流 / 淨利 < 0.80x）；現金轉換惡化（≤ −0.25x）；淨利與營業現金流背離（淨利成長，但營業現金流下降）。
- **營運資金：** 應收帳款成長快於營收（成長率差距 ≥ 10 pp）；存貨成長快於營收（成長率差距 ≥ 10 pp）。
- **流動性：** 流動比率偏低（< 1.00x）；流動比率惡化（≤ −0.15x）。
- **償債能力：** 利息保障倍數偏低（< 3.00x）；利息保障倍數惡化（相對變動 ≤ −25%）；現金流量對債務比率惡化（相對變動 ≤ −20%）。

門檻是 MVP 固定的篩選規則，不是產業基準。公式、15 個調查問題以及訊號與問題的對應，請見 [訊號與問題對照表](docs/signals-and-questions.md)（英文）。

## 5. 系統架構

分析引擎是一個 LangGraph 應用，由兩個 graph 組成：**Company Graph** 每家公司執行一次；**Question Subgraph** 對每個選出的問題執行一次，逐題依序進行。藍色節點是確定性的 Python，橘色節點會呼叫模型，綠色是人工。節點名稱沿用程式中的實際名稱。

### 5.1 Company Graph

```mermaid
flowchart TB
    ACQ[sec_acquisition<br/>10-K + XBRL] --> VAL[financial_validation<br/>已驗證數字]
    VAL --> SCR[signal_screening<br/>13 個訊號]
    SCR --> SEL(question_selection)
    SEL -->|有選出問題| IDX[document_index_preparation<br/>段落 + embedding]
    SEL -->|沒有訊號被標記：<br/>不呼叫模型| REP[report_composer]
    IDX --> QS[[Question Subgraph]]
    QS --> COL(result_collection)
    COL -->|下一題| QS
    COL -->|全部完成| REP
    REP --> HR([工作台中的<br/>人工覆核])

    classDef det fill:#E8F1FB,stroke:#0B5CAD,color:#0B2545
    classDef ai fill:#FFF4E0,stroke:#B26B00,color:#4A2C00
    classDef human fill:#E7F6EC,stroke:#1E7B3A,color:#0F3D1D
    classDef store fill:#F3F4F6,stroke:#5F6B7A,color:#1F2937
    class ACQ,VAL,SCR,SEL,COL,REP det
    class IDX,QS ai
    class HR human
```

### 5.2 Question Subgraph

```mermaid
flowchart TB
    R1[r1<br/>驗證數字] --> RET[retrieval<br/>前 15 個段落]
    RET --> SET(review_setup)
    SET -->|只需驗證數字的問題| REG
    SET --> MINI[mini<br/>LLM 評估]
    MINI -->|標記到風險| SOL[sol<br/>LLM 第二層覆核]
    MINI -->|沒有風險| AUTH
    SOL --> AUTH[authorization<br/>Python 檢查]
    AUTH --> REG[registry<br/>狀態 + 缺口]
    REG --> GATE(有已授權的<br/>說明？)
    GATE -->|有| FIN[final_answer<br/>LLM 只根據已授權證據<br/>撰寫主張]
    GATE -->|沒有| RES[question_result]
    FIN --> RES

    classDef det fill:#E8F1FB,stroke:#0B5CAD,color:#0B2545
    classDef ai fill:#FFF4E0,stroke:#B26B00,color:#4A2C00
    classDef human fill:#E7F6EC,stroke:#1E7B3A,color:#0F3D1D
    classDef store fill:#F3F4F6,stroke:#5F6B7A,color:#1F2937
    class R1,SET,AUTH,REG,GATE,RES det
    class RET,MINI,SOL,FIN ai
```

- **什麼時候會走第二層覆核。** 只有 Python 路由標記到風險時才會執行 `sol`：候選來源的會計基礎與問題的指標衝突或無法判斷，或偵測到語意風險。否則問題會從 `mini` 直接進入 `authorization`。
- **簡化的部分。** `registry` 代表三個節點（`r2_registry`、`r3`、`registry_finalize`）。有一個現金流問題走不需要檢索的勾稽路徑，評估發生錯誤時會直接跳到 `registry`。這些沒有畫出來。
- 問題經過的每個節點都會被記錄，Investigation 頁面把它顯示為 **Evidence Decision Trace**。

### 5.3 資料流

```mermaid
flowchart TB
    subgraph SRC["SEC EDGAR"]
        XBRL[(Company Facts<br/>XBRL 數值)]
        TENK[(10-K 申報<br/>文字)]
    end

    subgraph ENG["分析引擎（版本凍結）"]
        FIG[已驗證數字<br/>+ 13 個訊號]
        PAS[段落<br/>附證據 ID]
        EV[已授權證據<br/>+ 資訊缺口]
        OUT[各題結果<br/>+ 報告]
    end

    OAI{{OpenAI API<br/>embedding · gpt-5.4-mini · gpt-6.2-sol}}

    subgraph DATA["執行時資料 · Azure Files 上的 /data"]
        RUNS[(runs/<br/>結果 · 單次成本記帳)]
        REV[(reviews.sqlite)]
        BUD[(budget.sqlite<br/>每日與每月上限)]
        AUD[(稽核 JSONL<br/>雜湊鏈)]
    end

    DEMO[(Cached Demo<br/>隨 image 發布，唯讀)]
    UI[工作台]
    AN([分析師])

    XBRL --> FIG
    TENK --> PAS
    FIG -->|問題 + 數字| OAI
    PAS -->|段落文字| OAI
    OAI -->|排序、判斷、主張| EV
    FIG --> EV
    EV --> OUT --> RUNS
    RUNS --> UI
    DEMO --> UI
    UI <--> AN
    UI --> REV
    UI --> AUD
    UI -->|Live 執行上限| BUD

    classDef det fill:#E8F1FB,stroke:#0B5CAD,color:#0B2545
    classDef ai fill:#FFF4E0,stroke:#B26B00,color:#4A2C00
    classDef human fill:#E7F6EC,stroke:#1E7B3A,color:#0F3D1D
    classDef store fill:#F3F4F6,stroke:#5F6B7A,color:#1F2937
    class FIG,PAS,EV,OUT,UI det
    class OAI ai
    class AN human
    class XBRL,TENK,RUNS,REV,BUD,AUD,DEMO store
```

- **送到 OpenAI 的資料：** 申報文件段落、問題，以及作為背景的已驗證數字。覆核者名稱、覆核決定和密碼都不會送出。
- **數字從不來自模型。** 數字由 Python 根據 XBRL 數值計算，模型只會收到它們作為背景資訊。
- **工作台的兩種資料來源：** Cached Demo 的結果隨 image 發布，是唯讀的；Live 執行的結果寫入 `/data/runs`。工作台用同樣的方式讀取兩者。
- **引擎與應用分離。** 引擎的版本是凍結的，並在 CI 中檢查指紋。工作台負責顯示結果、記錄覆核和啟動 Live 執行，但不會改變計算或授權決定。

元件路徑、runtime 版本與設計沿革：[docs/architecture.md](docs/architecture.md)。

## 6. 關鍵設計決策

| 決策 | 原因 | 對應的商業需求或風險 |
| --- | --- | --- |
| **確定性財務計算** | 所有衍生的財務指標都由 Python 根據申報的 XBRL 數值確定性地計算，從不交給 LLM。 | 可重現性；數字幻覺 |
| **訊號驅動的問題選擇** | 只有被標記的訊號才會變成問題，讓調查保持聚焦。沒有任何訊號被標記的公司不需要呼叫模型；ORCL 的雲端執行呼叫次數為 0。 | 調查範圍；模型成本 |
| **LangGraph 編排** | 公司層級與問題層級的工作以不同的 graph 執行，狀態明確，因此每個階段都能追溯（[Evidence Decision Trace](docs/S3-simplified-mvp/productization/screenshots/finai-v1.0.3/03-trace-MDLZ-Q_OPI_001-annotated.png)）。 | 流程可稽核 |
| **檢索增強生成（RAG）** | 模型只判斷從申報文件本身檢索出的段落，不依賴一般知識。 | 以原始資料為依據 |
| **逐項要求的證據判斷** | 驗證數字（R1）與找出管理層說明（R2）分開處理。 | 區分「數字正確」與「原因已知」 |
| **證據授權** | 段落進入報告前，先由 Python 檢查模型的輸出。 | 沒有依據或引用錯誤的發現 |
| **會計口徑對齊** | 當段落講的是不同的口徑、會計基礎或指標時，規則式檢查可以撤回授權（例如淨利是否包含非控制權益）。 | 合併、部門與其他口徑之間的錯誤歸因 |
| **受限的回答、範本式報告** | 模型只能根據已授權證據撰寫說明句，並檢查其引用 ID。回答與報告以固定範本組成；無法追溯來源的主張不會放進報告。 | 沒有依據的敘述 |
| **明確標示證據不足** | 「證據不足」和「部分回答」是有效的結果，不是錯誤。 | 被迫或過度自信的結論 |
| **人在迴路的覆核** | 分析師對每個問題都記錄決定後，報告才能核准。 | 專業問責 |

FINAI 是決策輔助工具，不是自主運作的財務分析師。

## 7. 評估與驗證

### 7.1 財務資料品質（歷史評估）

5 家公司，各執行一次，由一位人工評分者評分（2026-12-09 經人工核准，未經獨立審閱）。Runtime 為 `da2f8ed9`（開發）與 `bb9bd377`（held-out 正式評估）。

| 指標 | 結果 | 意義 |
| --- | --- | --- |
| 已取得數值的正確率 | **54/54（100%）** | 系統取得的數值中，有多少是正確的 |
| 取得覆蓋率 | **54/58（93.1%）** | 評估預期的數值中，有多少被取得。缺少的 4 個是 SHW 兩個期間的營收與淨利 |
| 錯誤數值 | 0 | |

### 7.2 文字證據品質（歷史評估）

| 指標 | 開發集（MDLZ、UNP、ORCL） | Held-out（SHW、VZ） |
| --- | --- | --- |
| 文字回答覆蓋率（完整＋部分） | **5/5**（3 個完整） | **0/4** |
| 錯誤授權的說明 | 0 | **1**（會計基礎不一致） |
| 引用有效性 | 7/7 | — |
| 有來源支持的原子主張 | 29/29 | — |

- Held-out 結果保留原始評分，沒有修改。
- 會計基礎的錯誤之後已修正。修正後重跑 VZ，錯誤授權為 0，但這次重跑是回歸測試案例，不是新的 held-out 結果。
- 目前部署的引擎（`382dd147`）尚未在這個 benchmark 上重新做端到端評分。它相對於已評估 runtime 的變更，是以離線重播 138 筆已存歷史紀錄檢查，結果 0 筆改變（由開發者執行的檢查）。

### 7.3 軟體與部署品質（目前版本，V1.0.2）

| 檢查 | 結果 |
| --- | --- |
| 離線測試（引擎＋工作台） | **533 passed** |
| GitHub Actions | `CI`、`Workbench CI`（Linux＋Windows）、`Docker acceptance`、`Publish image to GHCR`：在發布 commit 上通過 |
| Docker 驗收 | 在 CI 中建置並檢查 image：健康檢查、凍結的 runtime 與 demo 頁面、image 中沒有機密或開發檔案、更換容器後資料仍保留 |
| Azure 部署驗收 | 健康檢查、資料保存在 Azure Files、Live 有密碼控管、不會把操作者名稱傳到瀏覽器 |
| Azure 上的 Live 模型執行 | ORCL：0 次模型呼叫，USD 0（沒有觸發任何問題）。MSFT：10 次模型呼叫，**USD 0.0106**，產出報告 |
| 日誌檢查 | 這些執行的容器日誌中沒有發現 API 金鑰、密碼雜湊或 stack trace |

軟體測試通過，代表程式行為符合規格，並不代表財務分析是準確的。

### 7.4 商業影響評估

**尚未評估：** 分析師節省的時間、調查生產力、人工工作量的減少、商業投資報酬率。這些是未來的評估方向，不是已達成的成果。

來源：[評分表](docs/S3-simplified-mvp/mvp-v1-deliverables/01-FINAL-SCORECARD.zh-TW.md) · [方法論](docs/S3-simplified-mvp/mvp-v1-deliverables/05-METHODOLOGY.zh-TW.md) · [benchmark.json](docs/S3-simplified-mvp/mvp-v1-deliverables/04-benchmark.json) · [V1.0.2 驗收](deploy/azure/V1.0.2-ACCEPTANCE.zh-TW.md)

## 8. 負責任的 AI 與治理

| 面向 | 實作 | 限制 |
| --- | --- | --- |
| **證據可追溯** | 數字連到 iXBRL 資料；已授權的說明引用已存的 10-K 段落並附來源連結。 | 連結取決於 SEC 文件是否仍可取得。 |
| **引用檢查** | Python 驗證每個引用的證據 ID 都存在於檢索到的段落中。 | 這只是存在性檢查。段落在語意上是否支持主張，由 LLM 判斷，評估時則由人工評分者判斷。 |
| **會計口徑對齊** | 針對特定情況的確定性否決規則：財務口徑定義、淨利基礎，以及因果說明開頭提到的是不同指標。這些規則只能撤回授權，不能新增授權。 | 只涵蓋已知模式，不是所有口徑不一致的情況。LLM 的分類本身不是確定性的。 |
| **不確定性與缺口** | 回答狀態、「Missing or not confirmed（缺少或未確認）」區塊，以及標示清楚的未授權候選段落。 | — |
| **人工覆核** | 逐題決定、Reject 必須填寫備註，以及綁定在確切已存報告上的報告核准關卡。 | 覆核者名稱是自行輸入的，不是經驗證的身分。 |
| **存取控管** | Live 分析預設關閉；啟動執行需要共用密碼，密碼以加鹽 PBKDF2 雜湊存放在 Azure Container Apps secrets 中。 | 共用密碼無法識別個別使用者。沒有 SSO 或 RBAC。 |
| **模型支出上限** | 每次執行 USD 0.20、每天 USD 1、每月 USD 5；一次只跑一個；重複請求間隔；逾時。另設 Azure 每月預算警示。 | 成本來自內部記帳，是估計值，不是供應商的帳單。 |
| **稽核紀錄** | 只能附加的 JSONL，以 SHA-256 雜湊鏈串接，並在 SQLite 中存放錨點。這是可偵測竄改（tamper-evident）的：驗證時能偵測到修改、插入和截斷。操作者名稱只留在伺服器端。 | 不是不可變的儲存。同時擁有兩個檔案寫入權限的人可以重建一條一致的雜湊鏈。 |
| **資料保存** | 執行結果、覆核、記帳與稽核紀錄存放在掛載於 `/data` 的 Azure Files 共用上。 | 單一區域的本地備援儲存（LRS）；沒有另外設定備份。 |
| **不受信任的申報文字** | 申報文字以證據資料的形式傳給模型，模型輸出在使用前會經過檢查。 | 尚未對提示注入（prompt injection）做對抗性測試。 |

FINAI 不宣稱符合任何法規、安全認證或已達正式上線標準。更多說明：[docs/governance.md](docs/governance.md)。

## 9. 技術堆疊與雲端部署

| 層級 | 技術 |
| --- | --- |
| 語言 | Python 3.13（應用與容器）；引擎也能在 3.11 上執行 |
| 編排 | LangGraph 1.2、LangChain Core |
| 模型（OpenAI API） | `gpt-5.4-mini` 負責證據評估，必要時由 `gpt-6.2-sol` 覆核；`text-embedding-3-small` 負責檢索 |
| 資料 | SEC EDGAR 申報文件與 XBRL company facts |
| 應用 | Streamlit 1.45、Altair |
| 儲存 | SQLite（覆核、支出記帳）、JSON 執行結果、JSONL 稽核紀錄 |
| 品質 | pytest、Playwright、Ruff、GitHub Actions |
| 雲端 | Docker、GitHub Container Registry、Azure Container Apps、Azure Files、Log Analytics |

```mermaid
flowchart LR
    PUSH[推送到<br/>部署分支] --> GHA[GitHub Actions<br/>測試 · 檢查 · Docker 驗收]
    GHA --> GHCR[(GitHub Container<br/>Registry image)]
    GHCR -.->|人工啟動<br/>部署腳本| ACA

    subgraph AZ["Azure · Japan East"]
        ACA[Container Apps<br/>Streamlit · 健康探測<br/>縮放 0–1]
        SECRETS[Container Apps<br/>secrets]
        FILES[(Azure Files<br/>SQLite · 執行結果 · 稽核)]
        LOGS[Log Analytics]
        ACA --- SECRETS
        ACA --- FILES
        ACA --> LOGS
    end

    USER[分析師瀏覽器] -->|HTTPS| ACA
```

- **自動化：** 持續整合、Docker 驗收，以及把 image 發布到 GHCR。
- **人工：** Azure 部署。操作者執行 [`deploy/azure/`](deploy/azure/) 中的腳本，並透過隱藏輸入的提示輸入機密，所以機密不會出現在程式碼、image 或日誌中。這不是全自動的 CI/CD。
- 健康探測使用 Streamlit 的 health endpoint。容器以非 root 使用者執行。

部署文件：[Docker](deploy/DOCKER.zh-TW.md) · [Azure 規劃](deploy/azure/AZURE-PLAN.zh-TW.md) · [部署紀錄](docs/README.md#deployment-and-operations)。

## 10. 快速開始

需要 Python 3.13。以下是 Windows PowerShell 指令；macOS 或 Linux 請改用 `.venv-app/bin/python`。

```powershell
python -m venv .venv-app
.\.venv-app\Scripts\python.exe -m pip install -r app/requirements-app-dev.txt
.\.venv-app\Scripts\python.exe -m pip install -e . --no-deps
```

以 Cached Demo 執行工作台（不需要 API 金鑰）：

```powershell
.\.venv-app\Scripts\python.exe -m streamlit run app/streamlit_app.py
```

執行測試：

```powershell
.\.venv-app\Scripts\python.exe -m pytest -q
```

或用 Docker 執行：

```powershell
docker build -t finai-workbench .
docker run -p 8501:8501 -v s3data:/data finai-workbench
```

**本機 Live 分析（選用，會產生 OpenAI 費用）：** 把 `.env.example` 複製為 `.env`，設定 `OPENAI_API_KEY` 和 `SEC_USER_AGENT`（SEC 要求的聯絡字串）。接著啟動 `Start S3 Workbench (Live).cmd`，這也需要一個本機的存取碼雜湊檔；請參考 [`app/tools/start_live.ps1`](app/tools/start_live.ps1)。不要把 `.env` commit 進版本庫。

## 11. 限制與路線圖

**目前的限制**
- 評估規模小：5 家公司，各執行一次，一位評分者。Held-out 的文字回答覆蓋率為 0/4。
- 只支援美國 10-K 申報公司。公司使用非標準 XBRL 概念時，部分數值會無法取得。
- 管理層說明可能引用 non-GAAP 數字。FINAI 會引用它們，但不會加上標示。
- 共用密碼存取、自行輸入的覆核者名稱，以及可偵測竄改但不是不可變的稽核紀錄。
- Azure 部署需要人工步驟。

**規劃中的工作（V1.1 待辦）**
- 擴大財務資料的取得範圍，包括利息費用的替代 XBRL 概念。
- 改善管理層揭露的檢索，避免產品層級的段落進入合併報表的答案。
- 支援匯出已核准的報告（PDF）。

**未來可能的方向**
- 在目前的規則之外，加強會計口徑驗證。
- 擴大 held-out 財務評估與回歸測試。
- 衡量分析師效率與調查時間的節省。
- 擴充存取控管（個人帳號）與稽核儲存。
- **Guide Mode（查核引導模式）。** 分析師先針對被標記的變動提出自己的假設，FINAI 再尋找支持、反對與替代的證據，並與自己先前的評估比較；這份評估在分析師的假設驗證完成前不會顯示。由分析師決定採用哪些結論。
- **人工補充證據（Human-supplied evidence）。** 覆核者可以加入引擎沒有檢索到的申報文件段落，並要求以相同的檢查驗證。Investigation 頁面已經有這個分頁，目前標示為規劃中、無法使用。
- **可重複使用的調查方向。** 在過去調查中證明有用的方向會成為候選項目，經覆核者核准後才會在新案例中提出，而且每個方向都會針對新的申報文件重新驗證。

以上三項已有設計，但尚未實作，範圍與發布版本也還沒決定。詳細內容：[Guide Mode 需求](docs/requirements.md) · [路線圖](docs/roadmap.md)。

詳細紀錄：[已知限制](docs/S3-simplified-mvp/mvp-v1-deliverables/07-KNOWN-LIMITATIONS.zh-TW.md) · [Bad case 紀錄](docs/S3-simplified-mvp/bad-cases/bad-cases.zh-TW.md) · [技術路線圖](docs/roadmap.md)。

## 12. 文件

| 主題 | 連結 |
| --- | --- |
| 完整文件索引 | [docs/README.md](docs/README.md) |
| 架構與元件路徑 | [docs/architecture.md](docs/architecture.md) |
| 篩選訊號與調查問題 | [docs/signals-and-questions.md](docs/signals-and-questions.md) |
| 評估評分表與方法論 | [評分表](docs/S3-simplified-mvp/mvp-v1-deliverables/01-FINAL-SCORECARD.zh-TW.md) · [方法論](docs/S3-simplified-mvp/mvp-v1-deliverables/05-METHODOLOGY.zh-TW.md) |
| 治理 | [docs/governance.md](docs/governance.md) |
| 開發日誌 | [docs/ai-assisted-development-log.md](docs/ai-assisted-development-log.md) |

大部分詳細紀錄以繁體中文撰寫。

## 13. 免責聲明與授權

**免責聲明。** FINAI 是用於展示與研究的作品集專案，不構成投資、授信、法律或會計建議，也不是正式的合規系統。輸出可能不完整或有誤，必須由合格的分析師對照原始申報文件確認。SEC 申報文件是公開資料，公司名稱僅用於識別所分析的申報文件。

**授權。** 本儲存庫未授予任何開源授權。除非另外加入授權檔案，否則保留所有權利。
