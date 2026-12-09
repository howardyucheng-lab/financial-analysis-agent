# R2 Top-15 Retrieval Failure Audit

範圍為 Stage 6C 已保存的 Starbucks、Apple、Walmart FY2025 10-K，每家 OCF、REV、OPM、INV 四題。以原始 10-K 快照、保存段落及來源覆核為依據。未新增 API、LLM、Embedding 或重排模型呼叫。

## 結論

在本次已有原文核對的代表直接證據內，只確認一個 A15 漏召回：Starbucks OCF 的 p0487 已在索引，原始問句的全域 cosine 排名第 37，A15 未收。只看敘述段落時排第 4，原文已完整包含原因及抵銷，無需重新切段。Stage 6C 的 Cross-Encoder 提到第 1，Merger 保留數值列後排第 2。已核對的直接證據在 Stage 6C 的 Top 15 沒有流失。

剩餘七題沒有符合整個 R2 查核口徑的已驗證直接說明。基於保存資料的核對範圍，這些是證據缺口或部分支持。未對整份申報作窮盡式負面驗證，也不把沒有確認的段落算成漏召回。

## 排名與來源判準

使用保存向量、原始問句、cosine 與同一去重函式重建全域排名。三公司各題的全域前 15 和 Paragraph 前 30 均與保存結果一致。Starbucks 索引含 1,185 段，Apple 674、Walmart 896；後兩家的表格限 Stage 6B 已驗證子集。Cross-Encoder 和合併順序使用實際保存結果。數字為順位，1 為首位。橫線表示未入該階段的保存列表。未核對存在的直接證據及未保存的實際 Merger 20／30 皆為 Not Observable。

此處 highly_relevant 指已核對且直接支持當期、同口徑 R2 的段落；context 指關聯背景或只解釋分部／其他口徑；irrelevant 指無法對本題提供實質資訊，例如只有標題的段落。這是本稽核的證據角色，與模型的 relevance 標記分開。Evidence ID 以短碼顯示，可由 [逐題原文與排名](trace.json) 找到完整 ID、原文及來源。

## 逐題追蹤

欄位順序為 **全域 → Paragraph → Cross-Encoder → 最終 Merger**。

| 公司／R2 | 已核對直接證據及排名 | 口徑、評估與故障分類 |
|---|---|---|
| Starbucks OCF | highly_relevant p0487：37 → 4 → 1 → 2 | 原文列出淨利下降、存貨增加與抵銷因素。A15 因全域 Top-K 截斷而漏掉，A15 評估 unsupported；整合版已引用且 supported。 |
| Starbucks REV | highly_relevant p0407：7 → 3 → 2 → 3 | 合併營收變動及抵銷因素，兩組均支持；p0408 是直營明細（8 → 4 → 7 → 8），p0410 是其他營收明細（11 → 5 → 20 → —）。後者因排序和容量未保留，p0407 已涵蓋本次採計的合併層級核心解釋。 |
| Starbucks OPM | highly_relevant p0399：5 → 5 → 3 → 5 | 合併營業利益率變動、基點及原因。兩組評估均支持。 |
| Starbucks INV | 無已驗證直接段落 | context p0487：9 → 4 → 7 → 8，屬營業現金流；p0648：3 → 1 → 2 → 3，屬存貨準備背景。整合模型誤判 p0487 為直接支持，口徑檢查後 unsupported。是 Evaluation 問題，兩段都已入選。 |
| Apple OCF | 無已驗證直接段落 | context p0461：6 → 5 → 2 → 3 為衍生工具現金流分類；p0504：5 → 4 → 9 → 10 為租賃付款。數值與會計背景無法直接解釋整體現金流變化。 |
| Apple REV | 無已驗證完整合併原因 | context p0287：16 → 13 → 14 → 15 是美洲營收，p0303、p0309 談 Mac／Services。整合版雖補入美洲說明，兩組仍只有部分支持。MD&A 標題 p0256 本身對原因無實質證據。 |
| Apple OPM | 無已驗證直接段落 | context p0315：2 → 2 → 2 → 4、p0318：4 → 4 → 4 → 6 為產品／服務毛利率。候選已入選，口徑與合併營業利益率不同。 |
| Apple INV | 無已驗證直接段落 | context p0142：6 → 5 → 1 → 2 及 p0092：10 → 9 → 14 → 15，為事前備貨政策與推出週期，沒有直接連到兩期期末餘額變動。 |
| Walmart OCF | highly_relevant p0400：1 → 1 → 1 → 2；p0441：2 → 2 → 3 → 4 | 兩段重述當年營業現金流的原因及抵銷。兩組均支持。前一比較年的因素不可併到當期。 |
| Walmart REV | highly_relevant p0410：1 → 1 → 6 → 7 | 合併總營收、銷售驅動因素及匯率抵銷，兩組均支持。p0354：26 → 25 → 1 → 2 只是 MD&A 報導期間與目的，屬 context。 |
| Walmart OPM | 無已驗證直接段落 | context p0371：1 → 1 → 7 → 9、p0382：2 → 2 → 5 → 7 為策略目標，p0411 談毛利，p0426 談分部費用率。兩組均只有部分支持，結案措辭已分清口徑。 |
| Walmart INV | 無已驗證完整期末原因 | context p0443：9 → 8 → 26 → —，在營運資金缺口段落把存貨及應收帳款增加連到較高銷售成長，有部分當期線索，未完整分解總期末存貨變動；p0583 是一般存貨政策。p0443 經重排退出實際 15，流失的是情境線索，尚不能判定必要直接證據漏召回。 |

## Recall 與 Top-K

只用六筆已核對代表段落作分母，屬五題；其餘七題不以零分加入分母。Walmart OCF 的兩段重複支持同一題，因此另報問題涵蓋率，避免該題權重加倍。Starbucks REV 子科目明細不納入合併層級代表集。

| 階段 | Recall@5 | Recall@10 | Recall@15 | Recall@20 | Recall@30 |
|---|---:|---:|---:|---:|---:|
| A 全域重播 | 4/6 | 5/6 | 5/6 | 5/6 | 5/6 |
| Paragraph 原始排序 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 |
| Cross-Encoder 排序 | 5/6 | 6/6 | 6/6 | 6/6 | 6/6 |
| 實際 Merger | 5/6 | 6/6 | 6/6 | Not Observable | Not Observable |

Top 15、20、30 的問題涵蓋在全域重播皆為 4/5，Paragraph 與 Cross-Encoder 皆為 5/5。實際 Merger 的 Top 15 為 5/5；實際 Top 20／30 與該容量的評估結果未執行。A 全域擴到 30 仍找不到第 37 的 p0487，Stage 6C 則已在 15 位內保留。以上是已核對代表集的覆蓋，不能當作完整語料 Recall。

## 修正優先順序

1. **Evaluation／會計口徑。** 保留 Starbucks INV 的負向回歸。R2 必須檢查期間、合併／分部、期末／現金流及策略目標／實績。Walmart INV 的部分線索可列為背景。無直接支持時應保留缺口。
2. **維持目前 15 位 Merger，監測原因證據。** 對照已核對直接證據沒有觀察到 Merger 的必要證據流失。保存全域、段落與重排順位，以便下一個已確認遺漏能定位在哪一層。對 Starbucks OCF，敘述候選配置已修正這次的問題。
3. **評估排序品質時保留負面案例。** p0354 是背景卻被排到 Walmart REV 第 1；p0410 同時從 Paragraph 第 1 降至重排第 6。代表段落的 Recall@5 曾下降，顯示不能只因 OCF 有改善就擴大重排。若要改順位或名額，先補更多經人工核對的直接與背景證據，再以同一池做對照。
4. **Chunking 暫不調整。** 已確認的 p0487 問題有完整原文且在索引中。本次無法證明其他缺口是 Chunking 遺失；若新增找到直接原文卻沒有對應段落，再另行追查。

原始輸入：[Stage 6C 層級資料](../s3-stage6c-integration/e2e/README.zh-TW.md) · [獨立 R2 覆核](../s3-stage6c-integration/final/source-review.zh-TW.md) · [結案覆核](../s3-stage6c-integration/final/closeout.json) · [封存原表](../s3-stage6b-cross-company/source-cache.zip)。
