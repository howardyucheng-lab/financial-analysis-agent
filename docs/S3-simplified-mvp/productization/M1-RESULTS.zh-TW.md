# S3 Workbench V1｜M1 實作與驗收結果

2026-12-10，Claude 實作，分支 `feature/web-ui`。依專案開發者指示「開始 M1」進行。**未經獨立覆核；API 呼叫 0 次。**

範圍依 [Streamlit V1 方案](STREAMLIT-V1-PLAN.zh-TW.md)第 5 節（M1：`runtime_check`、`run_store`、`presentation`，Standard Mode 與 Cached Demo；驗收 AC1–AC5）與 [UI/UX 設計方案](UI-UX-DESIGN.zh-TW.md)第 9、12 節。

## 1. 交付內容

| 位置 | 內容 |
| --- | --- |
| `app/streamlit_app.py` | 入口；`st.navigation` 四頁（Overview、Investigation、Review Center、Reports） |
| `app/s3_ui/runtime_check.py` | 啟動時依 `freeze.json` 與 `candidate-fingerprint.json` 重算 71 個檔案的 LF 正規化雜湊，不需要 git |
| `app/s3_ui/run_store.py` | 讀取一次執行的輸出資料夾；Key figures 只取 `screening.json` 的訊號數值 |
| `app/s3_ui/presentation.py` | 呈現規則：狀態標籤、拒答文字、未授權候選與拒絕原因、訊號規則與觀察值格式、頁首聲明、非 GAAP 說明 |
| `app/s3_ui/passage_links.py` | 10-K 段落連結（由原型擷取程式搬入 UI 層，邏輯相同） |
| `app/s3_ui/charts.py`、`theme.py`、`theme.css` | 四種訊號圖表（Altair）；Fluent-inspired 淺色色票、對比度計算、共用 CSS（只針對 `s3-*` class） |
| `app/s3_ui/shell.py`、`pages/` | 全域頁首（公司、資料來源切換、執行狀態）、聲明列、Overview、Investigation；Review Center 與 Reports 為 M2 佔位頁 |
| `app/tools/build_demo_data.py` | Cached Demo 打包與 `--check` 核對 |
| `app/demo-data/` | 5 家公司的保存結果與 `catalog.json`，共約 1.6 MB |
| `app/metadata/` | 兩份 UI metadata 草稿（由 `productization/metadata/` 以 `git mv` 移入，內容未改） |
| `.streamlit/config.toml` | 淺色主題、側邊欄底色、字型堆疊 |
| `app/requirements-app.txt` | `streamlit==1.45.1`、`altair==5.5.0` |
| `tests/app/`（5 個檔案） | 53 項測試，不需要 API key |

啟動方式（repo 根目錄）：

```powershell
streamlit run app/streamlit_app.py
```

## 2. 與方案不同或方案未定的地方

| 項目 | 實際做法 | 原因 |
| --- | --- | --- |
| Cached Demo 大小 | 約 1.6 MB，不是方案估計的約 22 MB | 只打包 UI 會讀的檔案：`composer/` 報告、`screening`、`selection`、`fiscal-metadata`、`workflow-trace`、`run`、`settings`、`Q_*.json`。未打包 SEC HTML 與 Company Facts JSON（`<TICKER>.json`，每家約 4 MB，UI 不讀） |
| `settings.json` 的 `output` 欄位 | 打包時移除（設計文件第 13 節第 4 點的建議） | 含開發機絕對路徑與使用者名稱。尚待專案開發者確認，但移除不影響任何畫面 |
| 敏感資訊檢查 | 打包時掃描本機路徑、e-mail、`sk-` 金鑰樣式與機密變數名稱，命中即中止 | 方案要求「含敏感資訊檢查」，規則由 Claude 擬定 |
| metadata 位置 | 移到 `app/metadata/`，設計文件連結已更新 | 讓 UI 與容器只依賴 `app/`；內容仍為草稿 |
| metadata 草稿狀態 | 畫面在調查理由下方與側欄標示「Draft … pending developer review」 | 設計文件第 13 節第 5 點尚未確認 |
| Live Analysis | 頁首可切換，但只顯示停用原因（M3 才實作；指紋不符時另列原因） | M1 範圍不含 Live |
| 頁首「Human review」 | 固定顯示 Not started／Not reviewed | 覆核功能在 M2 |
| 字型 | 寫在 `config.toml` 的 `font`（Streamlit 1.45 支援字型清單），共用 CSS 只套用到 `s3-*` 區塊 | 第一次用 CSS 套到 Streamlit 元件時，蓋掉了側欄的 Material Symbols 圖示字型，已改正 |
| 非 GAAP | 不把任何指標標為 GAAP；已授權解釋下方固定說明「管理階層說明可能引用非 GAAP 指標，系統不標示」 | 對應已知限制 Non-GAAP Disclosure Limitation |

## 3. 驗收結果（AC1–AC5 與設計文件的 M1 追加項目）

全部為離線測試；沒有呼叫模型、Embedding 或 SEC。

| # | 標準 | 結果 | 佐證 |
| --- | --- | --- | --- |
| AC1 | 核心 runtime 不變 | **達成** | `fingerprint.py --check`：`tree 382dd147be40 ok`；`git diff s3-mvp-v1 -- scripts src pyproject.toml` 為 0 行 |
| AC2 | 啟動指紋核對；竄改後停用 Live、頁首警告 | **達成（單元測試）** | `test_ui_runtime_check.py`：repo 通過（71 檔）；CRLF 副本仍通過；竄改 `run_s3_one_click.py`、刪除檔案、freeze 紀錄不可讀時都失敗。頁首警告與 Live 停用由 `shell.py` 依結果切換；竄改後的畫面沒有另做截圖 |
| AC3 | 5 家都能開啟，數值、主張與連結和保存的報告一致，無網路呼叫 | **達成** | `test_ui_apptest.py`：封鎖 socket 後，以 AppTest 逐家渲染 Overview，並逐題渲染 Investigation（MDLZ 7、UNP 5、ORCL 2、SHW 2、VZ 4 題），檢查題目、已驗證數值、已授權主張、段落連結、未授權候選與拒答文字 |
| AC4 | 呈現規則 | **達成** | `test_ui_presentation.py`：已授權、未授權、背景線索三類互斥，候選都有拒絕原因；MDLZ Q_NPM_001／Q_NET_001、UNP Q_NET_001、VZ Q_REV_001 顯示為「Not directly disclosed in the filing / could not be confirmed」；聲明固定；畫面文字不含「GAAP」標籤；狀態與拒絕原因文字和 `s3_report_composer`、`s3_delivery_report` 一致（parity test） |
| AC5 | Held-out 標示 | **達成** | `test_ui_demo_data.py`：SHW、VZ 標為 Held-out，並寫明正式結果為 `bb9bd377`（0/4，錯誤授權 1），本保存結果不取代它 |
| 12.6 #1 | 切換題目時各區塊來自同一題 | **達成** | 選取狀態只有一個（`question`，同步到網址 `?q=`）；AppTest 逐題比對 |
| 12.6 #2 | 多訊號題列出全部訊號 | **達成（測試資料）** | V1 Demo 沒有多訊號題；測試複製 MDLZ 並加入第二個訊號，畫面顯示「Triggering signals (2)」與兩個規則 |
| 12.6 #3 | 數值、門檻、狀態與 `screening.json` 一致 | **達成** | 門檻文字由引擎的 `threshold` 格式化；`null` 顯示 Not available 並列出 `missing`；UI 不重算、不改判 |
| 12.6 #5 | metadata 完整性 | **達成** | 15 題、13 個訊號；理由文字不含數字、ticker 與公司名稱 |
| 12.7 | 段落連結唯一定位、元素 id 存在 | **達成** | 18 個連結（MDLZ 12、UNP 4、VZ 2；ORCL、SHW 沒有引用段落）在保存的 10-K 中開頭文字唯一、id 存在。此測試需要本機保存的 10-K（gitignore），CI 會跳過 |
| 9.4 | 色票對比度 ≥ 4.5:1 | **達成** | 25 組文字／背景組合最低 4.53（白字在 `#0078D4` 按鈕上）；CSS 只使用色票中的顏色 |
| 9.4 | 各頁截圖檢查淺色主題一致 | **部分達成** | 在 Claude 內建瀏覽器以 1400×900 檢視 Overview（MDLZ、VZ）、Investigation（MDLZ Q_OPI_001、VZ Q_REV_001）與 Live 停用畫面，主題一致、表格與圖表可讀。**截圖未保存**：本機沒有 Playwright，Edge headless 只截到載入骨架 |

**其他測試**
- 新增程式 `ruff check app tests/app` 通過。repo 既有程式仍有約 6,600 項 lint 問題，與本次無關，未處理。
- 完整回歸：見第 4 節。

## 4. 完整回歸（AC12 的一部分，M3 才正式驗收）

- 專案 `.venv`（Python 3.13.5，沒有 Streamlit）執行完整 `pytest`：**381 通過、0 失敗**。即既有 340 項全部通過，加上新增測試中不需要 Streamlit 的 41 項；`test_ui_apptest.py`（12 項）因缺少 Streamlit 整檔跳過。
- 這 12 項 AppTest 在已安裝 Streamlit 1.45.1 的 Anaconda 環境另外執行，全部通過（`tests/app` 53/53）。Anaconda 環境沒有安裝本專案套件，不能用來跑完整回歸。
- 兩個環境合起來涵蓋全部 393 項，但**沒有一個環境同時具備全部依賴**。M3 的 AC12 需要在同一個環境（以及 CI 的 Windows 與 Linux）完整重跑。

## 5. 未驗證與限制

- **未經獨立覆核**；所有結果由實作者自行測試。
- Streamlit 畫面能開啟、測試通過，不代表財務內容正確。內容正確性仍以既有 Benchmark 與人工評分為準。
- 只在 Windows、Python 3.13.5、Streamlit 1.45.1 測試。CI（`ci.yml` 只安裝 `.[dev]`）沒有 Streamlit，AppTest 測試會跳過；CI 也沒有保存的 10-K，段落連結唯一性與打包核對會跳過。
- 窄螢幕版面、鍵盤操作與螢幕閱讀器未檢查（屬於「視覺調整」工作項）。
- Cached Demo 的結果來自 `da2f8ed9`／`1c7a5f6b`，不是 `382dd147` 的新執行；頁面已註明兩者只以離線重播證明等價。

## 6. 需要專案開發者確認

1. `settings.json` 移除 `output` 欄位，以及第 2 節的敏感資訊規則。
2. 兩份 metadata 草稿（15 題的理由文字、13 個訊號的顯示方式）。確認後把 `status` 改為已核准，畫面上的 Draft 標示會自動消失。
3. Cached Demo 改為約 1.6 MB、不含 Company Facts JSON。
4. 是否進入 M2（Review Center、Approval Gate、Audit Trail、下載）。
