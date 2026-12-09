# S3｜Starbucks FY2025 LangGraph 最終 E2E 驗收

2026-12-08。執行 **一次** Starbucks FY2025 正式一鍵 Graph E2E，11 題全數完成。遷移版內容指紋 **c4c4a25b7e438fb04585260265fe427e3294978724340914c0f471538bf246b3** 執行前後一致。使用已核對、鎖定 0000829224-25-000114 的 FY2025 10-K、FY2024 對照 10-K 與 Company Facts。SEC 回應使用保存資料，驗收範圍為既有公司 source replay 回歸。財報向量、查詢向量及模型回應均為新執行，沒有注入標註或歷史衍生資料。

正式一鍵派送至 run_s3_graph.py，compiled Company Graph 實際走 1 次 SEC 取得、驗證、訊號、選題、索引，11 次逐題子圖與收集，再產出原報告及 Composer。沒有逾時、重試或重跑。已發現一個合併營業利益率證據的可重現授權缺口，登記 BC-51；本輪保留規則與執行結果。

[候選版與來源核對](preflight.json) · [一鍵派送](one-click-dispatch.json) · [實際節點 trace](live-01/workflow-trace.json) · [正式報告](live-01/report.md) · [Composer Markdown](live-01/composer/investigation-report.md) · [Composer JSON](live-01/composer/investigation-report.json)

## 遷移前後 Evaluation Scorecard

| 指標 | 原循序 CLI | 本次 LangGraph | 依據與適用範圍 |
| --- | ---: | ---: | --- |
| 原表財務數值正確率 | 22/22 | **22/22** | 兩期篩選事實的原表錨點、期間、幣別、Concept、數值及合併 context |
| 訊號計算覆蓋／判定正確率 | 13/13、13/13 | **13/13、13/13** | 依原表數值獨立重算，兩次均 7 項觸發、6 項未觸發 |
| 自動選題及執行 | 11/11 | **11/11** | 篩選與選題 JSON 完全一致 |
| 財報索引／批次 | 1／5 | **1／5** | 公司 trace 與帳本；另有 11 次查詢 Embedding |
| Strict Recall／Precision@15 | 3/4、3/135 | **3/4、3/135** | 九道敘事題、固定且仍 provisional 的正例 |
| Inclusive Recall／Precision@15 | 7/23、7/135 | **7/23、7/135** | 包含原表中兩筆未進段落索引的融資列 |
| Strict Hit Rate／MRR | 3/4、0.3583 | **3/4、0.3583** | 4 題有 Direct，RR 合計 1.4333 |
| Inclusive Hit Rate／MRR | 5/6、0.2794 | **5/6、0.2794** | 6 題有 Direct 或 Partial，RR 合計 1.6762 |
| Mini 明列證據角色正確率 | 5/13 | **4/13** | 只比較可逐筆比對的 R2 模型連結角色，provisional |
| Requirement 分布 | 14 Supported／2 Partial／7 Unsupported | **13／2／8** | 各 23 項；只有 Q_OPM_001 R2 從 Supported 變 Unsupported |
| 敘事 Final Answer／回答覆蓋 | 2 次、2/9 | **1 次、1/9** | 新答覆保留 OPI 數值；本次生成的因果解釋為 0/9 |
| 最終主張／引用正確率 | 3/3、5/5 | **1/1、3/3** | 新主張的原文與兩期原表核對，引用按使用次數計 |
| 錯誤授權／未授權因果主張 | 0/2、0 | **0/1、0** | 已授權敘事證據分母；不能外推至未生成題目的敘事正確率 |
| API 次數、成本及牆鐘 | 31、USD 0.11408709、116.68 秒 | **30、USD 0.11023359、115.48 秒** | 保存 SEC 回應的 E2E，帳本估算 |

Strict／Inclusive Recall 的宏平均仍為 **75.00%（4 題）／46.39%（6 題）**，微平均 **75.00%（3／4）／30.43%（7／23）**。各題分子分母、原文、相似度與 N/A 保存在比較檔。Q_CA／Q_CL 是 Python 客觀查核題，未納入敘事平均，也都沒有 Mini、Sol 或 Final 節點。兩次已知正例的勝負一致。

## 編排、排名與模型輸出差異

- **編排核對通過。** 逐題財務指標一致，11 個問題的 trace 與實際模型節點一致。Sol 仍只由 T3 啟動 4 次（OPM、OPI、NET、INT）。Graph 只建一次文件索引，原生報告與 Composer 均包含 11 題。
- **排名有小幅波動，已核對的 Recall 不變。** 3／11 題排名 ID 順序完全一致，OPI 的兩個非正例互換位置，其餘七題以封面年度文字 p0002 取代 p0020，均為報導年度背景。敘事評分中五次新入榜的 p0002 均經原文確認只列財年，並不解釋原因。兩案使用相同文件、查詢和檢索規則，已觀察到新 Embedding 回應的分數差異，服務端差異原因未驗證。
- **OPM 的根因定位在 Sol 引文邊界與 Scope Gate。** 相同 Mini 候選都有 p0273，Sol 均評 Direct。舊引文包含開頭的合併營業利益句，本次引文從下一句的營業利益率起。用同一候選及現行 Python Scope 離線重播兩個逐字摘錄，舊版判 \`explicit_consolidated\`，新摘錄判 \`unconfirmed_financial_scope\`。OPM 因而未進組答，保留原因缺口。這是已識別合併脈絡的誤拒，未產生錯誤主張。
- **OPI 的新組答只談財務事實。** p0273 Partial 保留，其他三段局部提名被拒。唯一主張為 FY2024 合併營業利益約 USD 5.4B 至 FY2025 約 2.9B，與原表精確金額 USD 5,408.8M／2,936.6M 及原文一致。未把營業利益率原因外推為營業利益原因。
- **原已知限制維持。** REV 的 p0279 未進 Top 15；OCF、INT 已命中仍被 Scope 排除；INV 保留期末餘額與現金流口徑差異及原因缺口；DEBT 保留 USD 7.9M 勾稽差額。沒有重開分析型表格、Scope Override 或其他實驗。

[財務、訊號及節點核對](audit.json) · [逐題兩版比較與 provisional 評估](comparison.json) · [主張、三筆引用與 Scope 差分重播](claim-and-scope-review.json)

## 用量、延遲與停止

| 階段 | 次數 | 輸入／輸出 tokens | HTTP 累計秒 | 帳本估算 USD |
| --- | ---: | ---: | ---: | ---: |
| Embedding | 16 | 50,567／0 | 23.57 | 0.00101134 |
| Mini | 9 | 22,695／6,449 | 34.47 | 0.04604175 |
| Sol | 4 | 8,701／1,668 | 43.15 | 0.06018500 |
| Final Answer | 1 | 2,884／185 | 1.62 | 0.00299550 |
| **合計** | **30** | **84,847／8,302** | **102.82** | **0.11023359** |

全流程 **115.48 秒**。執行前獨立 E2E 帳本可用 USD 1.83836359，本次單輪硬上限 USD 0.50，執行後可用 **USD 1.72813000**。新增 SEC 請求為 0。每筆請求的預留、結算與原始模型回應均留存。[原始帳本及節點耗時](execution.json)

正式一鍵編排及產出驗證完成，BC-51 由人工覆核決定是否接受為已知限制。本次停止於驗收及紀錄，未修改正式版、修正 Scope 或重跑。
