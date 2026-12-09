# Handoff

ablation.py 在同一固定原版評估輸出上重建 A/B/C。run.py 讀 stage6c-claim-evaluator-integration 的四筆保存案例；pytest -q test_ablation.py 可重跑三項離線測試。A_B_C_comparison.json 保存輸入、原模型回應與各臂 Registry。

下一輪建立盲測的真實證據集，先讓財務覆核者標示必要會計口徑與實際原文，再測 Evaluator 原有 reason／limitation 的補強。保留部分支持的引用和未分別量化限制；對可能誤判的 supported 設為待覆核，不依公司、段落 ID 或單一文字做例外。

優先補獨立 company／period／account／value 證據和來源位置核查，再將通過的約束帶入 final assembly。尚未處理原版 Final Answer 對限制及 quote 的逐項傳遞、18 題回歸與跨公司泛化；不可把 C 的 not_verifiable 當成已解決此問題。
