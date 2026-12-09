# S3｜Mini Evaluator 分類一致性測試

2026-12-05。使用既有模型 gpt-5.4-mini、reasoning effort none、原有 Schema、相同題目與保存候選，每題新增四項判斷指引，不新增欄位。四題均一次真實 API 呼叫，Router 與授權依保存的既有 Python 邏輯離線重播。正式 S3 未改。

| 案例 | 原始 → 修改後 | B2 與授權 |
| --- | --- | --- |
| NVIDIA p0428 | 原為 R2 partial 支持、口徑 net_sales；修改後段落分類仍 highly_relevant，理由正確辨識分部營業利益，沒有輸出該段的 R2 link | T2/T3 均未觸發。p0428 不再進入 R2 授權，p0698 仍保留。 |
| Apple p0287 | 整題 partial 保留。p0287 的 link role 由 direct 調整為 partial，保留美洲地區限制 | T2/T3 未觸發，p0287 保留授權。 |
| Starbucks p0487／期末存貨 | 整題由 partial 轉 unsupported，段落 role 為 incompatible、口徑為 operating_cash_flow_movement | 原先 T2 觸發；修改後不再把段落當支持，因此 T2/T3 不觸發，無支持性授權。 |
| Starbucks p0487／營業現金流 | 維持 supported、direct、operating_cash_flow_movement，保留完整原因與抵銷 | T2/T3 未觸發，p0487 保留授權。 |

NVIDIA p0428 的理由與高度相關分類仍有語意上的張力。修改後沒有輸出該段 R2 link，所以沒有其新的 source_basis 可驗證。現有 Schema 支援 unknown，但本次不能說模型已正確標示 p0428 的會計口徑。結果只表明此次它沒有把 p0428 列為 R2 支持。

四次呼叫共 6,825 輸入及 2,170 輸出 Tokens，按 Mini 標準牌價估算 USD 0.01488375。每題各一次，原始與新輸出保存在 raw/、逐題 Router 與授權在 comparison.json。這是固定案例單次結果，其他段落與跨公司穩定性尚未驗證，暫不更新正式 S3 Prompt。
