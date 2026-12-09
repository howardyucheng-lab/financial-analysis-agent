# R2 Cross-Encoder 排名與下游 A/B 實驗總結

## 背景與目的

原始 A15 對財報段落與表格列做全域相似度排序。Starbucks Q_OCF 的營業現金流金額列進了前 15，但已在索引中的管理階層說明 p0487 全域排第 37。為了把直接回答查核問題的敘述往前移，實驗先以 Paragraph Embedding 取得候選，再以 Cross-Encoder 按「原始問題＋段落」評分。加入它的目的是改善語意證據排序，數值由結構化路徑處理。

## 實驗歷程

### 初始模型與控制變因

Q_OCF 的 14 段 Pilot 中，p0487 由合併候選第 6 升到第 1，兩次 CPU 推論分數相同，Top 5 仍有三個標題。[初始結果](../s3-cross-encoder-ocf-pilot/result.json)

Stage 5B 在每題固定同一組候選，比較原始問題／R2 問句與 Embedding／Cross-Encoder。OCF p0487 的 A／B／C／D 排名為 4／1／11／1，REV p0407 為 7／2／14／9，OPM p0399 為 5／3／4／1。這些結果提供了在隔離 Stage 6 語意路徑使用原始問題重排的依據；四題的候選來源不完全相同，未證明跨題優勢。[控制實驗](../s3-stage5b-controlled/result.json)

### R2 Top-15 Recall Audit

稽核涵蓋三家公司、四種語意問題，以六筆已核對代表段落、五題作分母，其餘沒有確認完整直接證據的七題不按漏召回計算。

| 階段 | Recall@5 | Recall@10 | Recall@15 |
|---|---:|---:|---:|
| 全域 Embedding | 4/6 | 5/6 | 5/6 |
| Paragraph Embedding | 6/6 | 6/6 | 6/6 |
| Cross-Encoder | 5/6 | 6/6 | 6/6 |
| Stage 6C Merger | 5/6 | 6/6 | 6/6 |

p0487 的完整路徑是全域 37 → Paragraph 4 → Cross-Encoder 1 → Merger 2。Walmart REV 的 p0410 是 1 → 1 → 6 → 7。五題的代表直接證據均在兩種 Paragraph Top 15 和實際 Merger Top 15；這不是整份財報的完整 Recall。[稽核與逐題排名](../r2-recall-audit/r2_recall_audit.md)

### Ranking Quality Audit 與第二次審閱

五題、每題 30 段共 150 筆保存候選，依相同公司、原始問題及同一候選池比較。初步標註類別為直接支持、部分支持、背景、無關和標題。第二次由同一助理重新審閱，保留原標籤和改後標籤。Walmart REV p0640 從 partial 改為 context，因其為會員費政策及金額；Starbucks OCF p1027 從 heading 改為 context，因其是財報索引項。兩者都非直接證據，因此本輪二元指標不變。

| 五題等權平均 | Paragraph Embedding | Cross-Encoder |
|---|---:|---:|
| Precision@5 | 0.24 | 0.20 |
| Recall@5 | 1.00 | 0.80 |
| Recall@10／15 | 1.00／1.00 | 1.00／1.00 |
| MRR，限保存 30 段 | 0.557 | 0.600 |
| NDCG@5，限保存候選 | 0.664 | 0.610 |

p0410 在 Walmart REV 從第 1 降到第 6，仍在 Top 15。排序指標各有升降，沒有顯示穩定整體優勢。標註不是獨立盲評，也不是已核准 Golden Set，Recall 分母只涵蓋保存的每題 30 段，不能視為整份財報的完整 Recall。[150 段初標](../r2-ranking-reviewed-pool/labels.json) · [第二遍與兩筆差異](../r2-ranking-second-review/result.json)

### Downstream Paired A/B Test

選 Starbucks Q_OCF、Walmart Q_REV。每題固定同一公司、原始問題、30 段候選、已驗證財務數據、Evaluator 和答案提示。Python 先保留結構化列，各臂依排序補足最多 15 段。每題每臂重複兩次，共八組 Evaluator 與 Final Answer。

| 題目 | Embedding 兩次 | Cross-Encoder 兩次 |
|---|---|---|
| Starbucks OCF | R2 均 supported，引用 p0487 | R2 均 supported，引用 p0487 |
| Walmart REV | R2 均 supported，引用 p0410 | R2 均 supported，引用 p0410；一次評估另外列背景 p0354 |

原文核對顯示八組都保留兩題的核心原因及抵銷／相關因素。Starbucks 四組保留淨利下降與存貨增加兩項因素，以及處分／減損和應付帳款的抵銷；Walmart 四組保留營收、銷售驅動、匯率影響及會員收入。模型評估器一次多引 p0354，但最終原因主張引用 p0410。兩題本次都有直接說明，八份 open_questions 均為空；這不能驗證無證據時的缺口處理。

保存 metadata 顯示 Evaluator 回應模型為 gpt-5.4-mini-2026-03-17。16 次模型呼叫共 51,228 tokens，其中 input 44,741、output 6,487。沒有重新 Embedding。八組 Final Answer 為模型 claims，沒有再執行 Stage 6C 的 Python 固定數值組裝，不能用來宣稱精確數值組裝通過。[下游實驗及八份原始輸入輸出](../ranking-answer-ab/README.zh-TW.md)

## 結論與限制

Cross-Encoder 在 Starbucks OCF 排名有明確改善，也使 Walmart REV p0410 從第一降到第六。五題暫定 benchmark 的 Precision@5、Recall@5 和 NDCG@5 未顯示穩定整體優勢，MRR 略高。兩題下游 A/B 中，兩種排序均正確整理核心 R2 說明及直接引用，未觀察到 Cross-Encoder 帶來額外最終 R2 答案改善。

未觀察到改善不等於證明 Cross-Encoder 無效。限制包括題數少、只有已找到直接證據的兩個下游案例、每臂兩次、150 段由同一助理初標及第二遍審閱、候選池固定、沒有獨立 Golden Set，以及下游測試未執行 Python 固定數值組裝。模型結果可能隨呼叫變動，不能僅依一次或兩次輸出推論普遍表現。

決策：[保留 Cross-Encoder，暫停優化，等待下游收益證據](DECISION.md)。實驗重跑位置與下一步見 [HANDOFF](HANDOFF.md)。
