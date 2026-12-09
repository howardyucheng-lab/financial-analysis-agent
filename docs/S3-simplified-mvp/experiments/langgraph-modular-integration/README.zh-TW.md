# S3｜LangGraph 模組化工作流程

## 入口與流程圖

正式入口為 [run_s3_one_click.py](../../../../scripts/run_s3_one_click.py)。它先用既有申報發現挑選兩期，再將鎖定參數傳給 [run_s3_graph.py](../../../../scripts/run_s3_graph.py)。後者執行 compiled Company Graph。每道題由一個 compiled Question Subgraph 獨立處理，按原選題順序逐題執行。

以下圖檔直接從兩個 compiled Graph 的 get_graph().draw_mermaid() 產生。[Company Graph](company-diagram.md) · [Question Subgraph](question-diagram.md) · [Company Mermaid 原檔](company.mmd) · [Question Mermaid 原檔](question.mmd)

公司路徑為 SEC 取得、財務驗證、訊號篩選、選題。只有選到題目才準備一次文件索引，再逐題執行並立即寫入結果。空集合直接產報告。保留原 report.md，再由 Composer 另外輸出 composer/ 的 JSON 與 Markdown。workflow-trace.json 保存實際節點 ID。異常終止時保存已走過的公司和題目紀錄。

題目路徑由 R1 起始。Q_OCF_003 接原有 Python 原表調節並結束。Q_CA_001／Q_CL_001 保留歷史檢索路徑，略過 Mini、Sol 與組答。其餘題目沿用 Mini、T2／T3 條件式 Sol、客觀及 Scope 檢查。一般 R2 需求及適用的 R3 條目先準備，再共同進 Registry，沿用有已授權原因時才開啟 Final Answer。KO 的公司層向量建置行為與舊入口一致。

## 目錄及 State

| 檔案 | 職責及修改位置 |
| --- | --- |
| [company.py](../../../../scripts/s3_workflow/company.py) | 公司圖、逐題迴圈、保存結果與 Composer |
| [question.py](../../../../scripts/s3_workflow/question.py) | 單題圖及各階段 Node Adapter |
| [state.py](../../../../scripts/s3_workflow/state.py) | CompanyState 及 QuestionState 的圖介面 |
| [routing.py](../../../../scripts/s3_workflow/routing.py) | 集中定義條件路由；改動路由時保留既有語意稽核 |
| [run_s3_mvp.py](../../../../scripts/run_s3_mvp.py) | 以可獨立呼叫的公司及題目階段保留核心邏輯，直接 CLI 仍順序執行同一套階段 |
| [s3_report_composer.py](../../../../scripts/s3_report_composer.py) | deterministic 報告。只讀保存結果，不影響授權 |
| [s3_acceptance_budget.py](../../../../scripts/s3_acceptance_budget.py) | 一鍵驗收的 metered Graph 派送，直接 MVP baseline 路徑仍可選 |

CompanyState 保存原始 args、公司執行上下文 execution、question_index、had_error、trace、question_traces 及待收集的 current_result/current_trace。execution 依序持有申報、取用資料、驗證事實、篩選、選題和共用文件／向量。每道題以新 QuestionState 開始，包含自己的 execution 與 trace。題目 execution 持有 qid、題庫、比較期間、唯讀共用文件和本題 rec，依序增加 R1、候選、Mini／Sol、授權、Requirement 和產出資訊。結果收集只持有產物及路徑紀錄。沒有 checkpointer、持久化內部圖狀態或平行調度。

## Company Node Reference

公司節點定義於 company.py，stage adapter 呼叫 run_s3_mvp.py 同名階段。修改數值或訊號邏輯時查看共用階段，修改下表轉接時查看 routing.py。

| Node ID／共用階段 | 輸入 | 輸出及路由 |
| --- | --- | --- |
| sec_acquisition／company_acquisition | 已選 ticker、CIK、accession、期間 | 建立輸出目錄與保存 SEC 回應 |
| financial_validation／company_validation | 原始申報、Company Facts、比較期 | 原表列、驗證後事實、財年與來源檢查 |
| signal_screening／company_screening | 驗證事實與財年 | 現行 13 項篩選狀態 |
| question_selection／company_selection | 篩選、題庫或固定題參數 | 選題、原始診斷與 run 摘要；選題空時直接去報告 |
| document_index_preparation／company_index | 原申報與非空題單 | 一次性段落、章節、向量及模型客戶端 |
| question_subgraph | 公司上下文及當前題號 | compiled 單題結果、節點 trace；依舊隔離每題執行錯誤 |
| result_collection／company_collect | 當前題輸出 | 寫入 Q_*.json 並前進題號；依剩餘題目迴圈或產報告 |
| report_composer | 保存篩選、題目與 trace | report.md、composer/、workflow-trace.json |

## Question Node Reference

節點定義於 question.py，修改商業規則請定位 run_s3_mvp.py 的明確階段函式。模型或財務變更仍須重驗。原始 Registry 判定在適用的 R3 條目準備完成後統一驗證。

| Node ID／共用階段 | 輸入 | 輸出及路由 |
| --- | --- | --- |
| r1／question_r1 | 題目、財務驗證結果、scope | 答題要求及數值。長債計算共享資料在這一步取得 |
| objective_reconciliation／question_objective_reconciliation | Q_OCF_003 核對後的原表列 | Python 原表調節及 Registry，直接去結果 |
| retrieval／question_retrieval | 問句、期間、共用向量 | 既有 Dense Top 15、查詢資訊及候選 |
| review_setup／question_review_setup | R1、R2 及候選 | Mini payload 或客觀驗證。CA／CL 走 Registry |
| mini／question_mini | R2 與同題候選 | 保存分類、連結及路由旗標。T2／T3 轉 Sol，失敗保留缺口 |
| sol／question_sol | 同題引文、需求及 Mini 結果 | 保存覆核及可檢查連結。失敗直接保留缺口 |
| authorization／question_authorization | 模型候選、原文、期間、既有 Scope | 客觀引文、範圍審核、局部／合併授權與理由 |
| r2_registry／question_registry | 驗證數值、獲授權原因 | R1／R2 需求資料與來源 |
| r3／question_reconciliation | 額外需求與原始勾稽 | 適用的 R3 及其差額／缺口；未實作的條目沿用舊狀態 |
| registry_finalize／question_registry_finalize | 全部需求和來源 | 最終 Registry、財務指標與資訊缺口 |
| final_answer_gate | 已授權的原因集合 | 有原因才走 final_answer |
| final_answer／question_final | 授權證據與固定提示／Schema | 生成、驗證引用與保存主張 |
| question_result | 本題 rec | 離開子圖，交給公司結果收集 |

## 離線回放方式

回放測試替換 SEC 傳輸與模型呼叫邊界。原始 Embedding 響應未保存，故使用能重現保存排序的確定性單位向量，仍以正式 cosine 和去重取得候選。此方式驗證相同檢索輸入下的編排及後續輸出，未重測 Embedding API 或檢索泛化。歷史 Mini／Sol／Final Answer 回應只在實際 payload 與保存輸入相同時提供。公司數值、篩選、選題、資料缺口、單題輸出及格式檢查以保存申報及同次 CLI 進行對比。牆鐘時間不納入等價比對。無訊號為以保存輸入控制篩選旗標的路由案例，資料缺失以空 Company Facts 回放驗證。

[等價測試](../../../../tests/test_s3_langgraph_equivalence.py) · [遷移指紋](migration-fingerprint.json)

## Evaluation Scorecard

| 離線驗收項目 | 覆蓋及判定依據 |
| --- | --- |
| CLI／Graph 公司輸出 | 5 個案例的數值、篩選、選題、驗證紀錄與原 Markdown 報告一致（Starbucks、PEP、KO、無訊號、資料缺失） |
| Question Subgraph 等價 | Starbucks 11、PEP 5、KO 1，合計 17 題。逐題核對 R1、候選、授權、Registry、生成主張、引用及缺口，並與歷史保存題目結果比對 |
| 模型及索引邊界 | 3 個有題目的公司各建一次索引，CLI／Graph 模型邊界呼叫序列相同。2 個沒有選題的案例均不建索引、不執行題目節點 |
| 條件及報告 | 逐題 trace 核對 Sol、客觀題及 Final Answer 路由；5 個案例均完成 Composer |
| 財務正確率、訊號準確率、Recall／Precision／Hit Rate／MRR、分類及生成準確率 | 本次評估依保存結果核對等價性。新增 Ground Truth 或真實推論的正確率為 N/A，語意指標沿用原公司驗收紀錄 |
| API、Token、成本 | 新增 API 0 次、Token 0、成本 USD 0。E2E 帳本唯讀確認 71 筆均保持 |
| 完整回歸 | **192／192 通過**，原有 187 項及新增 5 項。另獨立確認既有輸出目錄在直接 Graph 入口被拒時，檔案仍完整保留。[pytest 紀錄](regression.xml) |

核心遷移前 60 份檔案中 57 份逐位元組一致。變更為共用階段拆分、一鍵派送及驗收帳本的 Graph 入口，另納入 Graph 模組和既有 Composer。Mini、Sol、Final Answer 的 Prompt 與 Schema 雜湊均與前候選相同，Mini 核對 1 至 15 筆候選的全部 Schema。新流程內容指紋及變更清單載於 migration-fingerprint.json。本次未執行付費 E2E。
