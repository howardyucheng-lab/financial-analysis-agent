# S3｜Sol Scope Override 最終有限驗證結果

## 判定

Microsoft 正向案例以真實 Mini 和 Sol 恢復一筆有效證據，模擬 Scope 結果為 Direct，標記 `llm_verified_scope`。三筆負向案例均未新增錯誤授權，但實際進入 Override 的負向案例為 **0／3**。**Sol 負向驗收不足，維持現行正式架構。** 本輪未整合正式流程，也未生成 Final Answer。

## 逐筆比較

| 凍結案例 | 真實 Mini | 真實 Sol | Baseline → 模擬 Override |
| --- | --- | --- | --- |
| Microsoft FY2025 合併營收 | R2 Supported、Direct、net_sales | Aligned，原文與 Mini 摘錄完全相同 | Python 辨識不足 → Scope Direct |
| Cat Financial 子公司契約利息保障倍數 | R2 Partial、Partial、unknown basis，T3 觸發 | 未進入 Override；隔離實驗未執行既有 B2 | 前置關卡未通過；既有 B2 完整結果未測 |
| Microsoft 365 Commercial 產品營收 | R2 Partial、Partial、net_sales，只對產品範圍給支持 | 未進入 Override | Python 辨識不足，維持拒絕 |
| Caterpillar 局部資金來源與合併期末現金 | R2 Partial、Partial、operating_cash_flow_movement | 未進入 Override | Python 辨識不足，維持拒絕 |

Caterpillar 混合段落的 Mini 理由誤稱原文已明確連結局部正營業現金流與合併期末現金增加。原文把兩項資訊並列，沒有說明兩者的因果關係。該摘錄雖逐字有效，Partial 提名未達 Override 的 Direct 條件，也未形成錯誤授權。

Microsoft 正向案例的 Python 原始理由為 `unconfirmed_financial_scope`，沒有觸發 BC-48。Mini 摘錄通過候選索引、逐字引用及來源檢查，會計口徑為營收，沒有僅引用前一期。Sol 以同一段原文辨認公司整體營收變化，並註明段落未直接使用「consolidated revenue」字樣。凍結人工判準另以 FY2025／FY2024 的合併損益表核對期間、科目及金額。這些確定性檢查和 Sol 的語意判斷分別保存在 [Microsoft 逐筆紀錄](live-01/msft-consolidated.json)。

## 用量與留存

| 階段 | 輸入／輸出 tokens | 延遲（秒） | 共享帳本估算（USD） |
| --- | ---: | ---: | ---: |
| Microsoft 合併營收 Mini | 811／210 | 4.45 | 0.00155325 |
| Microsoft 合併營收 Sol | 698／177 | 5.48 | 0.00526000 |
| Cat Financial Mini | 856／265 | 1.55 | 0.00183450 |
| Microsoft 產品 Mini | 857／270 | 2.71 | 0.00185775 |
| Caterpillar 混合段落 Mini | 958／256 | 2.06 | 0.00187050 |
| **合計** | **4,180／1,178** | **16.25** | **0.01237600** |

本輪次級上限經確認調為 USD 0.50，共享上限 USD 1.00。帳本已結算 5 次呼叫，共享剩餘 USD 0.22261513，既有未明用量預留照常計入。費用為帳本估算。沒有額外模型呼叫、重試、模擬 Mini、Embedding 或 SEC 下載。

保存 [凍結模型輸入](model-inputs.json)、[人工判準](human-reference.json)、[SHA-256](freeze-manifest.json)、[呼叫與比較摘要](live-01/summary.json)，以及同一執行目錄下逐筆請求、原始模型回應和客觀檢查。既有 BC-48、章節 metadata、目錄及報告相關離線測試共 19 項通過。結果僅涵蓋本輪凍結樣本。
