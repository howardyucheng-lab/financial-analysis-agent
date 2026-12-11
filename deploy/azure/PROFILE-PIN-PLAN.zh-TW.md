# S3 Workbench｜個人 Profile ＋ 六位數 PIN 存取模型（提案，尚未實作）

> **已取消（2026-12-11）**：專案開發者決定不採用 Profile ＋ PIN，改為維持共用密碼模型，並只把 Live 操作者名稱從所有前端輸出中移除。曾經實作過一次（commit f5178cc），已用 git revert 撤回（commit 315ff3e），從未部署。本文件只保留作為決策紀錄。

2026-12-11，Claude 依專案開發者要求，檢查現有程式碼與儲存架構後提出。沒有修改程式、部署或正式資料；真正的 Live engine 維持關閉。

## 1. 現有架構重點（已檢查）

| 項目 | 現況 | 與本需求的關係 |
| --- | --- | --- |
| 共用密碼 | `access.py`：PBKDF2 secret；在 server 端解鎖 session（1800 秒）；猜錯次數依 IP 限制（只存在記憶體） | 保留。Profile 驗證的前提是共用密碼已解鎖 |
| 身分 | `identity.py`：自行輸入的名字，`user_id = "self:" + name`。覆核紀錄與 audit 依 `(run_id, source, user_id)` 分開 | 改成 `user_id = "profile:<profile_id>"`，資料表結構不需要改 |
| Live run | `/data/runs/<run_id>/status.json` 記錄 `user_id` 與 `operator`。`LiveRunner.runs()` 列出全部；`shell._live_context` 只接受 `runs()` 回傳的 run_id，URL 參數 `?live=` 也一樣 | **目前任何訪客都能看到全部 Live 歷史，也能用 `?live=<run_id>` 直接開啟**。這是要補的主要缺口 |
| UAT 覆核 | `/data/uat/reviews.sqlite` 與 audit，依 user_id 分開 | 改依 profile ID 分開 |
| 預算／並行 | `budget.sqlite`（全域每日與每月上限）、`live.lock`（全域只能一個）、重複請求時間窗 | 不改，維持全域 |

## 2. 架構與使用流程

```
公開訪客 ──（不需驗證）──> Cached Demo、個人沙盒覆核（不保存）
   │ 輸入共用密碼（既有）
   ▼
已解鎖 session（1800 秒）──> Profile 畫面：選擇既有 profile，或建立新的
   │ 新 profile：名稱（不可重複）＋ 設定 6 位數 PIN（輸入兩次）
   │ 既有 profile：輸入 PIN
   ▼
已驗證 profile ──> 自己的 Live 執行與歷史、UAT 覆核（/data/uat，依 profile ID）
   • 切換 profile：必須輸入目標 profile 的 PIN
   • 登出、手動鎖定、共用密碼 session 到期：profile 授權一起失效
```

- Profile 選擇與 PIN 輸入放在既有的側欄，在「Access password」區塊下方，不新增頁面。
- 公開訪客看不到 profile 名單、Live 歷史、Live 結果或 UAT 紀錄。
- 已解鎖但還沒驗證 profile 的人，看得到 profile 名稱清單，才能選擇（Netflix 式）；看不到任何 profile 的紀錄。

## 3. 程式與資料庫變更（全部在 `app/`，核心 `382dd147` 不動）

| 檔案 | 變更 |
| --- | --- |
| 新增 `app/s3_ui/profiles.py`（約 200 行） | **`/data/profiles.sqlite`**（DELETE journal，放在 Azure Files）：<br>• `profiles(profile_id TEXT PK = uuid4, name_key TEXT UNIQUE, display_name, pin_hash, active INTEGER, created_at, pin_set_at)`<br>• `pin_failures(profile_id, at)`：持久化的失敗紀錄<br>名稱正規化：`name_key = NFKC(name).strip().casefold()`，連續空白壓成一個，長度 2～40 字元。PIN 必須剛好 6 位數字，用 `access.make_hash` 做 PBKDF2 hash（加 salt，600,000 次迭代）。<br>函式：`create`、`verify`、`list_names`（只回傳顯示名稱與 ID）、`reset_pin`、`deactivate`。session 函式：`select`、`current`（同時檢查共用密碼 session 仍有效）、`clear` |
| `access.py`（小改） | `lock()` 與 session 到期時一併清除 profile 授權；`is_unlocked()` 不變 |
| `live_runner.py`（小改） | • `status.json` 增加 `profile_id`<br>• `runs(profile_id)` 只回傳 `profile_id` 相符的 run<br>• 新增 `open(run_id, profile_id)`：不符就丟出 `LiveError`<br>• `preflight` 在公開模式下要求已驗證的 profile（取代「輸入名字」）<br>• 全域預算、並行與重複請求檢查完全不變 |
| `shell.py`（小改） | • `current_user()` 在公開模式改回傳 profile 身分（`provider="profile"`、`verified=False`）<br>• `_live_context` 改用 `runs(profile_id)` 與 `open()`，所以 `?live=<別人的 run>` 會被視為不存在<br>• 側欄加上 profile 選擇、建立與 PIN 輸入，以及「Switch profile」和「Log out」按鈕<br>• 加一行說明：紀錄只有自己看得到，但系統擁有者可以檢視 |
| `review.py` | 不改。UAT 的寫入位置與 profile 身分由 shell 傳入，既有的 `(run, source, user_id)` 隔離就會生效 |
| `pages/live.py`（小改） | 歷史表只顯示自己的 run；沒有驗證 profile 時，顯示「選擇 profile 後才能執行與查看歷史」 |
| 新增 `app/s3_ui/admin.py`（約 120 行） | 只能用 `az containerapp exec` 在 container 內執行的 CLI，**沒有任何網頁入口**：<br>• `profiles`：列出 ID、名稱、狀態、失敗次數<br>• `runs [--profile]`：所有 run，包含沒有 profile 的舊紀錄<br>• `show-run <id>`：狀態、錯誤與費用<br>• `budget`：帳本內容<br>• `reviews [--profile]`<br>• `verify-audit`<br>• `reset-pin <profile_id>`：產生隨機 6 位數臨時 PIN，只顯示一次在管理者的終端機<br>• `deactivate <profile_id>` 與 `reactivate`<br>每個管理動作都寫進 `/data/audit/admin/_operations.jsonl`（沿用既有的 hash-chain AuditLog，tamper-evident），內容不含 PIN |

**PIN 防猜**（持久化在 `profiles.sqlite`，container 重啟或縮到 0 後仍然有效）：
- 同一個 profile 在 15 分鐘內錯 5 次，鎖 15 分鐘。
- 24 小時內累計錯 20 次，自動停用該 profile，需要管理者 `reactivate` 加 `reset-pin`。
- 既有依 IP 的共用密碼鎖定保留不變。
- 攻擊者必須先知道共用密碼才能嘗試 PIN；每天最多約 20 次，猜中 1/1,000,000 的 PIN 不可行。

## 4. 遷移與向下相容

- **沒有 profile 的既有資料**，例如 mock run `live-MSFT-20261211T051033Z-7abaf9`（`self:live acceptance`）、`/data/uat` 中 `self:` 的覆核、container check 紀錄：不刪除、不改動。因為它們沒有 `profile_id`，任何 profile 都看不到，只能用 `admin.py` 檢視。
- 原始的 audit 紀錄與 Cached Demo 不變。
- **本機模式**（沒有設定 `S3_REVIEW_WRITES`）：行為與 V1.0 完全相同，自行輸入名字。既有的 527 個測試應該都繼續通過。
- 沒有 `profiles.sqlite` 時會自動建立；不需要另外跑遷移腳本。
- 應用凍結會升級成 **V1.0.2**，核心不動。

## 5. 安全風險與剩餘限制

1. **6 位數 PIN 只是給受邀 UAT 使用者的輕量隱私保護，不是企業等級的身分驗證**。這點會寫進文件，畫面上也會提示。
2. 知道共用密碼的人看得到所有 profile 名稱（Netflix 式選單）。名稱可能是個人資料，建議使用者用暱稱。
3. 拿到共用密碼的人可以故意把某個 profile 的 PIN 打錯 5 次，讓它暫時鎖住（DoS）。鎖定只有 15 分鐘，管理者可以重設。
4. 系統擁有者（Azure Owner）可以檢視所有紀錄，畫面與文件會告知。PIN 是 hash，擁有者也看不到。
5. `reset-pin` 的臨時 PIN 會顯示在管理者的 exec 終端機。exec 的輸出不會寫進 container 的 console log，但需要在雲端驗收時確認。
6. Streamlit 的 session 只存在於 websocket 連線；關閉分頁後就要重新驗證。這是預期行為。
7. 全域預算與並行是共用的：某個 profile 用完當月預算，其他 profile 也無法執行。這符合「全域 USD 5」的要求。
8. 依 IP 的共用密碼鎖定仍然只存在記憶體（既有限制，不在本次範圍）。

## 6. 工作量估算

- 程式碼約 450～550 行，其中新增兩個檔案、修改 4 個檔案。
- 測試約 300～400 行。
- 大約 1～1.5 個工作階段。完成後跑完整離線回歸，凍結 V1.0.2，Docker 驗收。
- 不呼叫付費 API。

## 7. 測試計畫

**離線回歸（pytest，新增 `tests/app/test_profiles.py`）**
1. 公開訪客：看不到 profile 名單、Live 歷史或 UAT；`?live=<run_id>` 無效。
2. 建立 profile；名稱只差大小寫或前後空白時拒絕；PIN 格式錯誤時拒絕。
3. 正確 PIN 可以通過，錯誤 PIN 會被拒絕。
4. 錯 5 次後鎖定；換一個 session 或重新建立 store（模擬重啟）後鎖定仍在；24 小時累計錯 20 次後自動停用。
5. 跨 profile：`runs(A)` 不含 B 的 run；`open(B 的 run, A)` 丟出錯誤；UAT 覆核不會互相看到。
6. 切換 profile 需要目標 profile 的 PIN；`lock()`、共用密碼 session 到期、登出都會讓 profile 授權失效。
7. 持久化：重新建立 store、runner、service 後，profile 與歷史都還在。
8. Admin：可以列出與檢視所有紀錄，包括沒有 profile 的舊紀錄；`reset-pin` 後舊 PIN 失效、新 PIN 有效；`deactivate` 之後無法登入；admin audit chain 驗證通過。
9. 全域預算、單一並行、重複請求在不同 profile 之間仍然有效。
10. 既有的 Cached Demo、沙盒與 access 測試全部通過（527 個）。
11. `profiles.sqlite`、audit、session state、AppTest 的輸出中，都找不到明文 PIN 或共用密碼。

**雲端驗收（mock engine，需要另外核准部署；不放 OpenAI key）**
- 部署 V1.0.2 image，暫時設定 `S3_LIVE_ENABLED=1`、`S3_LIVE_ENGINE=mock`。
- 用兩個 profile 各跑一次 mock 執行，確認互相看不到，直接輸入對方的 run URL 也被拒絕。
- 測試 PIN 鎖定；重啟 revision 後鎖定仍在。
- 縮到 0 再冷啟動後，profile 與歷史都還在。
- 用 `az containerapp exec` 執行 admin 的列出、檢視、`reset-pin`、`deactivate`，並檢查 admin audit。
- 搜尋 log，確認沒有 PIN 或密碼。
- 驗收後把 Live 關回去。
