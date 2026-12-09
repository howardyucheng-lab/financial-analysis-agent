# S3｜Evaluator Prompt 回歸

2026-12-05。固定保存的候選、Mini 模型、Schema 與 B2 Router，使用新版 Prompt 實際評估 21 題。另六題 CA／CL 原本由 Python 客觀驗證，不呼叫 Evaluator。21/21 有結構化輸出。使用原先保存的 Mini 結果比較，逐題路由與授權見 comparison.json。

**不通過，保留現行 Prompt。** Microsoft OPM 僅有營業利益金額及營收成本說明，舊版同為 partial，但標記 unknown，會觸發 Sol，保存的 Sol 評為 unresolved。新版把兩段標為 grouped_balance_sheet_driver 並維持 partial，T2/T3 未觸發，兩段會進入支持性授權。這個口徑與原文不符，屬實質退步。不能只看新版排除了 NVIDIA p0428 就判定通過。

其他觀察：NVIDIA p0428 不再授權作營收原因；Apple p0287 仍保留分部營收 partial；Starbucks 期末存貨不再採用 p0487，OCF 仍保留。Microsoft 合併營收由 supported 降為 partial，雖保留直接證據，可能過度保守。NVIDIA OPM 新版將分部營業利益與費用原因列為 partial 並觸發 Sol，未執行新版 Sol 回應，不能推斷最終狀態。NVIDIA OCF 由 partial 升為 supported，原因只有營收成長，抵銷因素未揭露，是否完整滿足 R2 仍待核對。

B2 在 21 題由 6/21 變為 2/21。這僅比較 Mini 路由旗標，未對新增觸發執行 Sol，不代表最終 Router 結果。21 次 Mini 共輸入 52,292、輸出 16,819 Tokens，未回報快取命中。按 USD 0.75／4.50 每百萬 Tokens，估算 USD 0.1149045，單次延遲中位數 5.20 秒。保存全部候選、輸入、原始回應與授權比較。

六題原 Python 報表結果本次未重新計算。因已出現授權退步，本輪沒有把新 Prompt 接入 S3，也未重跑 Final Answer。正式入口原本需提供 SEC 身分、兩個期末日及題目，尚未達單一股票代碼一鍵分析。完整一鍵驗收仍待入口支援並端到端執行，不能以此次固定候選測試替代。
