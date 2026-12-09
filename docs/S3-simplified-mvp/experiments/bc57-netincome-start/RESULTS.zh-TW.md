# S3｜BC-57 現金流調節起點的 NetIncomeLoss 備援（UNP Q_OCF_003）

2026-12-09。由 Claude 實作並自我檢查，未經獨立覆核。全程離線，API 0 次。修改的 runtime 檔案只有 `scripts/s3_reconciliation.py`，**尚未凍結**；比較基準是 `ac22c780…`。

## 規則

- 現金流量表調節的起點列，優先使用 `us-gaap:ProfitLoss`。
- 只有整張現金流量表都沒有 `ProfitLoss`、**也沒有任何非控制權益（NoncontrollingInterest）的事實**時，才改用 `us-gaap:NetIncomeLoss`。如果出現非控制權益，就拒絕改用，回報 data_unavailable。
- 原有檢查全部保留：起點列與終點列都必須唯一、年度期間、USD、錨點、呈現符號，以及調節加總必須剛好等於營業現金流。
- 改用 `NetIncomeLoss` 時，輸出加上 `start_concept`，記錄預期 Concept、實際使用的 Concept 和改用原因。沒有改用時，輸出與 `ac22c780…` 完全相同。這樣 KO 等既有的重播測試資料不需要重錄。

## 驗收

| 公司 | 修正前 | 修正後 |
| --- | --- | --- |
| **UNP** | 找不到起點列 | **verified：10 列，淨利 7,138M → 營業現金流 9,290M，殘差 0**，每列都有原表錨點 |
| KO | verified，11 列，殘差 0 | 相同 |
| MDLZ、SBUX、PEP | 第 N 列呈現值不明確 | 相同 |
| ORCL | 找不到起點列 | 仍是 data_unavailable，改在第 9 列因呈現值不明確而停止（列為 Known Limitation） |

明細見 [replay.json](replay.json)，重播程式見 [replay.py](replay.py)。修正前的版本取自 Git HEAD 的 `s3_reconciliation.py`。

## 測試

新增 `tests/test_s3_reconciliation_bc57.py`，共 6 項：
- UNP 正例：10 列、數值、殘差 0、錨點與證據 ID 不重複、`start_concept` 紀錄。
- `ProfitLoss` 優先。
- 有非控制權益時拒絕改用。
- 起點列重複時拒絕。
- 期間錯誤時拒絕。
- 殘差不為 0 時拒絕。

與調節相關的既有測試 45 項全部通過，包括 SBUX、PEP、KO 的重播。完整回歸會在 MDLZ 修正完成後統一執行。

## 限制

- 只用到 UNP 這一個正例；SHW、VZ 屬於 Held-out，沒有拿來開發。
- 其他公司的「呈現值不明確」是另一類問題，不在本次範圍內。
