# S3 MVP v1｜異常訊號查核題覆蓋稽核

2026-12-05。離線對照正式題庫、13 個訊號映射、特殊訊號選題程式、S3 執行入口及 Coca-Cola 保存的原始 10-K、Company Facts。題庫與需求仍屬草稿。這次沒有新增 API 呼叫，也沒有修改程式、Evaluator、Router 或 Retrieval。

**15 題可由已確認的訊號映射觸發，全部列為 partially_implemented。** 其中六題已有 R1 財務介面和 R2 執行路徑，其餘九題只有通用檢索與保守缺口處理。此分類的 fully_implemented 要求對應資料、所有固定需求、可用輸出及驗證都完成。六題雖可執行，來源語意、跨公司和實際檢索仍有限制，故不把它們列為完全實作。兩題 Q_INV_002、Q_OCF_002 未出現在目前已確認的直接訊號映射。low_interest_coverage 產生財務觀察，沒有直接選題。

| Question ID | 觸發訊號 | R1 科目與計算 | R2 目標 | 能力 |
| --- | --- | --- | --- | --- |
| Q_REV_001 | revenue_profit_divergence、receivables_outgrow_revenue、inventory_outgrows_revenue | 兩期營收及年增 | 合併營收原因 | 部分；R1 已映射 |
| Q_INV_001 | inventory_outgrows_revenue | 兩期期末存貨及年變動 | 期末存貨餘額變動原因 | 部分；R1 已映射 |
| Q_AR_001 | receivables_outgrow_revenue | 兩期期末應收帳款及變動 | 應收帳款變動原因 | 部分；R1 未映射、無固定需求 |
| Q_OCF_001 | cash_conversion_deterioration、income_cash_flow_divergence、cash_flow_debt_deterioration | 兩期營業現金流及年變動 | OCF 變動原因與抵銷 | 部分；R1 已映射 |
| Q_OCF_003 | weak_cash_conversion、cash_conversion_deterioration、income_cash_flow_divergence | 淨利、OCF、現金流量表調節列 | 當期淨利至 OCF 的調節 | 部分；R1 未映射、無固定需求 |
| Q_OPM_001 | operating_margin_deterioration | 兩期營業利益、營收、利益率及百分點變化 | 合併營業利益率原因 | 部分；R1 已映射 |
| Q_OPI_001 | interest_coverage_deterioration；revenue_profit_divergence 條件成立 | 兩期營業利益及變動 | 合併營業利益原因 | 部分；R1 未映射 |
| Q_NPM_001 | net_margin_deterioration | 兩期淨利、營收、淨利率及百分點變化 | 淨利率或對應計算來源 | 部分；R1 未映射 |
| Q_NET_001 | cash_conversion_deterioration、income_cash_flow_divergence；revenue_profit_divergence 條件成立 | 兩期淨利及變動 | 合併淨利原因 | 部分；R1 未映射 |
| Q_CA_001 | low_current_ratio | 本期流動資產組成、總額與日期 | 合併資產負債表及日期 | 部分；R1 已映射 |
| Q_CA_002 | current_ratio_deterioration | 兩期流動資產總額與變動 | 流動資產變動原因 | 部分；R1 未映射、無固定需求 |
| Q_CL_001 | low_current_ratio | 本期流動負債組成、總額與日期 | 合併資產負債表及日期 | 部分；R1 已映射 |
| Q_CL_002 | current_ratio_deterioration | 兩期流動負債總額與變動 | 流動負債變動原因 | 部分；R1 未映射、無固定需求 |
| Q_INT_001 | interest_coverage_deterioration | 兩期利息費用與變動 | 利息費用變動原因 | 部分；R1 未映射 |
| Q_DEBT_001 | cash_flow_debt_deterioration | 兩期含流動部分長債帳面額；發債、償還與差額 | 當期發債償還及 R3 調節 | 部分；R1 未映射，入口未帶入 R3 |

條件式的 revenue_profit_divergence 只有對應營業利益或淨利下降才加入 Q_OPI_001 或 Q_NET_001。同一題由多訊號觸發時保留所有 Signal ID 並去重。詳細原始題目、固定需求和欄位清單見 coverage.json。

## Coca-Cola Q_OCF_003

原始 2025 現金流量表從 consolidated net income USD 13,137 million 起，列出折舊攤銷 1,050、股份薪酬 279、遞延所得稅 517、權益法淨收益扣股利 -1,038、匯兌調整 191、損益 -713、其他營業費用 1,052、其他項目 141、營業資產負債淨變動 -7,208，合計至 OCF 7,408。這些是同一期間的調節項；p0490 則說明 OCF 從 2024 至 2025 變動的原因，兩者的問題不同。

原表 iXBRL 使用 ProfitLoss 作合併淨利起點（f-284）。目前訊號篩選的 NetIncomeLoss 是歸屬母公司股東淨利 USD 13,107 million（f-164），差額 USD 30 million。計算現金轉換率時必須明確說明淨利口徑；重建現金流量表調節不能直接把 13,107 當成 13,137。

既有 XBRL prototype 能定位合併現金流量表與 OCF 總額，既有 HTML 表格擷取器能保存表格列，但 prototype 的 scopes 只為 OCF／營收／營業利益／存貨和流動科目建立已核對映射，沒有為調節列建立完整資料結構、正負號／單位／期間核對與加總驗證。需要沿用原表與 Parser，增加調節列映射及合計核對，再讓 R2 取得對應證據。原始公司檔案和位置見 [Coca-Cola 10-K](../s3-mvp-delivery/live-verified/KO.html)。

## Coca-Cola 長期債務缺項

目前篩選器只查 LongTermDebtCurrent 和 LongTermDebtNoncurrent，Coca-Cola Company Facts 在該 accession 的兩期沒有這兩個 Concept。原始負債表則有 LongTermDebtAndCapitalLeaseObligationsCurrent，2025／2024 分別 USD 1,822／648 million，以及 LongTermDebtAndCapitalLeaseObligations，分別 USD 42,119／42,375 million。故已確認本案的 Concept 映射不足；不能只依相似名稱將其普遍視作完全相同的長期債務。仍須核對租賃包含範圍、流動／非流動與帳面額、期間及來源，才可接入計算。現階段 unavailable 是保守行為。

## 必要修正順序

1. 以獨立狀態區分 not_implemented、data_unavailable、evidence_insufficient 和 evaluation_error，保持部分候選及來源。現在對未映射題目的 Registry 使用 unsupported，雖然報告有原因，狀態本身仍混合功能缺失與證據不足。
2. 優先完成 Q_OCF_003 的原表調節資料與淨利口徑；重新核對合計，避免將 OCF 年變原因誤作調節。保持 BC-38 的保守處理，直到驗證完成。
3. 確保所有固定需求逐項進 Registry。Q_DEBT_001 已有 R3，現行入口只組裝 R1／R2，R3 會被靜默遺漏；這是必要功能缺口。
4. 依實際觸發優先映射其他九題的 R1，保留資料缺失與未實作的區別。長債依原表驗證後再增加可共用映射，不修改既有閾值。
5. 對自動與固定題執行同一個覆蓋驗收，確認不得只憑相關段落就輸出完整原因。維持人工覆核及現有 Bad Case。


## 2026-12-05 整合後更新

Q_OCF_003 已接入合併現金流量表調節列與加總核對，Coca-Cola 原表與一鍵測試通過。其餘八題的 R1 映射仍未完成；Q_DEBT_001 的 R3 已保留為 not_evaluated／not_implemented。現有六題和 Q_OCF_003 均需更多公司與格式回歸，本清單的整體分類仍為 partially_implemented。 [整合驗收](../s3-question-coverage-integration/README.zh-TW.md)
