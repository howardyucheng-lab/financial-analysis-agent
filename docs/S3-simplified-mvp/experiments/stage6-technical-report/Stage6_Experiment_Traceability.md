# Stage 6 Experiment Traceability

下表路徑相對本報告目錄。逐題鍵使用 `{ticker}-Q_{topic}_001-{baseline|integration}`，topic 為 OCF、REV、OPM、INV、CA、CL。同一 Evidence ID 必須搭配 accession 閱讀。

| 實驗 | 執行檔與資料 | 核對欄位 |
|---|---|---|
| Stage 5B 查詢與排序 | [結果](../s3-stage5b-controlled/result.json) · [程式](../s3-stage5b-controlled/stage5b_run.py) | questions.groups A/B/C/D、revision、weights_sha256、api_usage |
| Stage 6 初版 | [候選](../s3-stage6-pilot/reranked.json) · [評估](../s3-stage6-pilot/evaluation-summary.json) | questions.*.structured_candidates、semantic_candidates、selected |
| Stage 6A | [保護程式](../s3-stage6a-protection/stage6a_protection.py) · [回歸](../s3-stage6a-protection/result.json) | human_verified_baseline_evidence、overflow、known_target_regression |
| Stage 6B | [驗證程式](../s3-stage6b-cross-company/stage6b_prototype.py) · [結果](../s3-stage6b-cross-company/result.json) · [原始快照](../s3-stage6b-cross-company/source-cache.zip) | coverage、companies.*.rows、forced_api_unavailable_test、acceptance_replay |
| Stage 6C Adapter | [程式](../s3-stage6c-integration/stage6c_adapter.py) · [回歸](../s3-stage6c-integration/regression.json) | verified_evidence、numeric_summary_only、guards_retained、overflow_test |
| 配對候選與初輪評估 | [檢索](../s3-stage6c-integration/e2e/stage6c_retrieve.py) · [初輪比較](../s3-stage6c-integration/e2e/comparison.json) | r1_rows_before／after、r2_source_review、usage |
| 第二輪配對答案 | [程式](../s3-stage6c-integration/final/stage6c_final.py) · [比較](../s3-stage6c-integration/final/comparison.json) | arms、cases、retry_tokens。個案 JSON 可讀 payload、raw_evaluations、accounting_checks、registry、final_answer |
| 離線數值組裝 | [replay.py](../s3-stage6c-integration/final/assembly/replay.py) · [結果](../s3-stage6c-integration/final/assembly/result.json) | cases.*.verified_financial_metrics、unconfirmed |
| R2 原文與主張覆核 | [來源](../s3-stage6c-integration/final/source-review.json) · [Claim Audit](../s3-stage6c-integration/final/claim-audit/result.json) | counts、statistics、cases.*.claims、source_refs |
| 結案換版 | [closeout.json](../s3-stage6c-integration/final/closeout.json) · [原交接](../s3-stage6c-integration/final/HANDOFF.zh-TW.md) | updated_case、before、after、statistics |
| Microsoft Holdout | [程式](../s3-stage6c-integration/e2e/stage6c_holdout.py) · [結果](../s3-stage6c-integration/e2e/holdout/result.json) · [快照](../s3-stage6c-integration/e2e/holdout/source-cache.zip) | prototype_sha256、company_facts、parser_only、requirements.*.R1.issues |

| 案例 | 證據 ID 短碼 | 對應問題 |
|---|---|---|
| SBUX INV R1／R2 | t0025-r008、p0487、p0648 | BC-26 現金流／期末餘額，BC-27 準備餘額僅作背景 |
| SBUX OCF R1／R2 | t0026-r024、p0487 | BC-33 候選覆蓋 |
| SBUX CA／CL | t0025-r015、r031–r034 | 非流動科目混入，見 Claim Audit。報告不新編 BC ID |
| SBUX REV | p0407、t0023-r007 | BC-30 揭露約數和正式 Python 指標 |
| AAPL／WMT INV | AAPL t0025-r009、WMT t0052-r008 | A15 比較期間序列化缺漏，見 Claim Audit 更正 |
| WMT OPM | t0050-r007、t0050-r011；p0371、p0382、p0426 | 數值推導與口徑，見 closeout.before／after |

[既有 Bad Cases](../../../zh-TW/docs/S3-simplified-mvp/bad-cases/bad-cases.zh-TW.md) · [AI 開發紀錄](../../../ai-assisted-development-log.md) · [題庫](../../question-bank-s3-draft.json)

Stage 7 續驗：[Microsoft 修正回歸](../stage7-parser-statements/result.json) · [Costco Holdout 結果](../stage7-costco-holdout/result.json) · [重跑說明](../stage7-costco-holdout/README.zh-TW.md)。歷史 Microsoft 5/6、0/6 保留在原 Holdout。

模型與設定：Embedding 使用 `text-embedding-3-small`。Cross-Encoder 使用 `cross-encoder/ms-marco-MiniLM-L-6-v2`，revision `233902d25c440f23af6f7d6e94d2946bac0bee0a`，權重 SHA-256 `821d1aa69520101d6e0737f78a042ae25b19e5cb9160701909d10434f4aeb0ae`。Prompt 由 [indexed_classification](../../../../scripts/run_s3_full_selected_batch.py:43) 及 [EVIDENCE_PROMPT](../../../../scripts/run_investigation.py:69) 讀取。Stage 6C 的 Final Answer runner 另附相同的口徑與缺口指令。實際模型名稱可在個案 JSON 的 model 欄核對，程式設定允許 OPENAI_MODEL 覆寫。Stage 5B 第一次存檔失敗請求的 token 用量未保存。工作區目前沒有可用的 Git commit 歷程。

Observed final model (both arms): gpt-5.4-mini. Indexed candidates: SBUX 1,185; AAPL 674; WMT 896.
