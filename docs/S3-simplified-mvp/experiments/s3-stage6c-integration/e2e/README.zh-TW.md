# Stage 6C｜三公司 E2E 比較與 Holdout

結果為 Partial。Starbucks、Apple、Walmart 的六題各執行 A15 與 Stage 6C，36 次既有評估均回傳。逐題的合併輸入、R1／R2 狀態、模型引用、驗證後數值摘要及缺口留在各案例 JSON，comparison.json 彙總配對結果。Baseline 有檢索和逐項評估輸出，尚未重跑原版最終答案，因此不能宣稱最終答案正確率提高。

兩條策略在各公司使用同一份原始問題向量與候選索引。Starbucks 使用既有 1,185 段。Apple／Walmart 的實驗索引採原始 HTML 敘述與 6B 已驗證表格列的子集，兩臂共享此子集。模型固定版本和權重沿用 Stage 5B。新增 Embeddings 13 次 104,438 tokens，Evidence Evaluation 36 次 86,680 tokens。

整合版在 18/18 題保留全部已驗證 R1 列，引用來自 Stage 6B 原表核對。LLM R1 有 16/18 supported。Apple 與 Walmart 的 Q_OPM 在模型輸入只有分子、分母，沒有 Python 計算結果，導致 partial 與 unsupported。最終數值摘要有已計算結果及兩筆原表引用。Starbucks 的 15 筆既有保護列保留。Q_OCF 找回 p0487，可引用來說明 OCF 變動。

## Bad Cases

- 評估輸入遺漏欄位。Q_OPM 遺漏已計算的比率與變動，Q_CA／Q_CL 的結構列文字只提供 balance 和日期，未清楚呈現合併報表名稱。資料見每題 integration JSON 的 diagnostics.payload 與 registry。部分報表日期評估因此相對 Baseline 從 supported 降到 partial。
- 會計口徑。Starbucks Q_INV R2 模型把 p0487 現金流說明誤標 supported，組裝階段只允許已有原文覆核的指定主張，未輸出該原因並保留缺口。其他新 R2 引用仍待獨立覆核，模型 supported 不視為驗收通過。

## Holdout

Microsoft FY2025 10-K，CIK 789019，accession 0000950170-25-100235，期間截至 2025-06-30（比較期 2024-06-30）。選擇此前未參與 Stage 6B 的 US GAAP 公司，凍結原型後以相同六項 R1 測試。Company Facts 路徑 5/6，唯一缺口 Q_CA 是 Fact Selection／Verification，應收帳款列名內含備抵標記，被當作同期間的重複 fact。Parser Fallback 0/6，現有 Parser 在三張報表都回報 Missing supported table title，屬 HTML Parsing。六項皆適用且原表有揭露。失敗保持 Unresolved。凍結原型雜湊、逐筆結果和來源快照見 holdout。

## Handoff

優先將 Python 衍生指標與完整報表名稱送入評估，並把 R2 口徑限制加入機器可執行的驗證。其後補原版 Final Answer 的對照與新引用的獨立覆核。Holdout 原因留作下一輪修正。正式流程維持隔離。
