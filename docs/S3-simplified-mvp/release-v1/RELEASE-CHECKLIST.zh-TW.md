# S3 MVP v1｜發版檢查清單（`s3-mvp-v1`）

2026-12-10，Claude 整理。發版候選 runtime 為 `382dd147be40aea6b12dbafcf078cda55cb877286516a778385f50423bfba366`。
**合併 main 與建立 tag 必須取得專案開發者的發版確認。**

## 1. 程式與驗收

| # | 項目 | 狀態 | 證據 |
| --- | --- | --- | --- |
| 1 | BC-63 修正與回歸測試 | 完成 | [驗收結果](../experiments/s3-components-refactor/RESULTS.zh-TW.md) |
| 2 | 最小重構：正式程式不再依賴實驗目錄與家目錄 | 完成 | 靜態掃描、換家目錄測試、只含程式的副本可匯入 |
| 3 | 完整回歸 | 340/340 | `s3-components-refactor/regression.xml` |
| 4 | 保存輸出等價：財務數值、異常訊號、檢索結果、證據授權、報告 | 相同 | LangGraph 等價測試（SBUX、PEP、KO） |
| 5 | 歷史重播 | 0 筆改變 | `s3-components-refactor/replay-b1.json` |
| 6 | 語意實驗重新計分、交付文件檢查 | 相同；9 個檔案、116 個數字、29 條主張 | — |
| 7 | 乾淨環境 CI（Windows，換家目錄，無保存資料） | 293 通過、47 跳過、0 失敗；lint 通過 | [CI 方案](CI-PLAN.zh-TW.md) 第 5 節 |
| 8 | 新 runtime 指紋 | `382dd147`，71 個檔案 | `s3-components-refactor/candidate-fingerprint.json`；`fingerprint.py --check` |
| 9 | 歷史版本與評分對應 | 保留 | 06、07；下方第 3 節 |
| 10 | Benchmark、Held-out、原始實驗紀錄 | 未修改 | 範圍內沒有變動 |
| 11 | 差異覆核資料包 | 已準備 | `review-package-382dd147/`；壓縮檔在 repo 根目錄（不在版本控制內） |
| 12 | 獨立差異覆核 | **待進行** | — |
| 13 | 機密檢查 | 保存資料與追蹤檔案中沒有 API key、`.env` 或 SEC 聯絡資訊 | 打包工具會在發現 `.env` 中的值時中止 |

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
Independent review: 60da5a12 conditional pass (differential); 382dd147 <result>
Known limitations: 07-KNOWN-LIMITATIONS.zh-TW.md
```

## 4. 保留的限制

- `382dd147` 沒有新的 E2E；行為相同由逐字複製、保存輸出等價重播與歷史重播證明。
- 新路由沒有真實模型觸發的證據。
- 第二輪覆核環境沒有重現完整的 330 項測試與歷史重播。
- Linux 尚未實測。
- 評分沒有經過獨立的重新評分。
