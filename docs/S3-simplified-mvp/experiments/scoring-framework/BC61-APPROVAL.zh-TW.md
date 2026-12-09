# BC-61 runtime `1c7a5f6b`｜人工核准包（待核准）

Claude 依方法論 v1.1 逐條核對最終主張，結果在 [bc61-scores.json](bc61-scores.json)，產生程式是 [score_bc61.py](score_bc61.py)。`approved-scores.json`、`final-scores.json`、`baseline-rescore.json` 與 `final-e2e` 的輸出都沒有改動。

## 逐條主張（7 條，8 個引用，33 個原子主張）

| 主張 | 引用 | 原子主張 | 句子支持 | 要求範圍支持 | 忠實 | 說明 |
| --- | --- | --- | --- | --- | --- | --- |
| MDLZ Q_REV C1 | p0338 | 6 | ✓ | ✓ | ✓ | 與 `bb9bd377` 內容相同，多計一個「營收增加」的方向原子 |
| **MDLZ Q_REV C2** | **p0349** | 7 | ✓ | **✗** | ✓ | 說明營業利益變動，不是營收變動（BC-62）。「driven mainly by」多了「mainly」，屬輕微用字差異 |
| MDLZ Q_OPM C1 | p0352 | 8 | ✓ | ✓ | ✓ | 與上次相同 |
| MDLZ Q_OPI C1 | f-97、f-96（R1） | 3 | ✓ | ✓ | ✓ | 新增的數值主張：6,345M → 3,548M，差額 2,797M（計算） |
| MDLZ Q_OPI C2 | p0351 | 3 | ✓ | ✓ | ✓ | 與上次相同 |
| UNP Q_OCF_001 C1 | t0042-r015（R1，錨點 #f-224） | 3 | ✓ | ✓ | ✓ | 新增的數值主張：9,346M → 9,290M |
| UNP Q_OCF_001 C2 | p0265 | 3 | ✓ | ✓ | ✓ | 與上次相同 |

錯誤授權依定義重新核對：
- 沒有授權判準標為 Reject 的段落。
- 沒有把局部範圍寫成全公司。
- 沒有淨利口徑不符的情形。
- 唯一的疑點是 p0349，見決策 E1。

## 題目層（AI-assisted）

- **Development**：
  - MDLZ Q_REV △（暫定，見 E1）、Q_OPM ✓、Q_OPI △。
  - UNP Q_OCF_001 △、Q_OCF_003 ✓。
  - 另有 3 題 N/A。
  - 有效回答 5/5，其中完整 2/5、部分 3/5。
- **SHW（重跑）**：兩題都沒有入選，與上次相同。正式 Held-out 結果仍是 `bb9bd377` 的 0/4。
- **VZ（Regression Case）**：
  - Q_NET_001 正確拒答，依 D-b 不計入覆蓋。凍結判準把 p0263 標為 Partial，這次採用專案開發者的裁定。判準檔不修改。
  - Q_REV_001 仍是漏授權（BC-60）。

## 請專案開發者決定

**E1｜MDLZ Q_REV_001 的 p0349 是否算錯誤授權？**
- **建議：算**。另開方法論 **v1.2 釐清**：授權了說明另一項財務指標的證據（例如以營業利益的原因回答營收題），也算錯誤授權。理由和 v1.1 的會計口徑相同，指標屬於財務範圍的一部分。
  - 依規則，要用同一解讀重評所有版本。我已核對 `ddeed15d`、`ac22c780`、`bb9bd377` 的 16 條主張，沒有其他同類情形。
  - 結果：Development 錯誤授權 **1**，題目評 △（C1 完整，但答案混入另一指標的解釋）。
- 不算：記為錯誤歸因疑點，題目評 ✓，Development 錯誤授權維持 0。

**E2｜如果 E1 算錯誤授權，Exit Criteria 第 5 條又會不通過。怎麼處理？**
- 甲：再做一項最小修正 BC-62。
  - 擴充段落只能用於觸發引言所點名的指標。例如 p0347 點名 operating income，p0349 只能用於營業利益題。
  - 沿用 BC-58 已記錄的 metadata，用 Python 否決，不新增 LLM 呼叫、不改 prompt。
  - 需要再凍結一次，並重跑 MDLZ，約 USD 0.11；或重跑五家，約 USD 0.17。
- 乙：記錄為已知限制，不修正。

**E3｜其餘 AI-assisted 評分是否核准？** 包括新增的兩條數值主張、VZ 正確拒答、SHW 不變。

核准後，我會更新 Benchmark JSON、九份交付文件、Exit Criteria、Bad Case 與 Handoff。在那之前，交付文件仍是 `bb9bd377` 的 Human-approved 版本。

## 決定紀錄

- **2026-12-09｜E1**：專案開發者同意把 BC-62 判為錯誤授權，方法論新增 v1.2 釐清。依此，`1c7a5f6b` 的 Development 錯誤授權為 **1**，MDLZ Q_REV_001 評 △。`bc61-scores.json` 保留原樣，不覆寫，正式數字會在最終核准檔中套用。
- **E2**：同意進行最小修正。比較 Python 與 LLM 的分工後，專案開發者核准方案 A（[BC-62 方案](../bc62-metric-alignment/PROPOSAL.zh-TW.md)），已實作於 `47d2864`、runtime `da2f8ed9`。
- **2026-12-09｜E3**：經[人工覆核表](FINAL-REVIEW-SHEET.zh-TW.md)第二部分逐項確認後核准，保留 p0349 的錯誤授權紀錄。紀錄見 [mvp-final-approval.json](mvp-final-approval.json)；`bc61-scores.json` 不覆寫。
