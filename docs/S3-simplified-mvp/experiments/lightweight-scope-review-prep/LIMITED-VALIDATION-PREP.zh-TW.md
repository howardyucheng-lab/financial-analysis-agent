# 有限 Scope Review｜人工核准前準備

`SCOPE-REVIEW-APPROVAL.zh-TW.md` 列出原六組保存案例、每個候選原文、預期 Scope Alignment 和理由，另加 IBM 候選，共七組九筆判斷。所有預期維持 pending，只有專案開發者或查核人員核准後才能作為人工參考；不要把 AI 整理視為已人工驗證。

Apple、Starbucks 與 Microsoft 的保存 HTML 使用現有 Parser 重新定位章節，並保留不同 Evidence ID／Parser 位置；章節階層可能誤繼承，須人工核對。IBM 源自 SEC 10-K 所附管理討論；搜尋 S3 文檔未找到 IBM 作為案例，但沒有證明所有歷史或提示均未使用它，故只標為**候選樣本外，待確認獨立性**。IBM 的單句談 Infrastructure，對合併營收問題先建議 unknown；若原文上下文能明確支持局部貢獻，人工可改為 partial。任何結論須尊重具體問題與完整原文，不能把 scope、會計科目與期間混成同一標籤。

本輪預算為 USD 0.15，同時受原 USD 1 共享帳本上限限制。`round_budget.py` 使用共享 SQLite Ledger 的原子預留，設定共享上限與起始消耗加 USD 0.15 中的較低值，將在途及未知用量計入；模擬超額及共享上限兩項測試通過。**目前這只是閘門原型，尚未接入模型測試 runner**，不可直接用未掛載閘門的程式執行。

策略 B 需先核准案例、凍結候選及實際 prompt/schema，並在 runner 每次重試與呼叫前使用此閘門；若 A 使用完全相同 Sol 輸入／模型／Prompt，可離線重播 B 的輸出，不能稱作兩次獨立模型實驗。倘若 A、B Sol 輸入或 context 不同，就不可直接重用。真實 API 成本需分開記錄 Sol 已有 B2 呼叫與本輪增量，未知用量保留預算。

尚未呼叫 LLM、未執行 A/B、未改正式程式。需人工核准後才能開始模型比較；驗收未完成前，不宣稱是否適合接入 MVP。
