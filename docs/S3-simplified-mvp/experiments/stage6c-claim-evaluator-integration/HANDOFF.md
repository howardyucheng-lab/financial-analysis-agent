# HANDOFF

- evaluator.py 是 isolated indexed_classification 擴充版；原有段落欄位與 Requirement 評估和 claims 在同一次模型呼叫內產生。
- live_shadow.py 對四份固定輸入逐一執行 A/B。四個 case JSON 含完整原文、finanical context、raw 回應、索引對照、schema／來源檢查及 usage。
- 既有 claim_guard.py 是本次實際使用的 Validator 快照。來源期間目前由測試輸入提供，尚非獨立來源驗證；不可移除此限制。
- fictional_direct 僅是模擬直接原因，實際財報仍缺已核對的直接期末存貨原因作 positive case。
- 重跑需專案 Python、必要的 .env 模型設定及成本；A/B 各一呼叫，這次合計 10,222 tokens。不要覆寫既有 JSON，先複製到新資料夾。

下一步先修資料契約，不更改 Retrieval，再以固定 p0443、p0487、p0648 和另一公司真實來源核對 claim 子關係、日期 unknown、字面 quote、科目及 Python verified facts。通過後才做 Registry／18 題。
