# S3 MVP｜Step 5 Final Answer 驗收

## 結果

2026-12-07，CAT Direct 與 Apple Americas Partial 兩筆指定 Final Answer 均通過逐主張覆核。兩筆各執行一次現行 Final Answer Generator，沿用保存的檢索順序及 Mini 輸出，以凍結版本重新執行 Python 的原表核對、授權、Requirement Registry 和報告流程。沒有新增 SEC、Embedding、Mini 評估或 Sol 呼叫。

正式內容指紋為 `510d530ba595fbbae6ab130babf22987ddd90bfbcd28605bd961fb1dcb029dc8`，以當前工作目錄的 60 份正式程式與配置內容計算。另保存 Git HEAD、Prompt、Schema、來源和測試指紋。完整回歸 **177 項通過**。正式執行依賴沒有載入 Scope Override，BC-46 至 BC-49 仍在現行流程。[架構決策](SCOPE-DECISION.zh-TW.md) · [正式指紋](fingerprint.json) · [回歸測試](regression.xml)

## 逐主張覆核

| 案例／主張 | 原文、範圍與數值核對 | 判定 |
| --- | --- | --- |
| CAT 唯一模型主張，FY2025 合併 OCF 較 FY2024 減少 USD 296M | p0323 明示合併 OCF 由 USD 12,035M 降至 11,739M。原表 f-393／f-392 支持兩期金額；差額為 296M。p0323 直接將下降主要歸因於扣除非現金項目影響後的稅前利潤較低，現金稅款較低和應計工資、薪資及員工福利變動為部分抵銷。回答保留管理階層歸因，方向、期間、分類及抵銷因素一致。 | 通過，Direct。單一引用 p0323 支持該主張各項內容。 |
| Apple 唯一模型主張的兩期合併數值 | 引用的合併損益表列與 f-79／f-78 均支持 FY2024 USD 391,035M、FY2025 USD 416,161M。兩期同公司、年度、幣別與合併口徑。 | 通過，數值由 Python 原表證據支持。 |
| Apple 同一主張的區域原因及缺口 | p0287 明示 FY2025 對 FY2024 的 Americas 淨銷售成長主要來自 iPhone 和服務，匯率造成不利影響。回答將這些因素限定在 Americas，合併營收原因仍列為未確認。匯率表述保留抵銷方向，沒有加上金額。 | 通過，合併 R2 維持 Partial，保留 evidence_insufficient。 |

CAT MP&E p0342 只出現在報告的未授權區塊。該區顯示逐字原文、同申報來源、MD&A 章節及 `different_financial_scope`，並說明不能作為合併支持。p0342 未進入 Final Answer 的授權輸入、證據清單或主張引用。該 Mini 連結的額外限制欄本來為空；此案例的限制由範圍不相符理由表達。Apple p0203 為早期 Context 排除，未進入支持性證據。BC-47 的範圍仍限於進入 `scope_authorization` 的拒絕項目。

[CAT 原始模型輸出](live/CAT/final-raw.json) · [CAT 逐項輸出](live/CAT/Q_OCF_001.json) · [CAT 人工覆核報告](live/CAT/report.md)

[Apple 原始模型輸出](live/AAPL/final-raw.json) · [Apple 逐項輸出](live/AAPL/Q_REV_001.json) · [Apple 人工覆核報告](live/AAPL/report.md)

## 保存資料相容性與成本

CAT 保存的 15 段均對應現行解析結果，p0323 和 p0342 的章節未改。Apple 歷史 p0287 以逐字文字對應現行 p0208，章節補為 `Item 7. MD&A → Segment Operating Performance`。Apple 兩個未提名為支持證據的歷史候選無法唯一對應，本輪不使用它們。此次只在重播副本更新 metadata。舊快取若存有 stale `section_path`，應在重用時依同一 filing 及逐字文字更新；原文和向量相容時可沿用原向量。原歷史快取與輸出皆留存。[相容性映射與驗收輸入](preflight.json)

| 呼叫 | 輸入／輸出 tokens | 延遲（秒） | 帳本估算（USD） |
| --- | ---: | ---: | ---: |
| CAT Final Answer | 2,292／99 | 2.14 | 0.00216450 |
| Apple Final Answer | 2,252／169 | 1.58 | 0.00244950 |
| **合計** | **4,544／268** | **3.72** | **0.00461400** |

兩次請求事前保守預留合計 USD 0.04451250。共享預算由 USD 0.21008513 可用餘額降至 USD 0.20547113。既有不明用量預留仍計入；費用為帳本估算。[費用摘要](live/summary.json)

Step 5 完成並停在指定兩筆驗收。Step 6 的 PEP／JNJ 財務數據缺失診斷待專案開發者確認後開始。
