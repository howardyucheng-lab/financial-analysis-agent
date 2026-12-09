# Hybrid Scope Discovery｜A. Ingestion Scanner 離線實驗

## 目的與結果

預期先依 iXBRL TextBlock 定位合併政策、列報基礎及部門資訊，再嘗試 FilingSummary 與章節／既有候選備援。原文僅作為後續判讀的候選，不自動確定財務範圍或核可狀態。本次使用 CAT、Apple、Walmart 保存的 HTML；無 LLM 或 Embedding 呼叫，不修改正式 S3 或 B–E 模組。

| 公司 | iXBRL 來源紀錄 | section_path 來源紀錄 | 既有格式來源紀錄 | 去重後候選 | 粗估文字 token |
| --- | ---: | ---: | ---: | ---: | ---: |
| CAT | 90 | 302 | 52 | 400 | 35,879 |
| Apple | 38 | 13 | 10 | 47 | 1,422 |
| Walmart | 113 | 3 | 1 | 109 | 9,214 |

來源紀錄可重複指向同一候選，故各欄不應相加；CAT 另帶入 15 筆已保存 semantic candidates。token 為英文字元數除以四的非常粗略估算，只含候選文字，不含 JSON、Prompt 或模型輸出，不能用作費用上限。CAT 數量大，不應假定單次模型呼叫一定容納得下。

## 實際定位

- CAT：`OrganizationConsolidationAndPresentationOfFinancialStatementsDisclosureAndSignificantAccountingPoliciesTextBlock`、`ConsolidationPolicyTextBlock`、`SegmentReportingDisclosureTextBlock` 等；MP&E 排除 Financial Products 的定義可在前述首個 TextBlock 的 continuation `id:f-476-1/leaf:4` 找到。既有名詞格式亦找回其他出處。
- Apple：`BasisOfPresentationAndSignificantAccountingPoliciesTextBlock`、`SegmentReportingDisclosureTextBlock` 等；列報基礎中的合併財報及全資子公司文字位於 `id:f-361-1/leaf:1`，也能對應保存的段落 `0000320193-25-000079-live-p0276`。
- Walmart：`OrganizationConsolidationAndPresentationOfFinancialStatementsDisclosureTextBlock`、`ConsolidationPolicyTextBlock`、`SegmentReportingDisclosureTextBlock` 等；合併原則及其內文位於 `id:f-476-1/leaf:3–4`，同一標題亦由 `id:f-478/leaf:0` 定位。

以上 Concept 均為 HTML 實際出現的 QName，其他命中包含部門表格、調節及 Walmart 自訂 Concept，完整清單見 JSON。HTML 引用的公司 schema 分別是 `cat-20251231.xsd`、`aapl-20250927.xsd`、`wmt-20250131.xsd`；相應 taxonomy schema／版本檔案未保存，本次不能獨立驗證 Concept 定義、taxonomy 版本相容性或是否缺漏。位置為本次 HTML 中的 iXBRL ID 與 leaf 索引，不一定是 SEC 網頁可直接點擊的永久錨點。

## 三層定位與驗收限制

1. **iXBRL**：三家公司均命中；支援 continuation、巢狀 TextBlock 及精確文字去重，保留各次來源。實際候選仍需人工核對，Metadata 不代表財務範圍已確認。表格內容與跨節文字的切分尚未充分驗證。
2. **FilingSummary**：保存資料沒有同 accession 的 `FilingSummary.xml`、其 R*.htm 或完整 taxonomy 文件。功能以模擬 XML、同 accession 與原文完全一致的段落做基本測試，未完成三家真實檔案驗收；原始文字相符也未必有唯一位置。若需驗證，須另外取得各財報同 accession 的 FilingSummary.xml、其中指向的 R*.htm，以及相應 taxonomy schema；本輪未下載。
3. **文字備援**：使用現有 Parser 的 section_path 各層及標題模糊匹配、既有名詞定義格式，並允許提供已保存語意檢索候選。Apple、Walmart 本次未提供已保存 semantic candidates。既有 section_path 可能誤繼承，例如 Apple 上述段落帶入的 cash-flow 標題，應視為未驗證上下文，不能作為已確定範圍。

已核對 Golden Case 僅 CAT 的 MP&E 排除 Financial Products 一項：**1/1 定義找到**，共四筆原文位置；不可把四個副本計為四個獨立 Golden Cases。Apple、Walmart 沒有事先獨立核准的完整 Gold Set，覆蓋率為 Unknown，不以定位到相關文字宣稱完整召回。沒有進行 Scope Dictionary 的 Sol 分類或授權正確性評估。

## 測試與待處理

離線 pytest：3 passed，涵蓋合成的巢狀與 continuation、去重、同 accession 的 FilingSummary 原文比對，以及非最後一層 section_path。真實 FilingSummary、外部 schema 驗證、HTML 表格內定義、更多公司及既有語意排名的完整性均未驗證。需要補足來源錨點與候選上下文、降低 CAT 候選量，再由使用者確認是否進一步驗證；不得將候選直接當作已核可 Scope Dictionary。
