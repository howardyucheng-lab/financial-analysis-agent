# Stage 6C｜擴大回歸與穩定性測試

2026-12-03。決策為暫不替換現有 GPT-5.4 Mini。Sol 在成功完成的配對中改善了 Requirement 判斷，整批仍有兩題輸出截斷，且一個已知會計口徑錯配會重現。

## 實驗範圍

- 以 Apple、Starbucks、Walmart 各六題的 Stage 6C 整合版保存輸出為來源。每題從原檔核對 15 個 Evidence ID、順序、原文和已驗證數值。兩組使用相同索引和輸入指紋。空白 section 保留為空白，沒有補造章節。
- 原有 18 題保存的 Mini 使用較早的 Evaluator，因此本輪新跑 18 題 Mini 和 18 題 Sol，建立同條件對照。兩組沿用 Evidence Span Extraction B 提示、原有欄位和分類值、Strict JSON Schema、同一 Guard 和 2,600 輸出 Token 上限。僅按既有索引規則展開 p1 到 p15 並傳入原有 R1、R2；五個控制案例仍維持單段單 Requirement。
- 五個控制案例每臂三筆獨立 API 回應。使用上一輪每臂已保存的第一筆，補跑兩次。共 66 筆比較，新增 56 次呼叫。Mini 為 gpt-5.4-mini-2026-03-17（none），Sol 為 gpt-6.2-sol（medium）。未調整正式流程，未執行檢索、Embedding 或 Final Answer。
- 參照 Stage 6B 已核對財務列、Stage 6C 保存的來源覆核，以及本輪對固定段落的暫定原文核對。沒有將新模型輸出當成正確標籤。原文語意標記未經新一輪獨立人工複核。來源、可支持範圍和限制見 source-review.json。

## 18 題回歸

| 指標 | Mini | Sol |
| --- | ---: | ---: |
| 結構化回應完成 | 18/18 | 16/18 |
| Requirement 狀態正確，含未完成 | 34/36 | 32/36 |
| Requirement 狀態正確，限雙方完成的 16 題 | 30/32 | 32/32 |
| 會計口徑正確，已標註且 Schema 可表達的 link | 15/15 | 15/15 |
| 支持角色正確，已標註的返回 link | 65/98 | 61/102 |
| 原文逐字引用與來源存在 | 110/112 | 126/126 |
| 引用語意正確，限有來源標籤的 Requirement 引用 | 100/105 | 94/95 |
| 錯誤 Supported | 0/7 | 0/7 |
| 原始 Partial 狀態遺失 | 0/2 | 0/2 |
| 已核對 Partial 引用遺失（原判／Guard 後） | 0/1／0/1 | 0/1／0/1 |

Requirement 準確率以保存的財務列和暫定 R2 狀態評分。會計口徑、支持角色及語意引用的分母依各臂實際回傳、且有可用標籤的項目計算。Mini／Sol 另有 16／3 筆引用缺少語意標籤。這些比例可用於診斷各組的輸出，無法直接推論完整候選池的準確率。Schema 無法精確表達合併營業利益率、當期合併報表日期等口徑，已排除於 Basis Accuracy。R1 多筆財務列共同涵蓋要求時，各列按其個別覆蓋判斷角色。Walmart OPM 的歷史 R2 暫定為 partial，固定候選未有獨立確認的直接部分原因引用，因此只列入狀態比較。

在共同完成的 16 題，兩個狀態改善出現在 Apple INV 和 Starbucks INV。Mini 將相關資訊當作部分原因，Sol 正確保留缺口。Mini 在 Walmart OPM 有兩個引文刪去了原始表格列中的中間內容，造成逐字檢查失敗。Sol 雖然更常保留逐字引文，仍有將支援部分組成的數值列標為 direct 的情況。逐題狀態、引用、原始角色及 Guard 的逐筆理由見 comparison.json。

### Guard 重播

同一來源 Guard 逐筆處理結構驗證通過的 link，只有可表達的目標和已核對的來源類型才傳入暫定覆核。會計口徑標記來自暫定原文核對，Guard 仍核對索引、逐字引文和來源。它是連結層級的限制，本輪將 Requirement 的 Guard 結果記作可採用的支持上限，不以多筆 partial 升格。Guard 未經人工確認的多數口徑維持 unresolved。16 個共同完成的配對中，兩臂的上限分布均為 supported 9、partial 1、unresolved 22。這項比較用於保障缺口，未用來計算模型原始準確率。

### 截斷定位

Starbucks OPM 和 REV 的 Sol 回應均因 length 在 2,600 輸出 Token 截斷。SDK 誤差紀錄分別保留 3,758／2,806 個輸入 Token 與各 2,600 個輸出 Token，均計入費用。兩次的截斷原文及細項用量未被首輪 SDK 路徑保存，reasoning／cache 資料記為未知。重現程式已修正診斷保存方式，本輪未重送這兩筆，也未修改輸出上限。

## 五個固定案例的三次重複

| 判斷指標 | Mini | Sol |
| --- | ---: | ---: |
| Schema | 15/15 | 15/15 |
| 會計口徑正確 | 15/15 | 15/15 |
| 支持角色正確 | 11/15 | 13/15 |
| Requirement 狀態正確 | 10/15 | 14/15 |
| 逐字引用與來源存在 | 15/15 | 15/15 |
| 有實際引用時，引用語意合格 | 9/15 | 9/10 |
| 錯誤 Supported | 0/9 | 0/9 |
| 預期 Partial 被降級 | 2/3 | 0/3 |
| 已核對 Partial 引用遺失（原判／Guard 後） | 0/3／0/3 | 0/3／0/3 |
| 三次的口徑、角色、Requirement 狀態與引用索引均一致 | 3/5 案例 | 4/5 案例 |
| 任取兩次比較，上列決策一致 | 11/15 對 | 12/15 對 |

Walmart p0443 的 Sol 三次保留 partial。Starbucks p0487 用於存貨題時，Sol 依次為 context／unsupported、incompatible／unsupported、partial／partial。第三次再次採用現金流存貨變動作部分支持，由相同 Guard 攔下。Mini 三次都誤列 partial，顯示一致性與準確率是不同指標。Starbucks p0648、同段 p0487 用於 OCF、Costco 淨銷售的 Sol 決策三次一致。兩組在相同來源覆核後，控制案例各有 6 筆 supported、3 筆 partial、6 筆 unresolved。

## API 成本、延遲與採用

| 本輪新增 28 次／每臂 | Mini | Sol |
| --- | ---: | ---: |
| Input Tokens | 63,277 | 63,277 |
| Output Tokens（含截斷） | 22,486 | 36,573 |
| 可取得的 Reasoning Tokens | 0 | 1,750（另兩筆未知） |
| 按標準 API 牌價估算 | USD 0.14864 | USD 0.49228 |
| 18 題回歸估算 | USD 0.13075 | USD 0.44158 |
| 18 題回歸單次請求延遲中位數 | 4.16 秒 | 27.12 秒 |
| 固定控制案例單次延遲中位數（各 15 筆） | 1.79 秒 | 6.52 秒 |

兩臂本輪新增成本共約 USD 0.64093。Sol 在 18 題回歸成本約 3.38 倍，延遲中位數約 6.52 倍。延遲包含並行請求下的服務與網路等待。兩次截斷的 cache 細項未保存，暫按未命中估算，金額為牌價估算，非帳單。[官方 API 牌價](https://developers.openai.com/api/docs/pricing)

在 16 個可比較案例中，Sol 的 Requirement 判斷有改善，但整批正確完成量較低。Walmart 存貨的改善能重現，Starbucks 的會計混淆尚未穩定消失。保留 Mini 為現行設定。若要再評估 Sol，先將輸出截斷作為隔離變因查驗，並針對 p0487 再核對錯配率。

## 保存與重現

- inputs.json 保存兩組共用 Prompt、固定候選、來源及歷史輸入檔名。
- raw/ 保存 56 筆新呼叫，包含可取得的原始輸出、metadata、錯誤和計時。控制組第一筆回應來自相鄰的 stage6c-span-test 和 stage6c-model-ab。
- source-review.json 保存逐題既有覆核、對照原文、適用 Requirement 及限制。完整原文可由 inputs.json 的 Evidence ID 取得。
- comparison.json 保存逐題模型原判、支持性引用、Guard 結果、錯誤歸因與成本。
- 以專案 Python 執行 score.py 可離線重建評分。run_expanded.py 會略過已保存的呼叫，使用 --prepare 只核對輸入。
