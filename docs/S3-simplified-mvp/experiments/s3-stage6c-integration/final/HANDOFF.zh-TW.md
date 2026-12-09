# Stage 6C Handoff Report

## 結案狀態

**Stage 6C — Fixed-Case Integration Validated**。Starbucks、Apple、Walmart 的 FY2025 固定案例已完成數值、證據與答案驗收。

**Generalization — Pending**。Microsoft Holdout 的 API 5/6、Parser 0/6 維持原結果。尚待解決列名裡的應收帳款備抵標記被讀成重複 fact，以及 Parser 未辨識原表標題。

## 開發歷程與比較

Stage 6A 找到數值證據在候選生成階段流失，以保護清單恢復。6B 提供原表核對、63 筆期間值及三公司數值驗證。6C 接上 Adapter、Merger、R1／R2 評估與 Python 數值組裝。配對實驗保留用量、原始候選及回應。原版與整合版使用各公司共用的候選索引，Apple／Walmart 的索引表格限當次已核對子集。沒有跨年度、跨更多公司或正式流程上線的驗證。

| 答案驗收 | A15 | 整合版結案 |
|---|---:|---:|
| 必要數值完整 | 4/18 | 18/18 |
| 整份答案完整 | 2/18 | 11/18 |
| 可靠且允許明示 R2 缺口 | 4/18 | 18/18 |
| 有主張需更正或釐清口徑 | 3/18 | 0/18 |

整合版保留 15 筆既有數值證據。七題 R2 仍有明示缺口。缺少直接解釋時應把限制寫進答案。

## Bad Cases 與剩餘問題

- 候選漏掉期末存貨數值，改由原表驗證後交給 Merger 保留。A15 的 Walmart 存貨輸入只含當期，原表則有兩期。
- A15 把 Starbucks 部分非流動科目列入流動組成，整合版使用原表區塊。
- Starbucks 的現金流存貨說明用於營業現金流題成立，但無法直接支持期末存貨餘額變動。整合版保留原因缺口。
- 最終生成可能省略已驗證數值，整合版由 Python 固定組裝。已驗證指標引用可依明確對照還原原表 ID。
- Walmart Q_OPM 將毛利率和分部費用率放在同一原因段。結案版分開標示兩種口徑，並明示目前缺少管理階層對合併營業利益率變動的直接解釋。

[原始 Claim Audit](claim-audit/README.zh-TW.md) · [原始 36 份答案](comparison.json) · [結案重驗](closeout.json) · [Microsoft Holdout](../e2e/holdout/result.json)
