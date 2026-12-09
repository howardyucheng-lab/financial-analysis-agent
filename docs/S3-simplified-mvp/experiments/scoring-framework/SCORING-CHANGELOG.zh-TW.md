# S3 評分修改紀錄

原始評分檔保留不改：`baseline-rescore.json`（ddeed15d、ac22c780）與 `final-scores.json`（bb9bd377，AI-assisted）。核准後的結果另存為 [approved-scores.json](approved-scores.json)，由 [apply_approval.py](apply_approval.py) 產生。E2E 的原始輸出在 `final-e2e/` 下，沒有改動。

## 2026-12-09｜專案開發者核准

**核准原文摘要**：A、B 原則同意，VZ 依要求調整；C 同意；D1 選甲；MDLZ Q_OPI_001 維持 △；VZ Q_NET_001 改為 ✗。

| 項目 | 原評分 | 核准後 | 決定者 |
| --- | --- | --- | --- |
| VZ Q_NET_001 題目層 | △ | **✗**：有生成回答，但會計口徑錯誤，不算有效的部分回答 | 專案開發者 |
| VZ Q_NET_001 主張 1 | Entailment 1/1；未評口徑 | 句子事實有支持；**題目要求的口徑沒有支持**；口徑不一致 | 依專案開發者要求，由 Claude 重新核對 |
| 錯誤授權（Held-out） | 0 | **1** | Claude 依定義判定，理由見下方 |
| MDLZ Q_OPI_001 | △ | △（維持） | 專案開發者 |
| Held-out 有效覆蓋 | 1/4 | **0/4**；另記「生成回答但口徑錯誤」1 題 | 專案開發者 |
| Development 覆蓋 | 5/5 | 5/5，分列為完整 3/5、部分 2/5 | 專案開發者 |
| 數值 Benchmark | 54 相符／4 無法取得 | 分列四項：已取得數值正確率 54/54、判準數值取得率 54/58、未取得 4/58、錯誤數值 0 | 專案開發者 |
| SHW 部門範圍測試 | — | 列為限制，不增加測試公司 | 專案開發者（D1 甲） |

## 錯誤授權的判定理由

方法論對錯誤授權的定義是：「把判準標為 Reject 的段落當作支持，或把局部範圍寫成全公司」。核心在於：授權步驟接受了財務範圍與題目要求不符的證據。方法論的 Claim Faithfulness 也把「期間、口徑、層級」都列為範圍的一部分。

VZ 的證據鏈如下：
- R1 的口徑：已驗證為「net income attributable to parent」（`us-gaap:NetIncomeLoss`）。
- Sol 判定的口徑：`consolidated_net_income`，含非控制權益。
- Python 的授權結果：`role=direct`、`reason=explicit_consolidated`。Python 只檢查「合併或局部」，沒有比對口徑。

授權步驟因此把另一個口徑的段落，當作這題的直接支持。所以計為 1 次錯誤授權，不因為原文沒有被判準標為 Reject 就排除。

**一致性檢查**：用同一個解讀重新核對三個版本的全部 16 條主張，只有這一條口徑不一致。`ddeed15d`、`ac22c780` 與最終版 Development 的錯誤授權仍然都是 0。

**方法論**：這次只是釐清定義（v1.1：會計口徑屬於財務範圍的一部分），沒有新增或放寬規則，並已依新的解讀重評全部版本。

## 新增的評分欄位

為了不把 Citation Validity 等同於 Citation Entailment，每條主張分開記錄以下各項：
- `citation_validity`：ID 能不能對應到真實來源。
- `citation_entailment_sentence`：原文是否支持主張中的句子事實。
- `citation_entailment_required_basis`：是否在題目要求的財務口徑上支持。
- `accounting_basis_alignment`：主張的口徑和題目要求是否一致。
- `atomic_support_on_required_basis`：在要求口徑上獲得支持的原子主張數。
