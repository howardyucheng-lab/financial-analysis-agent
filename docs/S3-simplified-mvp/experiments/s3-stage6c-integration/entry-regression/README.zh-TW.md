# S3 入口驗收｜固定回歸與即時冒煙

以獨立 runner 重播固定三公司 18 題。重新驗證封存 10-K 數值並對照原始 rows。18 題的合併候選 ID、順序、評估原文、來源和 Python 指標與保存輸入一致；15 筆保護列全部保留。使用既有口徑檢查與 Registry 重建缺口，保留已覆核主張和標示為背景的相關資訊。

Starbucks 存貨即時測試通過。實驗入口呼叫既有正式 S3 批次評估函式一次，使用保存排名與已驗證數值，不重跑 Embedding 或 Cross-Encoder，也沒有另外生成自然語言答案。Python 組裝仍輸出 2024 年 1,777.3 百萬美元、2025 年 2,185.6 百萬美元、年增 22.97% 及對應引用，期末存貨變動原因留缺口。正式預設路徑尚未切換。

重跑：以專案 Python 執行 stage6c_entry_regression.py <repo_root> <output.json>。附加 --live 時只跑 Starbucks 存貨並呼叫評估模型一次。

Live usage: 2867 tokens.
