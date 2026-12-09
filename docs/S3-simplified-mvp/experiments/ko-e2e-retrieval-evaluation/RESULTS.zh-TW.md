# S3 MVP｜KO 正式 E2E 與 PEP／KO 評估

## KO 實跑

2026-12-07。確認現行正式程式、Prompt、Schema、模型配置、題庫及授權依賴與 PEP 候選版一致，內容指紋為 `952e04a4d565ba5df1271f364bc9282fedcede8e83fec956de25794469cd9ab2`，直接沿用同版 181 項回歸結果。由正式 One-click 選定 KO FY2025 `0001628280-26-010047`，比較 FY2024 `0000021344-25-000011`，派送至正式 MVP。只執行一次。保存的兩份 10-K 與 Company Facts 雜湊留存，SEC 查詢由凍結回應重播。重新建立財報 Embedding，沒有沿用歷史向量或模型結果。

13 項訊號有 10 項可計算。只有 `weak_cash_conversion` 觸發，FY2025 比率約 **0.5652**，自動選出 **Q_OCF_003**。兩期歸母淨利、OCF 等 16 筆篩選金額均核對原表錨點。Q_OCF_003 為 Python 原表調節題，11 列核對成功，FY2025 合併淨利起點與調節項加總為 **USD 7,408M**，與 OCF 小計一致，兩項 Requirement 通過。兩項利息保障及現金流對長債惡化仍保留缺口。此路徑依正式分支跳過查詢 Embedding、敘事檢索、Mini、Sol 與 Final Answer，仍產生 Registry 及正式報告。

KO 8 次財報 Embedding，共 **109,626 tokens**，無模型評估或組答呼叫，完整執行 **24.17 秒**。獨立 E2E 帳本從 USD 0.03000742 增至 USD 0.03219994，KO 增量估計 **USD 0.00219252**，低於單公司 USD 0.50 上限。USD 2.00 總帳本剩 **USD 1.96780006**。

[KO Preflight](preflight.json) · [正式派送](one-click-dispatch.json) · [KO 正式報告](live-01/report.md) · [調節結果與來源](live-01/Q_OCF_003.json) · [KO 呼叫與預算](execution.json)

## Retrieval Evaluation

標註單位為同一 10-K 的可追溯段落或表格。Direct 直接支持題目指定的原因及範圍。Partial 支持部分原因，或有同一財報支持其與整體查核的關聯，並限制使用範圍。Context 提供期間、定義、相鄰科目或局部背景。其餘為 Irrelevant。

人工待覆核標註獨立依原文、章節、財務範圍及因果內容判定。由完整保存財報搜尋，同時檢視財報正文、MD&A 與相關表格，最後對照排名。保存三題全部 45 筆 Top 15 判斷及 Top 15 外的已識別來源，標記 **provisional**。全文件詞彙候選清單也一併保存，未逐筆審定所有詞彙候選，因此 Recall 的分母只涵蓋目前已識別的正例。另提供只算已索引正例的 Recall，分開辨識索引覆蓋與排名問題。

| PEP 題目 | Strict Recall／Precision | Strict Hit／MRR | Inclusive Recall／Precision | Inclusive Hit／MRR |
| --- | --- | --- | --- | --- |
| Q_REV_001 | 0/1；0/15 | 0；0 | 5/7；5/15 | 1；1/8 |
| Q_OPI_001 | 0/1；0/15 | 0；0 | 0/4；0/15 | 0；0 |
| Q_NET_001 | N/A；0/15 | N/A；N/A | N/A；0/15 | N/A；N/A |
| PEP 匯總 | 微平均 0/2；0/45 | 0/2；0.0000 | 微平均 5/11；5/45 | 1/2；0.0625 |
| KO | N/A | N/A | N/A | N/A |

PEP Inclusive Recall 的逐題宏平均為 **35.71%**（兩題有正例）；索引內微平均為 **5/10**。Precision 分母是已標註的 Top 15，NET 沒有已知正例仍可記 0/15。Hit Rate、MRR 和 Recall 以有已知正例的題目計算。PEP Q_CA_001、Q_CL_001 及 KO Q_OCF_003 均屬純 Python 原表查核，從敘事評估排除。

- **PEP 營收**：五個局部原因命中第 8、10、12、14、15 名。漏檢的已索引局部原因是 PBNA p0291。合併營收驅動 **第 14 表 Total 列**位於 SEC 原表，未進本版敘事索引，屬索引覆蓋缺口。第 13 名 p0275 只指向該章節。五個局部候選均被 Python 保守拒絕，這部分屬 **Authorization Rejection**，不算成 Retrieval miss。
- **PEP 營業利益**：合併原因 p0276 已在索引卻未進 Top 15，屬排名漏檢。依合併 p0276 可核對的三筆部門因素也漏檢。命中的 LatAm p0303 在本暫定判準屬 Context，Mini 評為 Partial，屬分類差異。Sol 仍限制為 LatAm，Python 維持拒絕。
- **PEP 歸母淨利**：已搜尋保存財報，目前未識別到明示歸母淨利整體變動原因的段落。保留為原始揭露不足待覆核，不能判定整份 10-K 沒有解釋，也無法量化漏檢率。

[Ground Truth 原文、排名、命中與漏檢](ground-truth.provisional.json) · [可編輯判準](judgments.json) · [離線評估程式](evaluate.py)

## Answer Coverage 與統一 Scorecard

| 指標 | PEP | KO | 依據 |
| --- | --- | --- | --- |
| Financial Data Accuracy | 16/16 | 16/16 | 所有本次選用的篩選事實逐筆核對合併 iXBRL context、概念、USD、日期、金額及原表錨點，分母不含資料缺項 |
| Signal Detection Accuracy | 9/9 | 10/10 | 以已核對原表值獨立重算每個可計算訊號的現行規則與門檻，分母不含 unavailable |
| Signal Coverage | 9/13 | 10/13 | 可計算訊號／已實作訊號 |
| Retrieval Recall@15 Strict／Inclusive | 0/2；5/11 | N/A | 已識別的正例，provisional 微平均 |
| Retrieval Precision@15 Strict／Inclusive | 0/45；5/45 | N/A | 已標註 Top 15，provisional 微平均 |
| Evidence Classification Accuracy | 6/7 | N/A | 只比較 Mini 明示的 7 個 R2 連結角色與同一候選的人工待覆核標註，不把沒有連結的項目當成模型分類 |
| Narrative Answer Coverage | 0/3 | N/A（0 題） | 至少部分回答／自動選出的敘事題 |
| Answerable Question Coverage | 正式 N/A；暫定 0/2 | N/A | 人工尚未確認答題分母。PEP 目前有兩題具 provisional 原因證據 |
| Final Answer 實際觸發 | 0 | 0 | 記錄的 Final Answer 呼叫 |
| Claim Accuracy／Citation Accuracy | N/A／N/A | N/A／N/A | 沒有生成模型主張或其引用；原表引用已另行核對 |
| 未授權生成主張 | 0 | 0 | 無生成輸出，本次對生成防護的證據量有限 |
| API Cost | USD 0.03000742 | USD 0.00219252 | E2E 帳本估算，PEP 16 次、KO 8 次 |
| Execution Time | 54.91 秒 | 24.17 秒 | 本機保存 SEC 資料、真實 API 的整段牆鐘時間 |

PEP 敘事題總數 **3**，完整／部分／無法回答為 **0／0／3**。KO 敘事題總數 **0**，自動選到的客觀調節題另計為 **1／1** 通過。兩家公司經人員確認的可回答敘事題數尚未取得；PEP 有 **2** 題可先送人工覆核。兩家公司都沒有新的 Final Answer 敘事主張可評。完整分子、分母和逐項覆核保存在 [Scorecard 資料](scorecard.json)。

## 是否再做一次 Retrieval 優化

建議在人工確認上述兩個合併正例後，考慮一次有限的離線檢索改善驗證。PEP 的直接證據出現兩種不同缺口，合併營收驅動表未進索引，合併營業利益段落已進索引卻未排入 Top 15。這兩項可各用保存資料檢驗，並保留 BC-47 的人工覆核及現行授權規則。五筆局部營收的授權拒絕不能單靠排名判定可改善，KO 的原表題也未提供跨公司敘事檢索對照。

本輪未實施優化、未重跑、未啟動第三家公司。
