# 淨利率題使用新的要求文字（BC-88，步驟 2）

日期：2026-12-27。分支：`feature/v1.2-layer1-statement-fallback`（只在本機）。依據：[方案](../v1.2-net-margin-attribution/PLAN.zh-TW.md)第 3 節的步驟 2，以及[付費驗證](../v1.2-net-margin-attribution/RESULTS.zh-TW.md)。

這個步驟沒有付費呼叫、下載、推送或部署，也沒有讀取最終 held-out 的 9 家公司。

## 1. 結論

- 打開 `S3_SECOND_REVIEW=on` 時，淨利率題會改問「管理階層有沒有直接說明**淨利率**為什麼改變」。預設關閉，關閉時和以前完全相同。
- 用 Starbucks 出錯的那次執行重播完整流程，**錯誤的句子不再出現**，原本格式的報告和四類報告都一樣。
- 其他 10 題的紀錄和付費執行相同。
- 這是離線重播，**還沒有用新文字做過完整的付費執行**。

## 2. 改了什麼

只改 `scripts/run_s3_mvp.py`：開關打開時，換掉淨利率題（`Q_NPM_001`）第二項要求（R2）的文字。

| | 文字 |
|---|---|
| 原本（題庫，沒有修改） | Identify evidence that specifically addresses net margin **or its calculation inputs**; operating margin evidence alone is insufficient. |
| 新的 | Identify management explanation that **directly addresses why net margin changed**. A passage that only reports or explains net income, revenue or operating margin addresses a related measure and is insufficient. |

新文字和付費驗證用的完全相同，有測試確認。提示詞、模型、輸出格式、檢索和授權規則都沒有改。

## 3. 重播完整流程（[replay.json](replay.json)）

模型的回答都來自保存的付費紀錄。淨利率題第一次審查的輸入，和付費驗證當時的輸入逐字相同。

| 情境 | 次數 | 結果 |
|---|---|---|
| 新文字，11 題完整執行 | 4（3 次流程圖、1 次命令列） | 沒有說明通過，不要求最後回答；報告寫「證據不足」；其他 10 題不變 |
| 強制送到第二個模型審查 | 3 | Sol 拒絕所有段落，錯誤的句子沒有出現 |
| 自編的淨利率說明 | 6 | 6 次都通過：D 句「有說明」3 次，E 句「部分說明」3 次 |

四類報告仍會列出營業利益率和營收的說明，但歸在「相關數字的說明」。

## 4. 驗收

| 檢查 | 結果 |
|---|---|
| 開關關閉，或設成 `on` 以外的值 | 要求文字和題庫相同 |
| 開關打開 | 全部題目中，只有淨利率題的一段文字改變 |
| 完整測試 | 770 項全部通過：先前的 759 項結果不變（其中 1 項因為要求文字改變而換了名稱），新增 11 項 |

核心版本 `af90c736`（76 個檔案，只改 `scripts/run_s3_mvp.py`），前一版 `8e00c622`；介面版本 `40d185418d2b`。

## 5. 限制

1. 自編句子的最後回答也是虛構的，只用來確認流程走得通。**沒有真實財報的正面例子**。
2. 新文字更嚴格，淨利率題會更常回答「證據不足」。這是預期的結果：沒有直接說明時，不應該寫成有。
3. 開關關閉時仍使用舊文字，所以錯誤仍可能發生。雲端版本也沒有改變。
4. 重播只有 Starbucks 一家公司；付費驗證另外用了 BALL 和 Mondelez 的段落。

## 6. 回復方式

關閉 `S3_SECOND_REVIEW`，或還原這次修改（前一版的紀錄在 `v1.2-net-margin-report/`）。
