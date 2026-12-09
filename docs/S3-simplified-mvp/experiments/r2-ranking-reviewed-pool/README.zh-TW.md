# 固定候選池 R2 排序覆核

範圍：Starbucks OCF／REV／OPM，Walmart OCF／REV，各題保存的同一個 30 段 Paragraph 候選池。原始問句、公司、文件和候選保持一致，分別使用保存的 Embedding 與 Cross-Encoder 排名。共 150 筆，來源與段落內容見 labels.json。

標註以能直接支持當期合併財務項目的完整變動解釋為 direct；子項或分部原因為 partial；只提供數字或一般政策為 context；標題為 heading；不同財務問題為 irrelevant。此批為單人初步標註，不是已獨立複核的 Golden Set，段落尤其是跨段落解讀仍待複核。指標以 direct＝1、其他＝0 的二元方式計算，分母僅限每題這 30 個已保存候選；不得稱為全財報 Recall。

| 題目 | 直接證據 | Precision@5 Emb→CE | Recall@5 Emb→CE | Recall@10／15 | 首筆直接證據倒數排名 Emb→CE | NDCG@5 Emb→CE |
|---|---|---:|---:|---:|---:|---:|
| SBUX OCF | p0487 | .20→.20 | 1→1 | 1／1，兩組 | .250→1.000 | .431→1.000 |
| SBUX REV | p0407 | .20→.20 | 1→1 | 1／1，兩組 | .333→.500 | .500→.631 |
| SBUX OPM | p0399 | .20→.20 | 1→1 | 1／1，兩組 | .200→.333 | .387→.500 |
| WMT OCF | p0400、p0441 | .40→.40 | 1→1 | 1／1，兩組 | 1→1 | 1→.920 |
| WMT REV | p0410 | .20→0 | 1→0 | 1／1，兩組 | 1→.167 | 1→0 |

五題等權平均 Precision@5 為 .24→.20；倒數排名平均約 .557→.600；NDCG@5 約 .664→.610。這些是暫定單人標註值，不能以單一直接段落或重複披露推論統計顯著。

Walmart REV 中 p0410 第 1→6。重排前五是 MD&A 介紹、其他損益、ROA／ROI、分部毛利率及收入認列政策，均未直接解釋合併營收變動。相對地，Starbucks OCF 的 p0487 由第 4 升第 1。效果有題目差異，尚不能確定系統性偏差，也未嘗試修改模型。

原始排名來源 [Starbucks](../s3-stage6c-integration/e2e/SBUX-ranked.json) 與 [Walmart](../s3-stage6c-integration/e2e/WMT-ranked.json)。沒有重新檢索或呼叫模型。
