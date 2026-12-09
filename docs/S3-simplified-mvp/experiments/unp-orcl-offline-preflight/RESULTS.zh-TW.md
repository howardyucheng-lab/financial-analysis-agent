# S3｜UNP、ORCL 離線預檢

分支 `s3/bc53-freeze`。已逐檔驗證 67 個 runtime 雜湊及候選指紋 `db64f0fd29ce1b56c9c26222d80ac681adbf58a582ea098480b16a9ed59d64c2`。API 0 次、無 E2E。正式程式和 provisional Golden 草案維持原樣。

## 已驗證與執行限制

| 項目 | UNP | ORCL |
| --- | --- | --- |
| FY2025 accession | 0000100885-26-000037 | 0000950170-25-087926 |
| FY2024 → FY2025 原表截止日 | 2024-12-31 → 2025-12-31 | 2024-05-31 → 2025-05-31 |
| FY2025 保存來源 | SHA-256、位元組數、CIK 與封面一致 | SHA-256、位元組數、CIK 與封面一致 |
| 主表定位（資產負債／損益／現金流） | 41／39／42，均唯一 | 35／36／39，均唯一 |
| 判準草案可重現性 | 12/12 | 12/12 |
| CA／CL 組成 | 原表頭路徑進入驗證，兩題留缺口 | 原表頭路徑通過，兩題均未走 BC-53 |
| 正式篩選與自動選題 | N/A，缺輸入 | N/A，缺輸入 |

「判準草案可重現性」是用產生草案的同一支 `build.py` `check()` 重算，只能證明草案可以重現、內容沒被改動，不能當成正式流程的獨立驗證。對正式流程有效的獨立比對如下：

- HTML-only 階段：ORCL 正式結構化列與草案 8/8 一致；UNP 0 筆通過核對。
- 補齊來源後：見下方「補齊來源後的正式前半段重播」。

三家公司預檢只保存 FY2025 原始 HTML，沒有兩家原始 Company Facts 及獨立 FY2024 10-K 封面和來源雜湊。正式公司驗證先要求 Company Facts，並要求兩期 fiscal metadata 均為 verified。直接從 FY2025 10-K 重核的 12 筆事實涵蓋兩期 Concept、美元值、期間、列名與錨點。ORCL 現行適配可把「May 31」及年份轉成對應的五月底日期。FY2025 封面驗證通過，FY2024 比較期 iXBRL context 正確，獨立 FY2024 封面與其財年標籤仍未驗證。

## 13 項訊號與選題的 HTML 限定診斷

重新擷取六種原表事實的兩期值，使用正式訊號與選題函數離線檢查。此測試略去正式 Company Facts 篩選與財年封面驗證，並只提供六科目。以下數字僅適用於本診斷，Golden 草案只用於輸出比較。

| 公司 | 可計算／觸發 | 五項 provisional 訊號觸發判定 | 診斷選題 |
| --- | --- | --- | --- |
| UNP | 8/13，觸發 2 項 | 5/5 一致。淨利與 OCF 背離、流動比率低於門檻觸發 | Q_NET_001、Q_OCF_001、Q_OCF_003、Q_CA_001、Q_CL_001 |
| ORCL | 8/13，觸發 1 項 | 5/5 一致。流動比率低於門檻觸發 | Q_CA_001、Q_CL_001 |

另五項在兩家均不可計算，因診斷輸入未包含應收帳款、存貨、利息費用與長債科目。完整十三項逐筆狀態、兩公司所有原表列、公司定位及 Golden 配對均保存在結果 JSON。 [逐筆結果](results.json) · [重現程式](run_preflight.py) · [來源清單及雜湊](../three-company-golden-preflight/filings.json)

## 根因與待決事項

- **UNP HTML 備援覆蓋缺口（BC-54）。** 三張主表成功定位，流動資產與流動負債表頭也命中。UNP 把量級與日期合寫成「Millions, … December 31」，年份另置相鄰欄。現行適配的量級比對要求括號包住的「(in millions)」類型，日期比對要求獨立的月日，三表都只有定位適配，無量級與日期適配，既有 HTML 解析器在三張主表產出 0 筆可供逐列核對的 fallback 列。缺 Company Facts 時，CA／CL 的 6／3 筆原表列均未通過，營收、營業利益與 OCF 亦未通過這條 HTML-only 驗證。完整 Company Facts 路徑是否可補足，待資料到齊後重驗。
- **ORCL 未觀察到 CA／CL 解析缺口。** 原表頭路徑下，CA 4 筆組成合計 USD 24,579 million，CL 5 筆組成合計 USD 32,643 million，均對回小計。
- **待決（已由下節處理）**：先補齊兩家已保存的原始 Company Facts、FY2024 10-K 與對應來源清單，再重播正式前半段。若 UNP 仍有缺口，最小修正是針對已唯一定位的主表解析明示量級與跨欄日期，保留 iXBRL context、USD、數值與一致性驗證，再以原表及歧義反例回歸。

## 補齊來源後的正式前半段重播

2026-12-09。Codex 暫時無法使用，由 Claude 接手實作。專案開發者同意下載 SEC 公開資料，本節尚未經獨立覆核。

**來源下載**：從 SEC 下載兩家的 Company Facts、submissions 及 FY2024 10-K，使用專案既有的 `SEC_USER_AGENT`，值不寫入任何檔案。FY2024 10-K 以正式入口的 `select_prior` 規則挑選，兩家都只有 1 個候選，封面財年與截止日均為 verified。網址、位元組數及 SHA-256 記錄於 [sources.json](sources.json)，下載程式為 [download_sources.py](download_sources.py)。

| 公司 | FY2024 10-K accession | 申報日 |
| --- | --- | --- |
| UNP | 0000100885-25-000042 | 2025-02-07 |
| ORCL | 0000950170-24-075605 | 2024-06-20 |

**重播方式**：用凍結版 `db64f0fd…` 依序執行正式 Company Graph 的 `sec_acquisition → financial_validation → signal_screening → question_selection`，67 個 runtime 檔案雜湊執行前已驗證。所有 SEC 請求都改由保存檔回應，其他網址會讓執行中止。程式也移除 OpenAI 憑證，並停在文件索引之前，所以沒有模型或 Embedding 呼叫。重播程式為 [run_front_half.py](run_front_half.py)，逐家輸出在 `front-half/`，摘要在 [front-half-summary.json](front-half-summary.json)。

| 項目 | UNP | ORCL |
| --- | --- | --- |
| 兩期財年標籤 | FY2024／FY2025 verified | FY2024／FY2025 verified |
| 結構化原表列 | 全部 Verified，0 筆未解決；Q_INV_001 因無存貨科目留缺口 | 全部 Verified，0 筆未解決；Q_INV_001 同上 |
| CA／CL | Pass（表頭路徑，Company Facts 核對） | Pass（表頭路徑） |
| 正式篩選輸入與草案 12 筆事實（獨立比對） | 12/12 一致 | 10/12 一致；兩期營收待核可（BC-55） |
| 13 項訊號 | 觸發 2、未觸發 7、unavailable 4 | 觸發 1、未觸發 6、unavailable 6 |
| 草案五項訊號 | 5/5 一致 | 2/5 一致；其餘 3 項因營收待核可而 unavailable |
| 自動選題 | Q_NET_001、Q_OCF_001、Q_OCF_003、Q_CA_001、Q_CL_001 | Q_CA_001、Q_CL_001 |

**判定**

- **BC-54**：正式路徑用 Company Facts 核對後，UNP 全部結構化列都通過，HTML 備援缺口不影響正式執行。因此不修改程式、不重新凍結，列為 HTML 備援限制。
- **BC-55**：ORCL 兩期營收的正確候選已找到並通過所有檢查，等待人工核可。核可前三項與營收相關的訊號為 unavailable。依判準草案這三項都不會觸發，所以自動選題不受影響。
- **兩家 unavailable 的其餘訊號**：長債、利息費用、存貨等科目缺少可核對的事實，詳細原因見各家的 `concept-diagnostics.json`。這是既有的保守缺口，不是新發現的錯誤。
- **ORCL 年度**：重播鎖定 FY2025 accession。正式一鍵入口預設可能抓到 FY2026，正式 E2E 必須用 source replay 執行。

**後續（2026-12-09）**：專案開發者先核可兩筆營收候選，紀錄存於 `approvals/`；之後採用 BC-55 自動採用並凍結為 `ddeed15d…`。在新版重播（`front-half-bc55/`）中，ORCL 兩期營收不帶核可檔即可自動採用，草案事實 12/12、訊號 5/5，選題不變。核可檔保留為歷史紀錄，正式 E2E 不需要它。[BC-55 驗證](../bc55-equivalent-concepts/RESULTS.zh-TW.md)

**待決**：UNP、ORCL 判準草案的核准。
