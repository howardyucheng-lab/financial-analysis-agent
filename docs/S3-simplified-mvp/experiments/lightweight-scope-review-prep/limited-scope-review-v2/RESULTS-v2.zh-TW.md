# 輕量 Scope Review｜一次有限模型比較

## 結論

七組九筆候選使用同一版 frozen input 與 prompt、GPT-6.2 Sol medium 各題一次，全部 Schema 與 candidate_id／逐字引用檢查通過。與專案開發者核准的預期完全一致 **7/9**；這是小樣本，不是跨公司可靠率。

在可對照的四筆保存 Mini 候選上，Baseline、A 模擬與 B 的既有 Python 授權回放結果相同：0 筆錯誤授權、1 筆有效證據未獲授權、1/1 筆有效 partial 保留。故本次**沒有觀察到最終授權改善**，暫不建議接入正式 MVP。這是既有授權函式的離線重播，不是完整 Final Answer E2E。

## 逐題

| 案例 | 預期 | Sol | 判讀與最終限制 |
| --- | --- | --- | --- |
| CAT p0342 | mismatch | mismatch | MP&E 不等於合併，現有 Python 拒絕 |
| CAT p0323 | aligned | aligned | 明示合併 OCF，現有 Python 保留 direct |
| Starbucks p0487 | aligned | aligned | Sol 明示現金流調整不能證明期末餘額；仍須 Accounting Basis 擋下原主張 |
| KO p0946 | aligned | partial | 模型把合併範圍與只涵蓋部分科目混合；與預期分類不同。既有 Period Alignment 仍須擋下 2024-only 原主張 |
| Apple p0287 | partial | partial | Americas 僅局部，現有 Python 保留 partial |
| Microsoft 公司營收 | aligned | aligned | 保存 Mini 提出 direct，但以凍結段落與現有 `authorization_role` 回放為 `unconfirmed_financial_scope`，仍拒絕；Sol aligned 不能覆蓋 Python，因此 A／B 均未修復此誤拒 |
| Microsoft 365 Commercial（兩組） | partial | partial／partial | Sol 保留局部限制；保存 Mini 將其標為 context、segment-only 判 unsupported，未進正式支持性連結；此處是 Scope 分類控制，不可當成最終授權已保留 |
| IBM Infrastructure | unknown | partial | 輸入沒有明示其對合併營收變動的貢獻，與凍結預期不一致；Sol partial 不得單獨構成合併歸因。無該案例保存的 Mini，因此沒有可觀察的 Baseline／最終授權比較 |

KO 的 partial 在最終期間控制下仍保守，但顯示 Scope 判斷與科目完整性混淆。IBM 的 partial 需留意：如果未經原證據與既有授權檢查就使用，存在擴張局部資訊的風險；本次沒有直接證明正式流程會誤授權 IBM。

## 比較範圍

四筆 paired 回放是 CAT 兩段、Apple p0287、Microsoft 公司營收段落。Baseline 使用目前 `authorization_role`；B 在同一保存資料的 Sol 結果後仍服從該函式；A 僅在 Python 返回拒絕或 partial 時模擬觸發，重用 B 的同一題輸入與模型結果。A 規則沒有在呼叫前完整形式化，**僅供探索**，不能當正式 Router 的無偏估計。Microsoft 的 Mini 來自保存的 Router 測試，Sol 凍結輸入中未包含該段 Mini 評估，故模型評估的條件不完全等同原正式呼叫。SBUX／KO 是已被其他控制擋住的負面控制，Microsoft 365 是未由保存 Mini 提名為支持的控制；IBM 缺 Mini。不能將這些控制直接併入四筆正式擬授權的誤拒分母。

## 模型用量與預算

7 次呼叫，input 4,746、output 1,633 tokens；output 含 reasoning。每個結果已保存原始回應與 metadata。依既有共享閘門的保守費率估算總成本 **USD 0.04006**，低於本輪 USD 0.15；共享帳本合計已使用／保留 USD 0.71868365，含先前 unknown usage 預留。這是依 API 用量與本地費率的估算，不是帳單。七次耗時合計約 30.5 秒，逐筆時間見 JSON；實際系統延遲還包含其他節點。

本次沒有執行第二輪 Prompt 最佳化、額外檢索或正式程式修改。KO 和 IBM 的 Scope 差異應保留供人工覆核；由於目前觀察不到授權改善且有分類錯誤，遵守停止條件，保留現行 MVP 規則與已知限制。
