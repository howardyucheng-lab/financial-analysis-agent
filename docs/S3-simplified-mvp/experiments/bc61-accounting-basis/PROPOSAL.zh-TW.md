# BC-61｜會計口徑授權：診斷與最小修正方案（待核准，尚未實作）

2026-12-09。專案開發者不接受將 Exit Criteria 第 5 條視為已處理，並把 BC-61 列為 MVP 凍結前最後一項必要修正。本文件只包含診斷、方案、測試設計與成本，**尚未修改任何 runtime 檔案**。`bb9bd377`、`fc53e57`、`f44d734` 及所有原始 Benchmark 與核准評分都保留不動。

重現方式：`python docs/S3-simplified-mvp/experiments/bc61-accounting-basis/diagnose.py` 產生 [diagnosis.json](diagnosis.json)，全程離線、不呼叫 API。

## 1. 診斷：各層有沒有可比對的會計口徑資訊

| 層 | 現有資訊 | 能否用來比對 |
| --- | --- | --- |
| **R1** | `financial_metrics[].accounting_basis` = `"consolidated statement; net income attributable to parent"`（`s3_r1_mapping.py:48`）。淨利題與淨利率題一律使用歸母淨利（`NetIncomeLoss`）。 | **能**。這是由 Python 決定的固定值，可作為題目要求的口徑。 |
| **Mini** | `links[].source_basis`，19 筆紀錄中幾乎都是 `"unknown"` | 不能 |
| **Sol** | `target_basis` 與 `claims[].basis` 是模型自由填寫的文字 | **不能**。Sol 沒有收到 R1 的口徑，只能自行猜測。MDLZ、SBUX 是歸母淨利，Sol 卻多次把 `target_basis` 填成 `consolidated_net_income`，所以不能拿它來判斷口徑是否一致。 |
| **runtime 對 Sol 結果的處理** | `run_s3_mvp.py:462` 只保留 `period_matches` 為真的 claim，**沒有比對 `basis` 與 `target_basis`** | — |
| **Python 授權** | `s3_scope.authorization_role` 只判斷「合併或局部範圍」（segment、地區、子集合）。VZ p0263 寫有「Consolidated Net Income」，於是以 `explicit_consolidated` 授權為 direct。 | **沒有口徑維度** |
| **原始財報** | 損益表（R1 已定位的 `statement_matches.income`）同時列出 `ProfitLoss`、NCI 與 `NetIncomeLoss` 的當期值 | **能**。可以客觀判斷兩種口徑是否不同。 |

**各公司損益表的當期值**（百萬美元，取自已保存的財報）

| 公司 | ProfitLoss（含 NCI） | NCI | NetIncomeLoss（歸母） | 兩種口徑 |
| --- | --- | --- | --- | --- |
| VZ | 17,608 | 434 | 17,174 | **不同** |
| MDLZ | 2,466 | 15 | 2,451 | 不同 |
| PEP | 8,295 | 55 | 8,240 | 不同 |
| KO | 13,137 | 30 | 13,107 | 不同 |
| SBUX | 1,856.7 | 0.3 | 1,856.4 | 不同 |
| UNP | — | — | 7,138 | 相同（沒有 NCI） |
| ORCL | — | — | 12,443 | 相同（沒有 NCI） |
| SHW | 損益表未定位（BC-59） | | | 無法判斷 |

**既有輸出的影響範圍**：所有保存的紀錄中共有 19 筆淨利題與淨利率題，只有 **1 筆**（VZ）進入 Python 授權。其餘都在 Sol 或更早的階段就已經不作答，所以修正後重播，預期只有 VZ 的結果會改變。

**根因**：題目要求的口徑（R1）沒有傳到授權步驟，授權規則本身也沒有口徑這個維度。只要引文寫出「consolidated」，就會被視為範圍相符。

## 2. 最小修正方案

**原則**：
- 不新增 LLM 呼叫，也不修改 Mini、Sol 的 prompt 或 schema。
- 不重構授權架構，`authorization_role` 的簽名與行為保持不變。
- 不針對 VZ 寫死任何規則。
- 只在原有範圍授權之後，多加一道 Python 口徑檢查，而且只會把授權降為拒絕，不會讓原本被拒絕的證據變成授權。

**觸發條件**：當題目的 R1 指標 `accounting_basis` 含有「net income attributable to parent」時才檢查，也就是只影響 Q_NET_001 與 Q_NPM_001。其他題目完全不受影響。

**新增的元件**

1. `scripts/s3_accounting_basis.py`（新檔，約 60 行），包含兩個函式：
   - **`income_statement_basis(html, statement_matches, current)`**：讀取 R1 已定位的損益表，取出當期的 `ProfitLoss`、NCI 與 `NetIncomeLoss`，回傳以下其中一種：
     - `nci_present`：兩種口徑的值不同。
     - `no_nci`：沒有 `ProfitLoss`，也沒有 NCI 事實；或兩者數值相同。
     - `unknown`：找不到損益表，或資料不完整。
   - **`net_income_basis_decision(quote, section_path, statement_basis)`**：先判斷引文提到的是哪一種淨利口徑。引文本身沒有限定詞時，才參考最深一層的章節標題：
     - **歸母**：`net (income|earnings|loss) attributable to <非 noncontrolling 的名稱>`，或 `attributable to common shareholders/stockholders`。
     - **含 NCI**：`consolidated net income/earnings`、`net income including noncontrolling interest(s)`。
     - **僅 NCI**：`attributable to noncontrolling interest(s)`。
     - **未限定**：只寫了 `net income/earnings/loss`。
     - **未提及**：引文沒有提到任何淨利指標，這道檢查不處理。

2. **判定表**

| 損益表狀態 | 引文口徑 | 結果 |
| --- | --- | --- |
| `no_nci` | 任何 | 維持原授權，因為兩種口徑相等 |
| `nci_present` 或 `unknown` | 歸母 | 維持原授權 |
| `nci_present` 或 `unknown` | 含 NCI、僅 NCI | **拒絕**，原因 `different_accounting_basis` |
| `nci_present` 或 `unknown` | 同時出現歸母與含 NCI | **拒絕**，原因 `unconfirmed_accounting_basis` |
| `nci_present` 或 `unknown` | 未限定 | **見決策點 D-a** |
| 任何 | 未提及 | 這道檢查不處理，維持原有規則 |

3. **`run_s3_mvp.py` 的修改**（約 10 行）：
   - 在公司設定階段（第 713 行附近，和 `cash_flow_reconciliation` 同一位置）計算 `company["income_statement_basis"]`。
   - 在 `question_authorization` 呼叫 `authorization_role` 之後套用判定，並在 `scope_review` 記錄 `accounting_basis_check`。
   - 證據被拒絕時沿用現有流程：沒有證據就輸出 `unresolved`，Final Answer 不會引用。

**不採用的方案**

| 方案 | 不採用的原因 |
| --- | --- |
| 把 R1 口徑傳給 Sol，由 Sol 判斷 | 修改 LLM 輸入，結果不確定，需要付費 E2E 才能驗證，也沒有 Python 的硬性防線 |
| 比對 Sol 的 `basis` 與 `target_basis` | 兩者是 Sol 自由填寫的文字，而且 Sol 不知道 R1 的口徑（見診斷） |
| 依 NCI 金額大小決定是否放行（例如 SBUX 只有 0.3M） | 「NCI 很小所以可以忽略」屬於未經驗證的財務推論 |
| 允許授權為 partial，並附上口徑差異說明 | 是否揭露口徑差異要靠 Final 模型的措辭，無法用 Python 保證。也和人工判定「不能視為有效的部分回答」不一致 |

## 3. 需要專案開發者決定的兩點

**D-a：損益表有 NCI，但引文只寫「net income」時怎麼處理？**
- **甲（建議）**：拒絕，原因 `unconfirmed_accounting_basis`。這和「引用品質及財務歸因正確性優先於覆蓋率」一致。代價是 MDLZ、PEP、KO、SBUX、VZ 的淨利題，必須有明確寫出「attributable to」的引文或章節標題才能回答。依目前保存的輸出，這些淨利題原本就都不作答，所以既有 Benchmark 的覆蓋率不會下降。
- **乙**：維持原授權。理由是 MD&A 的「net income」通常指歸母淨利，但這是推論。

**D-b：修正後 VZ Q_NET_001 怎麼評分（標記為 Regression Case）？**

凍結的 Held-out 判準把 p0263 標為 **Partial**，理由欄已註明「含 NCI，不是歸母數字」。人工核准時改評為 ✗，理由是「不能視為有效的部分回答」。修正後系統會拒絕 p0263，VZ Q_NET_001 不作答。
- **建議**：依人工核准的口徑規則，把這次不作答評為正確拒答（N/A 或「正確拒答」）。凍結的判準不修改，但在評分紀錄中說明兩者不一致，以及採用哪一方。原始 Held-out 結果（✗、錯誤授權 1 次）保留，不重新宣稱為 Held-out 成果。

## 4. 測試案例（全部離線）

新增 `tests/test_s3_accounting_basis_bc61.py`。損益表使用保存財報的實際表格，或最小的合成 iXBRL 片段。

**正向（必須維持授權）**
- P1：UNP 沒有 NCI，引文寫「consolidated net income increased…」，維持 direct。
- P2：MDLZ 損益表，引文寫「Net earnings attributable to Mondelēz International decreased…」，維持授權。
- P3：VZ 損益表，引文寫「Net income attributable to Verizon decreased…」，維持授權。
- P4：VZ 損益表，Q_REV_001 的引文寫有「consolidated net income」，不觸發檢查，因為 R1 不是淨利題。
- P5：NCI 值與 ProfitLoss 相同（NCI = 0），引文寫「consolidated net income」，維持授權。
- P6：引文沒有提到淨利指標，這道檢查不處理。

**反向（必須拒絕）**
- N1：VZ 實際的 p0263 引文加上 VZ 實際的損益表，拒絕，原因 `different_accounting_basis`。
- N2：引文寫「Net income including noncontrolling interests increased…」，拒絕。
- N3：引文寫「Net income attributable to noncontrolling interests increased…」，拒絕。
- N4：用 PEP 損益表搭配小寫的「consolidated net income」，拒絕，以確認規則不是只針對 VZ。
- N5：檢查只會降級：原本被 `authorization_role` 拒絕的證據，不會因口徑相符而變成授權。

**口徑不明**
- A1：損益表有 NCI，引文只寫「Net income decreased…」，依 D-a 判定。
- A2：引文同時出現 consolidated 與 attributable to，拒絕，原因 `unconfirmed_accounting_basis`。
- A3：找不到損益表（SHW 型態）、狀態為 `unknown`，含 NCI 的引文拒絕，歸母引文維持授權。
- A4：引文沒有限定詞，但最深一層章節標題是「Net Earnings Attributable to …」，以章節標題判定為歸母，維持授權。
- A5：期間錯誤：只有前期有 ProfitLoss，當期沒有，判為 `no_nci` 或 `unknown`，不得誤用前期資料。

**重播與回歸**
- R1：把保存的 19 筆淨利題與淨利率題紀錄重新跑新的授權步驟，只有 VZ 的結果可以改變，其餘 18 筆逐欄位相同。
- R2：五家 E2E 保存的所有題目重新跑授權步驟，非淨利題的 `scope_authorization` 逐筆相同。
- R3：完整 pytest，現有 246 項加上新增測試，全部通過。

## 5. 成本與時程

| 項目 | 預估 |
| --- | --- |
| 實作、測試與離線重播 | 不需要 API 費用 |
| 新 runtime 凍結 | fingerprint 會改變，需要專案開發者核准凍結 |
| 付費 E2E（建議） | 在新 runtime 上重跑五家公司，約 **USD 0.15**，上限建議 USD 0.30。帳本目前約 USD 0.86 / 2.00。VZ 標記為 Regression Case |
| 付費 E2E（最低） | 只重跑 VZ，約 USD 0.03。但 Development 三家就無法在最終 runtime 上驗證 |

授權步驟位在 LLM 之後，而且是決定性的，所以 R1、R2 重播就能證明規則的行為。付費 E2E 用來確認新 runtime 從頭到尾都能正常執行，並滿足 Exit Criteria 第 7 條「在最終版本上重跑」。

## 6. 範圍外

依指示，BC-58 剩餘限制、BC-59、BC-60 本輪都不修正。也不合併 main、不建立 Tag。
