# Q_OCF_001 R2｜Semantic Retrieval Ablation

沿用同一份 1,185 段快取與既有去重結果。Original Query 使用已保存的完整排名過濾 Paragraph；Requirement Query 使用 Stage 4 保存的 Paragraph 排名。本次新增 Embedding API 與 LLM 呼叫均為 0。

| 查詢 | Paragraph Top 10（依排名） | p0487 |
|---|---|---|
| Original Question | p0486、p0568、p0956、p0487、p0375、p0473、p0420、p0488、p0414、p0771 | 第 4 名，0.5062 |
| Requirement R2 | p0486、p0631、p0771、p0473、p0956、p0568、p0755、p0375、p0474、p0608 | 未進前 10 |

兩份清單依各自名次交錯合併，同順位先取 Original，依 Evidence ID 去重。共 14 段，p0487 在合併後第 6 位。再放入結構化金額列 t0026-r024，得到 15 段；p0487 排第 7，金額列排第 1。

合併段落中 p0486、p0568、p0631、p0473、p0375 是章節標題；p0956 為敏感度分析，p0771、p0755 涉及避險，p0420、p0414 涉及營業利益率或門市費用，p0488 討論投資現金流，p0474 和 p0608 是資金用途或現金管理背景。完整原文、相似度、來源、合併順序和 Top 15 保存在 result.json。

本次模擬保留兩筆已核對代表證據，但沒有做 Requirement Evaluation。Original 第 4 名僅是這份文件、這個查詢及既存向量條件的一次結果，不能據此推斷跨題穩定。兩次查詢的相似度未互相比較；交錯合併是本次明確採用的測試規則，非已核准正式策略。
