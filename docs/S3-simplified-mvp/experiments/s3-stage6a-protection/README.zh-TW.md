# S3 Stage 6A｜Structured Evidence Protection 離線檢查

## Root Cause

Q_INV_001 的 Stage 6 structured_candidates 是空清單，semantic_candidates 又只包含 Paragraph。t0025-r008 雖在 A Baseline，但從未傳到 Merger 的候選清單；流失發生在候選生成與輸入銜接，早於去重及 Top 15 截斷。

## 隔離修正

此實驗重用 Stage 6 排序，針對已有人工作業核對的 Baseline 財務表格建立 Regression Guard；這些列的標記為 Human-verified Baseline Evidence。Merger 先放入這些列，按 Evidence ID 去重，再以原 Cross-Encoder 排名填入語意候選。超出 15 的必要保護列放入 overflow，並標記未滿足；本批六題沒有發生 overflow，超量案例尚未獨立測試。

尚未有任何列取得 Python-verified Evidence 狀態。公司／申報文件欄位、parser 重跑的列名／兩期金額／單位有被檢查，但這不構成獨立核驗原始 iXBRL context、現金流期間起訖、Current／Noncurrent 區塊及單位 scaling。parser 既有 section 延續錯誤仍存在。該清單只應視為人工核對過的暫時保護，不應當成完整結構化財務驗證。

## 六題離線結果

| 題目 | 人工核對數值列保護 | 已知語意代表證據 |
|---|---:|---|
| Q_OCF | 1/1 | p0487 保留 |
| Q_REV | 無可用的已人工核對數值表格保護列 | p0407 保留 |
| Q_OPM | 無可用的已人工核對數值表格保護列 | p0399 保留 |
| Q_INV | 1/1，t0025-r008 恢復 | p0487 仍在候選，不能當作期末存貨原因直接證據 |
| Q_CA | 6/6 | 不適用 |
| Q_CL | 7/7 | 不適用 |

這些結果僅確認上述已核對代表證據是否入選，不等於每題 Requirement、所有必要數值或完整 Regression 已通過。Q_REV 與 Q_OPM 的 Structured Track 尚未補足。沒有新增 LLM 呼叫。Cross-Encoder、Parser、Question Bank、Golden Cases 和 Vector Cache 未修改。

逐筆狀態與檢查見 result.json。仍需實作與驗證獨立 iXBRL context 日期／duration、原表分類、單位與金額對應；核對前不得標 Python-verified，也不得正式整合。
