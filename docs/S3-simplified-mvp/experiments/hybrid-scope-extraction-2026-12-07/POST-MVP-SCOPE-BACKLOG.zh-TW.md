# Post-MVP｜進階 Scope 辨識（暫停）

以下不納入當前 MVP 驗收，實驗與原始輸出保留於本目錄。啟動條件是有明確的真實驗收缺口、比較案例、成本上限與停止標準。

- **Hybrid Scope Discovery／Source Index**：以 XBRL TextBlock、章節與原文定位定義；尚缺真實 FilingSummary、完整 taxonomy、表格與跨段定義驗證。曾在 CAT 找回 MP&E 排除 Financial Products；跨公司完整召回未知。
- **動態 Scope Dictionary 與 Sol Resolver**：確定性預載與按需批次辨識的隔離原型可找到 CAT 定義並保留 provisional。尚缺正式持久化、衝突處理、來源版本管理、語意核准及完整授權整合；模型自報與引用存在不能單獨證明範圍。
- **候選精簡與額外語意檢索**：按目標檢索、必要時補上下文；現有候選來源與上下文有不完整風險，不能以少數案例證明召回。暫不擴充 Scanner 或搜尋。
- **實驗成本與品質**：整批模型輸入草稿以 o200k 代理估算三家合計 178,596 tokens，非實際 Sol 用量；單一 Financial Products 按需請求估算 746 tokens，兩者內容不同不能直接證明同品質。一次固定索引 Sol 測試 440 input／157 output tokens、估算 USD 0.00377，來源及逐字引用匹配但範圍仍 unknown。更早三家公司 Sol 對照估算 USD 0.1055，CAT 定義分類改善，但兩筆其他引文未逐字匹配。

詳細資料：[原型](ON-DEMAND-SCOPE.zh-TW.md)、[固定索引實驗](SCOPE-FLOW-V3.zh-TW.md)、[TextBlock 完整性](TEXTBLOCK-COMPLETENESS.zh-TW.md)、[人工核對表](SCOPE-HUMAN-REVIEW.zh-TW.md)。
