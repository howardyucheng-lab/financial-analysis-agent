# S3 MVP｜正式驗收結果

2026-12-06。結論為 **尚未通過正式驗收**。原表勾稽、單次 API 預算閘門及多個既有流程通過。CAT Holdout 在報表解析中止，KO 流動資產出現期間錯配，剩餘查核仍待完成。

## Apple Q_DEBT_001

依原 2025 10-K 合併現金流量表的標準長債 Concept 驗證表列，重用同公司、無維度、期間、USD、縮放、呈現值與 Company Facts 核對。償還的正數 Fact 配對原表現金流出後，Python 計算時扣除該正額。Apple 無專屬對應。對照組以更改 Company Facts 金額檢查拒收。

| 需求 | 本次實際結果 |
| --- | --- |
| R1 | supported，FY2024 USD 96,662M → FY2025 USD 90,678M |
| R2 | unsupported，目前檢索取得的證據不足以支持 |
| R3 | partial，已核對發行淨額 USD 4,481M 與償還 USD 10,932M。原表錨點 f-337、f-340。+USD 467M 初步待調節。帳面額調整、融資範圍及完整原因待核對。 |

一次驗收先自動選到 FY2026，該題 R1 supported，R2/R3 缺口保留。這筆只保留為額外紀錄，計畫中的正常案例以確切 FY2025 accession 重跑確認。KO 固定債務題 R1/R3 仍 unsupported，R2 既有檢索有 FY2025 發行及償還段落，核可檔未變更。KO 模擬核可結果仍限原離線案例。R3 自動補查維持 deferred。

## 流程、缺口及阻擋項

| 階段 | 實測結果 |
| --- | --- |
| KO 固定 | 八題輸出。利息費用 R1/R2 supported，存貨／利息的既有驗證設定沿用。部分 R2 留 supported／partial／unsupported，以逐題產物為準。 |
| KO 一鍵 | 1 triggered、11 not_triggered、1 unavailable。Q_OCF_003 R1/R2 supported，報告保存。 |
| NVDA 一鍵 | 3 triggered、7 not_triggered、3 unavailable。選擇五題並產出報告；五個 R1 supported，營收 R2 partial，其餘四題 R2 缺口。 |
| CAT Holdout | 下載 10-K 與 Company Facts 後，原表 Parser 將表頭誤組為 STATEMENT 3, 2025 並拋出 ValueError，分析未進入訊號、檢索、生成。錯誤報告已保留。 |
| KO 流動資產 | Q_CA_002 p0946 明確說的是 FY2024，最終答案卻把它用作 FY2025 流動資產變動的部分原因。數值與引用 ID 可核對，財務歸因期間仍錯。 |
| KO 固定長債 | 2025 發行／償還回答有來源，另輸出 2024 提前償還及發行的描述，超出 R2 當期要求。 |

本輪即時輸出涵蓋 12/15 題、25/31 Requirements。Q_CA_001、Q_CL_001、Q_OCF_001 仍需結合保存案例核對最新版，沒有另外花費重跑。沒有宣稱每條主張或舊語意案例已完成獨立覆核。兩項確認的發布阻擋為 CAT 解析失敗及 KO 當期期間錯配。沒有發布標籤。

## 預算與版本

最初 one-click 測試有模型用量，但原 HTTP hook 未攔到實際請求，帳本為空。停止當時的 NVDA 階段。已保存用量以保守費率核算約 USD 0.103203，未完整記錄的中斷階段一併由 USD 0.200000 保留款涵蓋。無法由原帳本逐請求回證首批，亦未查核實際帳單。

將驗收 runner 改為顯式傳入計量 HTTP 客戶端，重新驗證後，Apple FY2025 與 NVDA 的實際帳本有 23 筆已結算 API 請求，CAT 未呼叫付費 API。修正後依顯示用量保守估算 USD 0.03210834。帳本合計已扣與預留 USD 0.23210834，剩餘 USD 0.76789166。Mock 測試涵蓋扣款、超額、未知用量、重試、在途保留及 Embedding。正式模型與 RAG 配置沿用其原有值。

[結構化逐題輸出與帳本摘要](formal-summary.json)。原始逐題資料、財報和帳本保留在工作區 s3-formal-run。


## BC-42／BC-43 定向重驗

CAT 表頭必須解析為有效月份與日期才可配上年度。保存原表離線擷取 8 筆資料，即時一鍵產出報告。KO R2 授權在 FY 已核對時排除只明示前期的引文；原始 RAG 與生成提示不變。離線重播確認 Q_CA_002 的 p0946 被排除，長債的 FY2025 段落保留。即時重驗 Q_CA_002 為 R1 supported、R2 unsupported；Q_DEBT_001 保留 p0510、p0511 的 FY2025 發行與償還，R1/R3 維持缺口。此規則僅涵蓋可辨識的明示前期引文。

CAT 自動選題 0 觸發、2 未觸發、11 無法評估。依計畫補驗 Q_OCF_001，取得合併 OCF 12,035M → 11,739M，但最終同時引用 Machinery, Power & Energy 部門 OCF 上升的段落 p0342。合併／部門範圍混用為新發現的驗收阻擋，另記 BC-44。最新版 pytest 145 項通過。即時涵蓋累計 13 題／27 個 Requirements；CA_001 與 CL_001 有保存案例但尚缺本輪即時輸出。

定向重驗估計費用 USD 0.03817677。帳本累計結算及預留 USD 0.27028511，剩餘 USD 0.72971489。含首批 USD 0.20 保留款。原始結果保留於工作區 s3-formal-run，更新的 formal-summary.json 保存每題與帳本資料。正式驗收仍受 BC-44 阻擋，無發布標籤。
