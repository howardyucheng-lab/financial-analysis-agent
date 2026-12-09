# Handoff

evaluator.py 為獨立 B 版 indexed schema，run.py 以先前 A 固定輸入及其歷史輸出進行三題對照。各 JSON 含原題、Verified metrics、A 原始 response、B 原始 response、映射、metadata 與 usage。三個真實段落皆為固定輸入，未執行實際 Top 15 召回。

請先補強來源對應：將 verified metric 的原始證據引用與 passage 分開，對照 R1 不能把 p0443 或 p0487 當作期末存貨金額來源。評估 R2 時檢查原文是否表示增加或抵銷、因素是否並列，並以原始段落人工覆核；不可單憑模型標籤當成會計事實。未知情況保留 unresolved。回歸應含真實可確認的期末存貨原因 positive case。
