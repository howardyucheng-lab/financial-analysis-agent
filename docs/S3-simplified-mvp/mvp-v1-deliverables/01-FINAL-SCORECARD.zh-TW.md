# 01｜S3 MVP v1 Final Benchmark Scorecard

最終 runtime `da2f8ed9…`（freeze commit `1ef25b0`）＝ `bb9bd377` 加上 BC-61（會計口徑否決）與 BC-62（財務指標否決）。2026-12-09。最終 runtime `da2f8ed9` 的評分（含 E3 歷史評分）由 Claude 協助評分，經專案開發者以[人工覆核表](../experiments/scoring-framework/FINAL-REVIEW-SHEET.zh-TW.md)逐項確認，**Human-approved 2026-12-09**；尚未完成獨立覆核。Held-out 正式結果維持 `bb9bd377`（Human-approved），不因後續修正而改寫。所有數字都附分子、分母、runtime 與輸出位置，詳見 [04-benchmark.json](04-benchmark.json)。樣本小，每家公司只跑一次，**不代表系統整體準確率**。

**結果組成**：MDLZ 在 `da2f8ed9` 上重跑；UNP、ORCL、SHW、VZ 沿用 `1c7a5f6b` 的輸出。兩版只差 BC-62 的否決，這四家的財報沒有因果引言，離線重播顯示授權不變。

## A. 品質

| 指標 | Development（MDLZ、UNP、ORCL），`da2f8ed9` | Held-out（SHW、VZ），`bb9bd377` 正式結果 | 單位 |
| --- | --- | --- | --- |
| 完整回答（✓） | 3/5 | 0/4 | 敘事題，N/A 不計入 |
| 部分回答（△） | 2/5 | 0/4 | 敘事題 |
| 有效回答覆蓋（✓＋△） | **5/5** | **0/4** | 敘事題 |
| 錯誤授權 | **0** | **1**（BC-61，會計口徑） | 次 |
| 漏授權 | 0 | 1（BC-60） | 次 |
| 客觀題 | 6/6 | 4/4 | 題 |

**VZ Regression Case（BC-61 修正後，`1c7a5f6b` 輸出，不是 Held-out 成果）**：正確拒答 1（Q_NET_001，口徑不符），錯誤授權 0，漏授權 1（Q_REV_001，BC-60）。正確拒答不計入覆蓋率。

**引用與主張（最終 runtime，Development 6 條主張）**

| 指標 | 結果 | 單位 |
| --- | --- | --- |
| 原子主張被原文支持 | 29/29 | 原子主張 |
| 原子主張在題目要求的口徑上被支持 | 29/29 | 原子主張 |
| Citation Validity | 7/7 | 引用 |
| Citation Entailment（句子事實） | 7/7 | 引用 |
| Citation Entailment（要求口徑與指標） | 7/7 | 引用 |
| Citation Completeness | 6/6 | 主張 |
| Claim Faithfulness（對原文） | 6/6 | 主張 |
| Accounting Basis／Metric Alignment | 6/6 | 主張 |

## B. 財務數值

| 指標 | 結果 |
| --- | --- |
| 已取得數值正確率（五家） | **54/54** |
| 判準數值取得率 | 54/58 |
| 未取得數值 | 4/58（SHW 營收、淨利各兩期，BC-59） |
| 錯誤數值 | **0** |
| Development 訊號判定與 `bb9bd377` 一致 | 39/39 |
| 結構化 OCF 調節（6 份保存財報，離線） | 2/6（BC-57 前為 1/6） |

## C. 檢索與覆蓋

| 指標 | 結果 |
| --- | --- |
| 判準 Direct／Partial 段落進入 Top 15（Development 入選題目） | 1/2 |
| MDLZ Q_OPI_001 原因段落進入候選 | 3/3（BC-58 前為 1/3） |

## D. 系統

| 指標 | 結果 |
| --- | --- |
| 三家 Development API 成本估算 | USD 0.1166（帳本估算，非帳單） |
| BC-62 MDLZ 重跑成本（含中止的第 1 次） | USD 0.1715 |
| 完整回歸 | 299/299 |
| 商業效率 Benchmark | **Not Evaluated** |
