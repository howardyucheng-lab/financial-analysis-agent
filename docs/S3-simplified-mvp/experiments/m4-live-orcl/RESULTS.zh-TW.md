# M4：真實 API E2E（第 1 次 ORCL、第 2 次 SBUX）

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

---

# 第 2 次：SBUX FY2026（2026-12-10）

專案開發者核准：SBUX、最新年報、自動選題。維持每次 USD 0.20、M4 總額 USD 0.40。曾提出把上限提高到 USD 1.00，後來撤回，本次未使用。歷史年度指定記為後續功能（[M3 結果 §8](../../productization/M3-RESULTS.zh-TW.md)）。

## 結論

**達成**。付費 API 路徑、證據授權、成本核對、Live Review、Audit Trail 與 3 種下載都以真實執行驗證通過。第 1 次通過即停止，未再執行。

## 執行前免費篩選

工具：[screen_free.py](screen_free.py)。以真實引擎執行，但閘門上限只有 1 nanodollar，所以第一個模型請求在送出前就被拒絕（exit 75，ledger 0 筆，USD 0）。

- 申報文件：FY2026（期末 2026-09-27）對 FY2025，兩者的期間都已驗證。
- 訊號：2 個觸發（`cash_conversion_deterioration`、`low_current_ratio`），11 個未觸發。
- 選題：Q_NET_001、Q_OCF_001、Q_OCF_003（RAG 題）、Q_CA_001、Q_CL_001（結構化 registry 題）。符合「至少 1 題 RAG」的條件，才進行付費執行。

## 實際結果

| 項目 | 結果 |
|---|---|
| Run | `live-SBUX-20261210T082824Z-ccec46`（引擎：real，Workbench + Edge） |
| 狀態 | Succeeded，exit 0 |
| 執行時間 | 引擎 44 秒；從介面送出到看到最終狀態 54 秒 |
| 申報文件 | 10-K `0000829224-26-000162`，FY2026 對 FY2025 |
| 模型請求 | 12 次：embedding 10 次、gpt-5.4-mini 2 次。Sol 0 次 |
| **實際成本** | **USD 0.01127487**（embedding 0.00109512 + mini 0.01017975） |
| 預估成本（只供參考） | USD 0.001–0.087 |
| 硬性上限 | 每次 USD 0.20（未觸及；單筆最大預留 0.0233），M4 總額 USD 0.40 |
| M4 累計 | USD 0.01127（第 1 次 0 + 第 2 次 0.01127）；每日預算簿紀錄一致 |
| 核心 fingerprint | `382dd147be40…` ok（執行前、執行後都檢查） |

## 成本核對（[reconcile.py](reconcile.py)）

- 12 筆 ledger 紀錄，全部以 OpenAI 回傳的 usage 和引擎價格表 `RATES` 獨立重算。結果與閘門結算的金額**完全相同（0 筆不符）**。
- 沒有任何一筆實際收費超過送出前的預留金額；沒有 usage 不明的紀錄。
- 合計與 `status.json`、Live 操作 audit（`committed_usd 0.011275`）、每日預算簿（11,274,870 nanodollars）一致。
- 未核對：OpenAI 實際帳單（本機無法存取）。請專案開發者到 OpenAI usage 頁面對照，約 USD 0.011。

## 證據授權

| 題目 | AI 狀態 | 檢索 | 已授權說明 | 待覆核候選 | 僅供參考 | 資訊缺口 |
|---|---|---|---|---|---|---|
| Q_NET_001 | Insufficient Evidence | 15 | 0 | 0 | 3 | 1 |
| Q_OCF_001 | Pending Financial Scope Verification | 15 | 0 | **1** | 0 | 1 |
| Q_OCF_003 | Answered | 0 | 0 | 0 | 0 | 0 |
| Q_CA_001 | Answered | 15 | 0 | 0 | 0 | 0 |
| Q_CL_001 | Answered | 15 | 0 | 0 | 0 | 0 |

- 授權閘門有作用：Q_OCF_001 的 1 筆候選段落沒有被當成已授權證據，覆核時必須勾選「已讀未授權原因」才能核准（audit 中 `candidates_acknowledged: true`）。
- **觀察**：本次沒有任何段落被授權為說明（3 題 RAG 題都是 0）。這是引擎對這份申報文件的判斷，不是 Workbench 的問題。本次不調查，也不修改核心。

## Live Review 與下載

- 5 題逐題核准 → Approval Gate 5 項條件全部通過 → 報告核准（畫面：[30](screenshots/attempt2-SBUX-30-live-review-start.png)、[31](screenshots/attempt2-SBUX-31-live-review-approved.png)、[32](screenshots/attempt2-SBUX-32-live-reports.png)）。
- 覆核 audit 共 17 筆事件（含 3 筆下載）。hash chain 驗證通過。Live 操作 audit 記錄了開始與結束兩筆事件。
- 下載 3 種：Markdown 報告（APPROVED）、AI JSON（與保存的原檔逐位元相同）、覆核包 zip（報告、AI JSON、review.json、audit-trail、manifest）。
- 證據：[evidence/attempt2/](evidence/attempt2/)，包含 ledger 用量（不含請求內容）。本機路徑已換成 `<repo>`，掃描後沒有金鑰。

## 0 題報告的核准（決策 3，已實作）

- 0 題的 run 可以選擇「核准」，但需要勾選確認聲明，且「無法計算」的訊號要逐項勾選「已知悉」。
- 畫面與 Markdown 報告分開列出「已觸發」、「未觸發（規則已評估，未達門檻）」和「無法計算（缺少輸入，未評估）」。
- 若有訊號觸發卻沒有選題，所有報告決策都會被擋下。
- 新增 5 項測試，app 測試 126 項通過。第 1 次的 ORCL run 屬於這種情況，但這次沒有用真實畫面重新操作。

