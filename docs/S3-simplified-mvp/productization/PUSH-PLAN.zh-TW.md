# GitHub Private Repository 推送計畫（待授權）

2026-12-10，Claude 準備。**尚未推送**，也尚未建立 remote。

## 1. 結論

可以推送：歷史中沒有任何真實的金鑰、SEC 聯絡資訊或個人 email。有一項異常需要決策（第 3 節：42 個實驗紀錄檔中有本機使用者資料夾名稱）。

## 2. 檢查結果

| 項目 | 結果 |
|---|---|
| 掃描範圍 | 所有分支與 tag 的全部歷史，2,156 個 blob |
| `.env` 真實值（OPENAI_API_KEY、SEC_USER_AGENT 與其中的 email） | 0 筆。以實際值逐位元組比對，值本身沒有輸出 |
| `sk-` 金鑰、Bearer token | 只在 `tests/app` 的刻意假值中出現（測試掃描規則用） |
| Email | 全部是範例地址（`example.com`、`example.org`） |
| 憑證指派 | 只有 `api_key="local-placeholder"` 與測試假值 |
| 秘密檔名（`.env`、`.pem`、`.key`、credentials） | 歷史中只有 `.env.example` |
| 提交者身分 | 只有 `Claude <claude@localhost>`（68）與 `Codex <codex@localhost>`（8），沒有個人 email |
| 大檔案 | 沒有 blob 超過 5 MB；`.git` 30 MB |
| 已忽略 | `.env`、`.env.*`、`var/`、`.venv-app/`、`*.sqlite*`、`*.log`、Live 原始輸出 |
| 未追蹤、不推送 | `.claude/launch.json`（本機工具設定，建議加入 `.gitignore`） |

## 3. 異常：本機路徑含使用者資料夾名稱

- 42 個檔案（全部是歷史實驗紀錄，例如各次 E2E 的 `one-click-dispatch.json`、`bc33` 診斷 README）含有 `C:\Users\<您的使用者資料夾>\…` 的本機路徑。
- 這些是原始實驗紀錄，依規定不能修改；改寫 Git 歷史也會改變所有 commit ID，包含已凍結的 `s3-mvp-v1` tag。
- **建議**：Private Repository 只有您授權的人看得到，接受現況，不改寫歷史。若日後要公開，再另外處理。

## 4. CI 設定

| Workflow | 平台 | 內容 |
|---|---|---|
| `app-ci.yml` | ubuntu-latest、windows-latest，Python 3.13 | fingerprint、demo-data、Workbench lint、完整 pytest（含 Linux 的 Chromium 下載測試） |
| `ci.yml` | ubuntu-latest，Python 3.11 | 核心測試（`--ignore=tests/app`）。已移除全庫 `ruff check .`：凍結 runtime 與實驗紀錄有 6,617 個歷史 lint 問題，不能修改 |

- CI 不需要任何 GitHub Secret，也不呼叫 API。
- `main` 分支上仍是舊版 `ci.yml`（含全庫 lint），推送 `main` 後那一次 CI **會失敗**。這是歷史 lint 問題，不是新問題。合併 `feature/web-ui` 後就會改用新設定。

## 5. 推送步驟（授權後執行）

1. 由您在 GitHub 建立**空的 Private Repository**（不要勾選 README、.gitignore、License）。本機沒有 `gh`，所以由您在網頁建立，並把網址告訴我。
2. 我在本機執行：
   ```
   git remote add origin <您提供的網址>
   git push -u origin feature/web-ui
   git push origin main s3-mvp-v1
   ```
   先推 `feature/web-ui`，讓兩個 workflow 在 Windows 與 Linux 執行。`s3/bc53-freeze` 已包含在 `feature/web-ui` 中，不另外推送。
3. 第一次推送時，Git Credential Manager 會要求登入 GitHub，請您自己完成登入；我不會輸入任何帳號密碼或 token。
4. 推送後，我回報兩個 workflow 的結果。Linux 驗收項目（`killpg` 停止程序樹、Linux 下載測試）以 CI 結果為準。

## 6. 需要您授權或決定

1. 是否接受第 3 節的本機路徑（建議接受）。
2. 是否把 `.claude/` 加入 `.gitignore`（建議加入）。
3. 建立 Private Repository 後提供網址，並明確授權推送第 5 節列出的分支與 tag。
