# BC-61 修正後五家 E2E（runtime `1c7a5f6b`）

2026-12-09 執行。Runtime `1c7a5f6be6079e48338696a3a4f75e8f9cdd97b005e5b63ea43c85f06b58db92`（freeze commit `e33cb5d`）＝ `bb9bd377` 加上 BC-61 口徑否決。評分為 **AI-assisted，待專案開發者核准**，見 [核准包](../scoring-framework/BC61-APPROVAL.zh-TW.md)。`final-e2e`（`bb9bd377`）的原始結果與所有評分檔都保留不動。

## 執行

| 公司 | 角色 | 呼叫 | USD | 秒 |
| --- | --- | --- | --- | --- |
| MDLZ | Development | 24 | 0.1104 | 103 |
| UNP | Development | 13 | 0.0280 | 35 |
| ORCL | Development | 8 | 0.0013 | 36 |
| SHW | Held-out 公司重跑（正式 Held-out 結果仍是 `bb9bd377`） | 8 | 0.0015 | 18 |
| VZ | **Regression Case** | 15 | 0.0242 | 41 |
| 合計 | | 68 | **0.1652** | |

硬上限 USD 0.30。帳本由約 0.863 增加到 1.028（上限 2.00）。

## 與 `bb9bd377` 相同的部分

- 五家公司的原表數值列、訊號判定都逐項相同。數值判準 54/54，取得率 54/58。
- UNP Q_OCF_003 的調節結果（10 列，殘差 0）完全相同。
- 損益表口徑判讀：MDLZ、VZ 為 `nci_present`；UNP、ORCL、SHW 為 `unknown`。

## BC-61 的效果

- **VZ Q_NET_001**：p0263 被拒絕，原因 `accounting_basis_mismatch`。系統不作答，報告中列出人工覆核事項，含兩期的歸母淨利、含 NCI 淨利與 NCI 數值。
- 其他公司沒有淨利證據進入授權，所以沒有其他題目受到影響，和離線重播一致。

## 模型變異造成的差異（與 BC-61 無關）

- **MDLZ Q_REV_001**：這次 Sol 沒有被呼叫（路由旗標全為 False），由 Mini 直接決定。Mini 改選 p0349，沒有選 p0343。
  - p0349 是 BC-58 從 p0347「Operating income decreased … due to the following:」擴充進來的段落，說明的是**營業利益**變動。
  - Mini 把它標為 net_sales 的部分證據。Python 依章節標題「Consolidated Results of Operations」以 `explicit_consolidated` 授權。
  - 最終答案多了一條主張：「higher net pricing was more than offset by increased input costs and unfavorable volume/mix…」。
  - 句子都在原文中，但這是營業利益的解釋，不是營收變動的解釋。
  - 在 `bb9bd377` 中沒有發生。記為 **BC-62**，評分方式待專案開發者決定。
- **UNP Q_OCF_001**：這次 Sol 沒有提出 p0212，所以也沒有被拒絕。答案內容和上次相同，另外多了一條數值主張。
- **MDLZ Q_OPI_001**：多了一條數值主張，營業利益 6,345M → 3,548M。原因部分仍然只有 p0351。

## AI-assisted 評分摘要

| 指標 | 結果 |
| --- | --- |
| 原子主張被原文支持 | 33/33 |
| 原子主張在題目要求範圍上被支持 | 26/33（p0349 的 7 個原子主張不計） |
| Citation Validity | 8/8 |
| Citation Entailment（句子／要求範圍） | 8/8 ／ 7/8 |
| Citation Completeness、Claim Faithfulness | 7/7、7/7 |
| 範圍與口徑一致 | 6/7 |
| Development 有效回答 | 5/5（完整 2/5、部分 3/5；MDLZ Q_REV 暫評 △） |
| Development 錯誤授權 | 依現行定義為 0；p0349 標為待決定 |
| VZ Regression | Q_NET_001 正確拒答（不計入覆蓋）；Q_REV_001 仍是漏授權（BC-60） |
