# S2 歸因覆核實驗的獨立執行入口

本入口保存原本的 S2 多階段流程，供日後研究因素歸因與最終主張範圍覆核。它是實驗用途，並非已驗證可靠的自動覆核功能。正式入口不再呼叫這兩項覆核；S2 的財務比較、題目充分性評估及其他行為仍依原實驗入口的參數運作。

## 位置與相依性

- `scripts/s2_attribution_experiment.py`：保存原執行腳本及模型提示的實驗入口。
- `src/financial_analysis_agent/agent/experiments/s2_evidence.py`：保存原多階段 RAG 與覆核邏輯。
- `src/financial_analysis_agent/agent/experiments/s2_graph.py`：使用 S2 自己的證據處理節點，避免結果被正式 Graph 節點過濾。
- `notebooks/agent_development/50_attribution_scope.ipynb`：先前歸因覆核的原型。

本實驗仍共用專案的 Planner、財務資料處理、其他 Graph 節點與安裝的套件；它不是完全獨立封裝。共用模組後續變動可能影響重現，應重新執行離線檢查。舊執行日誌、Notebook 與本次保存的程式用途不同，不能視為具有完全相同的資料及執行環境。

## 實驗執行方式

在 Repository 根目錄、已設定環境及所需 SEC 聯絡資訊與模型憑證的情況下，可使用既有財報向量快取與題庫執行：

```powershell
.\.venv\Scripts\python.exe .\scripts\s2_attribution_experiment.py --evidence-cache <cache-path> --question-bank .\docs\investigation-directions.json --advanced-reviews
```

`<cache-path>` 是需替換的本機檔案路徑。此命令會使用真實資料與模型服務並可能產生費用；應先確認模型、財報範圍、題庫版本與測試目的。它也會依當前題庫和共用模組執行，並不保證重現歷史輸出。請勿將 API key 放入命令或紀錄。

## 正式入口的變化

`scripts/run_investigation.py` 的 `--advanced-reviews` 仍啟用既有財務方向比較與題目充分性評估，也維持既有 Planner 補充題設定；它不再啟用歸因或主張範圍覆核。需要測試舊的 S2 多階段行為時，使用上方獨立入口。

正式回答的提示仍要求忠於證據及保留共同因素，但提示不等於驗證。引用 ID 有效也不證明引用語意或財務數字正確；最終結果仍需人工覆核。

## 驗證範圍

本次以離線模擬檢查實驗流程仍能輸出歸因與主張範圍覆核、正式流程不呼叫兩者，並檢查兩個 Graph 的證據節點。既有測試與新增隔離測試的結果見開發紀錄；沒有執行真實 API 或跨公司比較。
