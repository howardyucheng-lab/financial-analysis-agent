# S3｜BC-53 通用流動科目區塊

2026-12-09。新增既有合併資產負債表內的流動區塊辨識，未改訊號公式、題庫、模型或 Scope Authorization。執行範圍為保存財報離線驗證。

## 規則

1. 已唯一定位合併資產負債表，且有明示 Current Assets／Current Liabilities 表頭時，保留原有路徑。
2. 缺少明示表頭時，以唯一的 Assets／Liabilities 大標為候選起點，並要求唯一、列名與 iXBRL 科目均對應的流動小計終點。區塊必須連續。下列情況會讓整段保留缺口：
   - 任何有文字但沒有數值標記的列，包括寫在其他欄的分組名稱。
   - 未核對列。
   - 列名以 Total 或 Subtotal 開頭的中間小計。
   - 少數明確的非流動科目，或 us-gaap 科目名含 Noncurrent。

   非流動科目名單並不完整，公司自訂科目也不檢查名稱。能擋住其他非流動列，主要靠下一條的加總勾稽。
3. 每列沿用現有原表、非維度 context、日期、USD、符號及金額核對。組成加總必須與原表流動小計完全一致。已知的現金加短期投資小計，若列名不以 Total 開頭，會沿用既有勾稽排除後再加總；以 Total 開頭的小計則依上一條保留缺口。任何一列無法重驗，這條備援不提供組成。已驗證的篩選總額仍走原路徑。

規則無公司或題目特例。只支援可辨識的區塊及已知小計型態，其他版面仍可能需要人工覆核。

## 離線結果

| 驗收 | 結果 |
| --- | --- |
| MDLZ 流動資產 | Q_CA_001 原表需求通過，5 筆組成合計 USD 12,951M，另保留小計及引文 |
| MDLZ 流動負債 | Q_CL_001 原表需求通過，6 筆組成合計 USD 21,864M，另保留小計及引文 |
| 既有版型 | Starbucks／PEP 的 CA、CL 保存結果比對，核對原表列及需求狀態 |
| 反例 | 刻意設定錯期、錯幣、PP&E 非流動科目、組成和不符、分組插入、重複總計列，檢查備援拒絕。「重複」案例是兩列流動總計，不是中間小計 |
| 完整回歸 | 205 通過，0 失敗，220.43 秒。見 [pytest XML](regression-final.xml) |
| API、模型、檢索成效 | 新增 API 0 次、費用 USD 0。沒有重跑 E2E，檢索與敘事正確率 N/A |

[MDLZ 逐列原表輸出](mdlz-offline.json) · [實作](../stage7-costco-holdout/prototype.py) · [離線回歸](../../../../tests/test_s3_current_subtotal_boundaries.py)

## Claude 覆核後補驗

完整離線回歸 207 項通過，0 失敗、0 錯誤、0 跳過，326.67 秒。[pytest XML](regression-reviewed.xml)

- 區間內的無標記列須整列無文字才會略過。新增第二欄分組文字拒絕與空白分隔列接受兩項反例。第一次歷史回歸的分組列原在小計後，修正 fixture 後才在小計前測試；兩次結果均保留，新的跨欄反例另行補上。
- MDLZ 以保存原表重新產出結構化資料，僅 CA／CL 兩題改變。用保存的候選段落替代檢索節點後，兩題經 compiled Question Subgraph 的原表驗證、Registry 與 Composer 組裝均為 Answered，0 缺口、0 因果主張、0 模型呼叫。原表錨點保留在結構化列；現有下游 Evidence URL 指向申報文件，逐列錨點另附於重播產物。此測試涵蓋客觀題下游，未重跑敘事推論或完整 E2E。[重播程式](replay_objective.py) · [結果與 Trace](objective-replay.json)
- 依 MDLZ E2E 指紋的 67 個 runtime 路徑建立待複核快照，逐檔重驗壓縮檔雜湊，只有原表解析檔與舊 E2E 指紋不同。舊解析檔只留下歷史雜湊，無法從此快照逐位元重建。 [新快照指紋](reviewed-candidate-fingerprint.json) · [Runtime 原始碼](runtime-source.zip)

## 凍結

2026-12-09，Claude 第二輪唯讀覆核通過，專案開發者同意凍結 runtime SHA-256 `db64f0fd29ce1b56c9c26222d80ac681adbf58a582ea098480b16a9ed59d64c2`。指紋狀態已改為凍結。BC-53 測試、`regression-reviewed.xml`、`objective-replay.json`、重播程式及 `mdlz-offline.json` 的雜湊另外記錄在 `validation_artifacts_sha256`，不計入 runtime 樹雜湊。

| 複核項目 | 結果 |
| --- | --- |
| 跨欄防護 | 分組文字在第二欄、第三欄或 `<th>` 時保留缺口；只有 `$` 的列保留缺口；只有空白的分隔列可略過 |
| 離線重播 | 封鎖 API 後重跑 `replay_objective.py`，輸出與保存檔相同 |
| 快照 | 67 個路徑與工作樹及壓縮檔逐檔一致，樹雜湊可重算 |

已知限制如下，只會造成缺口，不會錯誤納入：
- 以 Total 開頭的重複小計會讓整段放棄，不是排除後再加總。
- 非流動科目的攔截主要靠組成加總須與小計一致。
- 表頭含不換行空白時可能兩條路徑都不收集。

Composer 不顯示 CA／CL 組成加總，Starbucks／PEP 也相同。下一步是正式 E2E，需專案開發者另行授權對象與金額。
