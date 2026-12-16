# 章節資料反事實重放結果

日期：2026-12-16。付費 API 呼叫：0。正式引擎、解析器、提示都沒有修改；沒有部署、推送，也沒有讀取 held-out 的 9 家公司。

## 1. 執行經過與保真度

| 步驟 | 結果 |
|---|---|
| 人工標註 | `annotate.py` 依每份財報的版面格式（粗體、斜體、底線、大小寫）決定標題層級，輸出 `manual-paths.json` |
| 凍結 | 標註與預測寫入 `FREEZE.json`（manual-paths sha `be3f46c3…`），之後才撰寫並執行 `counterfactual.py` |
| 保真度（O0：原路徑、原規則） | **42/42** 筆完全重現已保存的授權決定 |
| 模型輸入的段落文字 | 42/42 筆在路徑改變後不變（上下文擴充沒有因路徑而改變段落） |

候選段落的標註狀態：

| 公司 | 路徑改變 | 相同 | 無法判定（保留原路徑） | Item 7 以外（不標註） |
|---|---|---|---|---|
| CF | 31 | 0 | 0 | 20 |
| DVN | 12 | 9 | 7 | 14 |
| RTX | 28 | 8 | 0 | 11 |

## 2. 標註時發現的解析器原因

| 公司 | 原因 | 對 Bad Case 的影響 |
|---|---|---|
| CF | 每頁重複的頁首「CF INDUSTRIES HOLDINGS, INC.」是粗體全大寫，被當成第二層標題，覆蓋了真正的章節。該財報的格式很一致：粗體是章節，粗斜體是小節，斜體是更下一層 | BC-77 確認 |
| DVN | 「Results of Operations」和其後的「Production Volumes」……「Income Taxes」**標記完全相同**（粗斜體 10pt），Item 7 也沒有目錄。單從格式無法判斷前者包含後者；只看格式反而會把它們都放在「Business and Industry Outlook」之下。7 個候選段落標為無法判定 | **BC-78 需要修正**：這不一定是解析器錯誤，而是財報格式本身沒有提供層級 |
| RTX | 標題和其後的表格放在**同一個 `<div>` 裡**，而解析器會跳過任何含表格的節點，所以這些標題完全沒有被看到：分部名稱（Collins Aerospace、Pratt & Whitney、Raytheon）、「LIQUIDITY AND FINANCIAL CONDITION」，以及 RESULTS OF OPERATIONS 之下的粗斜體底線小標題（Operating Profit、Interest Expense, Net 等） | BC-79 根本原因找到；影響範圍比原先記錄的大 |
| MSI | BC-76，沒有保存的模型輸出，不在本次重放範圍 | 維持 BC-76 的規則層級結果 |

## 3. 主要結果：原授權規則 × 正確路徑（M0）

| 組別 | 證據 | 原決定 | 新決定 | 判定 |
|---|---|---|---|---|
| A、F | CF Q_REV_001 p0410（營收，Direct 標註） | 拒絕（unconfirmed） | **direct／explicit_consolidated** | ✓ 正確救回 |
| A、F | CF Q_INT_001 p0430（利息費用） | 拒絕（unconfirmed） | **direct／explicit_consolidated** | ✓ 正確救回 |
| A、F | **RTX Q_INT_001 p0311**（利息費用，既有的正確授權） | direct／company_level_section | **拒絕（unconfirmed）** | ✗ **正確證據被丟失** |

- 每組：救回 2 件、丟失 1 件。題數：CF 營收與 CF 利息兩題得到證據，RTX 利息一題失去唯一的授權證據。
- 新增錯誤授權：0。
- 其他所有決定不變，包括 CF p0548（路徑改為 `Liquidity and Capital Resources > Cash Flows`，仍以 company_level_section 授權）。

### 3.1 預測與實際結果

| 預測（凍結於 FREEZE.json） | 實際 |
|---|---|
| CF p0410、p0430 以 explicit_consolidated 救回 | ✓ |
| CF p0548 保持授權 | ✓ |
| DVN p0287、p0289 無法判定，仍拒絕 | ✓ |
| DVN 現金流段落仍拒絕（最深標題「Operating Cash Flow」） | ✓ |
| RTX p0422、p0423 仍拒絕（最深標題「2025 Compared with 2024 Operating Activities」） | ✓ |
| **RTX p0311 的既有授權會丟失**（最深標題變成「Interest Expense, Net」） | ✓ |
| RTX p0305 仍拒絕 | ✓ |

### 3.2 為什麼正確的路徑反而丟失證據

`company_level_section`（BC-56）**只看最深一層標題**，要求它完全符合公司層級標題（例如「results of operations」「cash flows」）。這是刻意的設計：避免分部標題底下的段落繼承上層的公司層級標題。

但正確的路徑通常比較深。RTX 的利息段落正確地位於 `RESULTS OF OPERATIONS > Interest Expense, Net` 之下；最深一層是科目名稱，不是公司層級標題，所以規則不再接受。原本能授權，其實是因為解析器**漏掉了**小標題。

同樣的機制也作用在 BC-80：RTX p0317（沒有說明原因的引言）在正確路徑下不再被授權（規則層級確認），這是好的改變。

**結論：解析器修正和授權規則不能各自獨立改善。**只修正解析器，會讓 `company_level_section` 失去部分正確授權；要保住它，授權規則也必須改成看整條路徑上的祖先標題，同時保留「分部標題之下不繼承」的保護。

## 4. 次要結果：候選語意授權 × 正確路徑（M1，只作參考）

| 組別 | 在 M0 之外再救回 | 說明 |
|---|---|---|
| A | DVN p0289（partial） | 與授權重放的 A1 相同 |
| F | DVN p0287（partial）、RTX p0305（direct） | 與授權重放的 F1 相同 |

- 候選規則**沒有救回 RTX p0311**：Sol 的 `target_basis` 是 `interest_expense_net`，不是以「consolidated」開頭，候選規則的條件不成立。這表示候選規則依賴 Sol 的口徑命名方式，也是一項脆弱點。
- 合計（每組救回／丟失）：

| | 只改路徑（M0） | 只改授權（授權重放 A1／F1） | 兩者都改（M1） |
|---|---|---|---|
| A 組 | +2／−1 | +2／0 | +3／−1 |
| F 組 | +2／−1 | +3／0 | +4／−1 |

## 5. 對開發順序的意義

1. **只修 CF 類型的頁首問題，風險低、效果明確**：救回 2 件，而且是由財報明寫的「Consolidated Results of Operations」決定授權，不依賴模型。
2. **RTX 類型（標題與表格同層）不能單獨修**：一修就會丟失 p0311。必須和 `company_level_section` 的祖先標題規則一起設計、一起驗證。
3. **DVN 類型無法從格式解決**：哪些小節屬於「Results of Operations」只能從內容判斷。這是語意問題，依 V1.1 原則，可以評估由模型判斷，而不是增加規則。
4. Mini 換 Luna 的評估照原計畫進行。路徑錯誤對兩個模型都相同，但修正後模型看到的路徑會不同，所以解析器修正後仍需小規模複測。

## 6. 限制

- 標註由 Claude 依格式完成，沒有第二位標註者。建議開發者抽查 `manual-paths.json` 中 CF、RTX 的幾個標題，判斷依據在 `outline-*.txt` 和 `annotate.py` 的註解。
- 保存的 Mini／Sol 輸出是在錯誤路徑下產生的。正確路徑可能改變模型的提名，需要端到端驗證。
- 檢索沒有重跑。Retrieval F 排除與章節路徑最後一層相同的獨立標題，路徑改變可能影響 Top 15，本實驗沒有量測。
- Item 7 以外的候選段落（45 個）沒有標註，維持原路徑。
- 只重放到授權為止，沒有產生最終回答。

## 7. 檔案

- `outline.py`、`outline-{CF,DVN,RTX}.txt`：標註輔助（每份財報 Item 7 的格式大綱）
- `annotate.py`、`manual-paths.json`：人工路徑
- `FREEZE.json`：凍結紀錄與預測
- `counterfactual.py`、`counterfactual-results.json`：重放程式與逐筆結果
