# S3 Stage 5B｜Controlled Cross-Encoder Evaluation

## 範圍

四題各自固定候選的 Evidence ID、原文與 Metadata，四組只改變 Query 與排序模型。Q_OCF 沿用已保存的雙 Query 合併 14 個 Paragraph；其餘三題使用 Stage 1 A15（含表格）。這些候選池在各題的 A、B、C、D 完全一致，但題目之間候選池生成方式不同。

A＝Original Question＋Embedding Cosine；B＝Original Question＋Cross-Encoder；C＝Requirement R2＋Embedding Cosine；D＝Requirement R2＋Cross-Encoder。

| 題目／已核對代表證據 | A | B | C | D |
|---|---:|---:|---:|---:|
| Q_OCF R2／p0487 | 4 | 1 | 11 | 1 |
| Q_REV R2／p0407 | 7 | 2 | 14 | 9 |
| Q_OPM R2／p0399 | 5 | 3 | 4 | 1 |
| Q_INV R2 | Unknown | Unknown | Unknown | Unknown |

每題代表證據只有一筆，不是完整標註的直接證據集合。這三筆分別在 A/B/C/D 的代表證據 Recall@5 為 OCF 1/1、1/1、0/1、1/1；REV 0/1、1/1、0/1、0/1；OPM 四組均為 1/1。Recall@10 為 OCF 1/1、1/1、0/1、1/1；REV 1/1、1/1、0/1、1/1；OPM 四組均為 1/1。這些只是已核對代表證據是否入選，完整 Recall 與 Precision 均為 Unknown。

相對 A，C 的 OCF p0487、REV p0407 排出前 10，屬這兩筆代表證據的排名退步。B 與 D 三筆代表證據均在前 10，不能因此推論其他證據沒有 Regression。Q_INV 的 p0648、p0487 分別為 A/B/C/D 的 3/3/2/1 與 9/8/12/14；兩者分別是存貨準備背景和現金流口徑，均不作為期末存貨變動原因的直接 Golden Evidence。

## 控制變因觀察

- Query Effect：A 對 C 比較同一 Embedding 模型。OCF 代表證據 4→11、REV 7→14、OPM 5→4。
- Model Effect：A 對 B 比較 Original Query，代表證據分別 4→1、7→2、5→3；C 對 D 比較 R2 Query，分別 11→1、14→9、4→1。
- 交互影響：模型帶來的排名變化隨 Query 不同，例如 OCF A→B 改善 3 名，C→D 改善 10 名；排序名次是序數，這些差異只作本案例觀察，不能推論統計顯著或跨題普遍效果。

固定模型 revision 233902d25c440f23af6f7d6e94d2946bac0bee0a，weights SHA-256 821d1aa69520101d6e0737f78a042ae25b19e5cb9160701909d10434f4aeb0ae。CPU 14–15 段單次推論各約 0.14–0.22 秒。沒有 LLM 呼叫。成功的 Embedding 批次呼叫一次、83 tokens；另有一次相同請求因結果儲存路徑錯誤而未落盤，其 token 用量未保存。

本次只驗證三筆人工核對代表證據與存貨題限制，不宣稱完整 Precision、Recall 或全面沒有 Regression。完整候選、分數與四組排名保存在 result.json。
