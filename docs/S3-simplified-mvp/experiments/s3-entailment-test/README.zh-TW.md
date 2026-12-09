# S3｜Evidence Entailment 對照

2026-12-05。五組固定案例，各以 Mini 一次產生 D1（無示例）與 D2（四個虛構示例），使用相同查核題及候選段落。D 新增支持主張和逐字引用、是否回答 Requirement 欄位；支援判斷依模型結構化輸出與逐字引用客觀驗證。比較 A／B／C 的保存結果，A 是先前一致性 Prompt 的保存回應。D 的 Schema 與 Prompt 均不同，無法單獨歸因於提示內容。

| 固定案例 | A | B | C | D1 | D2 |
| --- | --- | --- | --- | --- | --- |
| NVIDIA 營收 p0428 | 未授權 | 未授權 | 錯誤授權 | context，未授權；關係與 role 不一致 | 未授權 |
| Microsoft OPM | 錯誤 partial | 錯誤 partial，路由候選 | 錯誤 partial | 錯誤 partial | 錯誤 partial |
| Apple 區域營收 | partial 保留 | partial 保留 | partial 保留 | partial 保留，背景角色與關係不一致 | partial 保留 |
| Starbucks 期末存貨 | A 原案例排除 | 錯誤 partial，路由候選 | 錯誤 partial | 錯誤 partial | 錯誤 partial |
| Starbucks OCF | supported 保留 | supported 保留 | supported 保留 | 模型 supported，但引文非逐字，未授權 | 模型 supported，但引文非逐字，未授權 |

D1、D2 對 Microsoft OPM 與 Starbucks 存貨各有兩項錯誤支持。兩組都將 Starbucks OCF 的原文用省略號重寫，無法在原文逐字找到，客觀引用驗證因而拒絕已知有效證據。此情況在 Registry 應保留未確認缺口。D1 的 NVIDIA、Apple link 有 answer_relation 與 role 不一致，D2 的 NVIDIA 有效保留區域 partial，但尚不足以補救其他錯誤。

路由只依結構化欄位及客觀引文驗證：D1 三題、D2 一題出現待覆核旗標；兩組 Microsoft 與存貨錯誤因模型欄位自洽而未觸發。沒有實際呼叫 Sol，因此不能把旗標當成錯誤已被修正。

D1 共輸入 9,967、輸出 5,517 Tokens，估算 USD 0.03230，單次延遲中位數 8.45 秒；D2 共輸入 10,692、輸出 4,298 Tokens，估算 USD 0.02736，中位數 6.68 秒。新增十次 Mini 呼叫，沒有 Final Answer 或 Sol 呼叫。

五組各一次，無法得出跨公司可靠率。依專案開發者的停止條件，此方向沒有觀察到整體實質改善，停止作為本階段 MVP 優化；正式 S3、Router 及模型設定未改。comparison.json 保存逐題三組舊結果、D 輸出、引文檢查與路由；raw/ 保存模型原始回應。
