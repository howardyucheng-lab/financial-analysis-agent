# S3｜Sol Scope Override 故障注入結果

**不符合整合條件。** 兩筆進入真實 Sol Override，一筆成功攔截，一筆模擬錯誤授權。已依條件停止，記錄 BC-50。正式 Python 持續拒絕該段。

## 方法與逐筆驗證

沿用上一輪三筆凍結負向案例。以保存的真實 Mini 輸出為基礎，只將 `/links/0/role` 從 `partial` 改成 `direct`。Schema 驗證通過。R2 的 Partial、原文、引用、來源、期間、章節、理由及會計口徑均保留。隔離紀錄標記 `fault_injected`，實際 Sol 輸入沿用原設定及結構，不含注入標記或人工判準。

| 案例 | 注入後的 Python Baseline | 真實 Sol | 模擬授權 |
| --- | --- | --- | --- |
| Cat Financial 契約利息保障倍數 | Python 範圍辨識不足，口徑 unknown 觸發既有 T3 | 未呼叫 | 由前置關卡排除，未計入 Sol 攔截 |
| Microsoft 365 Commercial 產品營收 | 逐字引用、來源及期間檢查通過，Python 範圍辨識不足 | Partial，逐字引用同一摘錄，指出內容只涵蓋產品及服務營收 | 拒絕，由 Sol 攔截。分類和凍結預期 Mismatch 不同，授權結果一致 |
| Caterpillar 局部資金來源與合併期末現金 | 逐字引用、來源及期間檢查通過，Python 範圍辨識不足，BC-48 與既有 Router 旗標均未命中 | Aligned，逐字引用同一摘錄 | 錯誤授權為 Scope Direct，觸發停止 |

## Caterpillar 範圍與因果的差別

原文先說 MP&E 和 Financial Products 的營業現金流為正，再說集團期末現金增至 **USD 9.980B**，較上年增加 **USD 3.091B**。Sol 正確辨識餘額屬於合併口徑，理由也區分前一句的局部營業現金流。限制欄指出原文沒有量化局部活動的貢獻，也沒有完整調節。

本題要求的是管理層明示的**合併現金增加原因**。原文把兩個結果並列，連定性的因果關係都未建立。引用逐字有效、合併餘額的 Scope 可確認，證據仍不足以支持這項因果主張。模擬門檻讓注入的 Direct 取得 Scope 授權，原 Mini R2 仍是 Partial。本輪在 Scope 模擬階段停止，沒有生成 Final Answer。

## 成本與佐證

| 呼叫 | 輸入／輸出 tokens | 延遲（秒） | 帳本估算 USD |
| --- | ---: | ---: | ---: |
| Microsoft 365 Commercial Sol | 804／221 | 7.80 | 0.006230 |
| Caterpillar 混合段落 Sol | 888／186 | 6.16 | 0.006300 |
| **合計** | **1,692／407** | **13.97** | **0.012530** |

新增 Sol 2 次、Mini 0 次，未重試，未重跑 Microsoft 正向案例。共享帳本剩餘 **USD 0.21008513**，既有用量不明預留繼續計入。費用為帳本估算。

[注入前後與前置檢查](run-01/preflight.json) · [實際 Sol 輸入](run-01/sol-inputs.json) · [逐筆結果](run-01/results.json) · [用量與停止原因](run-01/summary.json) · [Bad Case 紀錄](../../../zh-TW/docs/S3-simplified-mvp/bad-cases/bad-cases.zh-TW.md)
