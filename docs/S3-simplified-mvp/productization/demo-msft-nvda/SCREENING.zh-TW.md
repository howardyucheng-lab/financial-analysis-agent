# MSFT、NVDA 免費篩選（Cached Demo 候選）

2026-12-10，Claude 執行。**沒有呼叫任何付費 API**：使用 M4 的 `screen_free.py`，透過凍結引擎的 one-click 入口執行，花費上限設為 1 nanodollar，所以引擎的預算閘門會在任何模型請求送出前就擋下。兩家的 ledger 都是 0 calls、USD 0。篩選門檻與自動選題都沒有更動，也沒有指定題目。

## MSFT：10-K `0001193125-26-323660`，FY2026（2026-06-30），對照 FY2025，兩個年度都已驗證

| 訊號 | 結果 | 數值 |
| --- | --- | --- |
| inventory_outgrows_revenue | **triggered** | 存貨 +48.9%（USD 0.94→1.40 bn），營收 +17.8%（281.7→331.8 bn），差距 31.1 個百分點，門檻 ≥ 10 |
| low_interest_coverage、interest_coverage_deterioration | unavailable | Company Facts 沒有 interest_expense |
| 其他 10 項 | not_triggered | |

自動選題：`Q_INV_001`、`Q_REV_001`，兩題都走 RAG。

## NVDA：10-K `0001045810-26-000021`，FY2026（2026-01-25），對照 FY2025，兩個年度都已驗證

| 訊號 | 結果 | 數值 |
| --- | --- | --- |
| operating_margin_deterioration | **triggered** | 營業利益率 62.4%→60.4%，下降 2.04 個百分點，門檻 ≤ −2 |
| inventory_outgrows_revenue | **triggered** | 存貨 +112.3%（10.1→21.4 bn），營收 +65.5%，差距 46.9 個百分點 |
| current_ratio_deterioration | **triggered** | 流動比率 4.44→3.91，下降 0.53，門檻 ≤ −0.15 |
| 利息覆蓋 2 項、cash_flow_debt_deterioration | unavailable | 缺 interest_expense、current_long_term_debt |
| 其他 7 項 | not_triggered | |

自動選題：`Q_OPM_001`、`Q_INV_001`、`Q_REV_001`、`Q_CA_002`、`Q_CL_002`，五題都走 RAG。

## 預估成本（只是參考，不是上限）

每題 RAG 的平均成本取自已保存的實際執行：USD 0.009～0.018（UNP、VZ、MDLZ；MDLZ 含 Sol 升級）。年報 embedding 每家約 USD 0.001～0.003。

| 公司 | RAG 題數 | 預估 | 每次執行的硬上限 |
| --- | --- | --- | --- |
| MSFT | 2 | 約 USD 0.02～0.04 | USD 0.20 |
| NVDA | 5 | 約 USD 0.05～0.09 | USD 0.20 |
| 合計 | 7 | 約 **USD 0.07～0.13** | |

## 需要注意

- `Q_INV_001`、`Q_CA_002`、`Q_CL_002` 在現有的 Cached Demo 裡都沒有保存輸出，這次會是 UI 第一次讀到這三題的真實結果。核准執行後需要驗證 Direct Answer、Trace 與報告是否相容。
- 結果可能是 Answered，也可能是 Evidence insufficient。依規則不會為了展示效果去更改結果。

原始結果：[screen-MSFT.json](screen-MSFT.json)、[screen-NVDA.json](screen-NVDA.json)。
