# S3 Stage 5｜Cross-Encoder 跨題驗證

模型 cross-encoder/ms-marco-MiniLM-L-6-v2，固定 revision 233902d25c440f23af6f7d6e94d2946bac0bee0a。model.safetensors SHA-256 為 821d1aa69520101d6e0737f78a042ae25b19e5cb9160701909d10434f4aeb0ae。其他 tokenizer 與 config 雜湊保存於 result.json。Python 3.13.5、PyTorch 2.15.0+cpu、Transformers 5.25.0，CPU 本機推論。無新增 LLM 或 Embedding 呼叫。

| 題目／已核對代表證據 | 候選池與 Baseline | 排名前→後 | 已核對代表證據 Recall@5 前→後 | Recall@10 前→後 |
|---|---|---|---|---|
| Q_OCF_001 R2／p0487 | 已保存雙 Query 交錯合併 14 段 | 6→1 | 0/1→1/1 | 1/1→1/1 |
| Q_INT_001 R2／p0424 | 已保存 Requirement 導向 Embedding Top 15 | 1→1 | 1/1→1/1 | 1/1→1/1 |

兩題均在各自原有候選池內重排，模型沒有取得 Golden Evidence ID。OCF 的 baseline 是交錯合併順序，不能稱為單一 Embedding 原始排名；INT 則是單一 Requirement 導向查詢排序。兩者候選生成方式與查詢文字不同，禁止把本次結果視為公平的單一 Embedding 對 Cross-Encoder 跨題平均比較。

OCF 的 Top 5 人工核對結果：直接解釋 0/5→1/5，標題 3/5→3/5，背景 2/5→1/5。INT 尚未對候選全量人工標註，Heading／Background 比例、Precision@5、MRR 與完整 Direct Evidence Recall 均為 Unknown。上表 1/1 僅以已核對代表證據作分母，不等於所有直接證據均已標註。兩筆代表證據均未被排除，其他必要證據的 Regression 為 Unknown。

兩次 CPU 推論完全一致（最大分數差 0）。OCF 14 段為 0.211、0.205 秒，INT 15 段為 0.701、0.719 秒；已快取模型載入約 3.646 秒。這是單機短測，未包含部署成本。無付費 API 成本。

結論：跨題證據不足以證明 Cross-Encoder 整體優於 S3 Embedding。OCF 目標改善，INT 維持第 1；需要固定同一檢索方式與查詢、更多公司及語意 Requirement、完整人工直接證據／標題／背景標記，才能比較 Recall、Precision、MRR 和 Regression。完整逐題分數與原文見 result.json。
