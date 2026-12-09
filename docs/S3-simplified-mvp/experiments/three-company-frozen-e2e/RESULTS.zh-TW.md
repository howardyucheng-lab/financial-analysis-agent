# S3｜三家公司凍結版正式 E2E（MDLZ、UNP、ORCL）

2026-12-09。專案開發者核准 UNP、ORCL 判準草案與付費預算（[核准紀錄](approvals.json)）。三家都用凍結版 runtime `ddeed15d…`，經正式一鍵入口與 LangGraph 各跑一次。SEC 輸入全部來自固定保存的檔案，執行中沒有新的 SEC 請求。runtime 執行前後雜湊一致。

| 公司 | 狀態 | 模型呼叫 | 費用 USD | 篩選事實（有錨點） | 判準事實 | 判準訊號 | 訊號 觸發／未觸發／無法計算 | 題目 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MDLZ | completed | 22 | 0.0744 | 16（16） | 12/12 | 5/5 | 4／6／3 | 7/7 completed |
| UNP | completed | 12 | 0.0269 | 14（14） | 12/12 | 5/5 | 2／7／4 | 5/5 completed |
| ORCL | completed | 8 | 0.0013 | 16（16） | 12/12 | 5/5 | 1／10／2 | 2/2 completed |

- 合計 USD 0.1026，各家都在 USD 0.50 上限內。帳本總額由 USD 0.3685 增為 USD 0.4710，總上限 USD 2.00。
- MDLZ 的事實數、訊號分布與題目，和舊候選版 `280762…` 的結果相同。
- ORCL 兩期營收由 BC-55 自動採用，沒有待核可項目。MDLZ 的 4 筆待核可與先前相同，不影響篩選與選題。
- **未涵蓋**：本表只驗證數值、錨點、訊號、選題與題目完成狀態。各題回答內容的人工判讀與 Evaluation Scorecard 尚未評分。另外由同一位 AI 執行與檢查，未經獨立覆核。

[執行程式](run_e2e.py) · [彙總](summary.json) · 各家輸出 `live-{MDLZ,UNP,ORCL}/` · 執行紀錄 `{MDLZ,UNP,ORCL}/execution.json`
