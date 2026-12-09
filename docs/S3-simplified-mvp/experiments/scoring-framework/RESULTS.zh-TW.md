# S3｜評分框架與基準版本重評（Provisional）

2026-12-09。離線，API 0 次。規則見 [方法論](METHODOLOGY.zh-TW.md)，逐條結果見 [baseline-rescore.json](baseline-rescore.json)，程式見 [rescore_baselines.py](rescore_baselines.py)。

**核准狀態**
- 原子主張與引用評分：AI-assisted（Claude），待專案開發者確認。
- `ac22c780` 的題目層結果：Human-approved，直接取自 `human-scores.json`。
- `ddeed15d` 的題目層結果：AI-assisted，用同一套標準評分。

## 逐主張與逐引用（品質 A）

| 指標 | ddeed15d | ac22c780 |
| --- | --- | --- |
| 主張數 | 6（2 題） | 5（3 題） |
| 原子主張 Fully | 20/20 | 20/20 |
| Partially／Unsupported | 0／0 | 0／0 |
| Citation Validity | 8/8 | 8/8 |
| Citation Entailment | 8/8 | 8/8 |
| Citation Completeness（主張） | 6/6 | 5/5 |
| Claim Faithfulness（主張） | 6/6 | 5/5 |
| 錯誤授權 | 0 | 0 |
| 漏授權 | 1（UNP Q_OCF_001） | 0 |

兩版**輸出的內容都正確、都被支持**，差別在於回答了多少、回答得多完整：
- `ddeed15d` 的 MDLZ 營收題只有金額與成長率，回答中自己說明段落沒有提供原因。實際原因在 p0338，但這段沒有被檢索到。
- `ac22c780` 補上了五項原因與抵銷因素。另外 UNP 營業現金流題由「漏授權」變成「有答但漏一項抵銷」。

## 題目層（敘事題 8 題）

2026-12-09 專案開發者決定：三題淨利類題目改評 **N/A**（MDLZ Q_NET_001、Q_NPM_001、UNP Q_NET_001）。理由是財報沒有直接歸因，系統不作答是正確的。原始人工評分檔 `human-scores.json` 保留不改，重新分類的紀錄寫在評分程式與 JSON 中。

| 結果 | ddeed15d（AI-assisted） | ac22c780（Human-approved） |
| --- | --- | --- |
| ✓ | 1/5（MDLZ 營業利益率） | 2/5（加上 MDLZ 營收） |
| △ | 1/5（MDLZ 營收：只有數值） | 1/5（UNP 營業現金流：漏 p0212 抵銷） |
| ✗ | 3/5（MDLZ 營業利益、UNP 營業現金流、UNP Q_OCF_003） | 2/5（MDLZ 營業利益、UNP Q_OCF_003） |
| N/A（正確不作答，不計入分母） | 3 題 | 3 題 |
| **敘事題覆蓋（✓＋△）** | **2/5** | **3/5** |

客觀題兩版都是 6/6。財務、檢索、系統指標取自各版原有的 scorecard，同樣寫入 JSON，以便日後產生交付文件。

**這條規則同樣套用到最終版與 Held-out**：評為 N/A 有兩個前提，一是判準已確認財報沒有直接揭露，二是系統確實不作答。如果判準有可用證據，例如 VZ Q_NET_001 的 p0263 列為 Partial，系統卻不作答，仍評為 ✗。

## 限制

- 兩版加起來只有 11 條主張、40 個原子主張，數量很少。
- 數值類的原子主張大多是逐字引用，引用指標滿分不代表能處理較難的推論。
- 原子主張由 Claude 拆分，沒有第二位評分者。
