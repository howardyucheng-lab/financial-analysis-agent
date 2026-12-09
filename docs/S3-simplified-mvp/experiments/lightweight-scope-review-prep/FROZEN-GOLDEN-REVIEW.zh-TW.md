# Scope Review｜凍結輸入與預期

依專案開發者指定的判準整理；實際輸入和預期分別保存為 `scope-review-frozen-inputs.json`、`scope-review-frozen-expected.json`。模型只會收到輸入，不提供預期答案；指紋見 `scope-review-freeze-manifest.json`。

| 案例／段落 | 凍結預期 | 獨立授權限制 |
| --- | --- | --- |
| CAT p0342 | mismatch | MP&E 排除 Financial Products，不能支持合併 OCF |
| CAT p0323 | aligned | 仍須來源、期間、內容檢查 |
| Starbucks p0487 | aligned | 補入已核對合併現金流背景；不得把 OCF 存貨調整當成期末餘額原因。若背景未送入，unknown 合理 |
| KO p0946 | aligned | 補入合併財報附註背景；2024 變動不可直接回答 FY2025。若背景未送入，unknown 合理 |
| Apple p0287 | partial | Americas 為總營收組成，不能擴大為完整合併原因；輸入加入分部與總額表摘要 |
| Microsoft 公司營收 | aligned | 仍須來源與內容檢查 |
| Microsoft 365 Commercial（兩個案例） | partial | 輸入明示其屬 Productivity and Business Processes，不擴大為完整合併原因 |
| IBM Infrastructure | unknown | 本次僅提供局部成長句，沒有足夠明示其對合併營收變動的貢獻；若日後增加關聯證據須重新凍結 |

Apple 與 Microsoft 章節依原始 SEC 財報重新核對；Microsoft 子項補上 Reportable Segments → Productivity and Business Processes。Starbucks 與 KO 除 Scope 分類外仍分別套用 Accounting Basis 與 Period Alignment。不得只以 Scope 分數替代最終授權驗收。

IBM 2025 文件為 SEC 同 accession 年報附件，10-K 明示其管理討論概覽以引用方式併入。搜尋目前可取得的 `docs`、`scripts`、`tests`、`notebooks` 文字與 Notebook，除剛建立的核對資料與紀錄外，未找到 IBM 被用於開發。它可作**依可取得紀錄界定的 holdout**；無法證明未保存的私人歷史不存在。來源：[IBM 10-K](https://www.sec.gov/Archives/edgar/data/51143/000005114326000010/ibm-20251231.htm)、[SEC 年報附件](https://www.sec.gov/Archives/edgar/data/51143/000005114326000010/ibm-20251231_d2.htm)。

專案開發者已指定各項修正原則；本具體輸入與附件尚未由其核准。取得核准前不執行 Sol。模型測試 runner 須逐次接入共享 Ledger 與本輪 USD 0.15 上限；現有 `round_budget.py` 目前只經離線模擬，尚未接至測試 runner。若本輪或共享餘額不足、請求用量不明，停止呼叫並保留結果。
