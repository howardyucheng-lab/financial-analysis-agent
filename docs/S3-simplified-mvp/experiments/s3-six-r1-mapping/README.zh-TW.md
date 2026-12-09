# S3｜六題 R1 財務資料映射

2026-12-05。以已保存的 Coca-Cola FY2024、FY2025 原始 10-K 和篩選事實執行離線驗證。R1 取用同一申報文件的 Company Facts，重用原財報 iXBRL context／科目／USD 檢查，並把原表 fact anchor 傳入。兩期缺項、年度資料缺少起始日、期間重疊或淨利率分母為零都保留 data_unavailable。R2 沿用現有題意及檢索，這次使用模擬空證據觀察 Registry，沒有呼叫 LLM。

| 題目 | 兩期或計算結果 | R1 |
| --- | --- | --- |
| Q_NET_001 | 歸屬母公司淨利變動 +USD 2.476B，+23.29% | supported |
| Q_OPI_001 | 營業利益變動 +USD 3.770B，+37.73% | supported |
| Q_NPM_001 | 22.59% → 27.34%，+4.75 個百分點 | supported |
| Q_AR_001 | 應收帳款變動 -USD 0.531B，-14.88% | supported |
| Q_CA_002 | 流動資產變動 +USD 5.047B，+19.41% | supported |
| Q_CL_002 | 流動負債變動 -USD 3.968B，-15.72% | supported |

Q_NET_001 與 Q_NPM_001 的淨利是歸屬母公司股東淨利，明確標示，和現金流量表調節所需的合併 ProfitLoss 區分。淨利率使用同期間營收和該淨利計算。變動金額、變動率及百分點變化保留輸入來源、期間與單位。前期數值為零時不輸出不可計算的比率，保留缺口。

Q_AR_001、Q_CA_002、Q_CL_002 原本沒有固定需求，已各新增 R1／R2 草稿；其餘三題沿用已有需求，不改題意。六題均提供固定題執行入口。覆蓋清單的 R1 映射從 7/15 增至 13/15。Q_INT_001、Q_DEBT_001 仍待後續映射。覆蓋狀態維持 partially_implemented，因其他公司、財報格式和 R2 原文仍需回歸。

離線六題 Registry 均正確保留 R1 supported 及測試用 R2 缺口，計算以獨立數字核對。缺收入、零分母和不同起始日均拒絕完整結果。既有 Registry 與 Summary 測試 8 項通過。新增 LLM 呼叫 0，檢索排序、Evaluator、Router 和模型配置不變。保存的 offline-results.json 含各數值、原表錨點與 Registry。


## Q_INT_001 R1 補充（2026-12-06）

Coca-Cola FY2024、FY2025 兩筆已核可的 InterestExpenseNonoperating 經既有 Concept Discovery 確認，Q_INT_001 固定映射現在可消費這兩筆原表已驗證事實。R1 取得 1,656M、1,654M；Python 計算變動 -2M、年增率 -0.1207729%。整合兩期營業利益後，利息保障倍數為 6.0338×、8.3204×，low_interest_coverage 與 interest_coverage_deterioration 均為 not_triggered。

單題回歸 1 passed、1 xfailed。Xfail 明確保護「原始未核可 InterestExpense 概念不可直接通過原表驗證」。另跑 Registry 回歸 5 passed。測試沒有 LLM 或 SEC API 呼叫，使用保存資料。核可僅限這兩筆 Coca-Cola 同來源、期間及金額，不能推廣成其他公司通用 Concept alias。
