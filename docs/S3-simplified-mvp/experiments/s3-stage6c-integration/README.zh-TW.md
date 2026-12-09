# Stage 6C - Adapter and Merger regression

狀態為 Partial。Step 2–3 已完成。使用 Stage 6B 封存結果重播 18 個數值案例，保留三家公司 63 筆已核對期間值及 Stage 6A 的 15 筆保護列。以實際 Merger 測試 16 筆必要列，成功回報 Overflow 與未滿足需求，亦確認 Unresolved 遭拒。Adapter 保留原始引用與 context，Python Summary 產出兩期數字及衍生指標。這是既有數值結果的整合回歸，尚未重跑財報擷取。

Starbucks 使用 Stage 6 保存的語意排行。Apple、Walmart 尚未建立語意候選。全部 R2 標為 Not Tested，數值摘要保留缺口。未進行 18 題完整 E2E、Baseline 比較或 Holdout，新增 API 呼叫為 0。逐案例輸出見 [regression.json](regression.json)。

在本目錄以專案 Python 重跑： python stage6c_adapter.py .. regression.json
