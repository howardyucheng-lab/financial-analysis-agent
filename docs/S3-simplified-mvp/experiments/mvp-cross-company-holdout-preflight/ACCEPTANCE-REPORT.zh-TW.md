# S3 MVP｜PEP／JNJ 有條件樣本外驗收報告

## 驗收範圍與結論

專案開發者確認七題參考後執行：PEP 五題來自已保存的自動選題，JNJ 因自動選題為零，依核准的固定題補測兩題。現有 Mini、B2、Accounting Basis、Period Alignment、Scope Authorization 與 Final Answer 設定未修改。沿用凍結 SEC 來源；**PEP 利息欄位僅在隔離驗收層從訊號計算移除**，兩個相關訊號輸出 unavailable，Q_INT_001 暫停。這是分段固定題驗收，不是不經干預的一鍵自動 E2E。

結果：7 題處理完成；14 個 Requirement 的系統狀態為 5 supported、1 partial、8 unsupported。其中唯一 supported 的 R2 是 Python 對 PEP 流動負債原表／日期的客觀確認；5 題需要管理層語意的 R2 均未支持。**沒有產生任何 LLM 財務原因主張**，故本次不能據此計算 Final Answer 主張正確率，或宣稱已證明系統能可靠生成有引用的語意回答。結果仍需人員核對。

## A. 財務數值與口徑

| 公司／題 | 結果 |
| --- | --- |
| PEP Q_REV／Q_OPI／Q_NET | R1 supported；兩期營收、營業利益及歸母淨利與核對原表數值一致，淨利保留母公司口徑。 |
| PEP Q_CA | R1 partial；只保留可驗證項目，存貨等組成／總額因來源小計不完整而留缺口。 |
| PEP Q_CL | R1、R2 supported；2025 年短期債務 6,861M、應付及其他流動負債 25,903M、總計 32,764M 與合併原表一致，保留來源與日期。 |
| JNJ Q_REV／Q_OCF | 兩題 R1 均 data_unavailable，未由模型補造數值；原表存在兩期收入及 OCF 數字。 |

PEP 原始自動訊號為 3 triggered、5 not triggered、5 unavailable，但其中利息保障使用「淨利息費用及其他」並非已驗證獨立利息費用，BC-46 保留 Release Blocker。驗收執行時該兩項訊號改為 unavailable；Q_INT 未執行。此隔離防護不代表正式映射已修正。JNJ 原始自動結果為 0 triggered、2 not triggered、11 unavailable；固定題不能算作自動選題成功。

## B. Retrieval 與 Evidence Evaluation

- PEP Q_OPI：原財報存在直接討論合併營業利益下降及抵銷的 `live-p0276`，本題 Top 15 未包含它；Mini／Sol 只得到局部段落，最終保留 R2 缺口。這是已核對來源相對本次 Top 15 的檢索遺漏，不代表整份財報缺乏揭露。
- JNJ Q_REV：原財報 `live-p0224` 對全公司營收成長的收購／出售影響提供具體部分資訊，本題 Top 15 未包含它；輸出保留 R2 缺口。此段只支持局部因素，不自動代表完整解釋。
- JNJ Q_OCF：Top 15 有 `live-p0306` 引導句，但其後的當期現金流組成在原表中；現有段落檢索未提供表格內容。當期組成不等於年變動原因，R2 不足的保守結果合理；是否另有充分的年變動說明尚未完成全文件人工核對。
- PEP Q_REV：Mini 找到五段分部說明並評 partial；Python 均回範圍未確認。原財報合併分析指向 Segment Review 作營收驅動資料，這些局部段落是否可連同原始上下文作有效 partial，須人員逐筆確認；暫記**可能誤拒**，不能計為已確認數量。

其他未選段落或等效證據可能存在；不得將已知段落未入 Top 15 等同沒有其他支持，也不根據模型自評給出整體 Recall。

## C. Scope Authorization 與 Human Review

本次沒有語意段落通過最後授權，故未觀察到 CAT 型的實際錯誤語意授權；這不證明防護對其他樣本可靠。PEP Q_REV 的五筆被拒來源、PEP Q_OPI 一筆與 JNJ Q_OCF 一筆在各題 JSON `scope_authorization` 內保留原文、來源、章節與原因，但 Markdown 報告不列出它們；BC-47 在第二家公司／案例再次暴露，人工僅看報告仍無法直接覆核被拒資料。

實際 metadata 亦有繼承錯誤：PEP 原始管理討論中 `IB Franchise`、`PBNA` 為不同事業群，但 `p0294` 路徑誤顯示 `PBNA → IB Franchise`；合併現金流討論 `p0346` 路徑殘留 `EMEA → Operating Activities`。本次 p0346 沒有被授權用作原因，不能聲稱已造成錯誤主張；錯誤上下文可能影響後續範圍判斷，待修正與回歸。BC-48 的局部與合併字樣混雜案例仍只是模擬，不可升格成實際錯誤授權。

## D. Final Answer、引用與缺口

PEP Q_CL 由 Python 顯示已驗證數值與來源；其他題目的資訊缺口均列入 Registry。7 題 LLM `claims` 數量皆為 0，且沒有執行 LLM Final Answer Generator（沒有獲授權的語意證據）；因此引用／主張一致性為 **Not Observable**，不是「零錯誤」。目前既無觀察到捏造語意主張，也尚未驗證有支持證據時模型能不超出授權範圍。

報告的缺口類別已記錄：PEP Q_CA 的數值來源不足為 `data_unavailable`，其餘未支持的語意事項為 `evidence_insufficient`；JNJ 兩題 R1 為 `data_unavailable`、R2 為 `evidence_insufficient`。注意 JNJ 的 unavailable 不等於原始 10-K 沒有數字。

## E. 費用、時間與限制

實際共 36 次受閘門管理的 API 呼叫：Embedding 185,966 input tokens（29 次）、Mini 13,895 input／3,793 output（6 次）、Sol 2,168 input／241 output（1 次，其中 reasoning 24）。共享 Ledger 以保守費率結算 **USD 0.04281747**；按標準費率及回報 cache usage 估算約 **USD 0.037396**，兩者均非實際帳單。共有約 USD 0.23850 共享額度尚未使用或預留。

原 USD 0.12 次級上限阻擋 PEP 第二題的 Sol 保守預留；依核准的 USD 0.50 上限將本輪限制調至 USD 0.20，仍保留約 USD 0.0813 給 CAT。初次停止時 PEP Q_OPI 的 Mini 已呼叫但題目 JSON 尚未落盤；續跑必須重新 Embedding 及重跑該次 Mini（記入上述成本），其第一次中間輸出不可重現。整段 E2E 牆鐘時間未完整量測；所存節點顯示各次檢索約 0.02–0.04 秒、完成的 Mini 約 2.6–4.3 秒、Sol 約 3.94 秒，Embedding 與結構化處理另見 `run.json`。

## Release 判斷與最小後續修正

- **明確阻礙：BC-46** — PEP 的淨利息及其他項目不能直接作獨立利息費用；正式流程仍未修復，只在本次隔離驗收層暫停。應以原表名稱與會計口徑建立共通驗證，缺少可靠值時顯示 unavailable，再跨公司測試。
- **明確阻礙：BC-47／Human Review** — 已拒證據在 JSON 卻不出現在報告，不符合已確認的報告式人工覆核要求。最小修正是在報告呈現來源、原文、section_path、拒絕原因及未授權狀態，禁止讓它成為已支持主張。
- **待決定的證據完整性風險** — PEP section_path 誤繼承已實際重現；需修正同層／上層切換後做跨公司回歸。BC-48 屬模擬風險，尚非本次真實錯誤授權。
- **驗收尚未滿足** — 五個語意 R2 都未有支持結果，Final Answer 語意主張未產生；需對有合法支持性證據的案例完成獨立 Final Answer／引用覆核，不能以零主張或 `completed` 視為通過。
- **可保留的限制** — 原表有資料而目前映射 unavailable、檢索漏證但清楚保留缺口、JNJ 固定題與自動選題分開、未經證實的 PEP partial，均可作已揭露限制；是否在業務上可接受仍由查核人員決定。進階 Scope 自動發現、額外語意搜尋及自主補查維持 deferred。

本輪到此停止；未修改正式 Prompt、Router、RAG 排序、Concept Mapping 或正式架構，未為 PEP／JNJ 增加正式公司規則。參考檔、已核准 Golden 指紋、每題候選、模型 raw、來源與用量保存在本實驗目錄。
