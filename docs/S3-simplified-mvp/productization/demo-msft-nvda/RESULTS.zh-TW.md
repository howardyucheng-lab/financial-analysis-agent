# MSFT、NVDA 加入 Cached Demo（主要示範公司）

2026-12-10，Claude 執行。專案開發者核准付費執行（「核准，執行 MSFT 和 NVDA」）。免費篩選見 [SCREENING](SCREENING.zh-TW.md)。

## 1. 付費執行

| 公司 | 入口 | 呼叫次數 | 實際費用 | 時間 | 結束 |
| --- | --- | --- | --- | --- | --- |
| MSFT | `app/s3_ui/live_entry.py one-click`（Workbench Live 的同一入口，真實引擎），每次執行上限 USD 0.20 | 10 | USD 0.010989 | 72 秒 | exit 0 |
| NVDA | 同上 | 17 | USD 0.041975 | 61 秒 | exit 0 |
| **合計** | | 27 | **USD 0.052964** | | 低於預估 USD 0.07～0.13 |

- Runtime：凍結核心 `382dd147`，沒有修改。
- 選題與免費篩選完全相同。
- 原始輸出放在 `experiments/demo-msft-nvda/live-*/`，依既有規則由 git 忽略。摘要見 [summary.json](../../experiments/demo-msft-nvda/summary.json)。

## 2. 引擎結果（原樣保存，沒有調整）

| 公司 | 題目 | AI 狀態 |
| --- | --- | --- |
| MSFT | Q_INV_001 存貨變動 | Insufficient Evidence |
| MSFT | Q_REV_001 營收變動 | Pending Financial Scope Verification |
| NVDA | Q_OPM_001 營業利益率變動 | Insufficient Evidence |
| NVDA | Q_INV_001 存貨變動 | Insufficient Evidence |
| NVDA | Q_REV_001 營收變動 | Pending Financial Scope Verification |
| NVDA | Q_CA_002 流動資產變動 | Insufficient Evidence |
| NVDA | Q_CL_002 流動負債變動 | Insufficient Evidence |

- 7 題的 R1（財務數字）都是 supported；R2（管理層說明）都是 unsupported，沒有任何一題得到授權說明。
- 有候選段落，但都沒有授權。原因各題不同：
  - REV 題：範圍無法確認。
  - CA_002：`no_authorization_saved`。
- **展示上的影響**：兩家主要示範公司都會呈現「數字已驗證、說明未授權」，沒有 Answered 的例子。目前的 Answered 例子在 VZ（Q_CL_001）、UNP、MDLZ。

## 3. Cached Demo 更新

- `app/tools/build_demo_data.py`：MSFT、NVDA 排在 `RUNS` 最前面，新增 role `primary_demo`，並附上來源說明文字。
- `app/s3_ui/presentation.py`：新增 role 標籤「Primary demo」。
- 選單順序：MSFT → NVDA → 原本 7 筆。預設是 MSFT，因為選單預設取第一筆，程式邏輯沒有改。
- 原本 7 筆的內容沒有變（`git diff --ignore-all-space` 無差異），只有行尾格式不同。
- 新增 2 個資料夾共 25 個檔案。Passage links：MSFT 3/3、NVDA 11/11，都在已保存的 10-K 中逐一確認是唯一段落。

## 4. 驗證

| 項目 | 結果 |
| --- | --- |
| 完整離線回歸 | 512 passed（核心＋app） |
| App 測試 | 172 passed。依 catalog 參數化的測試自動涵蓋 MSFT、NVDA 的 Investigation、Direct Answer 和 Markdown 報告 |
| 修改的測試 | 筆數與順序從 7 改為 9、連結數從 20 改為 34；新增「MSFT 為預設、MSFT 與 NVDA 排前兩位」的檢查 |
| 第一次讀到真實輸出的題型 | Q_INV_001、Q_CA_002、Q_CL_002 的 Direct Answer 數字與篩選數值一致 |
| Edge 實際瀏覽器（[browser-result.json](browser-result.json)、[screenshots](screenshots/)） | 預設開啟 MSFT；選單前三筆是 MSFT、NVDA、MDLZ；5 個頁面都沒有錯誤 |
| Core runtime fingerprint | `tree 382dd147be40 ok` |
| `build_demo_data --check` | up to date |
| 敏感資訊掃描（新增 30 個檔案） | 0 個命中 |
| Ledger 與 engine log | 放在 `var/`，已加入 `.gitignore`，不提交 |

## 5. 觀察（沒有修改）

- 比率圖下方的 x 是單位標題，Phase 2 就有。應用範圍已凍結，所以沒有更動。
- 營收與存貨題的 Direct Answer 只寫百分比；CA_002、CL_002 另外寫出金額變動。這是 HEADLINE 模板依可用指標決定的既有行為。
