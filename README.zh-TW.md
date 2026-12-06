# Financial Analysis Agent（財務分析代理）

這是一個以證據追溯為核心、支援公開公司財務初步盡職調查的 Financial Analysis Agent 作品。開發透過業務需求、架構決策、Notebook 原型、Python 模組與案例驗證逐步推進。

> 目前已實作 SEC 財務資料匯入、財務指標與 13 個候選訊號及計算依據；Agent 流程正在原型階段，LLM 調查、文件檢索、Guide Mode 與 UI 尚待開發。

[English README](README.md)

## 專案目的

如果分析結論無法回到原始資料，就很難被信任。未來本專案預計匯入財報、計算盈餘品質與期間差異、
檢索佐證內容，並產生附來源與限制說明的分析結果。

目前先完成：

- 簡單的 Python 套件結構、領域模型與 Tool 介面；
- 基本測試與自動品質檢查；
- 需求、架構、資料流、風險控制、驗收標準與 Roadmap；
- SEC 財務資料匯入、財務指標與 13 個候選訊號及計算依據；
- Starbucks 案例與評估參考資料；文件檢索、LLM 調查、Guide Mode、UI 與完整 Agent Evaluation 仍待實作。

## MVP 邊界

目標 MVP 接受受支援的公司代碼與兩個分析期間，取得結構化財務資料、執行訊號篩選，再調查選定事項並提供可追溯證據。一般模式呈現初步報告；規劃中的 Guide Mode 加入查核人員假設驗證與雙方結果對照。最終專業判斷由人工負責；完整 Agent 功能尚待開發。

完整範圍請看 [需求文件](docs/requirements.md) 與 [開發 Roadmap](docs/roadmap.md)。

## 本機開發環境

建議使用 Python 3.11 以上版本：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

執行檢查：

```powershell
python -m pytest
python -m ruff check .
```

目前沒有正式環境相依套件。每個里程碑需要時才加入，並先理解用途與取捨。

## 開發方式

先以 Notebook 驗證新概念與設計，再由專案開發者參與正式 `.py` 架構與核心實作，透過測試、案例及程式審查驗證結果。AI 分工如實記錄。詳見[開發合作方式](docs/development-collaboration.md)。

本專案供原型驗證與作品集展示，不構成財務建議，也不是可直接上線的法遵系統。
