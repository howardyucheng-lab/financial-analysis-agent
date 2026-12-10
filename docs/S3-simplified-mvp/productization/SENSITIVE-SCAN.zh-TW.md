# S3 Workbench｜敏感資訊掃描規則與測試結果

2026-12-10，Claude 整理。程式在 [`app/s3_ui/sensitive.py`](../../../app/s3_ui/sensitive.py)，本文件不含任何實際敏感內容：測試用的值都是虛構的（例如 `sk-FAKE…`、`fake.person@example.org`）。

## 1. 用在哪裡

| 位置 | 命中時的處理 |
| --- | --- |
| Cached Demo 打包（`app/tools/build_demo_data.py`） | 停止打包，列出檔名與命中的規則名稱，不印出命中的文字 |
| 覆核者名稱、題目決策 Notes、Reviewer Notes、報告決策 Notes（`review.py`） | 拒絕儲存，表單顯示「看起來含有憑證、e-mail 或本機路徑，請移除」，已輸入的內容保留在表單 |
| Audit Trail 每筆事件（`audit.py`） | 拒絕寫入。Notes 原文本來就不進 Audit Trail，只記長度與 SHA-256 |
| 測試 | 掃描 Cached Demo 全部檔案、SQLite（含 WAL）、Audit Trail、Markdown 下載、覆核包 zip 內每個檔案 |

部署用的 `settings.json` 在打包時移除 `output` 欄位（本機絕對路徑）。原始實驗資料夾 `docs/S3-simplified-mvp/experiments/` 的紀錄不修改（本次 `git status` 該目錄無變更）。

## 2. 規則

| # | 規則名稱 | 偵測內容 | 說明 |
| --- | --- | --- | --- |
| 1 | local Windows user path | `X:\Users`、`X:\\Users`（JSON 跳脫）、`X:\home` | 開發機使用者路徑，會洩漏帳號名稱 |
| 2 | local Windows user path | `X:/Users/`、`X:/home/` | 正斜線寫法 |
| 3 | local POSIX home path | `/home/<名稱>`、`/Users/<名稱>`（前面不是字母、數字或點） | 排除網址內的路徑片段 |
| 4 | e-mail address | `名稱@網域.頂級網域`（頂級網域至少兩個字母） | 包含 SEC User-Agent 中的聯絡 e-mail |
| 5 | OpenAI-style API key | `sk-` 後接 16 個以上的英數字、`_`、`-` | |
| 6 | bearer token | `Bearer` 後接 16 個以上的 token 字元 | HTTP Authorization 標頭 |
| 7 | credential assignment | `api_key`／`api-key`／`secret`／`password`／`access_token` 後接 `=` 或 `:` 與 8 個以上非空白字元 | 例如設定檔或 log 中的賦值 |
| 8 | secret environment variable name | `OPENAI_API_KEY`、`SEC_USER_AGENT` | 變數名稱出現就視為可能夾帶值 |

規則以正規表示式實作，回傳「檔名: 規則名稱」，不回傳命中的文字。

## 3. 已知限制

- 規則是樣式比對，不保證找出所有敏感資訊。例如不是 `sk-` 開頭的金鑰、沒有寫成賦值的密碼、純姓名，都不會被偵測。
- 覆核者名稱是自填的姓名，不視為敏感資訊；但含 e-mail 時會被拒絕。
- e-mail 規則可能誤判財報中的聯絡信箱。目前 7 份保存結果都沒有命中；若日後誤判，打包會停止，需要人工判斷後調整規則。

## 4. 測試結果（2026-12-10，統一環境 `.venv-app`，離線）

| 測試 | 內容 | 結果 |
| --- | --- | --- |
| `test_scan_rule_catches_planted_value`（9 項） | 每條規則各放一個虛構值，確認命中正確的規則名稱 | 通過 |
| `test_scan_ignores_ordinary_filing_content`（4 項） | 財報數值、SEC 網址、財報文字、「token」單字不誤判 | 通過 |
| `test_no_sensitive_content` | Cached Demo 7 份結果的全部檔案 0 命中；`settings.json` 沒有 `output` 欄位 | 通過 |
| `test_no_secrets_anywhere`（AC9） | 設定虛構的 `OPENAI_API_KEY`、`SEC_USER_AGENT` 環境變數後跑完整覆核流程；4 種虛構敏感值寫進 Notes 都被拒絕；SQLite、WAL、Audit Trail、Markdown、覆核包每個檔案都沒有虛構值，掃描 0 命中 | 通過 |
| `test_audit_never_stores_note_text_or_secrets` | Audit Trail 只有 Notes 的 SHA-256，沒有原文；含金鑰樣式的事件被拒絕寫入 | 通過 |
| `test_sensitive_note_is_refused_in_the_page`（AppTest） | 在 Review Center 輸入含虛構金鑰的 Note：顯示錯誤、未儲存，錯誤訊息與頁面文字不回顯該值（輸入框保留原輸入供使用者修改） | 通過 |
| `build_demo_data.py --check` | 打包內容與來源一致，掃描 0 命中 | `demo-data up to date` |
