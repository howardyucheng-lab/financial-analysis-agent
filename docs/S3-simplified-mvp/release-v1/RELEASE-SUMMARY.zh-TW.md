# S3 MVP v1｜Release Summary（`s3-mvp-v1`）

2026-12-10。專案開發者核准正式發版。

## 1. 發版內容

| 項目 | 值 |
| --- | --- |
| Tag | `s3-mvp-v1`（annotated），指向加入本文件與 freeze 紀錄的提交 |
| 分支 | `main` 由 `s3/bc53-freeze` 快進合併，沒有合併提交；`main`、`s3/bc53-freeze`、`s3-mvp-v1` 指向同一個提交 |
| 凍結 runtime | `382dd147be40aea6b12dbafcf078cda55cb877286516a778385f50423bfba366`，共 71 個檔案（[freeze.json](../experiments/s3-components-refactor/freeze.json)、[candidate-fingerprint.json](../experiments/s3-components-refactor/candidate-fingerprint.json)） |
| 取代 | `60da5a12`（凍結提交 `331364b`） |
| 相對 `60da5a12` 的變更 | BC-63（`s3_debt.py` 補上一行 import）；最小重構（正式程式改由 `scripts/s3_components/` 提供，不再依賴實驗目錄與家目錄）。業務邏輯、Prompt、模型路由與檢索策略都沒有改變 |
| 遠端 | repo 沒有設定遠端，沒有推送 |

**核對指令**（repo 根目錄，需要完整歷史）：

```powershell
python docs/S3-simplified-mvp/experiments/s3-components-refactor/fingerprint.py --check
```

```powershell
git rev-parse main s3-mvp-v1^{commit} s3/bc53-freeze
```

## 2. 評分與版本對應

| Runtime | 凍結提交 | 用途 |
| --- | --- | --- |
| `bb9bd377` | `b381786` | Held-out 正式結果：0/4，錯誤授權 1（保留，不改寫） |
| `1c7a5f6b` | `e33cb5d` | Final Composite Evaluation：UNP、ORCL、SHW、VZ |
| `da2f8ed9` | `1ef25b0` | Final Composite Evaluation：MDLZ |
| `60da5a12` | `331364b` | B1＋BC-57 |
| **`382dd147`** | **`s3-mvp-v1`** | BC-63＋最小重構；本次發版 |

- 最終評分為 Human-approved（[mvp-final-scores.json](../experiments/scoring-framework/mvp-final-scores.json)）。
- 評分的 E2E 證據來自 `da2f8ed9` 與 `1c7a5f6b`。`382dd147` 沒有新的 E2E。
- Benchmark、評分、Golden Cases、Held-out 結果與歷史凍結紀錄，自 `331364b` 以來都沒有變動（[發版檢查清單](RELEASE-CHECKLIST.zh-TW.md)第 5 節）。

## 3. 驗證證據（依來源區分）

| 來源 | 內容 |
| --- | --- |
| **獨立驗證**（第三輪差異覆核，有條件通過；Linux、Python 3.13.5，離線） | 資料包完整性；`fingerprint.py --check`；`derive.py --check`（含 AST 比對）；BC-63 的差異與 3 項測試；匯入方式的變更；語意實驗重新計分相同；交付文件一致性；受保護檔案沒有變動 |
| **只有開發者（Claude）實測** | 完整回歸 340/340；138 筆歷史重播 0 筆改變；SBUX／PEP／KO 保存輸出等價；只含程式的副本可匯入；**僅 Windows** 的乾淨環境 CI 293 通過、47 跳過、0 失敗 |
| **未能獨立重現** | 覆核環境無法安裝指定版本的依賴；Linux 上部分 pytest 為 244 通過、33 跳過、2 失敗、9 個收集錯誤，全部來自依賴缺少；有保存資料的完整執行逾時 |

開發者的實測結果不算獨立驗證。**本次發版不代表已完成 Linux CI 驗收**；正式 CI 啟用時，必須實際確認 Windows 與 Linux Runner 都通過。

## 4. 保留的限制

完整內容見 [07-KNOWN-LIMITATIONS](../mvp-v1-deliverables/07-KNOWN-LIMITATIONS.zh-TW.md)。重點：

- 完整回歸、歷史重播與保存輸出等價沒有獨立重現。
- 新的 F1／F3 Sol 路由沒有真實模型觸發的證據。
- Held-out 有 1 筆會計口徑錯誤授權，保留紀錄。
- 評分沒有經過獨立的重新評分；模型非決定性沒有估計變異。
- CI 沒有保存資料，47 項測試會跳過。

## 5. 發版約束的遵守情形

- 沒有修改核心邏輯，沒有新增實驗，沒有呼叫付費 API，沒有刪除歷史檔案。
- [檔案保留清單](FILE-RETENTION-PLAN.zh-TW.md)的 5 個確認項目仍待回覆，沒有刪除或搬移任何檔案。

## 6. 下一階段

- 在 `feature/web-ui` 分支進行 Streamlit 產品化。
- 先提交實作方案與驗收標準，經核准後才開始開發。
- V1 範圍：Standard Mode、Cached Demo、受控 Live Analysis、Human Approval Gate、Reviewer Notes、Audit Trail、報告下載。
- Guide Mode 留到 V2。
