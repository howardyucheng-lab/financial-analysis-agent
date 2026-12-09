# S3｜BC-56 公司層級 MD&A 章節的合併範圍授權

2026-12-09。由 Claude 依專案開發者指示實作，並自行檢查，尚未經獨立覆核。全程離線，API 0 次。修改的 runtime 檔案只有 `scripts/s3_scope.py`，**尚未重新凍結**。

## 問題

`authorization_role` 原本只在兩種情況下確認合併範圍：引文出現「consolidated」，或章節標題是 consolidated 開頭。單一事業公司（例如 UNP），或公司層級章節的引文（例如 Starbucks 的〈Cash Flows〉），都因此被判為 `unconfirmed_financial_scope`，正確證據遭到拒絕。

## 規則

不採用「單一營運部門就等於合併範圍」。原判定為 `unconfirmed_financial_scope` 的證據，只有以下條件全部成立時，才改為授權。授權時沿用原本的 support 等級，並註記理由 `company_level_section`。

1. 目標範圍是合併層級，而且章節路徑的第一層是 Item 7 MD&A。
2. **最深一層**標題在封閉清單內：Summary of Results、Financial Highlights、Results of Operations（可帶年度比較字樣）、Liquidity and Capital Resources、Financial Condition, Liquidity and Capital Resources、Cash Flows、Operating activities。部門或地區標題即使掛在這些標題底下，也不會繼承授權。
3. 引文沒有任何局部範圍字樣，包括部門、事業單位、地區、International、North America、Corporate and Other、U.S. market、子公司、Franchise 等，也沒有區域營收句型。
4. 引文沒有出現財報自行定義的子集合名稱。

原有判斷完全不變，包括明確合併字樣、子集合貢獻、地區營收屬部分支持（partial），以及 BC-48 的局部範圍處理。新規則只作用在原本會被拒絕的證據上。

數值交叉核對沒有設為必要條件，因為原因段落常常不含數字。

## 離線重播

從所有保存的 E2E 輸出中，收集 27 筆範圍授權決策，逐筆以新規則重新判斷。判準由 Claude 標記，屬 provisional，見 [cases.json](cases.json)。

| 類別 | 筆數 | 結果 |
| --- | --- | --- |
| 應授權（公司層級章節，原本被拒） | 8 | **8/8 改為授權**：UNP Operating activities；SBUX Cash Flows、Results of Operations、Financial Highlights（3 筆）；MDLZ Summary of Results（2 筆） |
| 應拒絕（部門或地區） | 14 | **14/14 維持拒絕**，錯誤授權 0：PEP 部門 6 筆、SBUX Segment Information 4 筆、SBUX Overview（North America）、MDLZ Europe、CAT 部門等 |
| 已由既有規則判定 | 5 | 5/5 結果不變 |

明細見 [replay.json](replay.json)，重播程式見 [replay.py](replay.py)。

## 測試

- 新增 `tests/test_s3_scope_bc56.py`，共 16 項，涵蓋：
  - UNP 正例，以及 support 等級是否沿用。
  - 不在清單內或不在 MD&A 的標題。
  - 部門標題掛在公司層級標題之下。
  - 引文含 North America、International、Segment、U.S. market、Corporate and Other、子公司。
  - 財報自定義的子集合名稱。
  - 地區營收不得升為直接支持。
  - 子集合目標不得擴大範圍。
- BC-48 既有測試照常通過。
- 完整回歸：228 項中 227 項通過，失敗 1 項，見 [pytest XML](regression.xml)。
  - 失敗的是 `test_official_graph_replays_cli[SBUX-saved]`。這項測試用 Starbucks 保存的模型回應，逐位元重播舊行為。新規則授權了更多證據，SBUX 的 Q_REV_001、Q_INT_001、Q_OCF_001 三題送進 Final Answer 的輸入已經和保存的不同，所以重播找不到對應回應。
  - 這是預期中的行為改變，也間接證明 SBUX 這三題確實會受惠；不是程式錯誤。專案開發者選擇重新錄製。
- **SBUX 重錄（付費，USD 0.1297，35 次呼叫）**：用候選版 `ac22c780…` 和保存的 SEC 來源重跑 SBUX，輸出存於 `sbux-rerecord/live-01`。重播測試已改指向這份新輸出，舊輸出保留作為歷史紀錄。
  - Q_OCF_001 從沒有回答變成 2 條主張，Q_INT_001 從沒有回答變成 1 條主張，兩題都使用 `company_level_section` 授權。
  - Q_REV_001 多了 1 條總營收的事實主張，原因部分仍列為缺口。
  - 部門與地區證據都維持拒絕。
- **重錄後的完整回歸**：228 項全部通過，見 [pytest XML](regression-final.xml)。
- 候選版 runtime SHA-256 為 `ac22c7802be3cf6a4e77a2445e7b73c8a80771291b2684faa571c4b687b0e7c9`，見[候選指紋](candidate-fingerprint.json)。**尚未凍結**。

## 停止條件判定

| 條件 | 結果 |
| --- | --- |
| 部門或地區反例的錯誤授權維持 0 | 達成（0/14） |
| BC-48、BC-52 情境維持拒絕或 partial | 達成：單元測試與完整回歸 |
| 改善不只來自 UNP 一題 | 達成：3 家、8 筆（UNP 1、SBUX 5、MDLZ 2） |

## 限制

- 標題清單是從這批案例歸納出來的，存在過度擬合的風險。其他公司的公司層級章節若用不同名稱，仍會被拒絕，這是保守方向的失誤。
- 重播只驗證範圍授權這一步。Mini 是否提出這些證據、Final Answer 怎麼寫，要等正式 E2E 才能確認。
- BC-50 屬於 Sol 階段，不經過本函式，只能由完整回歸確認不受影響。
- 判準由實作者自己標記，需要人工或 Codex 覆核。
