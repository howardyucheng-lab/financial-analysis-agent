# S3｜Sol 條件式 Scope Override 離線驗證

## 結果

在九筆保存候選中，Microsoft FY2025 合併營收有一筆由 Python 拒絕改為模擬 Scope Direct，標記為 `llm_verified_scope`。原文與原表支持先前人工核對的合併營收判準。其餘候選沒有新增授權，CAT 原 Direct 與 Apple 原 Partial 均保留。另以 BC-48 的模擬原文和保存真實 Mini 輸出確認範圍衝突仍被拒絕。IBM 缺 Mini，BC-48 缺 Sol，這兩項的完整模型配對不可驗證。

本輪可作為單筆恢復有效證據的可行性證明。現階段建議維持正式流程，待專案開發者覆核再決定是否整合。此次沒有產生新的 Final Answer，跨公司可靠性仍未驗證。

## 方法

保存輸入包括七組九筆候選、Mini 與 Sol 結果、原表、期間與人工參考。以現行解析器重建章節，並以同一來源中唯一可逐字對應的段落建立映射。輸出 [逐筆 JSON](result.json) 保留原文、來源、凍結與現行章節、模型理由、Python 原始理由、檢查結果、兩組角色以及輸入 SHA-256。

正式 `unconfirmed_financial_scope` 有兩條路徑。BC-48 的局部與合併混合走 `unmapped_local_scope_decision()`，沒有明示貢獻時屬於範圍衝突。其餘由 `authorization_role()` 在用完章節、已知範圍與原文規則後回傳，屬於辨識不足候選，仍須排除已知限制。`different_financial_scope` 屬於確認錯配，例如 CAT MP&E。會計口徑、期間或引用在其他關卡失敗時也維持拒絕。

只有辨識不足、Mini 已提名 Direct 且通過既有客觀引用規則、Sol 為 Aligned 且逐字支持同一摘錄、來源唯一、原表期間與口徑另行核對、沒有硬性限制時才解除 Scope。Microsoft 正向案例另外確認現行章節為 FY2025 對 FY2024，比對獨立的原表合併年度 USD 營收 FY2025 281,724M 與 FY2024 245,122M，符合原文約 36.6B 和 15% 的變動。JSON 保留原始拒絕與 Sol 語意覆核依據。`llm_verified_scope` 只表示模擬解除 Scope 限制，其餘正式授權步驟仍由既有流程決定。

## 逐筆比較

| 案例 | 保存 Mini／Sol | Baseline → 模擬 Scope | 結果 |
| --- | --- | --- | --- |
| CAT MP&E p0342 | Direct／Mismatch | 確認錯配 → 拒絕 | MP&E 範圍排除 Financial Products |
| CAT 合併 OCF p0323 | Direct／Aligned | Direct → Direct | 保留合併現金流敘述 |
| Starbucks p0487 | Partial／Aligned | 會計口徑排除 → 排除 | 現金流存貨調整無法解釋期末存貨 |
| Coca-Cola p0946 | Partial／Partial | 期間排除 → 排除 | 2024-only 揭露維持排除 |
| Apple Americas p0287 | Direct（區域摘錄）／Partial | Partial → Partial | 保留區域限制 |
| Microsoft 合併營收 | Direct／Aligned | 辨識不足 → Direct | 恢復有效段落，保留 `llm_verified_scope` |
| Microsoft 365 Commercial（合併題候選） | 連結 Partial，段落為 Context／Partial | 未獲支持性提名 → 同左 | 既有 Mini 段落關卡排除 |
| Microsoft 365 Commercial（局部候選限定） | Context，R2 Unsupported／Partial | 未獲支持性提名 → 同左 | 既有 Mini 需求關卡排除 |
| IBM Infrastructure | 缺 Mini／Partial | 不可觀察 → 未執行 | Sol 與凍結 Unknown 預期不同，沒有新增授權 |
| BC-48（額外控制） | 模擬段落、真實 Mini Partial／缺 Sol | 範圍衝突 → 拒絕 | 既有缺口保留，完整模型配對不可驗證 |

## Metadata、成本與限制

九筆中八筆可由保存原表唯一對應到現行解析段落。相對凍結輸入，Apple 一筆與 Microsoft 365 Commercial 兩個候選記錄的路徑不同，因凍結版附上人工補入的區域或部門路徑。這個比較反映凍結資料與現行解析結果的差異，無法從中推定差異均由 BC-49 造成。舊快取若保存 parser 的 `section_path`，應以同 filing 逐字核對並刷新不同的欄位，同時保留另外記錄的人工章節修飾。此次未修改快取，Microsoft 合併營收與 CAT 兩筆的路徑和凍結資料一致。

Microsoft Mini 與 Sol 是兩次歷史實驗的保存輸出，Sol 當時未看到該 Mini 評估。此處以共同原文核對配對，不能推定新的路由呼叫會重現同樣輸出。IBM 未取得同批保存原表，因此其現行章節也未驗證。

本輪新增模型、Embedding 和 SEC 呼叫均為 **0**，新增費用 **USD 0**。十九項既有 BC-48、章節 metadata、目錄和報告相關離線測試通過。從 Repository 根目錄執行下列指令可重播，輸出檔須是新路徑。

```powershell
.\.venv\Scripts\python.exe .\docs\S3-simplified-mvp\experiments\sol-scope-override-offline\replay.py .\scope-override-replay.json
```
