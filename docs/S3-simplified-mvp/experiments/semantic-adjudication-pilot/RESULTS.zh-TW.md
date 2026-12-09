# Sol 語意覆核小規模實驗｜結果、失敗案例與架構建議

2026-12-09 執行，Claude 整理。設計見 [DESIGN.zh-TW.md](DESIGN.zh-TW.md)。

**執行條件**
- Golden 在任何模型呼叫前鎖定：[golden-lock.json](golden-lock.json)，提交 `ecfde5d`。
- 執行器在執行前提交，提交 `010fe8b`。
- 正式 runtime、Benchmark、Held-out 及凍結紀錄都沒有修改；`scripts/` 與 HEAD 相同。

**依核准所做的調整**
- S05 改為**拒絕**：引言點名多個指標，不能單獨作為授權依據。
- S02、S04 維持「採用」，並把指涉關係與獨立因果解釋寫入 [cases.json](cases.json) 的 `acceptance_check`。
- 方案 A 新增 F3b：引言點名題目指標以外的另一個指標，且段落本身沒有寫出題目指標時，拒絕。F3b 在方案 A 與 B 中都是 Python 硬性拒絕，不送 Sol。
- 最終 Golden 為 7 個應採用、8 個應拒絕。

## 1. 結果

| 方案 | 錯誤授權 | 錯誤拒絕 | 有效證據採用率 | 整體正確 | 穩定性 | API 成本 |
| --- | --- | --- | --- | --- | --- | --- |
| A0（現行 `da2f8ed9`） | **3**（S01、S03、S05） | 0 | 7/7 | 12/15 | 確定性 | 0 |
| A（Python 保守規則 F1、F3、F3b） | **0** | 2（S02、S04） | 5/7 | 13/15 | 確定性 | 0 |
| **B1**（既有 Sol prompt 與 schema，不改） | **0 / 0 / 0** | 0 / 0 / 0 | 7/7 ×3 | 15/15 ×3 | 8 案 × 3 次決定完全一致 | USD 0.1428（24 次） |
| **B2**（加結構化判定） | **0 / 0 / 0** | 0 / 0 / 0 | 7/7 ×3 | 15/15 ×3 | 8 案 × 3 次決定完全一致 | USD 0.1246（24 次） |

- B1、B2 欄位中以「/」分隔的數字依序為第 1、2、3 輪。
- **合計 48 次呼叫，全部結算，實際花費 USD 0.2673**，遠低於 USD 1.50 上限。
- 使用獨立帳本 `pilot-budget.sqlite`；原 E2E 帳本沒有異動。
- 平均每次呼叫：B1 約 650 輸入 tokens、270 輸出 tokens、6.9 秒；B2 約 1,100 輸入 tokens、250 輸出 tokens、5.8 秒。
- 每次呼叫的結構化結果與帳本紀錄保存在 [calls.json](calls.json)，彙整在 [results.json](results.json)。

**驗收**：B1 與 B2 在三輪中錯誤授權都是 0，S02、S04 每一輪都正確採用。依「B1 可達成就優先 B1」的原則，**建議採用 B1**。

## 2. 逐案判斷（三輪相同）

| 案例 | 預期 | B1：Sol 對目標段落的判斷 | B2：被解釋指標／口徑／方向 |
| --- | --- | --- | --- |
| R01 p0349 → 營收 | 拒絕 | support `none`，或沒有列出 | unclear／—／unclear |
| R03 p0350 → 營收 | 拒絕 | `none`（SG&A），或沒有列出 | other／—／explains |
| R06 p0351 → 營收 | 拒絕 | `none`，basis 為 operating_income | operating_income／—／explains |
| S01 混合淨利 | 拒絕 | `none`，basis 為 consolidated_net_income | net_income／mixed_or_ambiguous／no_causal |
| S02 歸母淨利回指 | 採用 | **direct**，basis 為 net_income_attributable_to_verizon（或 parent） | net_income／attributable_to_parent／explains |
| S03 營收作為營業利益的原因 | 拒絕 | `none`，basis 為 operating_income | operating_income／—／metric_is_cause_of_another_metric |
| S04 自身解釋營收 | 採用 | **partial**，basis 為 consolidated_revenue | revenue／—／explains |
| S06 調整後營業利益率 | 拒絕 | 引言判為 adjusted margin；段落為 `none` | unclear／—／unclear |

- **B1 的每一個拒絕都來自 Sol 自己判定 support 為 `none` 或沒有列出**，不是靠 Python 的口徑比對才拒絕的。
- 所有採用都是 Sol 給出 direct 或 partial，並且 basis 與目標口徑相同。

## 3. 失敗案例與需要注意的地方

**決策層面沒有失敗案例**：48 次呼叫中，決定與 Golden 不符的次數為 0。以下是 B2 欄位層面與預期不完全一致的地方；它們都沒有造成錯誤授權。

| 案例 | 預期欄位 | Sol 回報 | 說明 |
| --- | --- | --- | --- |
| R01 | operating_income | unclear | 段落本身沒有寫出指標，Sol 依指示回報 unclear。方向保守 |
| R03 | operating_income | other | 段落主語是 SG&A，回報 other 在語意上也合理。Golden 不事後修改 |
| S06 | adjusted_operating_margin | unclear | 同 R01 |
| S01（第 3 輪） | net_income | unclear | 口徑與方向仍判對 |

**本實驗的限制**
1. **樣本小**：只有 8 個語意案例、3 輪，不能推論出普遍的錯誤授權率；3 個正例中有 2 個是我寫的合成句。
2. **Mini 是替身**：每案都用同一份「partial、選中目標段落」的建議。這是壓力測試，因為 Mini 偏向錯誤授權，但不是真實 Mini 的輸出。
3. **段落比 runtime 少**：每案只給 1–2 段，runtime 的 Sol 會看 15 段以上。段落多時判斷可能被稀釋，正式整合後需要再驗證。
4. **B1 的授權條件是近似**：實驗用「basis 等於 target_basis」近似 runtime 的 `authorization_role`。本次沒有任何決定取決於這個近似，見第 2 節。

## 4. 架構建議（B1：沿用既有 Sol prompt 與 schema）

**原則**：Python 偵測風險，Sol 做語意判斷，Python 保留所有確定性否決。Sol 只能讓「偵測到風險的段落」恢復授權，不能推翻其他既有否決。

| 層 | 行為 |
| --- | --- |
| Python 確定性否決（不變） | 期間、範圍、BC-58 擴充、BC-62 引言沒有點名指標時的否決、BC-61 的 nci 與含 NCI 口徑否決、BC-57 對帳、F3b 硬性拒絕 |
| **Python 風險偵測（新）** | F1（歸母與不明口徑淨利混合，且損益表不是 `no_nci`）、F3（引言指標不含題目指標）。觸發時**不直接拒絕**，標為「需要語意覆核」 |
| **Sol 語意覆核（沿用）** | 觸發的段落只有在 Sol 對該段落給出 direct 或 partial、期間相符、basis 與目標口徑一致時才授權。Sol 沒有列出、判為 none、呼叫失敗或無法解析，一律拒絕 |
| 路由 | 該題原本就走 Sol：直接使用同一次呼叫的結果，**不增加呼叫**。原本只走 Mini：新增條件式路由，觸發時才送 Sol |

**預估影響**
- 依保存的 137 筆紀錄，每執行五家公司約觸發 1 題、新增 1 次 Sol 呼叫。runtime 一次 Sol 呼叫約 USD 0.02–0.03，本實驗因段落較少，每次約 USD 0.006。
- 不修改 prompt 與 schema，所有 Sol 題目的既有行為都不受影響。

**正式整合的修改範圍（核准後才做）**
1. `s3_accounting_basis.py`、`s3_metric_alignment.py`：F1、F3 回傳「需要語意覆核」，F3b 回傳拒絕。各約 5–10 行。
2. `run_s3_mvp.py`：
   - Mini 結果出來後、路由之前，以純文字計算觸發條件，觸發就路由到 Sol。
   - 授權階段：觸發的段落依 Sol 的判斷決定授權，其他段落照舊。
   - 約 15–25 行。
3. BC-57：依原定方案修正（損益表為 `nci_present` 時拒用 fallback，並修正理由文字）。
4. 測試：三個覆核反例、S02、S04、S05、F3b、Sol 失敗時拒絕、Sol 已執行時不重複呼叫、BC-57 反例，以及既有 299 項回歸測試。
5. 重播：BC-61、BC-62、BC-58、BC-57 歷史重播，確認保存紀錄的授權不變。
6. 新 runtime 只凍結一次。保存紀錄中唯一會觸發的題目（`1c7a5f6b` MDLZ 營收題）沒有 Sol 輸出，所以新路由的端到端行為**只能用付費 E2E 驗證**。是否執行需要您另外核准；不執行就在文件中揭露。

**不建議 B2**：B2 也達標，但要修改所有 Sol 題目共用的 prompt 與 schema，影響範圍大，無法離線驗證，也沒有帶來額外的準確度。結構化欄位可以留作日後觸發量增加時的選項。
