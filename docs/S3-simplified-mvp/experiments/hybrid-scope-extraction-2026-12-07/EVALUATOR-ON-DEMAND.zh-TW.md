# CAT Scope Evaluator 按需辨識｜隔離驗證

## 執行結果

使用保存的 CAT Q_OCF_001 真實 Mini `parsed`、原候選與原 section_path，不重新呼叫 Mini。隔離 Adapter 在既有客觀檢查之後可使用：正常化、匯集名稱、來源字典查詢及現有 `authorization_role`。回放中 p0342 的 MP&E 因與合併範圍不同未獲授權；p0323 的合併 OCF 敘述維持 direct。有效部分支持、provisional 不得單獨核准、未知及衝突各有離線模擬測試；4 passed。

已有明示排除與來源的 provisional 字典可以作限制，但不能靠 provisional 核准同範圍主張。若原文另有既有授權規則可核對的局部對合併貢獻，才可保留 partial；是否足以證明語意仍需人工覆核。原始來源匹配只是客觀檢查，不代表財務語意已驗證。

## 未完成的資料流

現有 Mini Schema 沒有 scope_names 欄位，保存輸出也沒有，因此尚未從 Mini 實際擷取範圍名稱；只驗證了空欄位時 section_path 可找到已知 MP&E。風險訊號掃描目前也只是對 section_path 中既有字典名稱的偵測，尚未串接正式異常訊號。全部章節標題被當成候選時會產生如 Item 7、Sources of funds 的額外 unknown 缺口，不能認定名稱篩選已可用。語意檢索與上下文擴充沒有接入。此 Adapter 並未接入正式 Evaluator 或 Final Answer，現有 R1、檢索、Accounting Basis 與 Period Alignment 未變；完整端到端整合尚未完成。

## 一次 Sol 按需呼叫與新問題

使用先前保存的 Financial Products 候選，呼叫 gpt-6.2-sol medium 一次：輸入 655、輸出 242 tokens（含 reasoning 27），約 5.17 秒；按本地費率估算 USD 0.005695，非實際帳單。模型辨識涉及財務與保險子公司、類型回傳 unknown；引文與某一候選原文相符，但 `source_location` 輸出成 `0000018230-26-000008, id:f-476-1/event:4`，而候選位置僅為 `id:f-476-1/event:4`。因不符合原始 ID，Validator 正確拒絕，狀態維持 unknown；沒有猜測或自動修正 ID。模型實體與範圍判斷尚未經獨立人工核對。

這是新的引用格式可靠性問題；修正應讓模型使用固定索引、Python 確定性映射來源，再另行驗證，不能跳過逐字引用及 accession 核對。本次未修改原 Prompt 或再呼叫模型。完整請求、原始回應、usage 和驗證見 `scope-demand-request.json`、`scope-demand-live-response.json`、`scope-demand-live-validation.json`。下一步應先完成 Mini Schema、真正的訊號與語意備援整合，再進行完整資料流回歸；不得宣稱本階段已正式整合。
