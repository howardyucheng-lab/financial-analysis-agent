# S3｜BC-55 等值同義 Concept 自動採用

2026-12-09。依專案開發者指示，由 Claude 實作並自我驗證，尚未經獨立覆核。新候選版 runtime SHA-256 為 `ddeed15dfcf3ca2d49253c409972cefc3515fa1ffbc3c772cf203d049ca9e4ad`，相對已凍結的 `db64f0fd…` 只改了 `scripts/s3_concept_discovery.py`。**專案開發者已同意凍結本版**，凍結範圍限離線驗證；尚未執行正式 E2E，模型與 Embedding 呼叫 0 次。依方案 A，MDLZ、UNP、ORCL 三家正式驗收都改用這個版本。

## 問題

Company Facts 可能用多個 us-gaap Concept 揭露同一個數值。匯入時依固定順序只挑一個，如果挑到的 Concept 不是原表上標記的那個，原表核對就會失敗，系統會把同值候選交由人工核可。例如 ORCL 選了 `Revenues`，但原表標記的是 `RevenueFromContractWithCustomerExcludingAssessedTax`，結果兩期營收待核可，三項訊號無法計算。

## 規則

匯入的 Concept 未通過原表核對時，下列條件全部成立才自動改用原表上的 Concept：

1. 原 Concept 與候選 Concept 都在該科目的同義白名單中。目前只有營收：`Revenues`、`RevenueFromContractWithCustomerExcludingAssessedTax`、`SalesRevenueNet`。
2. 在同一 accession、同一 10-K、同一期間，Company Facts 中兩個 Concept 的值都只有一個，而且等於匯入值。
3. 候選通過現有的全部原表檢查：合併範圍、無維度、期間、單位、縮放與錨點。
4. 該科目在該期間只有一個候選紀錄。
5. 該候選目前是 `pending_approval`。已有人工核可或拒絕紀錄時，一律不覆蓋。
6. 沒有會計範圍問題，例如利息費用的範圍不符。

採用時會新增 `equivalent_concept_substitution` 診斷，記錄原 Concept、採用的 Concept、錨點及理由，人工查核報告會照常列出。任一條件不成立就維持原有行為，也就是待核可、不進入計算。

## 驗證

| 項目 | 結果 |
| --- | --- |
| 新增測試 | 5/5 通過：ORCL 正例 1 項，反例 4 項，涵蓋數值不同、候選 Concept 不在 Company Facts、科目不在白名單、已有人工拒絕紀錄 |
| 完整回歸 | 212 項通過，0 失敗、0 錯誤、0 跳過。[pytest XML](regression.xml) |
| 前半段 A/B 重播 | 同一套 harness、同一批保存的 SEC 來源，分別用凍結版與新版 `s3_concept_discovery.py` 跑到自動選題。[摘要](ab-front-half-summary.json) · [程式](ab_front_half.py) |

| 公司 | A/B 結果 |
| --- | --- |
| UNP、MDLZ、SBUX、PEP | 篩選事實、13 項訊號、選題、待核可數與診斷完全相同 |
| ORCL | 兩期營收自動採用（USD 52,961M／57,399M，錨點與判準草案一致），待核可 2 → 0。可計算訊號 7 → 11，新增營業利益率惡化、淨利率惡化、營收與利益背離、應收款成長，四項都是未觸發。判準草案五項訊號 5/5 一致，選題不變（Q_CA_001、Q_CL_001） |

A/B 的 MDLZ、SBUX、PEP 以保存的 live-01 來源執行。submissions 由 fiscal metadata 的 FY2024 來源網址合成，只用來讓同一套 harness 取到相同的前一年 10-K。`ab_front_half.py` 需要傳入凍結版 `s3_concept_discovery.py`（`git show da71974:scripts/s3_concept_discovery.py`）的暫存位置才能重現。

## 限制

- 白名單目前只有營收。其他科目要擴充時，需逐一確認會計上確實等價，並補上回歸。
- Company Facts 兩個 Concept 同值，只代表申報者回報相同數字，不代表會計定義完全相同。目前靠白名單來限定範圍。
- 有了自動採用後，`unp-orcl-offline-preflight/approvals/ORCL-concept-mappings.json` 的人工核可紀錄不再需要；正式 E2E 不帶核可檔即可取得 ORCL 營收。
- 本版由同一位 AI 實作與檢查，未經獨立覆核。

[新候選指紋](candidate-fingerprint.json) · [實作](../../../../scripts/s3_concept_discovery.py) · [測試](../../../../tests/test_s3_equivalent_concepts.py)
