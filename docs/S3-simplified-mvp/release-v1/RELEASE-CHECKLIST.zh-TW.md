# S3 MVP v1｜發版檢查清單（`s3-mvp-v1`）

2026-12-10，Claude 整理。發版候選 runtime 為 `382dd147be40aea6b12dbafcf078cda55cb877286516a778385f50423bfba366`。
**合併 main 與建立 tag 必須取得專案開發者的發版確認。**

## 1. 驗證結果

第三輪獨立差異覆核（覆核 HEAD `f7c3e23`，Linux、Python 3.13.5，離線）結論為**有條件通過**，詳見 [06 覆核紀錄](../mvp-v1-deliverables/06-HUMAN-REVIEW-RECORD.zh-TW.md)。以下依證據來源分成三類。

### 1A. 獨立驗證通過（覆核者實際執行）

| # | 項目 | 結果 |
| --- | --- | --- |
| A1 | 資料包完整性 | MANIFEST 908 筆 SHA-256 全部相符 |
| A2 | Runtime 指紋（從 bundle 獨立 clone） | `fingerprint.py --check` 通過：71 個檔案，`382dd147be40` |
| A3 | 新套件是否為逐字複製 | `derive.py --check` 通過（8 個模組與題庫，含 AST 比對） |
| A4 | BC-63 | 差異只有新增一行 import；3 項新測試 3/3 通過（未重跑「修正前會失敗」的負向驗證） |
| A5 | 匯入方式的變更 | `run_s3_mvp.py`、`run_s3_one_click.py` 的差異符合方案；靜態掃描沒有發現未列入指紋的直接本地匯入 |
| A6 | 語意實驗重新計分 | 相同；沒有新的模型呼叫 |
| A7 | 交付文件一致性 | `build.py --check`：9 個檔案、116 個數字、29 條主張 |
| A8 | Benchmark、評分、Held-out、歷史凍結紀錄 | `331364b..HEAD` 沒有變動；既有測試沒有刪改斷言 |

### 1B. 開發者（Claude）的實測結果，未經獨立重跑

| # | 項目 | 結果 | 證據 |
| --- | --- | --- | --- |
| B1 | 完整回歸（有保存資料） | 340/340 | `s3-components-refactor/regression.xml` |
| B2 | 保存輸出等價：財務數值、異常訊號、檢索結果、證據授權、報告 | SBUX、PEP、KO 共 5 組完全相同 | LangGraph 等價測試 |
| B3 | 歷史重播 | 138 筆，0 筆改變 | `s3-components-refactor/replay-b1.json` |
| B4 | 保存財報上的新舊解析器比對 | 相同 | `test_s3_components_equivalence.py` |
| B5 | 只含程式的副本（沒有 `docs/`） | 三個入口都能匯入 | [驗收結果](../experiments/s3-components-refactor/RESULTS.zh-TW.md) |
| B6 | 乾淨環境 CI（**僅 Windows**，換家目錄，無保存資料） | 293 通過、47 跳過、0 失敗；lint 通過 | [CI 方案](CI-PLAN.zh-TW.md) 第 5 節 |
| B7 | 淺層 clone 的指紋檢查 | 本機重現失敗（exit 128）；完整歷史的 clone 通過 | CI 提案已加 `fetch-depth: 0` |

### 1C. 因環境依賴限制未能獨立重現

| # | 項目 | 狀況 |
| --- | --- | --- |
| C1 | 依賴安裝 | 覆核環境的套件索引沒有提供 `requirements-ci.txt` 指定的版本；缺少 `langchain_openai`、`langgraph` 等 |
| C2 | 無保存資料的 pytest（Linux，換家目錄） | 只完成部分：244 通過、33 跳過、2 失敗、9 個收集錯誤，**全部來自依賴缺少**。**這不是 Linux CI 驗收** |
| C3 | 有保存資料的完整回歸、138 筆重播、LangGraph 等價、純程式副本匯入 | 執行逾時或沒有執行，未獨立重現 |

### 1D. 收尾項目

| # | 項目 | 狀態 |
| --- | --- | --- |
| D1 | CI 提案 `actions/checkout` 加上 `fetch-depth: 0`（覆核 P2） | 完成 |
| D2 | 06 覆核紀錄、07 已知限制區分三類證據 | 完成 |
| D3 | `PROJECT-IMPACT-REPORT` 附錄 B、C 的刪除 | 確認是專案開發者的修改：Claude 列出 14 行內容後，開發者回覆「提交刪除」，提交為 `f6a652a` |
| D4 | 指紋 `382dd147`、Benchmark、Golden Cases、Held-out 結果不變 | 見第 5 節 |
| D5 | 機密檢查 | 追蹤檔案與資料包中沒有 API key、`.env` 值或 SEC 聯絡資訊 |
| D6 | 發版確認 | **2026-12-10 專案開發者核准**；見 [Release Summary](RELEASE-SUMMARY.zh-TW.md) |

## 2. 發版步驟（取得確認後執行）

1. 確認工作樹乾淨、`fingerprint.py --check` 通過。
2. 在 `s3-components-refactor/` 寫入 freeze 紀錄（`382dd147`，取代 `60da5a12`），並在 06 記錄發版確認。
3. `main` 快進合併 `s3/bc53-freeze`（目前可以快進，不會產生合併提交）。
4. 建立附註 tag `s3-mvp-v1`，說明凍結的程式、評分證據的 runtime 與 Held-out 結果。
5. 不推送遠端（repo 目前沒有設定遠端）。

## 3. tag 說明（草稿）

```
S3 MVP v1

Frozen runtime: 382dd147 (60da5a12 + BC-63 + minimal refactor: runtime no longer depends on experiment folders or the home directory)
Scores: Human-approved; E2E evidence from da2f8ed9 (MDLZ) and 1c7a5f6b (UNP, ORCL, SHW, VZ) - Final Composite Evaluation
Held-out official result: bb9bd377 (1 accounting-basis false authorization, kept on record)
Independent review: 60da5a12 conditional pass; 382dd147 conditional pass (differential, offline; full regression/replay not independently reproduced)
Known limitations: 07-KNOWN-LIMITATIONS.zh-TW.md
```

## 4. 保留的限制

- `382dd147` 沒有新的 E2E；行為相同由逐字複製、保存輸出等價重播與歷史重播證明。
- 新路由沒有真實模型觸發的證據。
- 第二輪覆核環境沒有重現完整的 330 項測試與歷史重播。
- CI 只在 Windows 上由 Claude 實測；正式 CI 啟用時必須實際確認 Windows 與 Linux Runner 都通過，不得把第三輪覆核的部分測試描述為 Linux CI 驗收。
- 完整回歸、歷史重播與保存輸出等價只有開發者的實測結果。
- 評分沒有經過獨立的重新評分。

## 5. 不變性確認（D4，2026-12-10）

範圍是 `331364b`（`60da5a12` 凍結提交）到目前的 HEAD，加上工作樹。

| 項目 | 結果 |
| --- | --- |
| Runtime 指紋 | `fingerprint.py --check`：`tree 382dd147be40 ok`。收尾只改文件與 CI 提案，沒有動 runtime 檔案 |
| 變動範圍 | 只有 `scripts/`（BC-63、重構）、`tests/`、`s3-components-refactor/`、`release-v1/`、兩個覆核資料包、06／07／`build.py`／`PROJECT-IMPACT-REPORT`、交接文件、`.gitignore`，以及語意實驗的 `score.py` |
| Benchmark | `04-benchmark.json` 的 blob 相同（`7fecdd42e6`） |
| 評分 | `scoring-framework/` 沒有變動；`mvp-final-scores.json` 的 blob 相同（`67f664bcfc`） |
| Golden Cases | `semantic-adjudication-pilot/cases.json` 的 blob 相同（`dd17867788`），`golden-lock.json` 沒有變動；`qinv-golden-2026-12-01/`、`three-company-golden-preflight/` 沒有變動。`score.py` 只修改第二輪覆核要求的行尾驗證，竄改 Golden 時仍會驗證失敗 |
| Held-out | `held-out-shw-vz/` 沒有變動，正式結果仍為 `bb9bd377` |
| 最終 E2E 與歷史凍結紀錄 | `final-e2e/`、`bc61-final-e2e/` 與各 `freeze.json` 沒有變動 |
