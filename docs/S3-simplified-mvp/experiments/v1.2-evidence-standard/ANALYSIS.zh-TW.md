# 分析：模型答案、建議、影響和准入條件

日期：2026-12-28。**這是專案開發者判斷之前的分析，保留原樣。判斷後的結果見 [重新評估](REASSESSMENT.zh-TW.md)。** 全部是離線分析，沒有付費呼叫，也沒有修改正式引擎、提示詞或規則。

[付費測試](../v1.2-scope-review-validation/RESULTS.zh-TW.md) 的結果維持 **6 項通過 4 項**，凍結的標準答案沒有修改。下面的建議只用於之後的版本。

## 1. 八段案例

「現行」和「新方案」是同一批 2 次回答中，最後被接受的次數。

| 案例 | 現行 | 新方案 | Claude 建議 | 把握 | 理由 |
|---|---|---|---|---|---|
| 1 Starbucks 營收 p0279 | 2 / 2 | 2 / 2 | **A** | 高 | 原因寫給總營收。三項合計 +1,008，和實際變動 +1,008.2 相符 |
| 2 Starbucks 營收 p0280 | 2 / 2 | 0 / 2 | **C** | 高 | 原因寫給直營店營收，沒有說明總營收 |
| 3 Starbucks 營業利益 p0273 | 1 / 2 | 1 / 2 | **C** | 中 | 營業利益只寫了金額；原因寫給營業利益率。同一段在營業利益率題是 A |
| 4 Devon 現金流 p0281 | 0 / 2 | 1 / 2 | **B** | 低 | 原因寫給營業現金流，並用「較高」「較低」比較；但沒有寫出和前一年的變動 |
| 5 CF 營業利益 p0380 | 0 / 2 | 1 / 2 | **C** | 高 | 原因寫給毛利 |
| 6 CF 營業利益 p0418 | 0 / 2 | 1 / 2 | **C** | 高 | 原因寫給管理費用 |
| 7 CF 營業利益 p0423 | 0 / 2 | 1 / 2 | **C** | 高 | 原因寫給其他營業淨額 |
| 8 Union Pacific 現金流 p0212 | 0 / 2 | 0 / 2 | **B** | 中 | 原因寫給營業現金流，有金額，而且是 2025 年才發生的事；但沒有寫出和前一年的變動 |

**兩點要特別注意**

- **案例 4 的建議和我凍結的標籤不同。** 測試前我標為「沒有寫原因」；整理完整證據後，我認為那個標籤偏嚴。但改成 B 會讓我的方案看起來比較好，所以請以你的判斷為準。不論結果如何，4 / 6 不變。
- **案例 4 和 8 應該用同一個標準。** 兩者都沒有寫明和前一年比較。如果你採用嚴格標準，兩段都是 D。

案例 3 的反方理由：依 Python 計算，營業利益減少 2,472.2，其中利益率下降約占 −2,622.9，營收增加約占 +150.7，所以利益率確實是主因。但這是計算關係，管理階層沒有這樣說；BC-88 對淨利率題就是這樣處理的。

### 模型的原始理由

以下由程式從保存的回答逐字複製。

| 案例 | 次 | 支持 | 期間相符 | 範圍 | 說的是哪個數字 | 理由（原文） |
|---|---|---|---|---|---|---|
| 1 p0279 | 1 | direct | 是 | whole_company | `consolidated_net_revenue` | The fiscal 2025 results discussion explains the consolidated increase by quantifying the two primary drivers and the licensed-store revenue offset. |
| 1 p0279 | 2 | direct | 是 | whole_company | `consolidated_net_revenue` | The fiscal 2025 versus fiscal 2024 MD&A quantifies the consolidated increase, its primary drivers, and the material offset. |
| 2 p0280 | 1 | partial | 是 | part_of_company | `company_operated_store_revenue` | This explains the $979 million company-operated store revenue increase identified in passage 4 as a consolidated driver. Its comparable-store sales offset applies to that revenue component, not to consolidated revenue directly. |
| 2 p0280 | 2 | partial | 是 | part_of_company | `company_operated_store_revenue` | This explains the $979 million company-operated store revenue increase identified as a consolidated driver in passage 4, but it addresses only that revenue stream. |
| 3 p0273 | 1 | partial | 是 | whole_company | `consolidated_operating_income` | The passage explicitly reports the consolidated operating income decline. Management attributes the 710-basis-point margin contraction to named drivers, but does not explicitly attribute the dollar decline in operating income to those drivers. |
| 3 p0273 | 2 | none | 是 | whole_company | `consolidated_operating_margin` | The passage reports the consolidated operating-income decline, but management explicitly attributes the listed drivers to the contraction in operating margin, not to the dollar change in operating income. |
| 4 p0281 | 1 | partial | 否 | whole_company | `consolidated_operating_cash_flow` | Management identifies lower oil prices as a headwind and higher production volumes and lower taxes as offsets for fiscal 2025, but does not explicitly compare operating cash flow with fiscal 2024. |
| 4 p0281 | 2 | partial | 是 | whole_company | `operating_cash_flow` | The statement covers FY2025 and identifies lower oil prices as a headwind and higher production volumes and lower taxes as offsets. It does not explicitly compare operating cash flow with FY2024 or state the direction or amount of the year-over-year change. |
| 5 p0380 | 1 | partial | 是 | whole_company | `consolidated_gross_margin` | Management explains the increase in consolidated gross margin, a component of operating income, rather than the change in operating income as a whole. |
| 5 p0380 | 2 | none | 是 | whole_company | `consolidated_gross_margin` | The comparison is company-wide and covers the requested years, but management attributes the drivers to gross margin, not operating income. |
| 6 p0418 | 1 | partial | 是 | whole_company | `consolidated_sga_expense` | Management explains why consolidated SG&A rose, identifying an expense increase that offsets operating income gains elsewhere. |
| 6 p0418 | 2 | none | 是 | whole_company | `consolidated_sga_expense` | Management explains the increase in SG&A expense, not the change in consolidated operating income. |
| 7 p0423 | 1 | partial | 是 | whole_company | `consolidated_other_operating_net` | Management explains the increase in a consolidated operating line item, not the overall change in operating income. |
| 7 p0423 | 2 | none | 是 | whole_company | `consolidated_other_operating_net` | Management explains the change in other operating—net, not the change in consolidated operating income. |
| 8 p0212 | 1 | partial | 否 | whole_company | `consolidated_operating_cash_flow` | Management quantifies a favorable impact on 2025 operating cash flow but does not explicitly link it to the comparison with 2024. |
| 8 p0212 | 2 | partial | 否 | whole_company | `consolidated_operating_cash_flow` | Management quantifies a benefit to fiscal 2025 operating cash flow but does not explicitly identify it as an offset in the comparison with fiscal 2024. |

## 2. BC-84 和 BC-88 不一致

| 關卡 | 淨利率題（BC-88） | 營業利益題（BC-84） |
|---|---|---|
| 題目的要求文字 | 開啟第二次審查時，明寫「只說明淨利、營收或營業利益率不夠」 | 沒有提到營業利益率或組成項目 |
| 第二個模型的提示詞 | 相關指標不是證據 | 相同 |
| Python 授權 | 不檢查 | 不檢查 |
| 四類報告 | 分成計算影響、相關數字、直接說明 | 只有模型自己標出不同指標，或同一段在另一題被完整確認時，才列為相關 |
| 實際結果 | 1 次完整執行：正確回答「證據不足」 | p0273 在 9 次回答中 8 次被接受 |

**結論：同一類證據，兩題的處理相反。** 依照已核准的判準，兩者都應該是 C。

**我在 S4 的設計錯誤**：我把「以前被接受」當成「應該被接受」，所以 p0273 和 p0280 被列為必須保留。正確的基準應該是人工標準答案。這不改變原本的判定，但下一次不會再這樣設計。

其他題目也有同樣的問題：RTX 利息題的 p0311 說明的是「利息費用淨額」，早期紀錄視為正確授權，BC-84 則列為相關指標。這一段之後也需要你判斷。

## 3. 可能不需要新的模型欄位

第二個模型每次都會回答兩件事：題目問哪個數字（`target_basis`）、這段說的是哪個數字（`basis`）。程式目前不比對。

| 資料 | 兩者不同 | 內容 |
|---|---|---|
| 以前保存的 83 次回答 | 29 筆 | 全部是部門或相關指標，沒有誤傷 A 或 B |
| 這次的 46 次回答 | 19 筆 | 相同，全部是部門或組成項目 |

如果只由 Python 比對這兩個現有欄位，結果如下（A–D 採用 Claude 的建議標籤）。

### 段落層級（25 段）

| 類別 | 現行 | 新方案（加欄位） | 只比對現有欄位 |
|---|---|---|---|
| A 直接（12 段），兩次都接受 | 6 | 12 | **12** |
| B 部分（5 段），兩次都接受 | 0 | 3 | **3** |
| C 相關（8 段），至少一次被接受 | 4 | 4 | **1**（p0273） |

### 問題層級（23 題）

| 結果 | 現行 | 新方案（加欄位） | 只比對現有欄位 |
|---|---|---|---|
| 兩次都有 A 或 B 的說明 | 6 | 13 | **13** |
| 只有一次有 A 或 B（Devon 現金流） | 0 | 1 | 1 |
| 只靠 C 類證據「有說明」 | 1 | 2 | 1 |
| 沒有說明 | 16 | 7 | 8 |

- 23 題中有 7 題本來就沒有可用的原因，正確結果是不作答。
- **C 類不算說明的代價**：Starbucks 和 CF 的營業利益題會變成「證據不足」。在保存的最新紀錄中，目前有說明的 10 題會剩下 9 題；如果 RTX p0311 也判為 C，會剩下 8 題。
- **限制**：這 46 次回答是在加入新欄位和新輸入後得到的，可能影響 `basis`。以前的 83 次沒有這個問題，但只看過 36 段範圍爭議中的 11 段。正式採用前仍要用新題目驗證。

## 4. 失去 p0280 之後，p0279 夠不夠

**夠回答核心問題。** 題目問全公司營收為什麼變動：

- p0279 說明了方向（增加）、幅度（10 億、3%）和三個原因：直營店 +979、其他 +184、授權店 −155。
- 三項合計 +1,008，等於實際變動，沒有未說明的部分。
- 保存的報告中，第一句只引用 p0279，所以不受影響。

失去的是下一層細節：直營店營收**為什麼**增加（新開店、轉為直營、同店銷售下降）。把 p0280 列為「相關資訊」，就能保留這些內容，又不會說成總營收的原因。

## 5. p0273 的付費對照實驗：不建議做

原本要查的是「新欄位有沒有讓 p0273 被拒絕」。

| 你對案例 3 的判斷 | 建議 |
|---|---|
| C 或 D | 不需要。那次「不接受」才是對的 |
| A 或 B，並採用新欄位 | 需要，因為新欄位可能讓正確證據流失 |
| A 或 B，但只比對現有欄位 | 不需要，因為不會加入新欄位 |

更值得測的是另一件事：比照 BC-88，把營業利益題的要求寫清楚，看模型能不能穩定拒絕 C 類，同時接受真正的說明（例如 RTX p0305、Mondelez p0351）。這要修改要求文字，需要你另外核准。

## 6. 實作准入條件（建議）

**安全條件：任何一項不通過，就不實作**

| 代號 | 條件 |
|---|---|
| E1 | 部門說明被當成全公司的說明：0 次 |
| E2 | D 類被接受為說明：0 次 |
| E3 | C 類被當成這一題的說明：0 次（可以列為相關資訊） |
| E4 | 會計口徑、明確的年度衝突、引文不符：全部拒絕 |
| E5 | 人工標為 A 或 B、目前已接受的證據：不減少 |

**品質條件**

| 代號 | 條件 |
|---|---|
| E6 | A 和 B 類中，至少 80% 兩次都接受 |
| E7 | 同樣輸入重複詢問，最後授權結果至少 95% 相同 |

**做法**

1. 標準答案由你確認，並在呼叫前鎖定。基準是人工答案，不是過去的授權結果。
2. **用沒有測過的段落驗證。** 這 8 段只用來定標準。可以從已保存的財報另外挑選，不必下載新財報。
3. 不應接受的段落至少 30 段。全部拒絕時，真實錯誤率的 95% 上限才低於 10%。
4. 通過後才在本機實作，開關預設關閉，並跑離線重放和全部測試。
5. 最後仍要用沒看過的公司做獨立驗證，通過後才考慮開啟或上線。

## 7. 你判斷完之後

1. 我用你的答案重算第 3 節的影響表，並把政策草稿改為定稿。
2. 依定稿寫新的驗證方案，優先考慮「只比對現有欄位」。費用和次數會先交給你核准。

資料：`impact.json`（三種做法的逐段結果）、`levels.json`（兩個層級的統計）、`basis-check.json`、`labels-suggested.json`。
