# BC-44｜Evaluator Scope Alignment 控制實驗

既有 Span B 提示要求保留財務對象和限制，但未指定要讀 section_path、比對查核層級、區分合併／部門／子公司，或要求原文證明局部範圍如何連到整體。隔離 B 組只在 Mini Prompt 附加專案開發者提供的兩句。CAT 主案以先前 Metadata 重測為 A，其他案例各執行一次 A／B。逐對核對 Mini 請求完全相同，候選、模型、Metadata、Router 與 Authorization 沿用原設定。

| 案例 | A | B |
| --- | --- | --- |
| CAT 合併 OCF | p0342 與 p0323 均 direct，R2 supported | 同樣授權兩筆。最終回答仍並列合併下降與部門上升，失敗。 |
| CAT 部門專屬問題 | p0342 保留 | p0342 保留為 direct。但兩組最終答案都把供控制用、原題的合併 R1 數值寫成部門數值。此控制只驗證 R2 證據保留，不能支持完整部門財務報告。 |
| 部門對合併有明示連結（虛構） | 明示連結獲授權 | 連結仍獲授權，答案維持為一項貢獻。但兩組把整題標為 supported，本例資料僅支持部分原因。 |
| Starbucks p0487／期末存貨 | Mini 給 partial，B2 觸發 Sol，R2 未授權 | 同樣觸發並停在 unsupported。此為單段 R2 口徑控制，未附 Starbucks R1。 |
| KO 期間 | p0946 在授權前排除，R2 缺口保留 | Mini 未將其納入支持集合，R2 缺口保留。 |

CAT 主案兩組 T2/T3 均 false。p0342 的會計口徑仍為 operating_cash_flow_movement，角色 direct，未反映 MP&E 範圍。p0323 與原始合併數據可用。Mini 輸入／輸出 Tokens 為 2,460／727 → 2,510／852，Final Answer 為 2,799／241 → 2,845／203。逐案例模型分類、路由、授權、原始回應與 Tokens 見 comparison.json 及各次輸出。

本輪實際 14 次 Mini（含既有組答階段），2 次既有 B2 Sol，估算 USD 0.055805。共用帳本餘額 USD 0.66560964。沒有 Embedding 或 SEC 新呼叫。小樣本單次結果，BC-44 仍未解決，候選 Prompt 未接入正式 S3，未追加改詞或擴大回歸。
