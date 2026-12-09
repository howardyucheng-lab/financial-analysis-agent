# 輕量 Scope Review｜介面與驗收準備

## 目前正式資料流

對 R2，Mini 讀取查核題、Requirements、候選原文與 section_path，輸出候選分類、Requirement 狀態、引用索引與會計基礎。B2 Router 只在 T2 或 T3 呈現已知 accounting basis 衝突或 unknown 時呼叫既有 Sol；Sol 收到 Requirement、全部候選及 Mini 評估，輸出會計基礎、期間、支持程度、逐字引用與原因。接著 `router.objective` 驗證引用／來源，再做 Period Alignment、`authorization_role()` 範圍檢查，最後 Registry、證據授權與 Final Answer。

已存在的 Sol Review Schema 沒有逐筆 `scope_alignment` 欄位，也沒有完整問題目標範圍／確定性定義欄位。要重用同一次呼叫，需要隔離擴充既有 Sol payload、Schema 和 prompt，再確保 Python 逐筆驗證；不能假設現有 B2 本來就有完成使用者要求的 Scope Review。CA／CL 的客觀報表分支可直接由 Python 處理，不必無條件呼叫 Sol。

## 先凍結的候選比較規格

三組均使用相同保存問題、候選、Mini 判斷及同一版目標期間與字典；比較單位是原本準備作為支持性證據的段落，而非全部檢索結果。基礎客觀引用及 period 條件須保留，Sol 不得推翻已確定的 Python 限制。

- Baseline：現行 B2 與現行授權，不新增 Scope Review。
- A：沿用既有 B2；只有候選範圍不明、標題與目標有可觀察衝突，或現有授權回報 unconfirmed／different scope 等疑慮才觸發。A 的精確觸發欄位必須實作前凍結並在沒有答案標籤下重播；既有 B2 已呼叫時合併在同一次 Sol 呼叫中，不新增獨立 Agent。不能以標註答案或 Sol 結果當 Router 輸入。
- B：對通過來源與期間前置檢查、被 Mini 或既有 Sol 提議支持的段落逐題批次覆核；覆核後仍執行 Python 既有授權。對前期-only 段落應由既有期間規則排除，不為了覆核範圍而重新納入。

`aligned` 僅代表進入原授權；`partial` 必須保留來源明示的支持範圍與缺口；`mismatch` 拒絕該主張；`unknown` 不得直接支持並保留缺口。逐字引用、ID、accession 與來源 URL 必須由 Python 核對；使用固定索引映射較安全。Sol 自報或引用存在不等於獨立語意核准。

## 保存案例與待人工核對預期

`scope-review-cases.json` 保存問題、原始候選、來源與既有 Mini 輸出（可得時），並凍結來源 SHA-256。下列預期是從既有資料整理的候選參考，**本輪未完成新的獨立人工核准**，不得直接當作已批准 Golden Set。

| 案例 | 預期核對重點 | 備註 |
| --- | --- | --- |
| CAT OCF | MP&E p0342 不直接支持合併；p0323 保留合併支持 | 原始財報 MP&E 排除 Financial Products，保存了 section_path |
| Apple REV | p0287 僅美洲營收，保留 partial，不擴張為合併原因 | 保存的是已授權原文片段，section_path 尚未確認 |
| Starbucks INV | OCF 存貨調整不能作期末餘額原因 | accounting basis 控制，不是單獨的 scope 成功案例 |
| KO CA | FY2024-only 說明不當成 FY2025 原因 | 先走 period 控制；不必強行呼叫 Sol |
| Microsoft REV | 全公司與部門段落分別確認支持範圍 | 保存資料曾用於 Router 實驗；非已證明獨立 Scope holdout |
| Microsoft REV segment-only | 只能支持局部；須核對原始財報 | 保存 fixture 未附 section_path，也曾參與 Router 實驗 |

Microsoft 可作跨公司控制，但其獨立性不足，不能說已滿足未參與 Scope 開發的樣本外驗收；還需尋找並人工核准真正新公司。Apple 與 Microsoft 應先補原始段落／section_path；未核對前標示 Unknown。不得因這些控制未就緒就刪除或更改預期。

## 預算與 Token 預估

共享 USD 1 驗收帳本目前已結算或保留 USD 0.67862365，剩約 USD 0.32137635；含 4 筆 unknown_usage 保留，實際帳單可能不同。o200k_base 對六筆現有候選 payload 計 1,867 tokens，單筆 187–590；這只計 payload，不包括 Scope Prompt、Schema、模型內部封裝，也未確認為 Sol 實際 tokenizer。完整逐例數字見 `token-estimates.json`。

按照既有本地閘門的保守參考 Sol 輸入 USD 5／百萬、輸出 USD 10／百萬，若最多 6 次 Sol、每次最多 1,500 output tokens，並假設總輸入 6,000–12,000 tokens，估算增量約 USD 0.120–0.150；這是排程估算，不是正式預留或帳單。正式 Standard 短上下文公開價格為 input USD 2、output USD 10／百萬 tokens；快取寫入與服務層可能不同，本地閘門沿用較保守價格：[OpenAI Sol 模型價格](https://developers.openai.com/api/docs/models/gpt-6.2-sol)。最大輸出與實際每次請求必須經共享閘門事前預留；帳本不足或用量未知時停止。此估算未包含新公司的檔案／Embedding、額外 Mini、最終答案、重試及更大候選，須先去重並重新計算，不能保證整個正式驗收在剩餘預算內完成。

本輪無付費 API、無正式流程修改；未跑 A/B，沒有可報告的錯誤授權率或有效證據損失率。下一步先完成上述原文與人工預期核對、補新公司並凍結觸發條件，再用共享預算閘門進行小樣本比較；如果基準無等效保存 Sol 或實際模型條件不同，要先標註不可比，不得把模擬結果當成真實模型驗證。
