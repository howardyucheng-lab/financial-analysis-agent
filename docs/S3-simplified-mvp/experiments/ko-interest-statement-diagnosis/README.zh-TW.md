# Coca-Cola 利息費用原表驗證診斷

2026-12-06。離線讀取保存的 FY2025 Coca-Cola 10-K 與 Company Facts。未新增 API 呼叫或修改正式資料映射。

## 根因

兩期 Company Facts 的 us-gaap:InterestExpense 均有 annual fact，FY2024／FY2025 為 USD 1,656／1,654 million。現有 SecCompanyFactsClient 依 CONCEPTS 選取 InterestExpense，並取得同 accession、同期間的值。

接下來 validate_facts 按所選 concept 的完整名稱在合併損益表尋找 iXBRL。原表兩列的標籤為 us-gaap:InterestExpenseNonoperating，錨點 f-144（2024）、f-143（2025）。值與期間相同，但 concept 不同。原 10-K 的 InterestExpense 出現在其他位置；驗證器限定合併損益表，故兩期都被排除。這是 Concept 對應與原表驗證之間的落差。

將已選入的原始數值送入既有訊號公式，FY2024 保障倍數 6.033816、FY2025 8.320435，low_interest_coverage 和 interest_coverage_deterioration 均 not_triggered。此步只用來核對公式與門檻，沒有將未通過原表驗證的值作為正式輸入。

## 回歸測試

tests/test_ko_interest_statement_regression.py 使用保存的原始 10-K 和 Company Facts。第一項確認資料與原表的兩種 Concept 和數值；第二項要求原表驗證後兩個訊號都 not_triggered。目前第一項通過，第二項標記 strict xfail，因現行驗證器仍拒收兩期利息費用。這保留預期行為並使未修復問題可見；之後若修復使測試 XPASS，須移除 xfail 並重新驗證。沒有繞過原表驗證，R1 架構與正式映射未改。

後續修正應先確認 InterestExpense 與 InterestExpenseNonoperating 在同一原表列、年度、單位及金額上的對應，再接受經明確核對的候選 Concept。需涵蓋概念同時存在但數值不一致及多候選的情況。
