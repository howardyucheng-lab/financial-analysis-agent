# S3 條件核准後｜離線資料與 Scope 診斷

## PEP 利息費用與淨利口徑

PEP FY2024／FY2025 損益表原列為 **Net interest expense and other**，金額 919／1,121 USD million；iXBRL f-112／f-111 標為 `us-gaap:InterestExpense`。管理層說明該淨項目的變化也受到現金餘額及其利率影響。現行 `ingestion/sec.py` 把此 Concept 映射為 `interest_expense`，`calculate_interest_coverage` 以營業利益除以該數值，得到 14.02× → 10.26×；來源的淨額與其他項目並未證明等於獨立利息費用，因此數字雖一致，**會計口徑不符合直接當作獨立利息費用的要求**。兩項利息保障訊號及 Q_INT_001 應維持暫停驗收；資料與已產生的錯誤訊號不可視為已修正。本輪未改映射或訊號，見 BC-46。

正式 `net_income` 映射為 `NetIncomeLoss`；`s3_r1_mapping.py` 明示 **Net income attributable to parent**，報告亦註明歸屬母公司。PEP 9,578M → 8,240M 是母公司口徑，不等於含非控制權益總淨利 9,626M → 8,295M。現金流調節 `reconciliation()` 使用 `ProfitLoss` 作合併淨利起點；不可將兩者當同一項。淨利／現金流訊號使用歸母淨利，是否足以支持特定含非控制權益的調節結論仍需明確區分；單純數字不同本身不是錯誤。

## 四家公司 unavailable 的共同現象

| 公司 | unavailable／13 | 主要缺項與現行診斷 |
| --- | ---: | --- |
| CAT | 11 | 營收、營業利益等有 `concept_mismatch`／`statement_location_mismatch`；淨利、利息、債務有 `concept_not_found` 或候選不足 |
| PEP | 5 | 營業現金流有 `concept_mismatch`／`statement_location_mismatch`；應收與流動長債有 `concept_not_found`、候選或別名不足 |
| JNJ | 11 | 淨利、營業現金流及流動長債有原表定位／concept mismatch；營收、營業利益、利息有 concept／別名不足 |
| INTC（探索） | 10 | 營收、利息有 concept／別名不足，流動長債有 concept mismatch |

共同現象是**原表定位／Concept 匹配與候選發現不足**；這是程式診斷分類，不代表四家公司有相同根因。部分數字可在原表找到但未進入正式訊號；金額一致也不自動證明會計概念等價。詳見 `acceptance-diagnosis.json`。

## Scope MVP 邊界

1. **已知 mismatch**：CAT 現行保存結果中 p0342 被拒、p0323 保留；與合併結果有明確連結的模擬局部資料可保留 partial。其他公司格式仍未全面驗證。
2. **未知範圍**：一般無依據時現行函式可拒絕，但不能保證全部情況。用明確標示為模擬的反例：同一段先說某地區營收因定價增加，再說合併營收也增加；`authorization_role()` 因匹配 `consolidated revenue` 回傳 direct，即使這個句子本身未明示局部原因與合併變動有因果關係。這是規則可重現的**風險反例**，不是已觀察到的真實公司錯誤授權；現有機制不能證明符合「未知時不自動授權」的全面要求。
3. **待覆核資訊呈現**：在 CAT 實際 `Q_OCF_001.json`，被拒 p0342 的原文、來源、section_path 和拒絕原因存在 `scope_authorization`；但同次 `report.md` 不顯示該筆。`s3_delivery_report.py` 只顯示特定 `candidate_evidence_pending_review`，未一般化輸出 `scope_authorization` 的拒絕項。因此**人員只看 Markdown 報告時，看不到這筆拒絕原因與原文**；符合 user 要求的報告式 Human Review 尚未完成。尚未修改。
4. **Final Answer**：CAT 同次保存的 Final Answer payload 只收到 p0323 與 R1，未收到被拒 p0342；是該次正向證據。現行引用檢查僅驗證 ID 存在於送入 evidence，不能保證模型每個語意主張都受引用支持，故仍需人工覆核。

上述第 2／3 項為驗收缺口；第 2 項是否構成真實模型的錯誤授權尚待核實。依任務限制不在本輪修改，提出給人工決策。

## 支付限制與下一步

專案開發者原則核准本輪最高 USD 0.50，但此前的共享總額 USD 1.00 仍有效；帳本目前已使用或保留 USD 0.71868365，**實際共享剩餘僅 USD 0.28131635**，且包括四筆 unknown_usage 預留。除非另有明確授權調高共享上限，不得將本輪 0.50 解讀為額外可用預算。原定保留 CAT 資源的較保守 USD 0.12 測試方案仍可供核准，實際費用必須逐次通過雙重閘門。

七題人工核對資料見 `GOLDEN-REVIEW.zh-TW.md`；不將預期內容提供模型，亦不要求只能命中指定段落。全部仍待人工確認；未經確認，本階段沒有呼叫付費模型、沒有產生正式測試結果。PEP 的固定題清單已排除 Q_INT_001；JNJ 自動選題為零的結果與固定題補測須分開報告，不能稱為自動選題 E2E。
