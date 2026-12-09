# Stage 6C｜自動語意來源覆核

六個 CA／CL 沿用 Python 原表驗證。其餘十二題將固定候選、R2 及 Mini 原判送入 GPT-6.2 Sol（medium，輸出上限 5,200）。另以 Walmart p0443 為正向控制。原文覆核標籤只在評分時讀入。隔離腳本將 Sol 的目標口徑、來源口徑、期間、逐字引文及支持程度交給原 Guard，並保存三階段結果。這是模型覆核實驗，來源語意尚未由人工獨立驗證。

| 指標 | 結果 |
|---|---:|
| 十二題 Mini 原判符合保存的離線參考 | 10/12 |
| 十二題 Sol 原判符合離線參考 | 12/12 |
| 十二題 Guard 後符合離線參考 | 11/12 |
| 加上六題 Python 原表驗證 | 17/18 |
| 有充分來源的 R2 保留 | 5/5 |
| 引文為逐字且有來源 | 25/25，含控制 |
| 正向 Partial 控制 | 1/1 |

Starbucks OPM 的 p0399、Walmart REV 的 p0410 都保留；三個存貨題維持未解，Starbucks p0487 只在 OCF 查核可作直接支持。Walmart OPM 不將策略目標當作實際原因。Walmart p0443 保留銷售成長與存貨、應收款的群組關係，只認定部分支持。

Apple REV 的 p0287 被 Sol 正確標為美洲營收對合併營收的部分支持，但現有 Guard 將不同口徑一律歸為 incompatible（只有特定例外），因此降為 unresolved。Starbucks REV 的 p0408 同樣被排除，p0407 仍足以支持整題。這顯示組成或分部線索與完全不相容的會計口徑需要分開處理。p0443 是既有控制案例，不計入固定十八題。

新增 13 次 Sol 呼叫，13/13 完成。輸入 22,044、輸出 5,168（含 reasoning 509）Tokens。按既有 Sol 標準費率與實際回應的快取量估算共 USD 0.09577，單次延遲中位數 5.96 秒。[API 定價](https://developers.openai.com/api/docs/pricing)

未變更正式 S3、Retrieval、Final Answer 或模型路由。comparison.json 保存逐題比較、原始引文與 Guard 結果；raw/ 保存模型請求內容與回應。可用專案 Python 執行 run.py --score 離線重算。
