# S3｜ac22c780 後續診斷：UNP Q_OCF_003 與 MDLZ Q_OPI_001

2026-12-09。依專案開發者指示，本輪只做診斷並提出方案，**沒有修改 runtime**。`ac22c780…` 保留為修正前的穩定基準。全程離線，API 0 次。由 Claude 診斷，未經獨立覆核。

## 1. UNP Q_OCF_003：淨利與營業現金流調節（優先）

**現象**：R1、R2 都是 `not_evaluated`，原因是「Consolidated net income and OCF rows cannot be uniquely located.」。

**根因**：`scripts/s3_reconciliation.py` 第 26 行規定，調節的起點列必須標記 `us-gaap:ProfitLoss`（含非控制權益的合併淨利）。UNP 沒有非控制權益，現金流量表第 4 列「Net income」標記的是 `us-gaap:NetIncomeLoss`，因此找不到起點列，後面的逐列核對完全沒有執行。

**原始現金流量表核對（FY2025，單位：USD 百萬）**

| 列 | 科目 | Concept | 金額 |
| --- | --- | --- | --- |
| 4 | Net income | NetIncomeLoss | 7,138 |
| 6 | Depreciation | Depreciation | 2,465 |
| 7 | Deferred and other income taxes | DeferredIncomeTaxesAndTaxCredits | 241 |
| 8 | Other operating activities, net | IncreaseDecreaseInOtherOperatingCapitalNet | (193) |
| 10 | Accounts receivable, net | IncreaseDecreaseInAccountsReceivable | 34 |
| 11 | Materials and supplies | IncreaseDecreaseInMaterialsAndSupplies | (18) |
| 12 | Other current assets | IncreaseDecreaseInOtherCurrentAssets | 25 |
| 13 | Accounts payable and other current liabilities | IncreaseDecreaseInAccountsPayableAndAccruedLiabilities | (196) |
| 14 | Income and other taxes | IncreaseDecreaseInAccruedTaxesPayable | (206) |
| 15 | Cash provided by operating activities | NetCashProvidedByUsedInOperatingActivities | **9,290** |

調節項加總 = 9,290，**殘差 0**。

**最小修正方案**：起點列優先找 `ProfitLoss`；**只有當整張現金流量表都沒有 `ProfitLoss` 時**，才改找 `NetIncomeLoss`。其餘檢查全部保留不變，包括唯一起點列、唯一終點列、USD、年度期間、錨點、呈現符號，以及加總必須完全等於營業現金流。

**離線模擬**：在暫存副本上套用修正，不動 runtime，用 6 家保存的財報比較：

| 公司 | 修正前 | 修正後 |
| --- | --- | --- |
| UNP | 找不到起點列 | **verified，10 列，殘差 0** |
| KO | verified | 相同 |
| MDLZ、SBUX、PEP | Row N 呈現值不明確 | 相同 |
| ORCL | 找不到起點列 | 仍 data_unavailable，改在第 9 列因呈現值不明確而停止 |

**風險與防護**：如果公司有非控制權益，同時揭露 `ProfitLoss` 和 `NetIncomeLoss`，會優先使用 `ProfitLoss`，行為不變。如果以歸屬母公司淨利為起點卻漏了非控制權益列，加總就不會等於營業現金流，仍然會拒絕。

**驗收判準**：UNP 調節以原始現金流量表 10 列重建，殘差為 0；其他 5 家的結果與修正前相同，或只是在更後面的檢查停止，不得出現新的 verified 而殘差不為 0。

**範圍外但已觀察到**：MDLZ、SBUX、PEP 失敗在「呈現值不明確」，例如某些儲存格格式。這是另一個問題，這次不處理。

## 2. MDLZ Q_OPI_001：營業利益原因

**現象**：沒有回答。Sol 判定 p0347 只有引言，原因沒寫出來。

**根因**：

1. p0347 以「due to the following:」結尾，後面接的是**營業利益橋接表**。表格不會被切成文字段落，所以引言和原因被拆開了。
2. 表後的說明段落 p0349（價格、投入成本、量與組合）、p0350（SG&A）、p0351（匯率）沒有重複寫出「operating income」。單獨做 Embedding 時和題目相似度不夠：p0349、p0351 不在 Top 15，p0350 排第 15，Mini 判為 irrelevant。
3. 屬於**切塊造成的上下文斷裂**，不是授權規則的問題。這 3 段的章節都是〈Consolidated Results of Operations〉，現行授權可以接受。

**影響範圍調查**：掃描 6 家保存輸出的 Top 15，以冒號結尾的段落很多，大多是表格前的「as follows:」。其中屬於因果引言（「due to the following:」）的只有 MDLZ p0347，會影響 MDLZ 的 5 題。SBUX、PEP、KO 的重播測試資料都沒有這種段落。

**最小修正方案（檢索端鄰段擴充，不改切塊與 Embedding）**：

- 觸發條件：Top 15 中有段落以封閉清單內的因果引言結尾，例如「due to the following:」「driven by the following:」「as a result of the following:」，**而且**該段描述的是增減變化。
- 擴充方式：在**同一 section_path** 內，依序加入其後最多 3 段文字段落，跳過以「(1)Refer」開頭的註腳。遇到新主題開頭（「Income Taxes -」這類標題句）就停止。
- 擴充的段落標記為 `context_expansion`，放在 Top 15 之後送給 Mini，仍須經過現行範圍授權。
- 不改段落文字與 Embedding 輸入，SBUX、PEP、KO 的重播測試資料理論上不受影響，正式修改後要以完整回歸確認。

**已知風險**：p0349 本身沒寫「operating income」，Sol 可能仍判定歸因不夠直接。修正只保證證據會被送到模型面前，能不能變成回答要靠 E2E 確認。

**不建議**：全面改切塊，把表格前的引言與後段合併。這會改變所有段落 ID 與 Embedding，所有重播測試資料都要重錄，影響太大。

## 3. 保留的限制與規則

- **UNP p0212**：Executive Summary 的 H.R.1 抵銷因素，被範圍授權判為 `unconfirmed_financial_scope`。保留為 Known Limitation，**不擴充** BC-56 公司層級標題清單。
- **三題淨利類**（MDLZ Q_NET_001、Q_NPM_001、UNP Q_NET_001）：維持不作答的規則，不新增由組成因素推算財務歸因的功能。

## 建議順序

1. 實作第 1 項：只改 `s3_reconciliation.py` 的起點列，加上測試；接著離線驗證 6 家，完整回歸。
2. 實作第 2 項：檢索端鄰段擴充，加上測試，完整回歸。
3. 兩項完成後，重新凍結並重跑三家 E2E（約 USD 0.12），與 `ac22c780…` 逐題比較。
