# S3｜會計年度 metadata

本期由原 10-K 的 DocumentFiscalYearFocus、DocumentPeriodEndDate、DocumentFiscalPeriodFocus 取得，前期由 SEC submissions 中相同公司、前期期末日、在本期申報日或之前申報的 10-K 取得並獨立讀取以上欄位。保存各自來源網址。前期沒有結果時，手動值標記 unverified，未提供時標記 unavailable；手動值與可取得的來源衝突則報錯。

| 公司 | 本期 FY／結束日 | 前期 FY／結束日 |
| --- | --- | --- |
| NVIDIA | 2025／2025-01-26 | 2024／2024-01-28 |
| Microsoft | 2025／2025-06-30 | 2024／2024-06-30 |
| Walmart | 2025／2025-01-31 | 2024／2024-01-31 |
| Target | 2025／2026-01-31 | 2024／2025-02-01 |

四家公司均直接讀取本期與前期原始 SEC 10-K 的三個欄位，核對期末日；人工錯誤年度輸入均被拒絕，缺失前期來源的 fallback 標記為未驗證。NVIDIA 額外用模擬模型及候選檢查檢索字串與 Final Answer payload 取得同一組 FY 和期末日，未發生模型呼叫。四家公司本期、前期財務科目開始日與檢索內容未各自做完整線上回歸。

Retrieval 查詢只附加來源已驗證的 FY 和兩個期末日，Final Answer 收到各自的驗證狀態及來源。數值列沿用原財務期間檢查；已驗證的期間起始日會彙整至 metadata，並保留每個財務科目的原始起始日。尚未自動查找 SEC submissions 歷史分頁。本期財報不存在或欄位不完整時，手動標籤為未驗證；有資料的來源衝突會報錯。FY 未驗證時，檢索不加入該 FY。既有 MVP v1 腳本另存供回退。
