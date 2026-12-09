# S3｜Source Basis 架構小規模比較

2026-12-05。固定五組已保存候選、同一 Mini 模型與 R2。A 重用上次隔離版分類一致性 Prompt 的保存回應；B／C 在相同提示的基礎上，分別改變口徑欄位及其說明，並各自新增五次呼叫。A 並非正式入口舊 Prompt 的重新執行。B 補充 operating_income、operating_margin、cost_of_revenue；C 使用自由文字 source_subject 與固定 relationship。均保留 role。

B 的隔離路由依題目目標與已定義分類比較，口徑不同或 unknown 時提出 Sol 候選。C 只在 relationship 為 not_aligned 或 unknown 時提出 Sol 候選，partially_aligned 保留供部分支持。這些是本輪測試映射，Sol 未實際呼叫，觸發不等於已修正。授權欄是按 Mini 結果及逐字引用檢查的暫時結果。

| 固定案例 | A | B | C |
| --- | --- | --- | --- |
| NVIDIA 營收 p0428 | 本次保存回應未授權 p0428；段落仍 highly_relevant | 段落 context，未授權 p0428 | 描述為分部營業利益，但標 partially_aligned／partial，p0428 進入授權；未觸發 Sol |
| Microsoft OPM | 前次回歸誤將營業利益及成本作 partial 並標成 grouped_balance_sheet_driver，未觸發 Sol | operating_income、partial，觸發 Sol；Sol 前暫列授權 | 實際對象為 consolidated operating income，但標 partially_aligned／direct，未觸發 Sol，暫列授權 |
| Apple 營收 p0287 | 區域營收 partial 保留 | net_sales、partial 保留 | Americas net sales、partially_aligned／partial 保留 |
| Starbucks 期末存貨 p0487 | 單次一致性測試已排除 | 現金流口徑仍標 partial，觸發 Sol；Sol 前暫列授權 | 描述現金流，但標 partially_aligned／direct，未觸發 Sol，暫列授權 |
| Starbucks OCF p0487 | supported 保留 | supported／direct，保留 | supported／aligned／direct，保留 |

B 的口徑比舊固定分類更能描述營業利益金額。C 可用自由文字說清對象，但三個錯配中仍將關係標成 partially_aligned，原因與 role 也可能互相矛盾。B 的觸發能發現已知類別不符，不代表 Sol 已完成覆核；單純把不同類別一律當衝突也可能對有效部分關係增加覆核。這是隔離原型，沒有修改 Router 或正式 S3。

B 共 11,417 輸入／3,795 輸出 Tokens，估算 USD 0.02564，單次延遲中位數 5.32 秒。C 共 11,412／3,928 Tokens，估算 USD 0.02624，中位數 5.16 秒。無 Sol 呼叫。A 採歷史回應，未計入本輪成本。兩組有不同 Schema 與必要提示，不能將全部差異歸因於欄位設計。

五組各一次，沒有執行最終答案或大規模回歸。B 需要維護更多類別與對照；C 的欄位較容易擴充，但其對齊標記仍由模型判斷，不能視為已驗證。兩者都未通過本輪的安全授權目標。保留現行 MVP 與缺口管理；要繼續比較時，優先研究更可靠表達關係的方式，並包含有效分部 partial 與會計口徑不符的反例，無須直接擴大分類清單。
