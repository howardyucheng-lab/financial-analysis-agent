# Direct Answer 與一致性檢查

日期 2026-12-10。分支 `feature/web-ui`。由 Claude 實作與檢查，未經獨立覆核。只修改 App 的顯示層；核心 runtime `382dd147` 未變，沒有呼叫 API，也沒有推送。

## 1. VZ 流動資產（Q_CA_001）：原始輸出查核

來源：`app/demo-data/VZ-1c7a5f6b/Q_CA_001.json`，`VZ-bb9bd377` 的結果相同。

| 項目 | 原始引擎輸出 |
| --- | --- |
| 畫面顯示的 5 列 | `structured_rows` 逐列 `status: Verified`。依據是「Company Facts matched to original rendered iXBRL cell」，期間 2025-12-31，合併主體 context。**5 個數字都是逐列驗證過的，不只是「可取得」。** |
| 合計 56,922 | 這是年報自己的「Total current assets」列，和其他列一樣經過逐列驗證，不是 S3 算出來的。 |
| R1 partial | 同一區塊有 3 列無法驗證：Accounts receivable、Less Allowance for credit losses，以及一列沒有標籤的列。原因都是「API absent or ambiguous and existing parser fallback unavailable or inconsistent」。這 3 列**只在原因文字中記了名稱，沒有保存數值或列號**。 |
| R2 unsupported | 引擎規則（`run_s3_mvp.question_review_setup`）：CA／CL 題只有在 R1 為 Pass 時才確認 R2，不會檢索段落。R1 不完整，所以 R2 不成立。但紀錄沿用了 RAG 題的通用文字「The evidence retrieved so far is insufficient…」，並不是另外查到範圍或日期有問題。 |
| 最終狀態 | 報告組裝器（`s3_report_composer.display_status`）只在 R2 partial 或有授權說明時給 Partially Answered，因此 R1 partial 的客觀題被歸為 Insufficient Evidence，`evidence_status` 為「Evidence Not Found」。 |

觀察（只寫在本文件，不顯示在畫面上）：4 個已驗證項目加總為 19,048＋27,097＋2,441＋8,336＝56,922，等於合計。這表示無法驗證的 3 列很可能是 Accounts receivable, net 的明細列，但**尚未驗證**。

**顯示層修正：**
- Direct Answer 開頭為「Not confirmed」。
- 逐列顯示驗證依據。
- 註明合計是年報原列。
- 另列「Rows the engine could not verify」。
- R1 寫出 3 列無法驗證；R2 寫出依賴 R1 的引擎規則，並說明原紀錄只是通用文字。
- 引擎狀態維持 Evidence insufficient，不修改。

## 2. MDLZ 部分回答（Q_OPI_001）

引擎紀錄本身一致：R2 為 partial，有 1 則授權說明，`open_questions` 記錄了尚未解釋的部分。問題出在先前的示意圖：它把類別「evidence_insufficient」一律翻成「沒有段落被授權」。

**修正：** 有授權說明且狀態為 partial 時，改寫為「說明不完整：上方授權內容只涵蓋一部分；引擎記錄的未解釋部分：…」，內容逐字引用 `open_questions`。

## 3. 客觀題改用財務驗證的說明

- Q_CA_001、Q_CL_001、Q_OCF_003 的 Direct Answer、狀態列和右側面板，都不再使用 RAG 通用文字。
  - 右側面板改為「Financial verification」。
  - 狀態列改為「Financial verification incomplete…」。
- 測試確認這 3 題的回答與缺口說明，都不含「retrieved filing passage」、「No retrieved」或「evidence retrieved so far」。
- 引擎原始的缺口文字仍保留在「Recorded gaps (engine text, unchanged)」，供稽核。

## 4. 全題檢查

**題目範圍：**
- 題庫實際有 17 題。
- 保存結果中有 9 題、共 31 個題目實例：7 份 Cached Demo，加上 M4 SBUX Live。
- 其餘 8 題沒有保存輸出：INV_001、INV_002、AR、OCF_002、CA_002、CL_002、INT、DEBT。這些只用合成資料測試模板，**尚未以真實輸出驗證**。

**檢查規則**（`test_direct_answer.py` 與 [consistency_audit.py](consistency_audit.py)）：
- 每題都有直接回答。
- 顯示的狀態等於引擎的 `display_status`。
- 「Missing」列出的要求 ID 正好等於未 supported 的要求。
- 狀態為 Answered 時沒有缺口。
- 數字與引擎值逐項相同。
- 被拒絕的候選段落，引用紀錄中的拒絕原因代碼，例如 VZ 淨利的「different net income basis」。
- 變動題只使用該題自己的指標。修正前，OPM 會誤用營收 YoY，NPM 會混入營收。

**結果：**
- 引擎層級審查：31 題中有 2 題不一致，都是 VZ Q_CA_001，原因屬於核心（見第 5 節）。
- 其餘 29 題的狀態、要求、授權與缺口互相一致。

## 5. 屬於核心的問題（已記錄，待專案開發者核准，未修改）

| 編號 | 位置 | 問題 | 建議（需核准） |
| --- | --- | --- | --- |
| C1 | `scripts/run_s3_mvp.py` 題目評估 | CA／CL 題在 R1 不完整時，R2 記錄通用 RAG 原因，分類為 evidence_insufficient，但實際上沒有檢索。 | 改記專用原因，例如「Not assessed: depends on R1」。這會改變輸出內容。 |
| C2 | `scripts/s3_components/verified_rows.py`、題目紀錄 | 無法驗證的列只在原因文字中留名稱，沒有列號或數值，無標籤的列無法辨識。 | 在 `structured_rows` 中保存失敗列（status Unverified 加原因）。這會改變輸出結構。 |
| C3 | `scripts/s3_report_composer.py` `display_status`／`evidence_status` | R1 partial 但有已驗證數字的客觀題，被歸為 Insufficient Evidence／Evidence Not Found。 | 讓 R1 partial 也能得到 Partially Answered，或給客觀題專用狀態。這會改變評估結果。 |

在核准之前，畫面上的引擎狀態都維持原樣，只補充說明。

## 6. 測試

- Direct Answer 新增 13 項測試。
- `test_ui_apptest` 原本要求客觀題也顯示 RAG 拒答文字，已改為驗證財務驗證文字。這是第 3 點刻意做的行為變更。
- 完整離線回歸（核心＋app）**492 passed**。調整用字後重跑 app 測試，**152 passed**。
- fingerprint `tree 382dd147be40 ok`；`scripts/`、`src/`、`pyproject.toml` 無差異；ruff 通過。

## 截圖

- 修改前：[before/](before/)
- 修改後：[after/](after/)
- 示意圖：[mockup-approved-in-principle.png](mockup-approved-in-principle.png)
