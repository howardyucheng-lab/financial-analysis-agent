# S3 固定 11 題 Retrieval Comparison Dataset

日期：2026-12-02

## 範圍與方法

固定 Question Bank 的 11 道原始英文查核題、Starbucks FY2025 10-K 的 1,185 段快取、同一 Metadata Filter、text-embedding-3-small、cosine similarity，以及既有 `rank_passages` 和 `deduplicate_ranked`。先對全體去重排序，再分別套用 A、T1、T2、T3。配額不足才用另一類候選補足。本次各類候選都足夠，四種策略均輸出 15 段。

A 使用既有完整 Q_OCF_001 排名和 10 道題新建的完整排序。其他題的 Query Embedding 不在先前檔案中，故以一次批次 Embeddings API 呼叫補齊，向量已另存供重現。

## 驗收結果

- 11/11 題完成 A、T1、T2、T3，每題保存 Top 15 的 Evidence ID、最終排名、相似度分數、段落／表格類型、類型內排名，以及相對 A 的新增與流失 ID。
- A 的 ID 與順序和 11 份已保存 Baseline Top 15 全部一致。Q_OCF_001、Q_INT_001 既有 Baseline 快取雜湊相符；其餘九份先前輸出沒有快取雜湊，因此雖然 ID 與順序相同，仍缺少來源快取指紋可供獨立確認。
- T1 共納入 52 筆相對 A 的新 ID 並流失 52 筆。T2 新增／流失各 49 筆。T3 新增／流失各 57 筆。這是跨題候選差異數，不是 Golden Evidence Recall 或正確率。
- Q_OCF_001 的 p0487 在 A 不入 Top 15，完整排名第 37；T1 第 14、T2 第 11、T3 第 9。金額列 t0026-r024 在四種策略都保留第 2。
- Q_INT_001 的 p0424 與 t0023-r022 在四種策略中均保留。逐策略分數及位置見 JSON。

## 歷史引用流失待人工核對

以下只標示既有 Retrieval／Requirement 輸出曾引用、而配額初篩可能排除的段落。這些引用不是人工確認的 Golden Evidence，也不代表已確認回歸。

- Q_CA_001：T1、T2 可能排除 t0025-r008（存貨）；T3 可能排除 t0025-r006、r008、r009。
- Q_CL_001：T1 可能排除 t0025-r027、r024；T2 另可能排除 r022、r033；T3 另可能排除 r026。
- Q_NPM_001：三種配額都可能排除 p0431。該段是北美營收說明，與合併淨利率的必要證據關係仍須人工判斷。

本階段只產生檢索候選資料，不做 Requirement Evaluation，不判定 Confirmed Regression，也沒有呼叫生成式 LLM。

## API 用量

- Embeddings API：1 次批次呼叫，處理 10 道題。
- 輸入 Token：130。
- 約 1.715 秒。
- LLM 呼叫：0。
