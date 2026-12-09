# S3 Stage 2｜Required Evidence Review 與 Table Metadata 診斷

日期：2026-12-02  
範圍：Q_CA_001、Q_CL_001、Q_NPM_001 的 A、T1、T2、T3 Stage 1 Top 15。  
狀態：以下為 provisional review，依專案開發者指定的操作標準與原始 10-K 表格核對。沒有修改 Question Bank、Golden Cases、正式 Pipeline、快取或表格程式。

## Review 結果

### Q_CA_001｜流動資產組成

R1 核對的主要流動資產科目與總額是現金、短期投資、應收帳款、存貨、預付及其他流動資產、流動資產總額。原表位置與數值可由 t0025-r005 至 r010 核對。

| 策略 | R1 coverage | 回歸狀態 | 原因與缺口 |
|---|---|---|---|
| A | 完整 | No Regression | Top 15 含六個適用科目／總額證據。 |
| T1 | 部分 | Confirmed Regression | 缺存貨 t0025-r008。 |
| T2 | 部分 | Confirmed Regression | 缺存貨 t0025-r008。 |
| T3 | 部分 | Confirmed Regression | 缺短期投資 t0025-r006、存貨 r008、預付及其他流動資產 r009。 |

T1／T2／T3 補入的段落不能提供被排除科目的兩期金額。R2 四種策略皆為 No Regression，所選 t0025-r010 明確標示合併資產負債表、總流動資產科目與 2025-09-28 報導日。不過，T1–T3 的其他高排名表格列有錯誤的 Current assets 前綴，詳見 Metadata Issue。

### Q_CL_001｜流動負債組成

R1 核對的原表流動負債科目與總額為應付帳款、應計負債、應計薪資與福利、流動租賃負債、儲值卡負債及遞延收入流動部分、流動長期債務、流動負債總額。證據 ID 為 t0025-r022、r023、r024、r026、r027、r029、r030。

| 策略 | R1 coverage | 回歸狀態 | 缺少的流動負債列 |
|---|---|---|---|
| A | 完整 | No Regression | 七項都在 Top 15。 |
| T1 | 部分 | Confirmed Regression | 應計薪資及福利 r024；儲值卡負債及遞延收入流動部分 r027。 |
| T2 | 部分 | Confirmed Regression | 應付帳款 r022、應計薪資及福利 r024、儲值卡負債及遞延收入流動部分 r027。 |
| T3 | 部分 | Confirmed Regression | 應付帳款 r022、應計薪資及福利 r024、流動租賃負債 r026、儲值卡負債及遞延收入流動部分 r027。 |

R2 四種策略皆為 No Regression，所選 t0025-r030 保留合併資產負債表、流動負債總額與 2025-09-28 報導日。T1–T3 仍會選到若干非流動負債列，且快取錯誤地把 Current liabilities 前綴接在這些科目之前，可能使評估器誤判，詳見 Metadata Issue。

### Q_NPM_001｜淨利率變動

#### R1｜兩期淨利率及變化

使用既有 Python 函式 `calculate_net_margin`，依原表合併營收及歸屬 Starbucks 淨利重算。輸入均為 USD millions。

| 期間 | 合併營收 | 歸屬 Starbucks 淨利 | Python 淨利率 |
|---|---:|---:|---:|
| FY2024 | 36,176.2 | 3,760.9 | 10.396061% |
| FY2025 | 37,184.4 | 1,856.4 | 4.992416% |

變化為 **-5.403645 個百分點**。來源科目為 t0023-r007（Total net revenues）及 t0023-r027（Net earnings attributable to Starbucks）。按專案開發者的操作標準，這項 Python 結果可支持四種策略的 R1，狀態皆為 No Regression。這兩筆輸入行不在本次 Top 15，所以此處依賴 Python 財務資料路徑，不宣稱它們由 RAG Top 15 找回。

#### R2｜淨利率專屬資訊或計算輸入

四種策略均保留部分合併損益表計算輸入，例如 t0023-r012（G&A）、r022（利息費用）、r008（產品及配送成本）。但 Top 15 沒有合併營收 r007 與歸屬 Starbucks 淨利 r027，亦未找到直接說明合併淨利率變動的管理階層證據。

| 策略 | R2 coverage | Regression 狀態 | 缺口 |
|---|---|---|---|
| A | 部分 | No Regression | 有部分合併損益表輸入，但沒有完整輸入組或淨利率專屬說明。 |
| T1 | 部分 | No Regression | 保留上述三項輸入，另有部分費用及淨利資料；仍缺 r007、r027 和直接淨利率說明。 |
| T2 | 部分 | No Regression | 保留上述三項輸入，另有部分費用及淨利資料；仍缺 r007、r027 和直接淨利率說明。 |
| T3 | 部分 | No Regression | 保留上述三項輸入及少數其他項目；仍缺 r007、r027 和直接淨利率說明。 |

三種配額排除的 p0431 是北美營收說明，不能視為合併淨利率必要 Golden Evidence。三種策略沒有流失 A 中已確認必要的 Q_NPM 證據，但四種策略的 R2 仍只有部分支持。由於 Question Bank 的 R2 只寫「淨利率或其計算輸入」，未明確說明是否必須有管理階層原因解釋，本項判讀仍為 provisional。Python 數值計算只記在 R1，不拿來替代 R2 的檢索證據。

## 回歸狀態彙總

| 題目 | A | T1 | T2 | T3 |
|---|---|---|---|---|
| Q_CA_001 R1 | No Regression | Confirmed Regression | Confirmed Regression | Confirmed Regression |
| Q_CA_001 R2 | No Regression | No Regression | No Regression | No Regression |
| Q_CL_001 R1 | No Regression | Confirmed Regression | Confirmed Regression | Confirmed Regression |
| Q_CL_001 R2 | No Regression | No Regression | No Regression | No Regression |
| Q_NPM_001 R1 | No Regression | No Regression | No Regression | No Regression |
| Q_NPM_001 R2 | No Regression | No Regression | No Regression | No Regression |

本表的 Regression 結果依照已核對的原始資產負債表科目及專案開發者指定的完整性標準。全份紀錄仍標記 provisional，待專案開發者確認範圍與標記。

## Table Metadata Issue｜標題延續造成錯誤分類

原始 HTML 第 25 張表中的流動資產區塊在「Total current assets」後結束，接著列出長期投資、權益投資、PP&E、ROU 資產、遞延所得稅、其他長期資產、無形資產、商譽及總資產。快取卻將 Current assets 前綴接到：

- t0025-r011 至 r019：長期投資、權益投資、PP&E、ROU 資產、遞延所得稅、其他長期資產、無形資產、商譽、總資產。

原始 HTML 的流動負債區塊在「Total current liabilities」後結束，接著列出長期債務、非流動租賃負債、遞延收入、其他長期負債及總負債。快取卻將 Current liabilities 前綴接到：

- t0025-r031 至 r035：長期債務、租賃負債、遞延收入、其他長期負債、總負債。

表格標題、row label、報導日期及金額本身可與原表對上。已確認的問題在 section metadata 延續錯誤。

### 程式原因

在 `src/financial_analysis_agent/ingestion/filing_tables.py` 中，section 於表格開始時設成空字串，遇到以冒號結尾且非數字列時才更新。行標籤到達 subtotal（如 Total current assets）時不會清除 section，文字序列化仍將舊 section 前綴加到後續列。這可以解釋 Current assets 與 Current liabilities 分別延續到非流動科目的現象。

### 影響

- 錯誤前綴提高非流動科目對流動資產／流動負債查詢的相似度。
- Q_CA_001 的 A 排名中，total assets r019 排第 2，other long-term assets r016 排第 3，PP&E r013 排第 9，long-term investments r011 排第 10。這些佔用表格候選排名，T1–T3 配額因而擠掉有效的存貨列。
- Q_CL_001 的 A 排名中，total liabilities r035 排第 3，other long-term liabilities r034 排第 5，long-term debt r031 排第 7。這些錯誤標題的非流動列佔用配額，增加必要流動負債列被排除的機會。
- Requirement Evaluator 若只看序列化文字而不檢查 row label 與原表區塊，可能把非流動負債誤認為流動負債。

本階段只診斷與記錄，沒有修改正式快取或表格處理程式。

## 是否可擴大到固定 11 題

**目前不建議將此結果視為可直接擴大或採用配額策略的驗收。** Q_CA_001 與 Q_CL_001 已在三種配額中發現 Confirmed Regression，且 metadata 錯誤會系統性改變其表格排名。Table Metadata Issue 必須先納入後續固定 11 題評估的風險與人工核對清單。Q_NPM_001 的 R2 仍為部分支持，Question Bank 是否要求管理階層原因說明也待確認。

這些是 Stage 2 的 provisional 結論，不部署 Retrieval Strategy，也不修改 Golden Cases。
