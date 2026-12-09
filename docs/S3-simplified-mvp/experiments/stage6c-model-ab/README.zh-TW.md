# Stage 6C｜Evidence Evaluator 模型 A/B

以 Evidence Span Extraction B 的五組固定輸入比較 GPT-5.4 Mini（A，既有原始回應，reasoning effort 為 none）和 GPT-6.2 Sol（B，本次實際呼叫，medium）。離線逐題核對 Prompt、Payload、Evidence 索引和原文完全一致。兩組沿用 Chat Completions、Strict JSON Schema、2,600 輸出 Token 上限及同一來源覆核 Guard。Final Answer、Retrieval、Merger 與正式 S3 維持既有實作。本輪未執行 Final Answer Generator。

## 逐題結果

| 固定案例 | A 角色／Requirement | B 角色／Requirement | 原文核對 |
| --- | --- | --- | --- |
| Walmart p0443／存貨 | partial／unsupported | partial／partial | B 保留銷售成長、部分抵銷的方向，以及存貨和應收款合併揭露的限制。 |
| Starbucks p0487／存貨 | partial／partial | context／unsupported | B 正確保留缺口且未列為支持性引用。依固定判準，角色應為 incompatible。 |
| Starbucks p0648／存貨 | partial／unsupported（仍列支持性引用） | context／unsupported | 一般政策及準備金額未解釋期末存貨變動，B 正確未列為支持性引用。 |
| Starbucks p0487／OCF | direct／supported | direct／supported | 兩組皆保留當期主因及抵銷因素。 |
| Costco／淨銷售 | direct／supported | direct／supported | 兩組皆保留可比較銷售與新倉庫等原因。 |

A／B 的 Schema、基礎口徑、逐字引文均為 5/5。三個固定的原因或關係引文查核均為 3/3。角色命中由 3/5 升至 4/5，Requirement 狀態與支持性引用同時正確由 2/5 升至 5/5。使用暫定原文覆核重播同一 Guard，兩組結果均依次為 partial、incompatible、context、supported、supported。移除來源覆核輸入後，兩組都保留 unresolved。

## API 相容性與成本

| 每組五案例 | A | B |
| --- | ---: | ---: |
| Input tokens | 4,277 | 4,277 |
| Output tokens | 1,264 | 1,685 |
| Reasoning tokens（API 回報） | 0 | 0 |
| Token 總計 | 5,541 | 5,962 |
| 依實測用量與官方牌價估價（USD） | 0.00890 | 0.02540 |
| 單次請求延遲中位數 | 2.26 s | 6.91 s |

API 接受 B 的 model 與 medium 設定，五次呼叫均得到可解析的結構化回應。兩組未回報快取命中及 reasoning tokens，API 欄位不足以確認內部推理資源。成本以每百萬 Token 的 Input／Output 牌價計算，A 為 USD 0.75／4.50，B 為 USD 2／10。未取得帳單。A 是歷史五次呼叫，本輪新增呼叫五次，網路與服務延遲未控制。[官方 API 定價](https://developers.openai.com/api/docs/pricing)

## 改善幅度與成本分析

### 判斷品質

| 驗收指標 | Mini | Sol | 改善幅度 |
| --- | ---: | ---: | ---: |
| Support Role 正確 | 3/5（60%） | 4/5（80%） | +20 個百分點，增加 1 題 |
| Requirement Status 與支持性引用同時正確 | 2/5（40%） | 5/5（100%） | +60 個百分點，增加 3 題 |
| 會計口徑辨識、Schema、逐字引文 | 各 5/5 | 各 5/5 | 0 個百分點 |
| 主要引文完整性 | 3/3 | 3/3 | 0 個百分點 |

三題 Requirement 判斷改善都出現在存貨案例。Walmart p0443 恢復合理的部分支持；Starbucks p0487 與 p0648 去除了不適用的支持性引用。p0487 的角色仍應判為 incompatible，Sol 判為 context。兩組在輸入暫定原文覆核後，Guard 最終結果相同。本輪觀察到的收益在 Evaluator 輸出層，最終回答品質與跨公司效益尚待驗證。

### 費用與延遲

| 指標 | Mini | Sol | 差額 |
| --- | ---: | ---: | ---: |
| 五題 API 成本估算（USD） | 0.00889575 | 0.02540400 | +0.01650825（+185.6%） |
| 每題平均 API 成本估算（USD） | 0.00177915 | 0.00508080 | +0.00330165 |
| 1,000 次 Evaluator 呼叫推估（USD） | 1.78 | 5.08 | +3.30 |
| 輸出 Tokens | 1,264 | 1,685 | +421（+33.3%） |
| 總 Tokens | 5,541 | 5,962 | +421（+7.6%） |
| 延遲中位數 | 2.26 秒 | 6.91 秒 | +4.65 秒（約 3.06 倍） |

將 Mini 的 4,277 個輸入與 1,264 個輸出 Token 改用 Sol 牌價，五題成本增加 USD 0.01229825，約占成本增量的 74.5%。Sol 多產生的 421 個輸出 Token 約增加 USD 0.00421000，占 25.5%。這組拆解以 Mini 的 Token 用量作為共同基準。

| 案例 | Mini → Sol 成本估算（USD） | Mini → Sol 延遲（秒） |
| --- | ---: | ---: |
| Walmart p0443／存貨 | 0.00178 → 0.00537 | 2.41 → 6.91 |
| Starbucks p0487／存貨 | 0.00168 → 0.00558 | 2.36 → 7.58 |
| Starbucks p0648／存貨 | 0.00183 → 0.00413 | 1.82 → 5.76 |
| Starbucks p0487／OCF | 0.00188 → 0.00560 | 1.93 → 7.41 |
| Costco／淨銷售 | 0.00172 → 0.00472 | 2.26 → 6.16 |

每多得到一題正確的 Requirement 狀態與支持性引用，本輪平均多花約 USD 0.00550（五題總增量除以三題淨改善）。1,000 次估算假設每題用量和題型組合與本輪相同，僅涵蓋 Evaluator 費用。延遲來自各題各一次的已保存量測，執行時間與網路條件可能不同。歸因仍涵蓋模型與 reasoning effort 的共同變更。

## 決策與重現

B 改善了固定案例的支持狀態和引用決策，仍有會計口徑不符的角色誤判。API 成本約 2.86 倍，延遲中位數約 3.06 倍。本輪每題每模型一次，A 為保存結果，模型和 reasoning effort 同時改變，原文覆核為暫定。這些結果支持安排更多案例與重複測試，正式採用仍待穩定性驗證。

A 的輸入、原始回應和 metadata 保存在相鄰的 stage6c-span-test。B 的五份 JSON 和 run.py 保存在本目錄。以 python review.py 離線生成 comparison.json。每筆包含原文核對、引用、模型狀態、Guard 結果、Token 與延遲。
