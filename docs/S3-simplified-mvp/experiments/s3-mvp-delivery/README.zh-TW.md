# S3 MVP v1｜一鍵分析與驗收

Human-in-the-loop 企業財務查核輔助工具。查核人員負責核對資料、證據並作出最終判斷。

從專案根目錄執行，先在 .env 設定 SEC_USER_AGENT 和 OPENAI_API_KEY：

```powershell
.\.venv\Scripts\python.exe .\scripts\run_s3_one_click.py KO
```

程式選取 SEC 最近兩份 10-K，從本期及前期 iXBRL 核對年度，預設在 runs 產生唯一資料夾。report.md 是 Python 組裝的單一報告。篩選使用既有 13 個訊號、既有計算與題庫對應。共享題依 Question ID 去重，並保留所有觸發訊號。若需要固定題，可用：

```powershell
.\.venv\Scripts\python.exe .\scripts\run_s3_one_click.py KO --questions Q_OCF_001 Q_REV_001
```

指定輸出資料夾可用 --output；資料夾必須不存在。舊入口位於 scripts/run_s3_mvp_before_delivery.py、scripts/run_s3_one_click_before_delivery.py，原始 MVP v1 亦保留於 scripts/run_s3_mvp_v1.py。

## 實際驗收

首次從 SEC 下載 Coca-Cola FY2025 與 FY2024，Company Facts 同一 accession、精確期間進行訊號篩選。2025 年 OCF 為 USD 7.408B，淨利為 USD 13.107B，現金轉換率為 0.565，低於既有 0.8 門檻。13 個訊號有 1 triggered、11 not_triggered、1 unavailable。唯一選題 Q_OCF_003，且 RAG 實際執行。

第一輪模型將營業現金流年增因素說成淨利與現金流調節項目，這是錯誤歸因。該題目前沒有完成正式必要證據及 R1 的財務映射，修正後只列待核原文，不生成已確認原因；R1、R2 均保留不足。第二次完整執行驗證該保守處理。兩期 FY、題目來源、篩選運算與缺口已核對。已保存原始 SEC 資料及模型輸出。

固定題有六道既有財務映射。其餘題庫問題沿用原題執行檢索，暫用通用 R1/R2 描述，R1 未映射時列為缺口。Company Facts 只選相同 accession、期末日，並核對年度期間，部分用於篩選的科目尚未逐個對照原財報原表。財報中找不到或映射不足時標示 unavailable，不當成零。由於現階段的調節題尚無確認的答案，驗收只涵蓋資料流與缺口，不宣稱完整證據支持能力。

八項現有 Registry 與數值組裝測試通過；另離線確認去重、現金轉換比率及缺口。第二次正式驗收模型 1 次、未觸發 Final Answer，Embedding 109,666 Tokens，API 成本估算 USD 0.006947。所有測試在同一公司，不代表跨公司準確率。

## 待改善

1. 把現有六題之外的題庫需求與財務科目逐一核對並正式映射。
2. 強化 Company Facts 原表驗證、完整週期與不同產業科目支援。
3. 改善檢索漏證、模型支持範圍、表格與多年度處理。
4. 完成更多公司及獨立人工 Evaluation、Streamlit、Guide Mode 及 Azure。
5. 固定六題與其他題的完整真實 API 回歸仍待完成。

現行運作及明顯限制已記錄；尚未以完整驗證版宣稱凍結。僅在後續驗收完成後決定正式發布。
