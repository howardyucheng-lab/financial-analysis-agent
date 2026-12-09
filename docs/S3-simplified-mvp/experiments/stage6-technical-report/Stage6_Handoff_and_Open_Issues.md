# Stage 6 Handoff and Open Issues

| 項目 | 決策與驗收邊界 |
|---|---|
| Fixed-Case Integration Validated | 保存 Stage 6C 定稿、18 題 Claim Audit、原表快照與已驗證數值。完整答案 11/18，允許清楚 R2 缺口時可靠答案 18/18。 |
| Partially Validated | R2 支持僅 11/18。以可引用的直接揭露為準，七題保留缺口。 |
| Stage 7 數值 Holdout 已結案 | Microsoft 原始失敗保留，修正後回歸兩路各 6/6；Costco 凍結後首測兩路各 6/6，19 筆期間值一致。完整問答泛化尚未驗證。 |
| Not Production Validated | 隔離實驗維持現狀。正式流程的部署、監控、全量資料與營運風險待單獨驗收。 |

凍結本輪 A15 候選配置、Cross-Encoder revision、Merger 名額與保護規則、Stage 6B Canonical Mapping、既有題庫及 Golden Cases。保留原始 Claim Audit 和 Walmart 修正版本供稽核。現在的 R2 缺口是可接受的產品輸出條件，結案門檻無須要求所有原因都有揭露。

後續若啟動泛化，使用未參與開發的申報文件，先分辨原表存在但定位失敗、原本未揭露、資料不適用。Stage 7 已完成 Microsoft 修正與 Costco 數值驗收。若進入正式整合，先以固定案例核對入口產出的已驗證數值、原表引用及缺口。正式上線另訂 cache 更新、失敗重跑、模型成本與延遲門檻。[結案原始證據](../s3-stage6c-integration/final/closeout.json)
