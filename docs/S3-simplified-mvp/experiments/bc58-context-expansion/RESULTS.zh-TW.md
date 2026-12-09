# S3｜BC-58 因果引言後的條件式鄰段擴充（MDLZ Q_OPI_001）

2026-12-09。由 Claude 實作並自我檢查，未經獨立覆核。全程離線，API 0 次。新增 `scripts/s3_context_expansion.py`，修改 `scripts/run_s3_mvp.py` 的檢索結果與 Mini、Sol 的輸入。**尚未凍結**；比較基準是 `ac22c780…`。

## 問題

MDLZ p0347 以「due to the following:」結尾，後面接營業利益橋接表，原因寫在表後的 p0349–351。這幾段沒有重複寫出「operating income」，所以只有 p0350 以第 15 名進入候選。

## 規則

- **觸發**：Top 15 中某段以封閉清單內的因果引言結尾（due to／driven by／as a result of／attributable to／resulting from／reflecting the following:），**而且**該段含有增減字詞。
- **擴充**：依原始文件順序，在**同一 section_path** 內取其後最多 3 段，附加在 Top 15 之後。
  - 註腳（以「(1)」開頭）略過，不計入 3 段。
  - 遇到新章節、新主題標題（「Income Taxes - 」這類）、或開頭 60 個字元內出現局部範圍字詞，就停止。
  - 已經在候選中的段落不重複加入，但仍計入 3 段。
- **Metadata**：擴充段落保留 passage_id、section_path、原始來源，另加 `retrieval_method=context_expansion`、`trigger_passage_id`、`relationship=follows_causal_lead_in`、`document_order`。題目紀錄另存 `context_expansion` 稽核清單，記錄加入的段落與停止原因。
- **給 Mini 與 Sol 的說明**：擴充段落附一句 context，說明它接在第幾段引言之後，並明示「只能依本段文字判斷，這個位置不代表它解釋什麼」。
- **授權**：metadata 不參與範圍授權，擴充段落仍經過現行 `authorization_role` 與所有 Python 檢查。沒有觸發時，候選與模型輸入和 `ac22c780…` 完全相同。

## 測試

新增 `tests/test_s3_context_expansion_bc58.py`，共 12 項，涵蓋 8 項對抗情境：

| 情境 | 預期 | 結果 |
| --- | --- | --- |
| 同章節的後續原因 | 加入，並帶 metadata | 通過 |
| 遇到新章節 | 停止 | 通過 |
| 遇到不同財務主題 | 停止 | 通過 |
| 遇到局部財務範圍 | 停止 | 通過 |
| 註腳 | 略過，不計入 | 通過 |
| 沒有因果引言（3 種） | 不啟用 | 通過 |
| 已在候選中 | 不重複 | 通過 |
| 只有背景相關性 | metadata 不改變範圍授權結果 | 通過 |

另外驗證最多 3 段的上限，以及 MDLZ 真實資料：p0347 觸發後加入 p0349、p0351，p0350 原本就在候選中。

## 離線驗收（Retrieval 層）

用 6 家保存的 Top 15 和全文段落重新計算，明細見 [replay.json](replay.json)：

| 公司／題目 | 擴充前 | 擴充後新增 |
| --- | --- | --- |
| MDLZ Q_OPI_001 | p0347 第 1、p0350 第 15，**p0349、p0351 不在候選中** | **p0349、p0351** |
| MDLZ Q_OPM_001、Q_NPM_001、Q_REV_001 | 含 p0347 | p0349、p0351 |
| MDLZ Q_NET_001 | 含 p0347 | p0349、p0350、p0351 |
| UNP、ORCL、SBUX、PEP、KO 所有題目 | — | **無**（重播測試資料不受影響） |

**Retrieval 驗收通過**：p0349–351 都進入 MDLZ Q_OPI_001 的候選證據集合。

**尚未驗收**：Evidence Assessment 與 Final Answer 兩層要在凍結後執行 E2E 才能確認。如果檢索成功、Sol 仍然拒絕，就記錄根因，不放寬授權規則。另外，MDLZ 其他 4 題也會收到這 3 段，需確認模型不會把營業利益的原因套用到淨利或淨利率；這也是 E2E 的檢查重點。

## 完整回歸

**246/246 通過**，0 失敗、0 略過，見 [pytest XML](regression.xml)。包含 BC-57 與 BC-58，SBUX、PEP、KO 重播測試資料都不需要重錄。
