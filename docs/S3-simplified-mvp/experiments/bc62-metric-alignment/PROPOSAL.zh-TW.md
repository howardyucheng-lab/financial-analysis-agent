# BC-62｜Financial Metric Alignment：診斷與方案比較（待核准，尚未實作）

2026-12-09。專案開發者同意把 BC-62 判為錯誤授權，並要求在實作前先釐清 Python 與 LLM 的分工。本文件只有診斷與方案，**runtime 沒有任何修改**。

重現方式：`python docs/S3-simplified-mvp/experiments/bc62-metric-alignment/diagnose.py` 產生 [diagnosis.json](diagnosis.json)，全程離線。

## 1. 實作前診斷

**(1) Mini 有沒有收到 parent passage 的完整內容？有。**
- BC-58 只從候選集裡的段落觸發擴充，所以引言段落 p0347 一定也在候選集。
- 在 MDLZ 營收題中，p0347 是第 8 段，Mini 收到全文共 304 字。p0349 是第 16 段，附有中性說明：「接在第 8 段的『the following:』之後……此位置不代表它在解釋什麼」。
- Mini 讀了兩段，仍把 p0349 標為 `net_sales` partial。**錯誤來自 Mini 的語意判斷，不是缺少上下文。**

**(2) Mini／Sol 的 Schema 有沒有指標或適用性欄位？有，但無法拿來核對。**

| 模型 | 欄位 | 問題 |
| --- | --- | --- |
| Mini | `source_basis`：只能填 `ending_inventory`、`grouped_balance_sheet_driver`、`operating_cash_flow_movement`、`inventory_policy`、`net_sales`、`unknown` 其中之一 | **沒有營業利益、營業利益率、淨利等值**。p0349 只能被歸成 `net_sales` 或 `unknown`。Mini 選了 `net_sales` |
| Mini | `role`（direct／partial／context／incompatible／unknown）、`limitation`（自由文字） | 不記錄段落在解釋哪項指標 |
| Sol | `target_basis`、`claims[].basis`（自由文字）、`support`、`reason` | 指標名稱由 Sol 自行命名，Python 無法驗證；Sol 也不會回報依據哪段引言 |

**(3) 為什麼這次沒有進入 Sol？**
- 路由規則（`stage6c-router-holdout/frozen.py` 的 `flags`）只在兩種情況把營收題送給 Sol：
  - Mini 標記的 basis 屬於已知衝突類別（`ending_inventory`、`inventory_policy`、`operating_cash_flow_movement`）。
  - 或是 basis 為 `unknown`。
- Mini 把 p0349 標成 `net_sales`，於是 T1、T2、T3 都是 False，Sol 不會被呼叫。
- 過去 4 次執行，MDLZ 營收題都沒有進入 Sol。營業利益題則因為 Mini 標 `unknown`，每次都進入 Sol。

**(4) 能否只用既有欄位、不增加 LLM 呼叫、不大改 Prompt 就修正？**
- 只用 LLM 欄位做不到：Mini 的 enum 沒有營業利益，Sol 的指標名稱是自由文字。
- 只用 Python 與既有結構欄位**可以**做到。可用的資料有：
  - 段落順序與 `section_path`。
  - BC-58 的引言判斷 `is_trigger` 與停止條件。
  - 擴充段落記錄的 `trigger_passage_id`。
  - 題目 ID（Q_REV、Q_OPI……）。

**(5) 同一段落直接出現在 Top 15 時，會不會繞過限制？會。**
- 盤點 8 份保存財報後，引言只有 1 個，就是 MDLZ p0347，它管轄 p0349、p0350、p0351。
- 其中 **p0350 在 18 筆題目紀錄中直接進入 Top 15**，例如營收題第 15、營業利益率題第 11、淨利率題第 8，完全不經過擴充。
- 這 18 筆都沒有被授權，但路徑確實存在。如果限制只附在「擴充進來的段落」上，就會被繞過。
- **因此指標限制必須依文件結構判定，不能依段落的進入途徑判定。**

**授權歷史**：引言管轄的段落中，曾經通過 Python 授權的只有兩筆：
- p0351 用於營業利益題，在 `bb9bd377` 和 `1c7a5f6b` 都是 partial。這是正確的，p0351 本身就寫了「increased operating income by $94 million」。
- p0349 用於營收題，在 `1c7a5f6b`。這就是 BC-62。

## 2. 兩種方案的比較

| 面向 | 方案 A：Python 依結構判斷 | 方案 B：沿用 Mini／Sol 做語意判斷，Python 負責授權 |
| --- | --- | --- |
| 做法 | 對每個候選段落，不論是從 Top 15 還是擴充進來，都往回查同一章節內是否有引言管轄它（沿用 BC-58 的觸發與停止規則）。用封閉詞表判斷引言點名的指標，與題目指標比對 | 擴充 Mini 的 `source_basis` enum，或在 Sol schema 加入「解釋的指標」、「依據的引言」欄位。路由新增條件：連到引言管轄段落時一律送 Sol |
| LLM 呼叫 | 不增加 | 會增加條件式 Sol 呼叫，每次約 USD 0.005–0.01 |
| Prompt／Schema | 不改 | 要改：Mini enum 或 Sol schema，會影響所有題目 |
| Python 能否驗證 | 能。指標來自原文引言的字詞，決定性，可離線重播 | 不能直接驗證。模型標籤只能當作建議，最後仍要 Python 依原文核對 |
| 錯誤授權風險 | 低，而且只會否決。風險在於詞表沒涵蓋的指標寫法，這時判為 unknown，再依規則否決 | 中。模型可能再次誤標，這次 Mini 看到完整上下文仍然判錯 |
| 泛化 | 規則和公司、指標無關，但**樣本極少**：8 份財報只有 1 個引言。詞表的覆蓋率在其他公司尚未驗證 | 語意理解較有彈性，但驗證需要付費重跑多家公司 |
| 修改範圍 | 一個新的小模組（約 80 行）、`run_s3_mvp.py` 約 6 行，BC-58 的管轄範圍抽成共用函式 | 修改 schema、prompt、路由規則，並重新驗證既有題目的 Mini／Sol 行為 |
| 驗收成本 | 離線測試、歷史重播、完整回歸都不花錢，之後只重跑 MDLZ（約 USD 0.11） | 需要付費重跑所有受影響題目，結果每次不同，也不容易做離線回歸 |

**推薦方案 A。** Python 只做「結構與字詞比對」：哪段引言管轄哪些段落，引言點名了哪個指標。不判斷因果，也不採信模型標籤。語意判斷仍交給 Mini／Sol，Python 只在原文能明確證明不一致時否決。方案 B 留作 MVP 之後的強化方向，可以和方案 A 並用，但不能取代它。

## 3. 方案 A 的規則

**題目指標**（依題目 ID 固定對應，不由模型決定）：

| 題目 | 指標 |
| --- | --- |
| Q_REV_001 | revenue |
| Q_OPI_001 | operating_income |
| Q_OPM_001 | operating_margin |
| Q_NET_001 | net_income |
| Q_NPM_001 | net_margin |
| Q_OCF_001 | operating_cash_flow |

其他題目不套用這道檢查。

**指標詞表**（封閉清單，比對時由最具體的開始）：
- adjusted operating income
- operating (income) margin
- gross margin、net margin
- operating income／operating profit／income from operations
- gross profit
- net income／net earnings
- operating cash flow／cash provided by operating activities
- revenue／net sales
- SG&A、effective tax rate、interest expense

營業利益與營業利益率屬於不同指標，調整後營業利益也是獨立指標。

**判定**（只處理受引言管轄的段落；不受管轄的段落維持原有規則）：

| 條件 | 結果 |
| --- | --- |
| 段落本身寫出題目指標，例如 p0351 寫了 operating income | 維持原授權 |
| 引言點名的指標包含題目指標，例如 p0349 用於營業利益題 | 維持原授權。如果引言點名多個指標，記錄 `multi_metric` |
| 引言點名了指標，但不含題目指標，例如 p0349、p0350、p0351 用於營收題，或 p0349 用於營業利益率題 | **拒絕**，原因 `financial_metric_mismatch` |
| 引言沒有點名詞表中的任何指標 | **拒絕**，原因 `unconfirmed_financial_metric` |

**其他保證**
- **只能否決**：不提高支持等級，不讓已拒絕的證據重新通過。和 BC-61 的作法相同。
- **與 BC-61 的關係**：兩道檢查依序執行，任一否決就成立，彼此不影響。淨利題仍會先經過 BC-61 的口徑檢查。
- **報告**：被拒絕的證據列入人工覆核清單，寫明引言 ID、引言點名的指標、題目指標。
- **管轄範圍**：直接沿用 BC-58 的停止條件（新章節、新主題標題、局部範圍字詞、跳過註腳、最多 3 段）。把 `expand` 的迴圈抽成共用函式，擴充和授權使用同一套定義。BC-58 現有的 12 項測試，可用來確認擴充行為不變。

## 4. 測試設計（全部離線）

**正向**
- p0351 用於營業利益題：維持 partial。
- p0349 用於營業利益題：維持模型原本給的等級（引言含 operating income）。
- 不受引言管轄的段落（例如 p0338 用於營收題）：不檢查。
- BC-61 的全部測試照常通過。

**反向**
- p0349 用於營收題：`financial_metric_mismatch`。
- p0350 從 Top 15 直接進入營收題：同樣拒絕，確認繞過路徑已經封閉。
- p0351 用於營收題：拒絕。p0351 寫的是營業利益，不是營收。
- p0349 用於營業利益率題：拒絕，營業利益不等於營業利益率。
- 引言只點名 Adjusted Operating Income，用於營業利益題：拒絕。
- 引言管轄的段落用於淨利題：拒絕。

**多指標、主題轉換與指標不明**
- 引言同時點名營收與營業利益，用於營收題：維持授權，並記錄 `multi_metric`。
- 管轄範圍內出現新的主題標題：標題之後的段落不受管轄，也不檢查。
- 換章節、局部範圍字詞、註腳：和 BC-58 的停止條件一致。
- 引言沒有可辨識的指標（例如「…due to the following:」前面只有「The change」）：`unconfirmed_financial_metric`。
- 只否決：輸入已被拒絕的證據時維持拒絕；輸入 partial 時不會升級為 direct。

**重播與回歸**
- 保存的全部題目紀錄重新跑授權步驟：只有 `1c7a5f6b` 的 MDLZ Q_REV_001 p0349 改變。p0351 用於營業利益題，在兩次執行中都維持授權。
- BC-58 擴充重播（6 家）結果不變。
- 完整 pytest：現有 277 項加上新增測試，全部通過。

## 5. 驗收與成本

| 步驟 | 成本 |
| --- | --- |
| 實作、離線測試、歷史重播、完整回歸 | 不需要 API 費用 |
| 重新凍結 runtime（fingerprint 會改變） | 需要專案開發者核准 |
| **只重跑 MDLZ**（依指示） | 約 USD 0.11，建議硬上限 USD 0.20。帳本目前約 1.03 / 2.00 |
| 重新核對 MDLZ 所有最終主張與引用品質 | 不需要 API 費用 |

UNP、ORCL、SHW、VZ 不重跑，原因如下：
- 新檢查只作用在引言管轄的段落，而這些公司的財報沒有任何引言。
- 歷史重播可以證明它們的授權結果不變。
- 最終 runtime 的五家結果會組合呈現：MDLZ 用新 runtime，其餘四家用 `1c7a5f6b`。兩者只差 BC-62 的模組，報告中會明確標示。

## 6. 限制

- 這次只修正「引言管轄段落」這一類錯誤。對一般段落做指標比對，仍由 Mini／Sol 與既有規則負責。
- 8 份財報只有 1 個引言，規則的泛化證據有限。詞表沒有涵蓋的寫法會判為 unknown 並否決，所以只會造成漏答，不會造成錯誤授權。
- Mini enum 缺少營業利益等值、路由規則不把營收題送 Sol，這兩點在 MVP 內不修改，列為已知限制。
