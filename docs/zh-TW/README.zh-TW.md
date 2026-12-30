# FINAI

**AI 財務盡職調查工作台（AI-Powered Financial Due Diligence Workbench）**

分析人員要花不少時間閱讀財務報表和冗長的年報，才能找出值得注意的問題，並弄清楚公司表現為什麼改變。

FINAI 協助分析人員對公司財務狀況做初步評估。它先以固定規則篩檢獲利能力與盈餘品質、現金流、營運資金、流動性和償債能力的潛在問題，再用 AI 從年度申報文件（10-K）中檢索並評估管理層的說明，把每個財務訊號和支持它的證據連起來。

FINAI 結合規則式財務分析、檢索增強生成（RAG）與人工覆核，產出可追溯的調查發現，明確標示證據缺口，並限制沒有依據的 AI 推論。專業判斷仍由分析人員負責。

[![Workbench CI](https://github.com/howardyucheng-lab/financial-analysis-agent/actions/workflows/app-ci.yml/badge.svg?branch=main)](https://github.com/howardyucheng-lab/financial-analysis-agent/actions/workflows/app-ci.yml)
[![CI](https://github.com/howardyucheng-lab/financial-analysis-agent/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/howardyucheng-lab/financial-analysis-agent/actions/workflows/ci.yml)
![Python 3.13](https://img.shields.io/badge/Python-3.13-3776AB)
![LangGraph](https://img.shields.io/badge/LangGraph-1.2-1C3C3C)
![Streamlit](https://img.shields.io/badge/Streamlit-1.45-FF4B4B)
![Azure Container Apps](https://img.shields.io/badge/Azure-Container%20Apps-0078D4)

**[線上 Demo：Starbucks，V1.2](https://s3-workbench.icystone-9425405e.japaneast.azurecontainerapps.io/investigation?mode=live&live=live-SBUX-20261229T123005Z-3efa65&q=Q_OPM_001)** · [首頁](https://s3-workbench.icystone-9425405e.japaneast.azurecontainerapps.io/) · [架構](../architecture.md) · [評估](../S3-simplified-mvp/mvp-v1-deliverables/01-FINAL-SCORECARD.zh-TW.md) · [文件索引](../README.md) · [English](../../README.md)

> **狀態：** 這是作品集性質的 MVP，不是正式的銀行或法遵系統，也不提供投資建議。線上 Demo 自 2026-12-29 起執行 V1.2。選單中的 3 筆已存分析都是 V1.2 的結果。

<p align="center">
  <img src="../S3-simplified-mvp/productization/screenshots/finai-v1.0.3/00-hero-investigation-MDLZ-Q_OPI_001-annotated.png" alt="FINAI Investigation 畫面：Mondelez 營業利益的已驗證數字、已授權證據與資訊缺口" width="760">
  <br><sub>① 篩選規則標記訊號 ② Python 計算數字 ③ 通過授權的說明 ④ 明確列出的缺口 ⑤ 等待分析人員覆核 · <a href="../S3-simplified-mvp/productization/screenshots/finai-v1.0.3/02-investigation-MDLZ-Q_OPI_001-annotated.png">完整頁面</a> · <a href="../S3-simplified-mvp/productization/screenshots/finai-v1.0.3/00-hero-investigation-MDLZ-Q_OPI_001.png">無標註版</a>（截圖介面為英文）</sub>
</p>

## 專案重點

| 能力 | 內容 |
| --- | --- |
| **財務篩選** | 五個財務面向、13 個規則式訊號 |
| **訊號驅動的調查** | 被標記的訊號從 15 個預先定義的調查問題中選題 |
| **以證據為基礎的 AI** | 只從該公司的申報文件檢索，檢查會計口徑，必要時啟動第二層模型覆核 |
| **受控的 AI 輸出** | 只根據已授權證據撰寫說明，缺口明確列出 |
| **人工介入** | 分析人員逐題決定、報告核准關卡、可偵測竄改的稽核紀錄 |
| **雲端部署** | Azure Container Apps、自動化測試、模型支出上限 |

### 驗證摘要

| 評估項目 | 結果 |
| --- | --- |
| 財務數值（歷史評估，5 家公司） | 取得的數值 54/54 正確；預期 58 個數值取得 54 個 |
| 文字回答，開發公司 | 5/5 題有回答（3 題完整），錯誤授權 0 |
| 文字回答，**held-out** 公司 | **0/4 題合格回答，錯誤授權 1 次** |
| 目前部署的引擎（V1.2） | 尚未在這套基準上重新評分。[兩次新公司的小型測試](#v12測試了什麼用的是哪一種資料)：一次未通過，一次通過但 4 項說明漏掉 2 項 |
| 軟體測試（不代表 AI 準確度） | 533 個離線測試通過 |
| 商業影響 | 尚未量測 |

樣本小、只有一位評分者、未經獨立審閱。[完整結果與發現](#7-評估與主要發現)。

---

## 1. 商業問題與價值主張

| 商業挑戰 | FINAI 的做法 | 預期商業價值 |
| --- | --- | --- |
| 收集報表數字、重算比率，工作重複 | 自動取得 SEC 申報文件與 XBRL，由 Python 計算 | 減少人工整理 |
| 哪些變動值得調查，因人而異 | 每家公司使用相同的篩選規則與問題 | 初步篩檢更一致 |
| 管理層的說明埋在冗長的年報裡 | 針對每個問題檢索相關段落 | 更快找到相關揭露 |
| 文字說明可能指部門、調整後數字或其他期間 | 使用證據前先檢查財務口徑、會計基礎與指標 | 減少錯誤歸因 |
| 流暢的 AI 摘要可能寫出原文沒有的內容 | 只能根據已授權證據撰寫，否則顯示缺口 | 覆核者能夠查證的發現 |
| 結論的責任仍在分析人員 | 逐題決定、報告核准與稽核紀錄 | 責任歸屬清楚 |

**預期使用者：** 信用與股票分析師、盡職調查與審閱團隊，以及需要結構化調查路徑的資淺分析人員。

**適用範圍：** 對美國上市公司年度 10-K 做初步篩選與調查，比較最近兩個會計年度。不取代完整的盡職調查、授信核准、投資決策、會計判斷或專業審閱。

上表的商業價值是依設計推得的**預期效果**。分析時間、生產力和投資報酬率尚未量測。

## 2. 財務調查實例

**Mondelez International（MDLZ），FY2024 → FY2025**

| 指標 | FY2024 | FY2025 | 變動 |
| --- | --- | --- | --- |
| 營收 | USD 36,441M | USD 38,537M | +5.8% |
| 營業利益 | USD 6,345M | USD 3,548M | −44.1% |
| 營業利益率 | 17.4% | 9.2% | −8.2 pp |

**哪裡值得注意？** 營收成長，營業利益卻減少 USD 2,797M。「營收與獲利背離」規則標記這個情況，並提出問題：管理層如何說明營業利益的變動？

**FINAI 查到什麼？** 數字已和申報文件核對。只有一項管理層說明通過授權：匯率相關項目使營業利益**增加**了 USD 94M。這是**抵銷因素**，不是下滑的原因。

**哪些還沒有解答？** 下滑的主要原因。結果是**部分回答（Partially answered）**。關於定價、投入成本、銷量與組合、按市值評價影響的段落也檢索到了，以「候選證據，未授權」呈現。第二層模型覆核沒有接受它們作為營業利益的說明，例如某段沒有指明影響的是哪一個指標。先前一次針對同一份申報文件的人工審閱已確認，原因就寫在 MD&A 的這個部分。所以這是**系統的限制，不是公司沒有揭露**：這個案例中，系統比分析人員保守。

**分析人員下一步可以查什麼？**（*作者的解讀，不是 FINAI 的輸出。*）把 MD&A「Consolidated Results of Operations」下的候選段落和營業利益調節表一起閱讀，判斷哪些原因適用於合併數字。

<details>
<summary><b>引擎如何得出這個結果</b></summary>

取自已存的開發執行 `MDLZ-da2f8ed9`、問題 `Q_OPI_001`，依紀錄呈現。

1. **數字（R1）：** 支持。每個數值都連到 iXBRL 資料。
2. **檢索：** 17 個段落。相似度前 15 段，再加 2 段：某個檢索到的段落以「due to the following:」結尾，所以把它後面的段落一併納入。
3. **初步評估（MINI）：** 判定說明要求（R2）為部分支持，提名 5 個段落。
4. **路由：** 某個被提名來源的會計口徑未知，Python 把問題交給第二層覆核。
5. **第二層覆核（SOL）：** 只接受 USD 94M 的匯率敘述，作為部分支持。
6. **授權：** Python 檢查該段的財務口徑。R2 最終結果：部分支持。

</details>

### 同一份申報文件中完整回答的案例

| | |
| --- | --- |
| **問題**（`Q_OPM_001`） | 管理層如何說明營業利益率的變動（17.4% → 9.2%）？ |
| **已授權的說明** | 主要是商品與匯率衍生工具按市值評價的影響轉為不利、調整後營業利益率下降、併購相關項目轉為不利，以及 ERP 系統導入成本增加；重整費用與無形資產減損減少，抵銷了部分影響。 |
| **狀態** | 已回答，附原文段落連結 |
| **覆核** | 專案開發者評為正確（AI 協助評分，未經獨立審閱） |

同一段利益率說明在營業利益那一題**沒有**被接受，因為它說明的是另一個指標。這是舊版的結果，已不在 Demo 選單中，但兩個答案仍可[用連結打開](https://s3-workbench.icystone-9425405e.japaneast.azurecontainerapps.io/investigation?mode=demo&run=MDLZ-da2f8ed9&q=Q_OPI_001)。

## 3. 產品導覽

**線上 Demo：** https://s3-workbench.icystone-9425405e.japaneast.azurecontainerapps.io/

**第一次使用？（約五分鐘，不需登入，不呼叫模型）**
1. Demo 開啟時顯示 **SBUX**（Starbucks，FY2025），是 V1.2 的已存結果。
2. **Overview：** 看 13 個訊號中哪些被標記，以及有幾題找到說明、幾題只核對數字、幾題留給分析師。
3. **Investigation：** 比較營業利益率那一題（*Explanation found*，找到說明）和營業利益那一題（*No confirmed explanation*，沒有確認到說明）。
4. 打開 **Evidence Decision Trace** 分頁看原因。

| 步驟 | 頁面 | 使用者可以完成什麼 |
| --- | --- | --- |
| 1 | **Overview** | 掌握申報文件、關鍵數字，以及哪些訊號被標記、為什麼 |
| 2 | **Investigation** | 逐題檢視數字、證據、候選段落與缺口 |
| 3 | **Review Center** | 逐題核准（Approve）、退回（Reject）或要求進一步調查 |
| 4 | **Reports** | 對照 AI 結果與人工決定，下載 Markdown、JSON 或覆核資料包 |

| 模式 | 存取方式 | 用途 |
| --- | --- | --- |
| **Cached Demo** | 公開 | 真實申報文件的已存分析，不呼叫模型 |
| **Live Analysis** | 共用密碼 | 對指定股票代號做新分析，有支出上限 |

App 閒置時會縮減到零個容器，第一次開啟可能需要約一分鐘。

<details>
<summary>選單列出哪些已存分析，以及其他 Demo 細節</summary>

- 選單列出 3 筆 V1.2 的結果，都是 2026-12-29 在線上執行（引擎 `2d77e3b4`，第一次審查 `gpt-6-luna`）：**SBUX**（FY2025，排第一）、**CSCO**（FY2026）、**NVDA**（FY2024）。這三筆是看過結果後才選的，而且 SBUX 屬開發公司，所以只用來說明產品怎麼運作，不能當作對沒看過的公司的準確度證明。
- 舊版的 10 筆結果（第一次審查 `gpt-5.4-mini`）不再列入選單，但原樣保留，可以用連結打開，包括沒有通過的原始 held-out 結果：[SHW](https://s3-workbench.icystone-9425405e.japaneast.azurecontainerapps.io/?mode=demo&run=SHW-bb9bd377)、[VZ](https://s3-workbench.icystone-9425405e.japaneast.azurecontainerapps.io/?mode=demo&run=VZ-bb9bd377)。
- 顏色：綠色表示通過系統自己的檢查，不代表答案一定正確；黃色表示只說明或核對了一部分；灰色表示沒有確認到足夠的說明；紅色表示數字未能核對成功。
- 過去的 Live 執行紀錄所有人都看得到，但不顯示操作者名稱。

</details>

### Evidence Decision Trace：一個答案是怎麼得出的

<p align="center">
  <img src="../S3-simplified-mvp/productization/screenshots/finai-v1.0.3/03-trace-MDLZ-Q_OPI_001-annotated.png" alt="MDLZ 營業利益問題的 Evidence Decision Trace" width="760">
</p>

每個檢索、模型和 Python 階段都讀自已存的執行紀錄，不會事後生成理由。

<details>
<summary>各編號區塊說明</summary>

① 六個階段，全部讀自已存紀錄。② 初步評估（MINI）認為證據只有部分支持。③ 因某個提名來源的會計口徑未知，Python 路由升級覆核。④ 第二層覆核（SOL）認為多數段落沒有說明下滑原因。⑤ Python 授權檢查剩下那段的口徑。⑥ 最終決定：R2 部分支持。⑦ 每個段落在各階段的判定。

</details>

<table>
  <tr>
    <th width="33%">Overview</th>
    <th width="33%">Review Center</th>
    <th width="33%">Reports</th>
  </tr>
  <tr valign="top">
    <td><a href="../S3-simplified-mvp/productization/screenshots/finai-v1.0.3/01-overview-MDLZ-da2f8ed9-annotated.png"><img src="../S3-simplified-mvp/productization/screenshots/finai-v1.0.3/01-overview-MDLZ-da2f8ed9-annotated.png" alt="Overview 頁面" width="260"></a></td>
    <td><a href="../S3-simplified-mvp/productization/screenshots/finai-v1.0.3/10-review-center-approved-annotated.png"><img src="../S3-simplified-mvp/productization/screenshots/finai-v1.0.3/10-review-center-approved-annotated.png" alt="Review Center 頁面" width="260"></a></td>
    <td><a href="../S3-simplified-mvp/productization/screenshots/finai-v1.0.3/11-reports-approved-annotated.png"><img src="../S3-simplified-mvp/productization/screenshots/finai-v1.0.3/11-reports-approved-annotated.png" alt="Reports 頁面" width="260"></a></td>
  </tr>
</table>

<details>
<summary>截圖圖例與拍攝說明</summary>

- **Overview**（MDLZ，13 個訊號中 4 個被標記）：① 關鍵數字，各自連到 iXBRL 資料 ② 執行狀態、模型成本與回答狀態 ③ 13 個訊號的規則、觀察值與結果。
- **Review Center**（ORCL 核准後）：① 逐題決定 ② AI 結果，唯讀 ③ 決定表單，Reject 需填備註 ④ 報告核准關卡 ⑤ 可偵測竄改的稽核紀錄。
- **Reports**（ORCL 核准後）：① AI 結果 ② 人工核准 ③ 下載 ④ 所有已存的執行紀錄，包括原始 held-out 結果。
- 外框顏色：**藍**＝確定性處理、**橘**＝檢索或模型、**灰虛線**＝資訊缺口、**綠**＝人工。
- 2026-12-11 以本機執行的 V1.0.3 和 Cached Demo 拍攝，沒有呼叫模型。外框和標籤是在截圖用的瀏覽器中加上的，不屬於 app。「Analyst A」是測試用的覆核者名稱。無標註版本在[同一資料夾](../S3-simplified-mvp/productization/screenshots/finai-v1.0.3/)。

</details>

## 4. 核心功能

| 功能 | 說明 | 處理方式 |
| --- | --- | --- |
| 資料擷取 | SEC EDGAR 10-K 與 XBRL company facts | 確定性 |
| 財務篩選 | 13 個訊號，結果為*標記*、*未標記*或*無法計算* | 確定性 |
| 問題選擇 | 被標記的訊號對應到固定題庫 | 確定性 |
| 證據檢索 | 以 embedding 為申報文件段落排序 | 檢索 |
| 證據評估 | 逐項要求判定*支持*、*部分支持*或*不支持* | 模型 |
| 證據授權 | 檢查引用、財務口徑、會計基礎與指標 | 以 Python 檢查模型輸出 |
| 回答與報告 | 根據已授權證據撰寫簡短主張，其餘由固定範本組成 | 受限的模型，接著確定性處理 |
| 人工覆核 | 決定、備註、核准關卡、稽核紀錄 | 人工 |
| Live 分析控管 | 密碼、支出上限、一次只跑一個 | 營運控管 |

<details>
<summary><b>13 個篩選訊號與門檻</b></summary>

- **獲利能力與盈餘品質：** 營業利益率惡化（≤ −2.0 pp）；淨利率惡化（≤ −2.0 pp）；營收與獲利背離（營收成長，但營業利益或淨利下降）。
- **現金流：** 現金轉換偏弱（營業現金流 / 淨利 < 0.80x）；現金轉換惡化（≤ −0.25x）；淨利與營業現金流背離（淨利成長，但營業現金流下降）。
- **營運資金：** 應收帳款成長快於營收（成長率差距 ≥ 10 pp）；存貨成長快於營收（成長率差距 ≥ 10 pp）。
- **流動性：** 流動比率偏低（< 1.00x）；流動比率惡化（≤ −0.15x）。
- **償債能力：** 利息保障倍數偏低（< 3.00x）；利息保障倍數惡化（相對變動 ≤ −25%）；現金流量對債務比率惡化（相對變動 ≤ −20%）。

</details>

門檻是 MVP 固定的篩選規則，不是產業基準。公式、問題與對應關係見[訊號與問題對照表](../signals-and-questions.md)（英文）。

## 5. 關鍵設計決策

| 決策 | 原因 | 對應的需求或風險 |
| --- | --- | --- |
| **確定性財務計算** | 數字與比率由 Python 依申報的 XBRL 數值計算，從不交給模型 | 可重現性；數字幻覺 |
| **訊號驅動的調查** | 只有被標記的訊號才會變成問題；沒有標記就不呼叫模型 | 分析注意力；模型成本 |
| **LangGraph 編排** | 公司層級與問題層級分成不同的 graph，狀態明確，條件路徑都有紀錄 | 流程可稽核 |
| **檢索增強生成（RAG）** | 模型只判斷這份申報文件的段落，不靠一般知識 | 以原始文件為依據 |
| **逐項要求的判斷** | 「數字正確」（R1）和「管理層說明了原因」（R2）分開判斷 | 數字已驗證不代表原因已知 |
| **有條件的第二層模型覆核** | 規則標記口徑不明或衝突時，使用較強的模型。線上 V1.2 另外要求：任何說明採用前都要經過它審查 | 在高風險情況下平衡成本與可靠度 |
| **會計口徑驗證** | 規則可以撤回指向其他口徑、基礎或指標的證據 | 部門或調整後數字被當成合併數字 |
| **證據授權** | 段落支持任何主張之前，先通過 Python 檢查 | 沒有依據或引錯來源的發現 |
| **受限生成** | 模型只能根據已授權證據撰寫，並檢查引用 ID | 沒有依據的敘述 |
| **人工介入覆核** | 每一題都有決定後，報告才能核准 | 專業問責 |

「證據不足」和「部分回答」是有效的結果，不是錯誤。FINAI 是決策輔助工具，不是自主運作的分析師。

## 6. 系統架構

```mermaid
flowchart TB
    SEC[(SEC EDGAR<br/>10-K + XBRL)] --> VAL[財務資料驗證]
    VAL --> SCR[規則式篩選<br/>13 個訊號]
    SCR --> Q[調查問題]
    Q --> RET[證據檢索]
    RET --> LLM[LLM 評估<br/>MINI]
    LLM -->|標記風險| SOL[第二層覆核<br/>SOL]
    LLM -->|無風險| AUTH[證據授權]
    SOL --> AUTH
    AUTH --> OUT[調查發現與<br/>資訊缺口]
    OUT --> HR([人工覆核<br/>與核准])

    classDef det fill:#E8F1FB,stroke:#0B5CAD,color:#0B2545
    classDef ai fill:#FFF4E0,stroke:#B26B00,color:#4A2C00
    classDef human fill:#E7F6EC,stroke:#1E7B3A,color:#0F3D1D
    classDef store fill:#F3F4F6,stroke:#5F6B7A,color:#1F2937
    class VAL,SCR,Q,AUTH,OUT det
    class RET,LLM,SOL ai
    class HR human
    class SEC store
```

藍色是確定性的 Python，橘色會呼叫模型，綠色是人工。只需要數字的問題（流動資產與負債組成、現金流勾稽）會略過部分步驟。

| 名詞 | 意義 |
| --- | --- |
| **MINI** | 逐段、逐項要求的初步評估：線上 V1.2 使用 `gpt-6-luna`；較早的版本，以及 V1.2 開關關閉時，使用 `gpt-5.4-mini` |
| **SOL** | `gpt-6.2-sol`：第二層覆核。線上 V1.2 中，任何段落都要先經過這個模型審查，才能當作說明；較早的版本只在路由標記風險時執行 |
| **R1 / R2 / R3** | 一個問題的要求：R1 驗證數字；R2 找出管理層說明；R3（債務問題）勾稽變動 |
| **證據授權** | 由 Python 決定哪些段落可以支持書面主張。只能限制證據，不能增加 |

<details>
<summary><b>詳細圖：Company Graph</b>（每家公司執行一次）</summary>

```mermaid
flowchart TB
    ACQ[sec_acquisition<br/>10-K + XBRL] --> VAL[financial_validation<br/>已驗證數字]
    VAL --> SCR[signal_screening<br/>13 個訊號]
    SCR --> SEL(question_selection)
    SEL -->|有選出問題| IDX[document_index_preparation<br/>段落 + embedding]
    SEL -->|沒有問題：<br/>不呼叫模型| REP[report_composer]
    IDX --> QS[[Question Subgraph]]
    QS --> COL(result_collection)
    COL -->|下一題| QS
    COL -->|全部完成| REP
    REP --> HR([工作台中的<br/>人工覆核])

    classDef det fill:#E8F1FB,stroke:#0B5CAD,color:#0B2545
    classDef ai fill:#FFF4E0,stroke:#B26B00,color:#4A2C00
    classDef human fill:#E7F6EC,stroke:#1E7B3A,color:#0F3D1D
    class ACQ,VAL,SCR,SEL,COL,REP det
    class IDX,QS ai
    class HR human
```

</details>

<details>
<summary><b>詳細圖：Question Subgraph</b>（每題執行一次，逐題依序）</summary>

```mermaid
flowchart TB
    R1[r1<br/>驗證數字] --> RET[retrieval<br/>前 15 段<br/>+ 因果接續段落]
    RET --> SET(review_setup)
    SET -->|只需數字的問題| REG
    SET --> MINI[mini<br/>LLM 評估]
    MINI -->|標記風險| SOL[sol<br/>LLM 第二層覆核]
    MINI -->|無風險| AUTH
    SOL --> AUTH[authorization<br/>Python 檢查]
    AUTH --> REG[registry<br/>狀態 + 缺口]
    REG --> GATE(有已授權的<br/>說明？)
    GATE -->|有| FIN[final_answer<br/>LLM 只根據已授權證據<br/>撰寫主張]
    GATE -->|沒有| RES[question_result]
    FIN --> RES

    classDef det fill:#E8F1FB,stroke:#0B5CAD,color:#0B2545
    classDef ai fill:#FFF4E0,stroke:#B26B00,color:#4A2C00
    class R1,SET,AUTH,REG,GATE,RES det
    class RET,MINI,SOL,FIN ai
```

- 當提名來源的會計口徑與題目指標衝突或未知，或偵測到語意風險時，會執行 `sol`。線上 V1.2 中，如果規則只憑第一個模型的判斷就會接受某一段，也會先交給 `sol` 審查，並由它指出這一段在解釋哪個指標，再由 Python 比對是否和題目相同。
- 檢索取前 15 段。若其中一段以「due to the following:」這類因果引言結尾，再加入其後最多 3 段。
- `registry` 代表 `r2_registry`、`r3`、`registry_finalize`。現金流勾稽路徑和評估錯誤路徑沒有畫出。

</details>

<details>
<summary><b>詳細圖：資料流</b></summary>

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

    OAI{{OpenAI API<br/>embedding · gpt-6-luna · gpt-6.2-sol}}

    subgraph DATA["執行時資料 · Azure Files 上的 /data"]
        RUNS[(runs/<br/>結果 · 單次成本記帳)]
        REV[(reviews.sqlite)]
        BUD[(budget.sqlite<br/>每日與每月上限)]
        AUD[(稽核 JSONL<br/>雜湊鏈)]
    end

    DEMO[(Cached Demo<br/>隨 image 發布，唯讀)]
    UI[工作台]
    AN([分析人員])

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

- 送到 OpenAI 的內容：申報文件段落、問題，以及作為背景的已驗證數字。覆核者名稱、覆核決定和密碼不會送出。
- 數字由 Python 計算，模型只把它們當背景資訊。
- 工作台負責顯示結果、記錄覆核、啟動 Live 執行，不改動計算或授權決定。

</details>

元件路徑、版本與設計沿革：[docs/architecture.md](../architecture.md)。

## 7. 評估與主要發現

### 主要發現

- **表現好的部分：** 申報的財務數值。取得的數值全部正確，開發公司的主張都有引用支持。
- **失敗的部分：** 文字回答的泛化能力。兩家 held-out 公司的 4 題沒有一題得到合格回答，且有 1 次錯誤授權（會計基礎不一致）。
- **看出的風險：** 問題出在把證據對到正確的口徑、基礎和指標，以及模型判斷證據的寬嚴，而不在數字本身。
- **事後修正：** 加入會計基礎否決和財務指標否決。VZ 重跑的錯誤授權為 0。
- **尚未驗證：** 那次重跑是回歸案例，不是新的 held-out 結果，不能證明修正可以泛化。部署中的引擎沒有重新評分，商業影響也沒有量測。

### V1.2：測試了什麼，用的是哪一種資料

V1.2 是 2026-12-29 起的線上版本（引擎 `2d77e3b4`）。下面三類檢查回答不同的問題，結果不能合併計算。

| 檢查 | 公司 | 結果 | 能說明什麼 |
| --- | --- | --- | --- |
| **開發資料** | Starbucks，以及其他用來建立和修正規則的財報 | 用來找出並修正錯誤 | 不能說明新公司的表現 |
| **未見過的公司，第一次測試**（較早的 V1.2） | 3M、Martin Marietta、SLB | **未通過：5 項上線條件達成 4 項。**檢查 54 個數字，沒有錯誤；採用了錯誤的說明（[紀錄](../S3-simplified-mvp/experiments/v1.2-three-company-test/RESULTS.zh-TW.md)、[事後的標籤檢討](../S3-simplified-mvp/experiments/v1.2-three-company-test/RESULTS-REVISED.zh-TW.md)） | 當時還存在的錯誤 |
| **未見過的公司，第二次測試**（目前線上的引擎） | Palo Alto Networks、UnitedHealth、Constellation Brands | 5 項上線條件全部達成。檢查 48 個數字，沒有錯誤；採用 2 項說明，都正確；**4 項可用的說明漏掉 2 項**；財報沒有說明的 8 題都正確地留為未回答（[紀錄](../S3-simplified-mvp/experiments/v1.2-three-company-test-2/RESULTS.zh-TW.md)） | 新公司的初步跡象，樣本太小，不能當作比率 |
| **線上驗收** | Starbucks FY2025，屬開發公司 | 執行完成，11 題都處理完畢：4 題有公司說明，2 題只問金額，5 題有未確認的部分（[打開結果](https://s3-workbench.icystone-9425405e.japaneast.azurecontainerapps.io/investigation?mode=live&live=live-SBUX-20261229T123005Z-3efa65&q=Q_OPM_001)） | 部署後的系統能運作。**流程完成不代表答案準確** |

測試程式和標準答案由 AI 開發助理 Claude 撰寫；第一次測試有兩段有爭議的證據由專案開發者判定。以上都不是獨立驗證。另有 9 家公司保留給最終測試，尚未使用。

**V1.2 的已知限制**（[案例清單](docs/S3-simplified-mvp/bad-cases/bad-cases.zh-TW.md)）

- **錯誤歸因（BC-97，未解決）：**只說明金額包含什麼的句子，可能被當成金額變動的原因。更嚴格的 Prompt 能擋下已知案例，但也會拒絕正確的證據，所以沒有採用。
- **漏掉說明（BC-98）：**模型只看得到檢索選出的 15 段。第二次測試漏掉的兩項說明都是營收，都不在這 15 段中。
- **不是每家公司都能分析（BC-67、BC-99 至 BC-101）：**第二次測試看了 9 家，6 家能完成準備，3 家符合測試條件。原因包括特殊的封面日期格式、一份財報有兩個申報公司，以及無法對應的營收標籤。

### 工程決策：用實驗證據選擇 LLM 架構

現行引擎有些拒絕來自用關鍵字判斷語意的規則。V1.1 的離線實驗要回答：這個判斷是否該交給 LLM。以 50 題保留案例（應授權 16、不應授權 34）比較現行規則和四種設計；提示詞事先凍結，標籤在任何判定呼叫前定案。

**系統層級**（模型回答＋引文檢查＋Python 硬性控制；「正類」＝授權證據）：

| 設計 | Accuracy | Precision | Recall | 錯誤授權 | 單段引文的語意判定費用（USD，估計） |
| --- | --- | --- | --- | --- | --- |
| 現行規則（離線重播） | 60.0% | 35.7% | 31.2% | 34 題中 9 | 不呼叫模型 |
| 只用 Mini | 68.0% | 50.0% | 81.2% | 34 題中 13 | 0.0023 |
| **只用 Sol** | 90.0% | 92.3% | 75.0% | 34 題中 1 | 0.0061 |
| Mini → Sol | 90.0% | 92.3% | 75.0% | 34 題中 1 | 0.0070 |
| Mini 與 Sol 都同意才通過 | 90.0% | 92.3% | 75.0% | 34 題中 1 | 0.0084 |

費用欄只包含這一個判定步驟，**不是**一次完整分析的費用；完整分析還有 embedding、引文提名和答案生成。

**模型層級**（原始回答，未套用任何 Python 檢查）：

| 模型 | Accuracy | Precision | Recall | 錯誤授權 |
| --- | --- | --- | --- | --- |
| Mini | 68.0% | 50.0% | 100.0% | 34 題中 16 |
| Sol | 92.0% | 83.3% | 93.8% | 34 題中 3 |

硬性控制擋下 Sol 的 2 件錯誤授權，也拒絕了 3 段正確引文，對系統結果有正負兩面影響。

**先用小模型不一定比較便宜**

| 每段引文（USD，估計） | 只用 Sol | Mini → Sol |
| --- | --- | --- |
| Mini 呼叫（每段都做） | — | 0.0023 |
| Sol 呼叫 | 0.0061（每段都做） | 0.0047（0.0061 × 升級率 78%） |
| **期望費用** | **0.0061** | **0.0070（貴約 16%）** |
| 每 1,000 段引文 | 6.07 | 7.04 |
| 改用預算閘門較保守的 Sol 輸入單價 | 0.0095 | 0.0097（貴約 2%） |
| 平均延遲 | 5.3 秒 | 6.1 秒 |
| 錯誤授權／錯誤拒絕 | 34 題中 1／16 題中 4 | 34 題中 1／16 題中 4 |

損益兩平：升級率要低於 1 −（Mini 費用 ÷ Sol 費用）＝ **62%**，串接才省錢。實測是 **78%**（39／50），因為 Mini 常常接受錯誤證據卻沒有表示懷疑，判通過的也必須交給 Sol。此結論只適用於本次的路由政策與工作負載，不代表所有多模型設計。

**資料改變了哪些決定**

- **以只用 Sol 作為主要開發候選。** 它和兩種雙模型設計一樣可靠、比兩者便宜，也最簡單。只用 Mini 更便宜，但可靠度不足。
- **沒有任何改動上線。** 沒有設計通過全部事先訂定的驗收條件（第一項「零錯誤授權」就未達到），因此正式引擎維持不變。

樣本小、50 題中有 14 題是為實驗撰寫、只有一位標註者，且部分驗收條件未評估。方法、失敗分析與限制見：[決策紀錄](docs/S3-simplified-mvp/V1.1-ARCHITECTURE-DECISIONS.zh-TW.md) · [實驗報告](docs/S3-simplified-mvp/experiments/v1.1-semantic-shadow/HELDOUT-RESULTS.zh-TW.md) · [混淆矩陣](../S3-simplified-mvp/experiments/v1.1-semantic-shadow/CONFUSION-MATRICES.zh-TW.md)。

### 歷史評估

5 家公司各執行一次，由一位評分者評分（AI 協助，2026-12-09 經人工核准，未經獨立審閱）。開發公司：MDLZ、UNP、ORCL；held-out：SHW、VZ。

| 財務資料 | 結果 |
| --- | --- |
| 已取得數值的正確率 | **54/54（100%）** |
| 取得覆蓋率 | **54/58（93.1%）**；缺的 4 個是 SHW 兩期的營收與淨利 |
| 錯誤數值 | 0 |

| 文字證據 | 開發 | Held-out |
| --- | --- | --- |
| 回答覆蓋（完整＋部分） | **5/5**（完整 3） | **0/4** |
| 錯誤授權 | 0 | **1** |
| 漏授權 | 0 | 1 |
| 引用有效性 | 7/7 | — |
| 有原文支持的原子主張 | 29/29 | — |

### 量測的是哪一版引擎

| 階段 | 引擎版本 | 性質 |
| --- | --- | --- |
| 原始 held-out 評估 | `bb9bd377` | 正式結果，保留原評分 |
| 開發評估 | MDLZ 用 `da2f8ed9`；UNP、ORCL 沿用 `1c7a5f6b` 的輸出 | 兩版只差指標否決 |
| 修正後回歸 | `1c7a5f6b`（VZ） | 僅為回歸測試 |
| 2026-12-29 以前部署的引擎 | `382dd147` | 未重新評分。以離線重播 138 筆已存紀錄檢查變更，結果 0 筆改變（開發者自行執行） |
| 部署中的引擎（V1.2） | `2d77e3b4` | 未在此基準上重新評分。用 3 家沒用過的公司測試（[紀錄](../S3-simplified-mvp/experiments/v1.2-three-company-test-2/RESULTS.zh-TW.md)，開發者自行執行）：48 個數字全部正確；採用 2 項說明，都正確；4 項可用的說明漏掉 2 項。樣本很小，不是獨立驗證 |
| 商業影響 | — | 未評估 |

### 軟體與部署檢查

這些代表軟體行為符合規格，**不能**當作 AI 準確度的證據。

<details>
<summary><b>版本檢查（V1.0.2），包含 533 個離線測試通過</b></summary>

| 檢查 | 結果 |
| --- | --- |
| 離線測試（引擎＋工作台） | **533 passed**（V1.0.3 的 repo 狀態亦同） |
| GitHub Actions | `CI`、`Workbench CI`（Linux＋Windows）、`Docker acceptance`、`Publish image to GHCR` 在發布 commit 上通過 |
| Docker 驗收 | 健康檢查、凍結的 runtime 與 demo 頁面正常；image 內沒有機密或開發檔案；更換容器後資料仍在 |
| Azure 驗收 | 健康檢查、資料保存在 Azure Files、Live 有密碼控管、不向瀏覽器傳送操作者名稱 |
| Azure 上的 Live 模型執行 | ORCL：0 次模型呼叫，USD 0（沒有觸發問題）。MSFT：10 次模型呼叫，USD 0.0106，產出報告 |
| 日誌檢查 | 這些執行的容器日誌中沒有 API 金鑰、密碼雜湊或 stack trace |

</details>

來源：[評分表](../S3-simplified-mvp/mvp-v1-deliverables/01-FINAL-SCORECARD.zh-TW.md) · [方法論](../S3-simplified-mvp/mvp-v1-deliverables/05-METHODOLOGY.zh-TW.md) · [benchmark.json](../S3-simplified-mvp/mvp-v1-deliverables/04-benchmark.json) · [V1.0.2 驗收](deploy/azure/V1.0.2-ACCEPTANCE.zh-TW.md)

## 8. 負責任的 AI 與治理

| 風險面向 | 控制措施 | 重要限制 |
| --- | --- | --- |
| 財務資料可靠性 | 數值取自 XBRL，由 Python 計算 | 公司使用非標準 XBRL 概念時，部分數值取不到 |
| 證據可追溯 | 數字連到 iXBRL 資料；說明引用申報原文 | 連結取決於 SEC 網站是否可用 |
| 會計口徑一致 | 規則可以撤回口徑、基礎或指標不同的證據 | 只涵蓋已知模式；模型分類不是確定性的 |
| 沒有依據的推論 | 只用已授權證據；缺口明確列出 | 段落是否支持主張，仍由模型判斷 |
| 引用驗證 | 每個引用 ID 必須存在於檢索到的段落中 | 這是存在性檢查，不是語意檢查 |
| 人工問責 | 每題都有決定後才能核准 | 覆核者名稱是自行輸入的，未經驗證 |
| 可稽核性 | 雜湊鏈串接、可偵測竄改的稽核紀錄 | 不是不可變的儲存 |
| 成本與存取 | 支出上限；Live 預設關閉、以密碼保護 | 共用密碼無法識別個人；沒有 SSO 或 RBAC |

對惡意申報文字的提示注入（prompt injection）抵抗力沒有做過對抗測試。FINAI 不宣稱符合法規、通過安全認證或可正式上線。

<details>
<summary>實作細節</summary>

- **存取：** 共用密碼以加鹽 PBKDF2 雜湊存放在 Azure Container Apps secrets。
- **支出上限：** 每次執行預設 USD 0.27（公開展示為 USD 0.50）、每天 USD 1、每月 USD 5；一次只跑一個；重複請求間隔；逾時；Azure 每月預算警示。費用為內部記帳估算，不是供應商帳單。
- **稽核紀錄：** 只能附加的 JSONL，含 SHA-256 雜湊鏈與 SQLite 錨點。驗證時能偵測修改、插入和截斷；同時能寫入兩個檔案的人可以重建一條一致的鏈。操作者名稱只留在伺服器端。
- **儲存：** 掛載於 `/data` 的 Azure Files 共用，單一區域的本地備援，沒有另外備份。

</details>

更多說明：[docs/governance.md](../governance.md)。

## 9. 技術堆疊與雲端部署

| 層級 | 技術 |
| --- | --- |
| 語言 | Python 3.13（應用與容器）；引擎也能在 3.11 上執行 |
| 編排 | LangGraph 1.2、LangChain Core |
| 模型（OpenAI API） | `gpt-6-luna`（線上 V1.2），有條件以 `gpt-6.2-sol` 覆核；檢索用 `text-embedding-3-small` |
| 資料 | SEC EDGAR 申報文件與 XBRL company facts |
| 應用 | Streamlit 1.45、Altair |
| 儲存 | SQLite、JSON 執行結果、JSONL 稽核紀錄 |
| 品質 | pytest、Playwright、Ruff、GitHub Actions |
| 雲端 | Docker、GitHub Container Registry、Azure Container Apps、Azure Files、Log Analytics |

部署在 Azure Container Apps（Japan East），replica 在 0 到 1 之間縮放。

- **自動化：** 持續整合、Docker 驗收，以及把 image 發布到 GHCR。
- **人工：** Azure 部署，由操作者執行 [`deploy/azure/`](../../deploy/azure/) 中的腳本，透過隱藏輸入的提示輸入機密。這不是全自動的 CI/CD。

<details>
<summary>部署圖</summary>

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

    USER[分析人員瀏覽器] -->|HTTPS| ACA
```

容器以非 root 使用者執行，健康探測使用 Streamlit 的 health endpoint。

</details>

部署文件：[Docker](deploy/DOCKER.zh-TW.md) · [Azure 規劃](deploy/azure/AZURE-PLAN.zh-TW.md) · [部署紀錄](../README.md#deployment-and-operations)。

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

**本機 Live 分析（選用，會產生 OpenAI 費用）：** 把 `.env.example` 複製為 `.env`，設定 `OPENAI_API_KEY` 和 `SEC_USER_AGENT`（SEC 要求的聯絡字串），再啟動 `Start S3 Workbench (Live).cmd`。啟動時還需要本機的存取碼雜湊檔，見 [`app/tools/start_live.ps1`](../../app/tools/start_live.ps1)。不要把 `.env` commit 進版本庫。

## 11. 限制與路線圖

**目前的限制**
- 評估規模小：5 家公司、各執行一次、一位評分者。Held-out 的文字回答覆蓋為 0/4。
- 只支援美國 10-K 申報公司。公司使用非標準 XBRL 概念時，部分數值取不到。
- 管理層說明可能引用 non-GAAP 數字。FINAI 會引用，但不另外標示。
- 共用密碼存取、自行輸入的覆核者名稱、可偵測竄改但並非不可變的稽核紀錄，以及需要人工步驟的 Azure 部署。

**下一步優先事項**（建議）
1. 更大規模的 held-out 評估，並做獨立審閱。
2. 改善合併層級問題的檢索與證據評估。
3. 提高會計口徑驗證的可靠度。
4. 量測商業影響：調查時間與分析人員工作量。

**已規劃（V1.1 待辦）：** 納入更多利息費用的 XBRL 概念；避免產品層級的段落進入合併層級的回答；匯出已核准報告（PDF）。

**已設計、尚未實作**（範圍與版本未定）：
- **Guide Mode（查核引導模式）：** 分析人員先提出假設，FINAI 再尋找支持、反對與替代的證據。
- **人工補充證據：** 覆核者補上引擎漏掉的段落，以相同的檢查驗證。
- **可重複使用的調查方向：** 經核准的方向在新案例中提出，並依新的申報文件重新驗證。

詳見：[Guide Mode 需求](../requirements.md) · [路線圖](../roadmap.md) · [已知限制](../S3-simplified-mvp/mvp-v1-deliverables/07-KNOWN-LIMITATIONS.zh-TW.md) · [Bad case 紀錄](docs/S3-simplified-mvp/bad-cases/bad-cases.zh-TW.md)

## 文件

| 主題 | 連結 |
| --- | --- |
| 完整文件索引 | [docs/README.md](../README.md) |
| 架構與元件路徑 | [docs/architecture.md](../architecture.md) |
| 篩選訊號與調查問題 | [docs/signals-and-questions.md](../signals-and-questions.md) |
| 評估評分表與方法論 | [評分表](../S3-simplified-mvp/mvp-v1-deliverables/01-FINAL-SCORECARD.zh-TW.md) · [方法論](../S3-simplified-mvp/mvp-v1-deliverables/05-METHODOLOGY.zh-TW.md) |
| 治理 | [docs/governance.md](../governance.md) |
| 開發日誌 | [docs/ai-assisted-development-log.md](../ai-assisted-development-log.md) |

大部分詳細紀錄以繁體中文撰寫。

## 免責聲明與授權

**免責聲明。** FINAI 是供展示與研究用的作品集專案，不構成投資、授信、法律或會計建議，也不是正式的法遵系統。輸出可能不完整或有誤，必須由合格的分析人員對照原始申報文件確認。SEC 申報文件是公開資料，公司名稱僅用於識別所分析的文件。

**授權。** 本 repository 未授予任何開源授權。除非另外加入授權檔案，否則保留所有權利。
