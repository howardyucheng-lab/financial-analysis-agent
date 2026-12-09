# Decision｜暫不直接替換 Keyword Guard

Decision 1 不成立：原版 Evaluator 在 p0443 能表達 partial，但在 Starbucks p0487 原判 supported，移除 Guard 後會錯誤完整結案。

優先研究 Decision 2：沿用現有 Evaluator，改善其 evidence sufficiency 理由與 limitation 的輸出，並以不依公司或特定段落的方式保留人工審查缺口。C 只阻止自動結案，不能自動辨識口徑，不能宣稱解決語意問題。

Decision 3 暫不作為必須方案。p0443 顯示同段不同會計關係需要更細緻的理解，但一次 replay 尚不足證明必須引入 Atomic Claim Ontology。先比較小幅補強現有欄位是否可達標。正式流程與舊 Guard 不變。
