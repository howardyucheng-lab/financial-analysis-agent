# S3｜一鍵入口固定題驗收

2026-12-05。以股票代碼 NVDA 執行 run_s3_one_click.py，由 SEC 公司代碼表與 submissions 最近資料選擇最新兩份 10-K，接到現有 S3 CLI。使用既有 Mini Prompt，前一期 FY 由前一年原始 10-K 的 iXBRL 獨立核對。選到 FY2026（2026-01-25）與 FY2025（2025-01-26）。六題均完成。

| 題目 | R1 | R2 | 結果 |
| --- | --- | --- | --- |
| CA | supported | supported | 6 個財務指標 |
| CL | supported | supported | 4 個財務指標 |
| INV | supported | partial | 保存原因缺口；答案呈現存貨準備政策及當期餘額，未把它說成期末餘額變動原因 |
| OCF | supported | partial | 管理階層說明營收帶動 OCF，保留缺口 |
| OPM | supported | unsupported | 已驗證數值與原因缺口 |
| REV | supported | partial | 區域原因及合併原因缺口 |

這是最新 NVIDIA 年報的入口、資料連接及缺口檢查。尚未逐項獨立人工覆核所有來源與結論，因此不能宣稱六題語意全面驗收。腳本執行六道固定查核題，未連接原始訊號自動選題，輸出保留 JSON 而非整合成單一報告。SEC submissions 只查近期清單，缺兩個年度時停止。

模型及向量費用依回報使用量估算約 USD 0.04344。完整來源、模型輸入輸出、期間、原表數值、缺口與查詢保存在 live/。 [NVIDIA FY2026 10-K](https://www.sec.gov/Archives/edgar/data/1045810/000104581026000021/nvda-20260125.htm)

使用方式是在專案根目錄執行，輸出目錄必須不存在。

```powershell
.\.venv\Scripts\python.exe .\scripts\run_s3_one_click.py NVDA --output .\analysis-nvda
```
