# 01｜S3 MVP v1 Final Benchmark Scorecard

Runtime `bb9bd377…`（freeze commit `b381786`），2026-12-09，**Human-approved**。所有數字都附分子、分母、runtime 與輸出位置，詳見 [04-benchmark.json](04-benchmark.json)。樣本小，每家公司只跑一次，**不代表系統整體準確率**。

## A. 品質

| 指標 | Development（MDLZ、UNP、ORCL） | Held-out（SHW、VZ） | 單位 |
| --- | --- | --- | --- |
| 完整回答（✓） | 3/5 | 0/4 | 敘事題，N/A 不計入 |
| 部分回答（△） | 2/5 | 0/4 | 敘事題 |
| 有效回答覆蓋（✓＋△） | **5/5** | **0/4** | 敘事題 |
| 錯誤授權 | **0** | **1**（BC-61，會計口徑） | 次 |
| 漏授權 | 0 | 1（BC-60） | 次 |
| 客觀題 | 6/6 | 4/4 | 題 |

Held-out 另有 1 題（VZ Q_NET_001）生成了回答，但會計口徑錯誤，評為 ✗。

**引用與主張（最終版 5 條主張）**

| 指標 | 結果 | 單位 |
| --- | --- | --- |
| 原子主張被原文支持 | 21/21 | 原子主張 |
| 原子主張在題目要求的口徑上被支持 | 19/21 | 原子主張 |
| Citation Validity | 5/5 | 引用 |
| Citation Entailment（句子事實） | 5/5 | 引用 |
| Citation Entailment（要求口徑） | 4/5 | 引用 |
| Citation Completeness | 5/5 | 主張 |
| Claim Faithfulness（對原文） | 5/5 | 主張 |
| Accounting Basis Alignment | 4/5 | 主張 |

## B. 財務數值

| 指標 | 結果 |
| --- | --- |
| 已取得數值正確率 | **54/54** |
| 判準數值取得率 | 54/58 |
| 未取得數值 | 4/58（SHW 營收、淨利各兩期，BC-59） |
| 錯誤數值 | **0** |
| Development 訊號判定與前兩版一致 | 39/39 |
| 結構化 OCF 調節（6 份保存財報，離線） | 2/6（BC-57 前為 1/6） |

## C. 檢索與覆蓋

| 指標 | 結果 |
| --- | --- |
| 判準 Direct／Partial 段落進入 Top 15（入選題目） | 3/4 |
| MDLZ Q_OPI_001 原因段落進入候選 | 3/3（BC-58 前為 1/3） |

## D. 系統

| 指標 | 結果 |
| --- | --- |
| 五家 API 成本估算 | USD 0.142821（帳本估算，非帳單） |
| 完整回歸 | 246/246 |
| 商業效率 Benchmark | **Not Evaluated** |
