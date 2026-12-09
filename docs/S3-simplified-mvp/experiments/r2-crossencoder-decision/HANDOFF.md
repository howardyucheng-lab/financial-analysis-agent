# HANDOFF｜R2 排名與下游評估

## 現況

S3 實驗支線保留 Structured Evidence、語意 Embedding、可切換 Cross-Encoder 與 Merger。最新決策是暫停 Cross-Encoder 優化，優先調查 R2 直接證據不足的案例。保留固定案例的 R1 數值驗證與來源限制，避免以語意排名取代會計判斷。

## 原始檔案索引

- 初始 Q_OCF Cross-Encoder：[README](../s3-cross-encoder-ocf-pilot/README.zh-TW.md)、[結果](../s3-cross-encoder-ocf-pilot/result.json)、[程式](../s3-cross-encoder-ocf-pilot/cross_encoder_pilot.py)。
- Stage 5B 原始問題／R2 × 兩模型：[結果](../s3-stage5b-controlled/result.json)、[查詢向量](../s3-stage5b-controlled/query-vectors.npz)、[程式](../s3-stage5b-controlled/stage5b_run.py)。
- R2 排名與 Top-K：[報告](../r2-recall-audit/r2_recall_audit.md)、[逐段 trace](../r2-recall-audit/trace.json)。原始三公司 30 段候選和重排在 [SBUX](../s3-stage6c-integration/e2e/SBUX-ranked.json)、[AAPL](../s3-stage6c-integration/e2e/AAPL-ranked.json)、[WMT](../s3-stage6c-integration/e2e/WMT-ranked.json)。
- 150 段初標：[資料](../r2-ranking-reviewed-pool/labels.json)、[報告](../r2-ranking-reviewed-pool/README.zh-TW.md)。[第二遍標註](../r2-ranking-second-review/result.json)保留原標籤及修正；這不是獨立覆核。
- 先前五題排序後 Evaluator：[報告與十份原始 JSON](../r2-evaluator-comparison/README.zh-TW.md)。兩題、每臂兩次的下游答案比較：[報告](../ranking-answer-ab/README.zh-TW.md)、[執行程式](../ranking-answer-ab/run.py)，同目錄八份 JSON 包含候選、payload、評估回應、答案與 token metadata。
- 獨立盲評包現放於共享工作區的 `r2-blind-review`，其回覆尚未完成。應隱藏 private-key.json 的原標籤與排序後再交由獨立覆核者填寫。

## 重現與判讀

離線重算先固定來源檔與公司 accession，使用保存的各自 Top 30 和題目，不要重新找段落。Embedding 與 Cross-Encoder 各取前 15，並以同一已驗證 Structured Evidence 做合併。排序指標必須限定已標註池及 direct 定義，分母不完整則標 Unknown。原始下游測試每臂兩次；若重跑模型，結果可能變動，應另外記錄模型快照、prompt、候選與 token，不覆寫原 JSON。

Cross-Encoder 為 `cross-encoder/ms-marco-MiniLM-L-6-v2`，revision `233902d25c440f23af6f7d6e94d2946bac0bee0a`，權重 SHA-256 `821d1aa69520101d6e0737f78a042ae25b19e5cb9160701909d10434f4aeb0ae`。下游保存的 Evaluator response metadata 為 `gpt-5.4-mini-2026-03-17`，整批八組共 51,228 tokens。設定名稱與服務快照並存，成本應依實際用量另外核算。

## 下一步優先事項

追查缺少 R2 直接證據的案例，先確認原始 10-K 是否明確揭露，再判斷段落切分、候選召回、會計口徑或資料缺口。對既有成功案例暫停重複測試。只有兩排序 Top 15 集合影響必要證據或實際回答失敗，才進一步做配對排序／答案比較。比較最終答案時，要分別檢查模型 claims 與 Stage 6C Python 數值組裝。
