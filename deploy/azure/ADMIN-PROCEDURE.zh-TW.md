# S3 Workbench｜系統擁有者管理程序（V1.0.2）

適用版本：V1.0.2 的 profile ＋ 6 位數 PIN 存取模型。本程序**沒有網頁管理介面、沒有管理者登入頁，也沒有萬用 PIN**。

## 權限依據
- 管理操作以系統擁有者的 Azure 權限（訂閱 Owner）為依據，透過 `az containerapp exec` 進入 container 執行。
- 沒有 Azure 權限的人無法執行這些指令。
- `--actor` 或 `S3_ADMIN_ACTOR` 只是自行輸入的標籤，**不是經過驗證的身分**。

## 執行方式（PowerShell）

```powershell
$az = "C:\Program Files\Microsoft SDKs\Azure\CLI2\wbin\az.cmd"
& $az containerapp exec -g rg-s3-workbench -n s3-workbench --command "python -m app.s3_ui.admin --actor owner profiles"
```

- 如果 app 已經縮到 0，先開一次網址把它喚醒，再執行 exec。
- 指令在 container 內讀寫 `/data`（Azure Files），與網頁使用同一份資料。

| 指令 | 用途 |
| --- | --- |
| `profiles` | 列出所有 profile：ID、名稱、是否啟用、24 小時內 PIN 錯誤次數 |
| `runs [--profile ID]` | 列出所有 Live 執行，包含沒有 profile 的舊紀錄（標示為 legacy record） |
| `show-run RUN_ID` | 單一執行的狀態、錯誤、費用，以及 engine log 最後 30 行 |
| `budget` | Live 預算帳本：每次的預留與實際扣款 |
| `reviews [--profile ID]` | UAT 覆核紀錄（決定、報告決定、筆記） |
| `verify-audit` | 驗證所有 audit hash chain，列出**第一個**不一致的檔案與事件 |
| `reset-pin PROFILE_ID` | 產生隨機的 6 位數臨時 PIN，只在這個終端機顯示一次 |
| `deactivate PROFILE_ID` | 停用 profile，之後無法開啟 |
| `reactivate PROFILE_ID` | 重新啟用，並清除 PIN 錯誤紀錄 |

## 稽核
- 每個管理指令（包括只是查看資料）都會寫一筆 `admin.<指令>` 事件到 `/data/audit/admin/_operations.jsonl`，內容包括時間、actor、profile ID、筆數、結果（ok / fail / error）。
- `reset-pin`、`deactivate`、`reactivate` 也會在 `/data/audit/profiles/_operations.jsonl` 寫入 `profile.*` 事件。
- audit 紀錄都不含 PIN 或密碼。
- 臨時 PIN 只出現在管理者的 exec 輸出中，請以私下管道交給 profile 擁有者。

## 常見處理
1. **忘記 PIN**：先用 `profiles` 找到 ID，再執行 `reset-pin <ID>`，把臨時 PIN 私下交給本人。目前沒有「強制下次修改 PIN」的功能，請提醒本人妥善保管。
2. **自動停用**（24 小時內錯 20 次）：先確認原因，再依序執行 `reactivate <ID>` 和 `reset-pin <ID>`。
3. **停用離開的使用者**：執行 `deactivate <ID>`。紀錄會保留，管理者仍然可以查看。
4. **定期檢查**：執行 `verify-audit`；結束碼 1 代表有不一致，第一個問題會列在 `FIRST INCONSISTENCY:` 之後。

## 告知使用者
- 側欄會顯示：紀錄對其他使用者隱藏，但系統擁有者可以為了維護、品質保證和稽核而檢視。
- 6 位數 PIN 是輕量的隱私保護，不是身分驗證。
