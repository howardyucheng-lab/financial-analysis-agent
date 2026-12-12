# V1.1 基準評估公司名單

日期：2026-12-12。狀態：**專案開發者已確認**。依[抽樣規則](SAMPLING-RULE.zh-TW.md)抽出；沒有讀取任何公司的申報內容。

## 角色指定（2026-12-12，專案開發者）

- 下列 10 家「診斷組」正式指定為 **Diagnostic Set**。結果已被看過、也會用來修正，**不得再作為 V1.1 最終 Held-out 測試**；之後只能當迴歸案例。
- 「確認組」9 家是最終 Held-out 測試的保留名單，定版前不讀取申報。

## 抽樣紀錄

- 種子：`62ed4fa39983f8e253298a374609b8f1bf66bdf8`
- 母體：[List of S&P 500 companies](https://en.wikipedia.org/w/index.php?title=List_of_S%26P_500_companies&oldid=1390039731)（版本 1390039731，最後編輯 2026-12-07 UTC）。依 CIK 去重 500 家，排除金融、不動產與用過的公司後 375 家。
- 排除規則 3 依 SEC submissions 中繼資料核對（只看申報清單，未開啟申報文件）。

## 診斷組（10 家）

本輪 10 家 × 11 指標 × 2 期＝220 個值，只做取數測試（抽樣規則修訂 2）。

| 產業 | 代號 | 公司 | CIK | 期末 | Accession |
| --- | --- | --- | --- | --- | --- |
| Communication Services | TKO | TKO Group Holdings | 1973266 | 2025-12-31 | 0001193125-26-071651 |
| Consumer Discretionary | RCL | Royal Caribbean Group | 884887 | 2025-12-31 | 0000884887-26-000007 |
| Consumer Staples | GIS | General Mills | 40704 | 2026-05-31 | 0001628280-26-046466 |
| Energy | DVN | Devon Energy | 1090012 | 2025-12-31 | 0001193125-26-056485 |
| Health Care | WST | West Pharmaceutical Services | 105770 | 2025-12-31 | 0000105770-26-000010 |
| Industrials | RTX | RTX Corporation | 101829 | 2025-12-31 | 0000101829-26-000006 |
| Industrials（第 2） | NOC | Northrop Grumman | 1133421 | 2025-12-31 | 0001133421-26-000003 |
| Information Technology | MSI | Motorola Solutions | 68505 | 2025-12-31 | 0000068505-26-000010 |
| Materials | CF | CF Industries | 1324404 | 2025-12-31 | 0001324404-26-000007 |
| Utilities | ED | Consolidated Edison | 1047862 | 2025-12-31 | 0001047862-26-000031 |

## 確認組（9 家，版本定案前不讀取）

| 產業 | 代號 | 公司 | CIK |
| --- | --- | --- | --- |
| Communication Services | GOOGL | Alphabet | 1652044 |
| Consumer Discretionary | NCLH | Norwegian Cruise Line Holdings | 1513761 |
| Consumer Staples | CASY | Casey's General Stores | 726958 |
| Energy | CVX | Chevron | 93410 |
| Health Care | DVA | DaVita | 927066 |
| Industrials（第 3） | FIX | Comfort Systems USA | 1035983 |
| Information Technology | FSLR | First Solar | 1274494 |
| Materials | STLD | Steel Dynamics | 1022671 |
| Utilities | NEE | NextEra Energy | 753308 |

## 排除與遞補

| 公司 | 原因 | 遞補 |
| --- | --- | --- |
| ExxonMobil（CIK 2115436） | 該 CIK（ExxonMobil Holdings Corp）尚無 10-K | 診斷組改為 DVN，確認組順移為 CVX |

版本控制中的文字檔沒有發現上述公司曾用於開發或評估（`RTX` 的唯一命中是 NVIDIA 的 GPU 產品名；圖片檔的位元組命中不計）。

## 您確認時請留意

- **公用事業（ED）與能源（DVN）** 的損益表和製造業差異大，可能讓現有指標不適用。這正是要量測的情況，但若您認為超出產品目標範圍，需在讀取申報**前**決定。
- 抽樣規則已 commit 但尚未 push，本機 commit 的防竄改證明力有限。要更容易被查證，需在讀取申報前 push。
