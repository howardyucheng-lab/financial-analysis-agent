# 專案檔案盤點與清理｜2026-12-02

本次盤點涵蓋工作樹，略過 Git 內部資料與本機虛擬環境的內容，也未讀取 .env 的值。重複檔依 SHA-256 比較。引用檢查涵蓋 Markdown 相對連結、程式、Notebook 與設定中的檔案名稱，動態路徑及個人的外部腳本仍須人工確認。

## 清理清單與保留理由

| 分類 | 項目 | 處理 |
| --- | --- | --- |
| 可安全刪除 | pytest、Ruff 快取與 Python .pyc | 逐檔核對 Git 追蹤、引用、位置及雜湊。實際刪除清單見下方。 |
| 建議封存 | 已結束的實驗中間輸入、重複範圍記錄、舊批次的逐階段原始輸出 | 先保留原位。未來移動前須核對離線重播及歷史引用。 |
| 需要人工確認 | Graphify 輸出與快取、scripts/run01.txt、本機 VS Code 設定、歷史報告的相對連結 | 先保留。它們可能用於圖譜、手動執行、開發環境或歷史對照。 |
| 必須保留 | S3 原始碼、Notebook、測試與 fixtures、題庫及快照、Golden Cases、Bad Cases、Evaluation、實驗 Prompt、結果及用量 | 分別支援現行功能、重播與比較。同內容的題庫或模組快照仍代表當次實驗輸入。 |
| 必須保留 | 原始向量快取與含表格向量快取、擷取結果與待覆核表格 | 兩份快取涵蓋不同資料。未來需先固定資料版本並重跑 Vector Baseline，再比較 Hybrid。 |
| 必須保留 | S1、S2 開發歷程、歷史題庫與 S3 封存檔 | 保留歷史決策及策略比較所需的原始證據。 |

## 清理後的結構

```text
financial-analysis-agent/
  .github/                       CI
  .venv/                         本機執行環境
  .vscode/                       工作區設定
  src/financial_analysis_agent/  正式功能與獨立實驗模組
  scripts/                       執行入口與歷史操作紀錄
  tests/                         測試及 fixtures
  notebooks/
    financial_foundations/       財務工具 Notebook
    agent_development/           Agent Notebook 與原始向量快取
  docs/
    S1-early-development/        早期實驗及紀錄
    S2-multi-stage-rag/          多階段覆核實驗及紀錄
    S3-simplified-mvp/
      experiments/               現行實驗、含表格快取與檢索比較計畫
      experiments-archive/       封存的中間產物
      bad-cases/                 架構與查核邊界案例
```

[盤點明細](repository-cleanup-inventory.json)包含各目錄檔案數、快取、逐檔清理清單與重複群組。Markdown 錯誤連結清單是清理前的紀錄。

## 執行結果

- 69 份可重建快取已移除，共 391,307 bytes.
- 修正 S3 實驗 README 的 24 個不同連結路徑（25 處引用）。S1 歷史備份的 11 處失效連結已登記，保留備份原文。
- 8 組內容相同的檔案均保留。兩份向量快取與所有已保存實驗結果均保留。

- 清理後 129 項離線測試全部通過。兩份向量快取與 S3 實驗 README 連結已複核。
