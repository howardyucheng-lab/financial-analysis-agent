# S3 MVP v1｜獨立覆核請求（給 Codex 或其他覆核者）

覆核對象：分支 `s3/bc53-freeze`，從 `1ad24d0` 到最新的交付提交。實作者是 Claude，過程中沒有獨立覆核。覆核時不需要呼叫 API，全部使用保存的輸出。

## 請檢查

1. **BC-57**（`scripts/s3_reconciliation.py`）
   - 改用 `NetIncomeLoss` 的條件：沒有 `ProfitLoss`、也沒有非控制權益。
   - 只有改用時才寫 `start_concept`，以免改變 KO 的重播結果。
   - 6 項負面測試能否真正防住錯誤。
2. **BC-58**（`scripts/s3_context_expansion.py`、`run_s3_mvp.py`）
   - 觸發清單是否封閉。
   - 停止條件：新章節、新主題、局部字詞、註腳。
   - metadata 有沒有進入任何授權或 Python 判斷。
   - 給模型的說明文字是否中立。
3. **凍結**：`final-e2e/candidate-fingerprint.json` 中 68 個檔案的雜湊，與 `b381786` 的內容是否一致。
4. **Held-out 程序**
   - `held-out-shw-vz/approval.json` 的提交時間，是否早於 SHW、VZ 的帳本紀錄。
   - 預測登記（`6587ce6`）是否早於凍結（`b381786`）。
5. **評分**
   - `approved-scores.json` 的每一條變更，是否都能在 `SCORING-CHANGELOG` 找到。
   - BC-61 計為錯誤授權的理由是否成立。
   - 是否還有其他主張口徑不一致，卻被漏判。
6. **交付文件**
   - 執行 `python docs/S3-simplified-mvp/mvp-v1-deliverables/build.py --check`，確認文件與 JSON 一致。
   - 抽查 02 的原文引用是否和 10-K 原檔相符。
7. **措辭**
   - 01、08、09 有沒有把小樣本的 100% 寫成整體準確率。
   - Held-out 的負面結果有沒有被淡化。

## 回報格式

每項標記為「通過」、「問題（嚴重度）」或「無法判斷」，並附檔案與行號。結果記錄到 `06-HUMAN-REVIEW-RECORD.zh-TW.md` 的「獨立覆核」段落。
