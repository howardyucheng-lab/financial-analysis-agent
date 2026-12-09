# BC-32 Q_CA_001 Root Cause 診斷結果

## 診斷結論

**根因仍為 undetermined。** 原始失敗回應沒有保存 finish_reason、status、incomplete_details，因此無法事後確認當次 API 是否因 Token 上限、Schema 或其他原因停止。不能把推測升級成確認原因。

## 已確認

- 原批次輸入 15 個 passage IDs，Structured Output 可解析，但只回傳 4 個 classifications。Prompt 有要求每個 ID 分類，Schema 也未對清單設 max_length。
- 原回應用量為 450 output tokens，低於 max output tokens 1,800。原始 finish metadata 未保存。
- 使用同一份保存的 15 段、同一份合併分類與 Requirement Prompt、同一 Schema 及 1,800 輸出上限，重複執行三次。三次均完整回傳 15/15 IDs，無重複、無 parse error，finish_reason 都是 stop。
- 三次輸出 tokens 為 1,187、1,154、1,161，延遲為 8.420、7.151、7.402 秒。

## 分類

- token_limit：未確認。原回應只有 450 output tokens，三次重現均低於 1,800 並正常 stop。
- schema_constraint：未確認。Schema 使用可變長度 passages list，重現皆成功完整解析。
- instruction_omission：不是 Prompt 缺少「分類每個 passage ID」要求。模型是否在原次未遵循要求，可能性仍在，但因缺少原始 metadata，不能確認。
- 最終根因：undetermined。這次重現未再出現漏段，顯示原問題在目前相同設定下未必穩定重現。

## 後續診斷紀錄

批次程式已加入輸出 Token 上限、expected/returned IDs、missing/duplicate IDs、finish_reason、status、incomplete_details、raw response 與 usage 紀錄。未來若再發生，可依當次證據判斷原因。即使根因未明，Python 完整 ID coverage validator 仍必須保留。

本次三次模型呼叫合計 9,643 tokens。完整原始回應、Schema、Prompt、Metadata 與逐次用量保存在同一資料夾。


## 離線定位｜原始回應與解析結果比對

逐題比對請求 ID、保存的原始模型 JSON、Pydantic 結果及批次錯誤。四題的原始與解析後 ID 清單完全相同。Q_CA_001 原始回應已有 11 段漏列，Q_INT_001 漏 10 段，Q_OCF_001 漏 9 段。Q_REV_001 共回傳 15 筆，但將 t0026-r021 寫為 p0026-r021，屬 ID 錯寫。批次於覆蓋驗證時拒收，缺漏不是在 Python 解析或保存時產生。當次停止原因未保存，模型為何產生不完整清單仍為 undetermined。此次離線比對未呼叫 API。
