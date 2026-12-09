# Stage 6C｜Structured Reasoning + Structured Output A/B

## 方法

A 為保存的原版 indexed_classification，B 使用同一題目、同一段原文與相同已驗證財務指標，在 passage review 新增 accounting_alignment：question_target、evidence_basis、relationship、sufficiency、reason。B 使用 Literal 的 unknown 表達不確定性，沒有要求輸出冗長思考過程。各段保留原有 relevance、reason、limitation、Requirement status 與 evidence_indices，Python 將索引還原 Evidence ID。

A 使用此前保存的模型輸出，B 新呼叫一次，非同時配對。這是 evaluator 層級比較，沒有修改或呼叫既有 Python Guard，沒有重新檢索、Embedding、Merger 或 Final Answer。每組僅一段、一次回應。

## 結果與原文核對

| 固定輸入 | A 的 R2 | B alignment／R2 | 人工原文判斷 |
|---|---|---|---|
| Walmart p0443 | partial | partial／partial，引用 p0443 | 有部分線索但 B 的簡短理由未寫出與銷售成長的關係；它說存貨增加「contributed to the working capital deficit」，忽略原文是部分抵銷缺口增加，方向需要修正。未達完整語意驗收。 |
| Starbucks p0487 | supported | partial／partial，引用 p0487 | 識別出現金流量口徑，但 p0487 的存貨調整不能直接支持期末存貨餘額變動。partial 容易被誤認為期末原因部分支持，仍須 Guard 或人工確認。 |
| Starbucks p0648 | unsupported | alignment=partial，R2=unsupported，無 R2 引用 | 原文是存貨政策與準備餘額，R2 不支持；alignment 的整題 partial 容易混淆，須限定它只代表背景，不能升格 R2。 |

Walmart 原文指出短期借款和應付帳款增加推高營運資金缺口，增加的存貨和應收帳款則部分抵銷這個影響；後兩者與較高銷售成長有關。不能說存貨增加推高缺口，也不能把銷售成長當作存貨增加的唯一或已分別量化原因。

B 的三次嚴格輸出都成功解析，固定 passage 欄位、索引映射與 Requirement 狀態完整，Schema 成功率 3/3。B 三題的 alignment.sufficiency 與 R2 status 在前兩題都是 partial，政策題則為 partial／unsupported；因 passage 對問題可有背景資訊而不支持 R2，必須明確分辨判斷粒度，不能把前者直接映射為後者。

B 的 R1 也出現來源風險：Walmart p0443 與 Starbucks p0487 都被當作 R1 證據 ID，但 R1 的兩期金額實際來自 supplied verified_python_metrics，而非引用段落本身。這是數值來源／引用錯配，不能依 schema 成功就視為正確。原始 output 保存在逐題 JSON。

A 歷史呼叫各為 1,240、1,229、1,177 tokens；B 新呼叫為 1,613、1,621、1,555 tokens，A 合計 3,646，B 合計 4,789（增 1,143 tokens）。A／B 的延遲分別為 Walmart 2.90／3.14、Starbucks 現金流 2.73／1.91、政策 1.43／2.76 秒；各一次，不能作穩定延遲推論。B response metadata 的模型為 gpt-5.4-mini-2026-03-17，finish_reason 均 stop。

## 結論

不建議替換舊 Guard 或進入正式整合。新欄位提供了可審核的口徑描述，但 Walmart 方向／因素不完整、Starbucks 現金流被 partial 引用，以及 R1 引用與 verified metrics 不對應，均須修正或加入獨立來源驗證。p0443 是固定輸入，不能當作 Retrieval 已找回。沒有人工核對的真實直接期末原因 positive case，該類結果尚未驗證。此結果均為小樣本 provisional，不代表跨公司泛化。
