# Stage 6C｜Evidence Span Extraction Test

## 方法

A 使用 [保存的五次短引文回應](../stage6c-basis-recognition/README.zh-TW.md)。B 只改提示中的摘錄指令，允許可完整表達因果的連續原文。已逐題斷言 payload 與索引一致，兩組模型回應 metadata 的版本相同。B 明確指定 gpt-5.4-mini-2026-03-17 快照以對齊 A。Accounting Basis Schema 和 Guard 沿用。這是歷史對照，每題每版各一次。

| 案例 | 短引文 A | 證據片段 B | 模型支持角色或狀態的問題 |
|---|---|---|---|
| Walmart p0443／期末存貨 | 引文漏掉銷售成長，Guard unresolved | 同一句保留存貨與應收帳款並列、與銷售成長相關、部分抵銷缺口增加。原文覆核後 Guard partial | 模型仍回 R2 unsupported 且附引用，與 partial link 不一致 |
| Starbucks p0487／期末存貨 | Guard incompatible | 仍為 incompatible，引文屬現金流調整 | 模型仍誤標 partial |
| Starbucks p0648／期末存貨 | Guard context | 仍為 context，未提供原因 | 模型仍誤標 link partial，而 R2 unsupported 卻附引用。摘錄也過長 |
| Starbucks p0487／OCF | 摘錄未列完整抵銷因素 | 同一連續片段涵蓋兩期、淨利下降、存貨增加、處分／減損相關調整與應付帳款。原文覆核後 Guard supported | 模型 direct／supported 與原文一致 |
| Costco FY2025 淨銷售 | 多個短句分別支持部分因素 | 同一連續片段涵蓋可比銷售、購物頻率、平均客單及新倉庫銷售。原文覆核後 Guard supported | 模型 direct／supported 與原文一致 |

Walmart、Starbucks OCF、Costco 三個摘錄目標均達成。B 的會計口徑 5/5 與原文核對一致，A 也是 5/5。B 的五筆引文皆逐字存在，Requirement／Evidence 索引全部通過。缺少獨立來源覆核時仍是 unresolved。覆核由此輪助理對照原文，狀態 provisional。部分與完整支持的 Guard 結果皆以單筆連續原文為依據。

A 保存用量 5,025 tokens。B 五次新呼叫 5,541 tokens，增加 516（約 10.3%）。比較含輸入與輸出用量，不能視為普遍成本。正式 S3、Guard 與多證據聚合維持原狀。這輪能確認摘錄較完整，模型對支持角色與 Requirement 狀態的問題仍在，暫不替換 Guard。

逐題 JSON 保存實際提示、來源與回應。comparison.json 包含 A／B、覆核理由和 token／延遲。使用專案 Python 執行 run.py；已有 JSON 會跳過。review.py 重播本輪覆核，若原回應引文變更，須重新對照原文。
