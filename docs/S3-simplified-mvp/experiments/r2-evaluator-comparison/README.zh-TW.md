# R2 排序後 Evidence Evaluator 配對實驗

五題均固定同一 30 段候選、原始問題、R1/R2 定義及現有 indexed_classification Evaluator；分別按 Embedding 與 Cross-Encoder 次序取前 15。兩臂的 Top 15 集合可不同，這正是實驗因素。五題 × 兩臂各執行一次模型評估；未執行 Final Answer 生成。

| 題目 | Embedding R2／引用 | Cross-Encoder R2／引用 |
|---|---|---|
| Starbucks OCF | supported／p0487 | supported／p0487 |
| Starbucks REV | supported／p0407 | supported／p0407 |
| Starbucks OPM | supported／p0399 | supported／p0399 |
| Walmart OCF | supported／p0400、p0441 | supported／p0400、p0441 |
| Walmart REV | supported／p0410、p0432 | supported／p0410 |

本次五題兩臂 R2 均為 supported。引用依既有 provisional 標註對照，p0487、p0407、p0399、p0400、p0441、p0410 是直接支持段落。Walmart REV 的 p0432 是部分支持／分部項目，與 p0410 一同出現在 Embedding 臂引用。Cross-Encoder 雖把 p0410 排到第 6，在 Top 15 仍可讓 Evaluator 找到並引用。這是一次模型輸出，不代表每次都會如此。

Evaluator 使用相同程式、同一個模型實例與固定 Schema；模型輸出可能有隨機性。各臂只跑一次，不能把差異全歸因於排序。直接／部分支持的標註尚未完成另一位查核者的盲評；不得宣稱完整引用正確率或跨公司泛化。沒有重新檢索、Embedding 或生成最終答案。

10 次 LLM 評估共 25,143 tokens。原始 payload、ID 對照、回應、Validator 結果及每次用量保存在逐題 JSON。
