# M4：ORCL 真實 API E2E（第 1 次）

2026-12-10，Claude 依專案開發者核准執行：ORCL，每次上限 USD 0.20，總額 USD 0.40，最多 2 次，第 1 次通過即停止。驅動程式：[run_m4.py](run_m4.py)（Edge 真實瀏覽器操作 Workbench；執行前先以 MOCK 引擎完整演練一次）。

## 結論

**部分達成**。真實引擎經由 Workbench 執行成功，但**沒有產生任何模型請求**，因此「付費 API 路徑」與「Live Review 流程」都沒有被驗證到。第 2 次執行尚未進行，待決策。

## 實際結果

| 項目 | 結果 |
|---|---|
| Run | `live-ORCL-20261210T080313Z-9fb226`（引擎：real） |
| 狀態 | Succeeded，exit 0 |
| 執行時間 | 69 秒（引擎紀錄的結構化階段 43.5 秒） |
| 申報文件 | SEC 最新 10-K `0001193125-26-277521`，FY2026（期末 2026-05-31）對 FY2025 |
| 模型請求 | **0 次** |
| 實際成本 | **USD 0.0000**（ledger 結算 0；每日預算簿：開始時預留 0.20，結束後改為實際值 0） |
| 預估成本（只供參考） | USD 0.001–0.087 |
| 硬性上限 | 每次 USD 0.20（本次沒有被觸及），每日 USD 0.40 |
| 剩餘授權額度 | USD 0.40（1 次執行，未花費） |
| 核心 fingerprint | `382dd147be40…` ok（執行前、執行後都檢查） |

## 0 次請求的原因（已查證，不是閘門被繞過）

- ORCL 已申報 FY2026 10-K。Cached Demo 用的是 FY2025。
- 13 個篩選訊號中，11 個未觸發、2 個無法計算（存貨、長期負債缺值）。例如流動比率從 0.75 升到 1.12，不再低於 1.00 的門檻。
- 因此引擎選出 **0 題**。workflow trace 只跑了公司層 5 個節點（sec_acquisition → financial_validation → signal_screening → question_selection → report_composer），沒有任何題目層節點，而模型只在題目層才會被呼叫。
- 證據：[evidence/attempt1/](evidence/attempt1/)，包含 status、screening、selection、workflow-trace、報告，以及 Live 操作 audit 的 2 筆事件。

## Live Review 流程

- **未驗證**：0 題時，Review Center 只顯示「No questions to review in this run」，沒有逐題決策，也就無法提交報告決策或下載正式覆核包。
- 依 MOCK 演練結果，同一支驅動程式能完成整個流程（2 題核准 → 報告核准 → 3 種下載），但那不是真實 API 的結果。

## 這次執行發現並已修正的問題

| 問題 | 修正 |
|---|---|
| Live 執行的來源面板顯示「Cached Demo · read-only」 | 改為「Live run · saved run folder」 |
| 成本列顯示「None s」 | 改用開始與結束時間計算秒數，並標示「Workbench ledger」 |

兩項都已加入回歸測試；app 測試 121 項通過。

## 待決策

1. **第 2 次執行要不要做、怎麼做**：
   - 重跑 ORCL 自動選題，結果會相同（0 題）。10 分鐘內也會被重複請求控制擋下。
   - **建議**：第 2 次仍用 ORCL，但在表單中指定題目，例如 `Q_CA_001 Q_CL_001`（ORCL FY2025 跑過的 2 題）。預估 USD 0.01–0.03，上限仍為 0.20。這樣才能驗證付費請求、ledger 結算與 Live Review 全流程。
   - 這和「第 1 次通過即停止」的指示有出入，所以**未經您同意不會執行**。
2. **0 題的產品行為**：建議讓 0 題的報告可以直接提交「確認無待覆核題目」的決策，並保留 audit 紀錄；或維持現況（不能核准），由您決定。
