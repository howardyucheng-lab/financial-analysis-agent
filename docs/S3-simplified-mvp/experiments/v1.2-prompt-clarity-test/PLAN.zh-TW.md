# 小實驗：把 Prompt 寫清楚，能不能減少「答非所問」

日期：2026-12-28。狀態：**免費的準備已完成，等待付費核准**。

## 要回答的問題

題目問營業利益的**金額**，但段落的原因是寫給營業利益**率**的。第二個模型常把這種段落標成「部分支持」。加上更清楚的說明之後，它會不會改成「不支持」，而且不誤拒正確的段落？

## 兩種 Prompt

系統提示詞、輸出欄位和段落完全相同，只有這一題的要求文字不同。

| | 內容 |
|---|---|
| **現在** | Identify management explanation of consolidated operating income change and distinguish segment-only drivers. |
| **更清楚** | 原文不變，後面加三句 |

加上的三句：

1. **定義部分支持**：Partial means that the filing states a reason for part of the change in *(目標指標)* itself.
2. **說明不算的情況**：If a passage reports *(目標指標)* but gives its reasons for another measure, for example for a ratio when the question asks about an amount, or the reverse, the support is none, not partial.
3. **先說清楚原因屬於誰**：In basis, name the measure that the stated reason explains, not every figure the passage mentions.

## 案例

| 題目 | 次數（每種 Prompt） | 應採用 | 應拒絕 |
|---|---|---|---|
| Starbucks 營業利益（金額） | 5 | — | **p0273**：有金額，但原因是寫給比率的；另有 4 段部門資料 |
| Starbucks 營業利益率 | 3 | **p0273（同一段文字）** | 4 段部門資料 |
| Mondelez 營業利益（金額） | 3 | p0351：匯率項目使營業利益增加 9,400 萬 | p0352：原因是寫給比率的 |
| RTX 營業利益（金額） | 3 | p0305：直接說明金額的原因 | — |

全部是開發時用過的財報。**沒有使用 76 段驗證資料和 9 家保留公司。**Starbucks 和 RTX 的判斷沿用先前的標籤；Mondelez 兩段是我依你核准的原則判讀，還沒有經你確認。

## 判定標準（呼叫之前固定）

| # | 標準 |
|---|---|
| T0 | 用現在的 Prompt，p0273 的錯誤 5 次中至少出現 3 次。否則沒有東西可以比較，結論是「無法判斷」 |
| T1 | 用新的 Prompt，模型 5 次都不採用 p0273 |
| T2 | 用新的 Prompt，每一段應採用的證據每次都採用 |
| T3 | 加上程式規則和名稱比對之後，沒有任何錯誤授權 |
| T4 | 模型引用 p0273 時，寫出的指標是比率，讓程式能夠比對 |
| T5 | 沒有失敗的呼叫 |

- T0、T1、T2 都通過 → 這個寫法值得加進驗證計畫的步驟 2。
- T1 通過但 T2 沒有 → 寫法太嚴，不採用。
- T1 沒有通過 → 只靠 Prompt 不夠。

**限制**：只有 3 家看過的公司，每題 3～5 次。結果可以支持或否定這個寫法，不能證明它對新公司有效。

## 費用

28 次呼叫，只呼叫第二個模型。估計 USD 0.39，上限 USD 0.50。達到上限、輸入有變或程式有變就停止。不重跑。
