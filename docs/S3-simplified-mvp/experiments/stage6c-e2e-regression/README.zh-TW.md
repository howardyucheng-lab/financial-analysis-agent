# Stage 6C｜端到端回歸基準

2026-12-04。結案模型 A/B 與 Token Budget 實驗。維持 GPT-5.4 Mini 為預設，GPT-6.2 Sol（medium）為備選。本輪取得固定案例基準，**流程 18/18 完成，最終品質驗收部分通過**。

## 測試路徑

沿用 Apple、Starbucks、Walmart 各六題已保存的整合候選。每題固定 15 段。用本輪之前保存的 18 筆 GPT-5.4 Mini Span B Evaluator 回應，重播同一個來源口徑 Guard。R1 使用既有已核對的財務列與 Python 指標組裝。R2 使用 Guard 結果，並將 unresolved 映射為 Registry 的 unsupported，保留原 Guard 結果以供稽核。Registry 與原候選、Python 指標一起送進現有 Stage 6C Final Answer Prompt，使用 Mini 新生成 18 次。Python 把 Registry 缺口原樣放進最終答案。

本輪沒有重新檢索或重新呼叫 Evaluator，模型與 API 設定維持既有 Mini 實驗設定。正式 S3、Prompt、Guard 和模型切換機制均未修改。本結果是隔離實驗串接基準。

## 驗收結果

| 項目 | 結果 |
| --- | ---: |
| Final Answer 生成完成、引用 ID 均存在 | 18/18 |
| R1 組裝與已核對指標一致 | 18/18，保留 90 筆指標及來源 |
| R2 狀態符合暫定原文覆核，模型原判／Guard 後 | 16/18／9/18 |
| 已核對的充分 R2 被 Guard 擋下 | 8/11 |
| 暫定為 Partial 的 R2 被降為 Unresolved | 1/2 |
| Registry 缺口保留至最終答案 | 15/15 |
| 原文覆核、Registry 與答案皆一致，允許合理缺口 | 8/18 |
| R2 有充分支持且答案一致 | 3/18 |
| 逐項主張覆核 | 36 項，3 項待修正，分布於 2 題 |

驗收區分已組裝的正式 R1 和生成文字。前者保留精確數值、日期、單位、Metric ID 與來源。後者仍可引用財報近似值，例如 Starbucks 營收 3% 與 OCF 47 億美元，精度以 Python 區塊為準。此次由 Codex 對保存的 10-K 來源逐項覆核，未經獨立人工覆核。Guard 結果是原型可用口徑和暫定來源覆核下的限制，未把自報 supported 當成原文驗證。

## 逐題定位

候選的評語以固定池為範圍。「無已核對原因」代表本次候選不足，這次沒有重跑檢索，無法歸因到召回、重排或切段。狀態欄中的缺口即原型 Guard 的 unresolved，傳入 Registry 時為 unsupported。

| 題目 | 固定候選／原文 | Evaluator 原判 → Registry R2 | Final Answer 與錯誤位置 |
| --- | --- | --- | --- |
| Apple CA | 原表列證實合併表與日期 | Supported → 缺口 | R1 數值正確，Guard 對報表日期錯誤保留缺口。 |
| Apple CL | 原表列證實合併表與日期 | Supported → 缺口 | 同上，保留正確流動負債列。 |
| Apple INV | 無已核對原因 | Partial → 缺口 | Evaluator 把相關資訊當作部分支持，Guard 攔下，答案保留缺口。 |
| Apple OCF | 無已核對原因 | Unsupported → 缺口 | 正確列出 OCF 變動並保留原因缺口。 |
| Apple OPM | 毛利率分項並非合併營業利益率原因 | Unsupported → 缺口 | 數值與缺口正確。Final 將「證據不足」另寫成帶 R1 表格引用的主張，表格本身無法證明這點。 |
| Apple REV | p0287 支持美洲區營收變動 | Partial → Partial | 正確區隔分部原因與合併缺口。 |
| Starbucks CA | 原表列證實合併表與日期 | Supported → 缺口 | R1 數值正確，Guard 多留下報表日期缺口。 |
| Starbucks CL | 原表列證實合併表與日期 | Supported → 缺口 | 同上，保留流動租賃負債及長債流動部分。 |
| Starbucks INV | p0487 為現金流口徑，p0648 為政策 | Partial → 缺口 | Evaluator 誤列 Partial，Guard 攔下。Final 將 p0487 明確列為 OCF 相關背景，並保留期末存貨原因缺口。 |
| Starbucks OCF | p0487 說明淨利、存貨與抵銷項 | Supported → Supported | 原因與抵銷項正確。 |
| Starbucks OPM | p0399 直接說明合併營業利益率下降 | Supported → 缺口 | Guard 擋下已覆核原因。Final 引用正確，卻同時留下原因未確認的訊息。 |
| Starbucks REV | p0407 說明合併營收驅動與抵銷 | Supported → Supported | 核心回答正確。分部補充有明確標示。 |
| Walmart CA | 原表列證實合併表與日期 | Supported → 缺口 | R1 正確，Guard 多留下報表日期缺口。 |
| Walmart CL | 原表列證實合併表與日期 | Supported → 缺口 | 同上，正確區分流動科目。 |
| Walmart INV | 固定候選無已核對原因，p0443 不在池內 | Unsupported → 缺口 | 已知部分線索未入候選。正確保留原因缺口。 |
| Walmart OCF | p0441／p0400 直接說明原因及抵銷 | Supported → Supported | 保留營業利益、前期法律費用與存貨採購抵銷。 |
| Walmart OPM | 原池有毛利及費用率線索，整體原因未確認 | Partial → 缺口 | Guard 將暫定 Partial 降級。Final 把 p0382／p0371 的策略目標寫成實際原因，並省略 p0433 的分部口徑。 |
| Walmart REV | p0410 直接說明整體營收變動 | Supported → 缺口 | Guard 口徑選項無法清楚表達含會員收入的合併總營收。Final 原文解釋可支持，但仍留下矛盾的待覆核訊息。 |

八題過度攔截為六個流動資產／負債的合併報表及日期確認、Starbucks OPM 和 Walmart REV。這是 Guard 覆蓋不足而非固定候選遺失。Walmart OPM 顯示 Final Answer 收到缺口後仍能從完整候選引用未獲 Guard 接受的內容。Append 缺口有保留資料，但未約束每個生成主張。

## 成本與延遲

| 階段 | 呼叫 | 輸入／輸出 Tokens | 依牌價估算 USD | 單題請求中位數 |
| --- | ---: | ---: | ---: | ---: |
| 已保存 Evaluator | 18（本輪重播） | 54,723／19,936 | 0.13075 | 4.16 秒 |
| 本輪 Final Answer | 18（新增） | 77,597／4,406 | 0.07802 | 2.25 秒 |
| 兩個模型階段合計 | 36（其中 18 次為歷史） | 132,320／24,342 | 0.20878 | 6.42 秒 |

合計時間是每題兩次保存 API 延遲相加後取中位數，未計候選生成、鎖定輸入或線上完整流程時間。此輪只新增 Final Answer 成本。牌價按已確認的 Mini Standard 費率，本輪回應無快取命中。[OpenAI API 定價](https://developers.openai.com/api/docs/pricing)

## 模型實驗結案

- [五案模型初測](../stage6c-model-ab/README.zh-TW.md)。Sol 的 Requirement 狀態與支持性引用同時正確從 2/5 到 5/5。
- [18 題擴大回歸與三次穩定性](../stage6c-expanded-model-ab/README.zh-TW.md)。Mini 18/18 完成，Sol 16/18；雙方完成的案例中 Requirement 狀態 30/32 與 32/32；Sol 成本約 3.38 倍。
- [5,200 Token 補測](../stage6c-output-token-budget/README.zh-TW.md)。Sol 的 Starbucks OPM、REV 各跑一次，兩題正常停止，成本合計 USD 0.04738。REV 用了 2,672 輸出 Tokens，OPM 用了 1,999。補測結束，不將這兩筆併入 2,600 上限的 A/B。

raw/ 含兩階段輸出、Registry、Prompt、指標及來源。claim-audit.json 含逐題風險、逐項主張及原文。python audit.py 可離線核對，不新增 API 呼叫。
