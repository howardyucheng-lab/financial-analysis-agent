# S3 Development Records

### 2026-12-09 | Q_OCF_003 與 Q_OPI_001 診斷

- UNP Q_OCF_003：根因是調節起點列只接受 ProfitLoss。暫存副本模擬改為「沒有 ProfitLoss 時才用 NetIncomeLoss」後，UNP 10 列調節殘差為 0，其他 5 家結果不變或在更後面的檢查停止。
- MDLZ Q_OPI_001：「due to the following:」後接橋接表，表後說明段落沒有寫出 operating income，未進 Top 15。方案是檢索端同章節鄰段擴充。
- 兩項都沒有修改 runtime，API 0 次，`ac22c780…` 維持基準。[診斷](experiments/post-ac22c780-diagnosis/RESULTS.zh-TW.md)

### 2026-12-09 | 三家 E2E 人工評分

- 專案開發者完成 14 題評分：數值 13/13，引用 3/3 題（5/5 主張），錯誤授權 0，原表題覆蓋 6/6，敘事題 ✓2、△1、✗5。
- 評分確認：MDLZ Q_OPI_001 屬檢索漏檢；UNP Q_OCF_003 屬結構化缺口；3 題淨利類題目原文沒有直接歸因。UNP Q_OCF_001 漏掉的抵銷因素 p0212 被 BC-56 標題清單擋下，列為後續項目。[Scorecard](experiments/three-company-bc56-e2e/SCORECARD.zh-TW.md)

### 2026-12-09 | BC-56 修正、凍結與三家重跑

- `s3_scope.py` 新增公司層級 MD&A 章節授權。離線重播 8/8 改善，錯誤授權 0/14。SBUX 付費重錄 USD 0.13，重播測試改用新的重錄輸出。完整 pytest 228 項通過。
- 專案開發者同意凍結 `ac22c780…`，三家 E2E 重跑合計 USD 0.1192，敘事回答由 2/8 升到 3/8，數值與訊號維持全對。由 Claude 實作與檢查，未經獨立覆核。[結果](experiments/three-company-bc56-e2e/RESULTS.zh-TW.md)

### 2026-12-09 | 三家 E2E Evaluation Scorecard

- 從保存輸出離線計算，API 0 次。財務數值 36/36、訊號判定 15/15、客觀原表題 6/6；敘事回答覆蓋 2/8，更正前一版的 2/9。
- 沒有回答的 6 題中，授權漏判 1 題（BC-56）、切塊或檢索漏檢 1 題、結構化資料缺口 1 題、原文可能本來就沒有直接解釋 3 題。檢索指標只有 2 個判準案例，屬 provisional。[Scorecard](experiments/three-company-frozen-e2e/SCORECARD.zh-TW.md)

### 2026-12-09 | 三家凍結版正式 E2E

- 經專案開發者核准，在 `ddeed15d…` 依序執行 MDLZ、UNP、ORCL，三家都 completed，判準事實 12/12、訊號 5/5，合計 USD 0.1026。回答內容尚未人工評分。（[三家 E2E](experiments/three-company-frozen-e2e/RESULTS.zh-TW.md)）

### 2026-12-09 | BC-55 等義 Concept 自動採用與重新凍結

- 營收匯入 Concept 未通過原表核對時，若候選 Concept 屬封閉白名單、該期間只有一個候選、在 Company Facts 中兩個 Concept 同值，且沒有人工決定紀錄，就自動採用候選，並留下診斷紀錄。
- 新增測試 5 項，完整 pytest 212 項通過。前半段 A/B 重播中，UNP、MDLZ、SBUX、PEP 結果完全相同；ORCL 兩期營收自動採用，草案事實 12/12、訊號 5/5，選題不變。
- 專案開發者同意凍結 `ddeed15d…`，取代 `db64f0fd…`，三家正式驗收都改用此版。API 0 次，未經獨立覆核。[驗證](experiments/bc55-equivalent-concepts/RESULTS.zh-TW.md)

### 2026-12-09 | UNP、ORCL 補齊來源與正式前半段重播

- Codex 完成 HTML-only 預檢後暫時無法使用，由 Claude 接手。經專案開發者同意，從 SEC 下載兩家的 Company Facts、submissions 及 FY2024 10-K，並記錄雜湊。
- 用凍結版離線重播正式 Company Graph，從取得來源到自動選題，不呼叫模型。兩家財年標籤均為 verified，結構化原表列全部通過。UNP 判準草案事實 12/12、五項訊號 5/5 一致，選出 5 題。ORCL 事實 10/12，兩期營收待人工核可（BC-55），選出 2 題。
- BC-54 不影響正式路徑，不修改程式、不重新凍結。本輪尚未經獨立覆核。[預檢與重播](experiments/unp-orcl-offline-preflight/RESULTS.zh-TW.md)

### 2026-12-09 | BC-53 候選版凍結

- 專案開發者同意凍結含 BC-53 的候選版，runtime SHA-256 為 `db64f0fd…`。下方「未更新候選版本指紋」是修正當時的狀態，現已由凍結指紋取代。
- Claude 兩輪唯讀覆核：首輪找到非首欄分組列可能被略過，Codex 修正後完整回歸 207 項通過。第二輪在封鎖 API 的條件下重跑 MDLZ 客觀題重播，結果與保存產物一致；67 個 runtime 檔案、壓縮快照及樹雜湊也逐一吻合。
- 凍結指紋另記錄 BC-53 測試、回歸 XML 及重播產物的雜湊。範圍限離線驗證，未執行正式 E2E，API 0 次。[複核紀錄](experiments/bc53-current-subtotal-boundaries/RESULTS.zh-TW.md) · [凍結指紋](experiments/bc53-current-subtotal-boundaries/reviewed-candidate-fingerprint.json)

### 2026-12-09 | BC-53 流動科目組成辨識

- 合併資產負債表若沒有獨立流動科目表頭，以原表大標與唯一的流動小計界定完整區塊，逐列沿用既有驗證，組成合計須與原表小計一致。
- MDLZ 保存財報的流動資產及流動負債明細均通過離線勾稽。Starbucks、PEP 保存結果用於比對原有版型，歧義案例用於驗證拒絕行為。
- 新增 API 次數為 0。本輪未更新候選版本指紋或重跑 E2E。驗收詳見 [BC-53 離線結果](experiments/bc53-current-subtotal-boundaries/RESULTS.zh-TW.md)。

### 2026-11-30 | Simplified MVP execution path

- Expected: with a question bank, retain triggered mandatory questions and answer from retrieved filings and Python financial context, including optional sourced company background. Keep experimental reviews available separately.
- Observed: the CLI skips supplemental question generation by default when a bank is supplied and turns off the additional model reviews unless --advanced-reviews is specified. Offline synthetic checks verified three inventory questions, a skipped supplement, and preservation of company context. The existing 119 tests passed.
- Evidence and limits: planner, Graph and CLI integration checked with fake dependencies. No live API or full end-to-end evaluation was run. Without a question bank the original LLM planner path remains. The question sufficiency status and semantic/numeric claim verification are not part of the simplified path, and figures remain pending review. The original advanced implementation remains available through the explicit flag.


### 2026-11-30 | S3 follow-up decision scaffold

- Expected: provide an English notebook for the Project Developer to implement the decision after an initial evidence assessment, using one follow-up query at most and two final explanation states.
- Observed: Notebook 51 contains synthetic inputs, validation and routing TODOs, and a verification cell. Notebook JSON was read back successfully. The Project Developer has not completed the functions; behavior, real model decisions and Graph integration remain unverified.
- Evidence: notebook structure check only. No model or API call was performed.


### 2026-11-30 | S3 follow-up routing verification

- Expected: route sufficient reviews to answer, partial reviews with a query to one follow-up, and partial reviews without a query to answer with a gap; reject invalid status and missing gap.
- Observed: all Notebook 51 code cells executed offline and the three routes and two boundary checks passed.
- Evidence and limitations: synthetic inputs only; the assessment model, search budget enforcement and production Graph integration remain unverified.


### 2026-11-30 | S3 first-round retrieval scaffold

- Expected: provide an English notebook for reusing the existing scope, ranking and deduplication functions to retrieve at most 15 first-round passages.
- Observed: Notebook 52 contains a retrieval function TODO, synthetic verification and an optional guarded embedding call using a predefined question and local filing cache. Notebook structure was read successfully.
- Limitations: the Project Developer has not implemented the function; behavior and the real filing output remain unverified. No API request was made.


### 2026-11-30 | S3 first-round retrieval review

- Expected: filter filing scope, rank all eligible passages, deduplicate to at most 15 and retain duplicate records without changing inputs.
- Observed: the Project Developer implemented the function. Synthetic notebook checks passed, and a company with no eligible passages raised ValueError.
- Evidence and limits: offline execution of Notebook 52 cells and a synthetic boundary case. The saved real-filing cell was disabled; real embeddings and Graph integration remain unverified.


### 2026-11-30 - S3 first-round saved output review

- Expected: the real filing retrieval returns at most 15 deduplicated passages, retaining passage IDs and source URLs.
- Actual: Notebook 52 saved output shows 15 passages and 12 embedding tokens; p0487 appears at rank 3. No notebook error output was saved.
- Evidence: notebooks/agent_development/52_s3_first_round_retrieval.ipynb, real-retrieval cell (execution 5).
- Remaining gap: retrieval ranking alone does not establish that a passage answers the question; evidence selection and answer sufficiency have not been verified by this check.


### 2026-12-01 | S3 question bank restructuring

- Expected: 13 signals with five focused draft questions each; preserve existing mandatory flags where IDs remain.
- Actual: 65 questions; 24 new IDs; 1 removed IDs: ['inv_valuation_policy']; 28 retained mandatory flags.
- Evidence: docs/investigation-directions.json and docs/investigation-directions.zh-TW.md, version 4.
- Remaining gap: reviewer approval, industry applicability, full semantic review, retrieval cost, historical question mapping and new supplemental coverage are not yet validated. Splits of mandatory compound questions do not automatically make new questions mandatory.


### 2026-12-01 | Question bank validation

- Expected: 13 signals, five unique questions per signal, and the existing mandatory-planner tests pass.
- Actual: 65 unique draft IDs across 13 signals, with at least two mandatory flags per signal; four mandatory-question tests passed.
- Evidence: JSON structural assertions and `python -m pytest tests/test_mandatory_questions.py -p no:cacheprovider -q`.
- Remaining gap: these checks do not establish accounting accuracy, question suitability, semantic uniqueness, coverage of split mandatory topics, or real retrieval quality.


### 2026-12-01 | Shared-question bank initial design draft

- Expected: create a separate draft with centrally defined question IDs, mappings for the existing 13 signals, and distinction between direct and conditionally considered questions without changing the formal planner.
- Actual: AI drafted 17 shared questions and 13 signal mappings; references and exact signal names passed local structural checks. Low interest coverage has no drafted direct narrative question; triggers, applicability and historical question coverage remain pending review. The Project Developer directed the design and requested the draft.
- Evidence: docs/S3-simplified-mvp/question-bank-s3-draft.json and question-bank-s3-draft.zh-TW.md. Existing bank and production code were not changed.
- Remaining gap: no semantic, accounting, industry or real-case validation; no approval of mandatory scope, automatic conditional activation, complete legacy ID mapping or integration.


### 2026-12-01 | Inventory signal question mapping review

- Expected: record the Project Developer's confirmation of two direct and two conditional inventory signal question associations, without approving other signals or activating conditional questions.
- Actual: inventory mapping marked confirmed pending implementation; other mappings and question definitions remain draft. Chinese review note added.
- Evidence: docs/S3-simplified-mvp/question-bank-s3-draft.json and question-bank-s3-draft.zh-TW.md.
- Remaining gap: conditional activation, evidence interpretation, retrieval quality, other signals and production integration are unverified.


### 2026-12-01 | Shared-question selection prototype scaffold

- Expected: record the approved same-company, same-period ID-based question reuse rule and prepare an English notebook for Project Developer implementation.
- Actual: AI created Notebook 53 with sample data, an unfinished selection function, acceptance checks and reference reflection; existing Planner was inspected and rejects duplicate mandatory IDs rather than merging them. The Project Developer approved the proposed selection approach.
- Evidence: notebooks/agent_development/53_s3_shared_question_selection.ipynb and src/financial_analysis_agent/agent/planner.py.
- Remaining gap: implementation, boundary checks and production integration are not completed or verified; receivables mapping is an unapproved example, and conditional activation is excluded.


### 2026-12-01 | Shared-question selection review

- Expected: select direct questions for triggered signals, merge shared IDs without losing signal links, reject missing references, and preserve inputs.
- Actual: Project Developer implemented Notebook 53; saved cells replayed offline and all assertions passed. Additional empty list, duplicate signal and unavailable signal checks passed. AI converted three comments to English to follow notebook language preference.
- Evidence: notebooks/agent_development/53_s3_shared_question_selection.ipynb and offline replay.
- Remaining gap: only synthetic single-company-period inputs were checked; conditional activation, real question-bank mapping, reporting of unavailable signals and production integration remain unverified.


### 2026-12-01 | Unavailable signal notebook review

- Expected: return unavailable signal data with signal_id and missing keys, and pass the saved assertions.
- Actual: Project Developer's function finds the unavailable signal and its missing data but returns the key name instead of signal_id; the saved expected-output assertion fails. The empty-input assertion has not run after that failure.
- Evidence: notebooks/agent_development/53_s3_shared_question_selection.ipynb, saved execution cells and AssertionError.
- Remaining gap: key naming must be corrected and all assertions rerun; integration and real data remain unverified.


### 2026-12-01 | Unavailable signal fix verified

- Expected: retain unavailable signal IDs and missing data, including empty inputs.
- Actual: Project Developer changed the output key to signal_id; saved assertions and an additional two-signal synthetic case passed offline.
- Evidence: notebooks/agent_development/53_s3_shared_question_selection.ipynb and offline replay.
- Remaining gap: real screening integration and combined question-selection output remain unverified.


### 2026-12-01 | Combine direct questions and unavailable signals

- Expected: return selected direct questions and unavailable signal gaps together while excluding conditional questions and preserving source inputs.
- Actual: AI added a notebook wrapper using the Project Developer's existing two functions; an offline synthetic replay passed existing assertions, mixed-status, empty-input, conditional-exclusion and missing-list isolation checks.
- Evidence: notebooks/agent_development/53_s3_shared_question_selection.ipynb, combined selection section and offline replay.
- Remaining gap: real question-bank input, conditional activation, cross-company scoping and formal Planner integration are not validated. The new notebook cell has not been executed in the user's notebook session.


### 2026-12-01 | Load real draft question bank in prototype

- Expected: load the S3 draft JSON, use the Project Developer-confirmed inventory mapping and return its two direct questions without activating conditional ones.
- Actual: AI added an offline notebook cell and replayed the notebook against the local draft; it returned Q_INV_001 and Q_REV_001, with no unavailable signals.
- Evidence: notebooks/agent_development/53_s3_shared_question_selection.ipynb and docs/S3-simplified-mvp/question-bank-s3-draft.json.
- Remaining gap: individual question definitions and other mappings remain draft; conditional selection, real financial screening, retrieval and production integration were not tested. The new cell has not been executed in the Project Developer's session.


### 2026-12-01 | Signal mapping review gate prototype

- Expected: reject triggered signals with unknown or unconfirmed question mappings, accept the confirmed inventory mapping, and retain data gaps for unavailable signals even if their mapping is draft.
- Actual: AI added an offline notebook wrapper and replayed saved cells; all three cases passed using the local draft bank.
- Evidence: notebooks/agent_development/53_s3_shared_question_selection.ipynb; offline replay of the draft and confirmed mappings.
- Remaining gap: this validates mapping status only; individual question wording and the global bank remain draft. No production integration, real screening or retrieval was tested. The new notebook cell has not been run in the Project Developer's session.


### 2026-12-01 | Receivables mapping confirmation and shared-question check

- Expected: record the Project Developer's confirmation of receivables and revenue direct questions, then merge the shared revenue question for two confirmed signal mappings.
- Actual: mapping marked confirmed pending implementation; AI added a notebook example. Offline staged execution returned three unique questions, with Q_REV_001 linked to both inventory and receivables. The draft-rejection example now uses an unconfirmed operating-margin mapping.
- Evidence: docs/S3-simplified-mvp/question-bank-s3-draft.json, Chinese review note and notebooks/agent_development/53_s3_shared_question_selection.ipynb.
- Remaining gap: confirmed mappings do not approve the whole bank; real screening, filing search, cross-period scoping and production integration remain unverified. The new cell has not been run in the Project Developer's notebook session.

- Post-install check: all Notebook 53 code cells replayed offline using the updated local draft bank; confirmed/draft mapping and three-question shared-ID assertions passed. No model or filing retrieval was called.


### 2026-12-01 | Conditional-question proposal simulation

- Expected: demonstrate candidate proposals using synthetic source passages and hand-authored model stand-ins; reject unknown candidate IDs, unknown evidence IDs and proposals without evidence.
- Actual: AI created Notebook 54 and executed its cells offline; the supported and no-support examples behaved as expected and invalid references were rejected. A deliberately unrelated but valid evidence ID passed structural validation, demonstrating the semantic limitation.
- Evidence: notebooks/agent_development/54_s3_conditional_proposal_simulation.ipynb, offline synthetic replay. Project Developer requested AI-run simulation.
- Remaining gap: no LLM, actual filing, retrieval, real source verification or production integration was performed; syntactically valid IDs do not establish semantic support. Notebook output cells have not been run in the Project Developer's session.


### 2026-12-01 | Real cached filing passage manual handoff example

- Expected: demonstrate a traceable conditional-question proposal using an existing real filing paragraph without a model or new retrieval call.
- Actual: AI manually selected SBUX FY2025 p0487 from the local cache and manually proposed Q_OCF_002; the prototype accepted the known IDs and retained the cited filing source and pending-human-review status.
- Evidence: notebooks/agent_development/54_s3_conditional_proposal_simulation.ipynb and the local sbux_2025_embeddings.npz cache; offline replay.
- Remaining gap: the paragraph and proposal were handpicked; this is not an independent model decision, a retrieval test or a semantic validation. No API or live filing request was made, and the new cell was not executed in the Project Developer's session.


### 2026-12-01 | Conditional-question model trial on retrieved Starbucks passages

- Expected: retrieve up to 15 passages using the confirmed direct inventory question, then let the model evaluate both draft conditional questions without specifying a target passage or answer.
- Actual: AI ran one live embedding request and one structured model call. Q_OCF_002 was proposed citing p0487 (retrieval rank 4); Q_INV_002 was not proposed and cited p0648 and p0192. Query embedding used 13 tokens; model used 2324 input and 152 output tokens.
- Evidence: docs/S3-simplified-mvp/experiments/conditional-candidate-2026-12-01/ including full candidates, source records, input, model output and usage.
- Remaining gap: the proposed candidate directions were supplied by the draft bank, not independently discovered; p0192 is a truncated risk passage. The inventory write-down activation guidance references a concern while the model reason references recognized charges; this distinction and completeness remain unresolved. One company, one query and one run do not establish reliability. No second retrieval or full S3 Graph was executed.


### 2026-12-01 | Record S3 conditional-criteria discrepancy

- Expected: preserve the observed mismatch between inventory write-down activation guidance and the model's stated reason without claiming an unproven missed decision.
- Actual: AI recorded S3 BC-24 as pending confirmation, linked the experiment and cross-referenced existing BC-17 for truncated context. The Project Developer authorized direct recording of future relevant bad cases.
- Evidence: docs/S3-simplified-mvp/bad-cases/bad-cases.zh-TW.md and saved conditional-candidate experiment.
- Remaining gap: contextual source review, interpretation of the concern criterion and a reproducible evaluation are pending; no correction or live retest was performed.


### 2026-12-01｜S3 選題決策與 Bad Case 寫法

- **預期**：紀錄專案開發者確認的 S3 選題方向，以淺白文字更新 BC-24，並讓後續 Bad Case 沿用同樣寫法。
- **實際**：AI 在 AGENTS.md 加入淺白說明要求，更新 BC-24，記錄 Python 依已確認的訊號對應選題、取消該項 LLM 啟用判斷的設計決策，保留原始實驗與尚待確認的證據限制。
- **證據**：AGENTS.md、docs/S3-simplified-mvp/bad-cases/bad-cases.zh-TW.md，以及該案例連結的原始實驗紀錄。
- **未解落差**：這是設計與文件更新，尚未修改正式流程或驗證新策略；無法據此宣稱模型證據理解、跌價問題或段落上下文已修復。


### 2026-12-01 | Working-capital screening to shared-question prototype

- Expected: use the existing screening function on synthetic financial facts, merge shared questions for two confirmed triggered signals, and retain missing-data gaps without selecting questions for unavailable signals.
- Actual: AI added a Notebook 53 example and executed all cells offline in a staged copy. Both synthetic signals triggered, the revenue question was shared once, and the missing current receivables fact was retained as an unavailable signal.
- Evidence: notebooks/agent_development/53_s3_shared_question_selection.ipynb, synthetic screening integration section.
- Remaining gap: no real SEC ingestion, full 13-signal screening, retrieval, LLM or formal Planner integration was tested. The new cell has not been executed in the Project Developer's notebook session; question definitions remain draft.


### 2026-12-01｜確認其餘 11 個訊號題目對應

- **預期**：依專案開發者確認更新 13 個訊號對應；營收與獲利背離只選實際下降的獲利題，利息保障倍數偏低先呈現 Python 數值。
- **實際**：AI 記錄全部對應已確認。後兩項所需的選題及數值輸出尚未實作，因此 Notebook 原型遇到這兩個已觸發訊號會明確停止，不會錯選或把空問題當作完成。其他訊號依確認對應選題。
- **證據**：docs/S3-simplified-mvp/question-bank-s3-draft.json、中文說明及 Notebook 53；暫存副本中離線執行 Notebook 全部程式並通過相關斷言。
- **未解落差**：兩項規則尚待實作；題目文字、資料正確性、真實 SEC 資料及正式 Planner 整合尚未驗證。未採用 LLM 自動決定條件式問題；原有候選資料仍作歷史草稿。

- Post-install verification: 13 mappings are marked confirmed; all Notebook 53 code cells passed offline with the live draft bank, including the pending-rule safeguards. No API was called.


### 2026-12-01 | Signal-specific S3 selection notebook scaffold

- Expected: prepare an English notebook for the Project Developer to implement profit-divergence question selection and a traceable low-interest-coverage observation using existing screening and calculation tools.
- Actual: AI created Notebook 55 with two unfinished functions, synthetic scenarios, expected outputs and reference reflection. Its setup and three triggered divergence scenarios passed offline; no implementation assertions were run.
- Evidence: notebooks/agent_development/55_s3_signal_specific_rules.ipynb; offline synthetic setup replay.
- Remaining gap: both functions, failure boundaries, combined-selection integration, true financial facts and formal Graph remain unimplemented or unverified. No model or external data call was performed.


### 2026-12-01 | Signal-specific rule notebook review

- Expected: select revenue plus only declining profit measures; calculate low-interest coverage using current-year sources and preserve provenance.
- Actual: Project Developer completed both Notebook 55 functions. Offline replay passed three divergence cases and the 2.0 coverage example; missing, duplicate and non-triggered source cases were rejected, and source-copy isolation passed.
- Evidence: notebooks/agent_development/55_s3_signal_specific_rules.ipynb and offline synthetic boundary checks.
- Remaining gap: prototype assumes trusted existing screening output, has not been connected to shared selection or the formal Planner, and was not tested on real filings or all malformed numeric inputs.


### 2026-12-01 | Special-signal handoff scaffold

- Expected: prepare one consistent handoff for additional question IDs or traceable financial observations, reusing the Project Developer's two completed functions.
- Actual: AI added an English TODO and acceptance checks to Notebook 55; example syntax was checked offline. No handoff implementation was written or executed.
- Evidence: notebooks/agent_development/55_s3_signal_specific_rules.ipynb, section 3.
- Remaining gap: Project Developer implementation, tests, shared-selection merging, real data and production integration remain unverified.


### 2026-12-01 | Special-signal handoff review

- Expected: reuse existing functions to return selected question IDs for revenue-profit divergence and a financial observation for low interest coverage, rejecting unsupported and unavailable signals.
- Actual: Project Developer completed the wrapper; all Notebook 55 cells replayed offline, and unavailable-state checks for both signal types passed.
- Evidence: notebooks/agent_development/55_s3_signal_specific_rules.ipynb and offline synthetic replay.
- Remaining gap: handoff is not connected to the shared-selection workflow or production Planner; no real financial data, model or filing retrieval was tested.


### 2026-12-01 | S3 unified question-selection experiment

- Expected: combine notebook-tested direct selection and special-signal handoff for one scoped screening report, without changing production Planner or activating conditional questions.
- Actual: AI organized the Project Developer's Notebook 53 and 55 functions into an S3-only experimental module and added a controller. Seven offline synthetic tests passed in staging for shared questions, three divergence patterns, low coverage, missing data and selected invalid inputs.
- Evidence: src/financial_analysis_agent/agent/experiments/s3_question_selection.py, tests/test_s3_question_selection.py and docs/S3-simplified-mvp/selection-prototype.zh-TW.md.
- Remaining gap: real SEC data, real retrieval, malformed numeric inputs, all 13 signals in an integrated case and production Planner integration remain unverified. The bank wording is draft; source scope checks do not certify accounting correctness.

- Post-install check: all 129 repository tests passed offline, including seven new S3 selection cases. No model or external data call was made.


### 2026-12-01 | Starbucks saved facts to S3 question-selection replay

- Expected: screen 13 signals from saved traceable SBUX financial facts, select and deduplicate direct questions, and retain an unavailable signal when a fact is deliberately removed.
- Actual: AI replayed 22 saved 2024/2025 facts offline: seven signals triggered, six did not, and 11 unique questions were selected; the revenue question retained two signal links. Both profit measures declined and their questions were selected. Low interest coverage did not trigger. Removing 2025 inventory as a synthetic variation produced one unavailable signal and preserved the missing fact.
- Evidence: docs/S3-simplified-mvp/experiments/sbux-screen-selection-2026-12-01/ contains source input, results, scripts, draft bank and selection module snapshots.
- Remaining gap: source facts came from a previous saved log and were not independently rechecked against SEC; no live SEC, LLM, retrieval, true low-coverage triggered case, production Graph or cross-company verification was performed. The removed fact is simulated, not an actual missing SEC fact.


### 2026-12-01｜依訊號整理 Starbucks 選題報告

- **預期**：以七個觸發訊號為主，整理各自選出的問題，保留共用題的對應關係。
- **實際**：AI 依保存的篩選與選題 JSON 更新中文執行報告，核對七個訊號及 11 個不重複問題 ID。
- **證據**：docs/S3-simplified-mvp/experiments/sbux-screen-selection-2026-12-01/README.zh-TW.md 與同目錄結果 JSON。
- **未解落差**：本次僅整理既有結果，沒有重新檢索財報或驗證問題答案；中文為題意翻譯。


### 2026-12-01｜補充題庫與選題數量

- **預期**：在執行報告說明本次題庫數量、訊號與問題的關聯次數及去重結果。
- **實際**：AI 根據實驗保存的題庫快照及結果 JSON 核對 17 題、13 次關聯、去重後 11 題，並補入中文報告。
- **證據**：docs/S3-simplified-mvp/experiments/sbux-screen-selection-2026-12-01/ 下的 README、question-bank-snapshot.json 與 s3_real_screening_trial_result.json。
- **未解落差**：此項為既有資料的整理，沒有重新測試選題、財報檢索或模型回答。


### 2026-12-01｜S3 Q_INV_001 單題 RAG 實驗

- **預期**：以指定 Starbucks 2025 10-K、既有 Python 期末存貨與年增率，檢索最多 15 段、分類及選證，資料不足時補查最多一次，產生可追溯且不過度推論的回答。
- **實際**：AI 建立並執行英文 Notebook 56。第一輪 15 段、模型初始只分類 4 段且選入一個無關段落，程式擋下後分三批補分類並重新選證；第一輪回答引用背景段落而被擋下。一次補查取得 5 段；同一 p0487 從背景變成直接證據，最終回答通過結構檢查，但助理初步核對認為將現金流調整延伸為期末餘額原因不宜直接採用，仍待專案開發者覆核。僅提供政策背景的單次負向控制有保留缺口。
- **用量**：兩次 embedding 共 55 tokens；9 次 LLM 呼叫合計 9,230 input、1,518 output tokens，包含補分類、重新選證、回答及負向控制。
- **證據**：Notebook 56；docs/S3-simplified-mvp/experiments/q_inv_001_20261201T080722Z_e2efb1/ 的完整輸入、來源、原始輸出、用量、程式驗證及助理初步核對。S3 BC-25、BC-26 記錄問題。
- **未解落差**：這是單題單公司；完整 10-K 及來源數值尚未由專案開發者重新核對，不能判定公司未揭露、檢索漏找或模型漏判。分類語意、最終答案及財務數字尚未取得人工驗證；沒有修改正式 Graph 或題庫。

- 套用後檢查：Notebook 56 在預設不呼叫 API 的設定下可離線重跑；已保存的實驗結果確認首輪 15 段、補查一次及最終 3 段。此項僅驗證檔案與流程，未重新驗證模型語意。


### 2026-12-01｜Q_INV_001 直接證據精簡重測

- **預期**：沿用已保存 Top 15，不重新搜尋；模型只選直接解釋期末存貨餘額變動的證據，否則保留缺口。
- **實際**：AI 使用 gpt-5.4-mini 呼叫一次；模型未選任何直接證據，p0487 未被選中，程式輸出資訊不足，沒有另呼叫模型作答。input 2,207、output 92、共 2,299 tokens；新增 embedding 呼叫為零。
- **證據**：Notebook 57 與 docs/S3-simplified-mvp/experiments/qinv_direct_retest_20261201T082852Z_5bf15c/ 的輸入、模型原始回應及用量。
- **未解落差**：單次同一組段落，未重查完整 10-K 或驗證跨案例穩定性；不能證明無其他揭露或 BC-25、BC-26 已完全解決。正式 Graph 與題庫未變更。


### 2026-12-01｜存貨題離線上下文盤點

- **預期**：獨立盤點既有財報快取，尋找可供後續人工覆核的存貨變動相關段落，不改變原 Top 15 重測結果。
- **實際**：AI 以簡單關鍵字離線篩選 1,094 段符合文件範圍的快取，得到 6 段候選，包括 p0487 和 p0648；未呼叫模型。
- **證據**：docs/S3-simplified-mvp/experiments/qinv_direct_retest_20261201T082852Z_5bf15c/offline-context-scan.json 及同目錄報告。
- **未解落差**：關鍵字可能漏掉表格、同義詞及被拆分的上下文；未人工檢查完整原始 10-K，不能判斷是否未揭露或先前檢索漏找。


### 2026-12-01 | Q_INV_001 independent Golden Case rerun

- Expected: separate cash-flow inventory movement from period-end balance causation and search once more only if needed.
- Actual: AI checked the SEC filing before running the model. Top 15 included p0487 at rank 4. The model selected it as direct, skipped follow-up, and made a balance-sheet cause claim despite acknowledging the evidence gap. Golden Case failed; BC-26 reproduced.
- Evidence: docs/S3-simplified-mvp/experiments/qinv-golden-2026-12-01/ contains the reference, ranked passages and live outputs. Embedding 13 tokens; LLM 2,632 input and 174 output.
- Remaining gap: one company and question; this run did not exercise follow-up because of the incorrect initial selection.


### 2026-12-01 | Q_INV_001 source scope and answer consistency

- Expected: classify the verified cash-flow passage as context and suppress unsupported causal claims.
- Actual: AI updated Notebook 57 and replayed the saved Top 15. The model still proposed p0487 as direct; the Python source-scope rule excluded it. Final result insufficient, with no cause claims. One LLM call: 2,406 input and 68 output tokens; no embedding calls.
- Evidence: docs/S3-simplified-mvp/experiments/qinv-scope-fix-2026-12-01/.
- Remaining gap: the guard covers the explicitly reviewed passage. Model classification alone still failed BC-26.


### 2026-12-01 | S3 relevance classification replay

- Expected: classify every cached candidate and keep accounting scope distinct from causation.
- Actual: AI updated Notebook 57. All 15 IDs were returned in one call; p0487 was highly relevant with a cash-flow limitation. Python rendered sourced balances, reviewed disclosure and the open cause separately.
- Evidence: docs/S3-simplified-mvp/experiments/qinv-relevance-2026-12-01/. Same Top 15 comparison: prior 2,406 input / 68 output; now 2,345 input / 903 output.
- Remaining gap: single case; verified source scope and answer rendering are specific to this experiment.

- Answer output follow-up: joined relevance, reason and limitation from the saved classification by evidence ID. Offline replay verified field equality and preserved the unresolved cause. No API call.

- Documentation follow-up: consolidated BC-25 and BC-26 into case histories, retaining links to the initial failure, Golden Case, scope guard and relevance replay. Case-level retest passed; broader regression remains pending. BC-24 was retained.


BC-25 已移出 S3 Bad Case 清單。這是分類輸出漏段及格式檢查的執行問題，歸入開發日誌。保留原編號供歷史追溯。

## 逐段分類漏段

### BC-25｜要求檢查 15 段，AI 只檢查了 4 段【本案重測通過】【急迫】

最初只收到 4 段分類，模型還選了一段自己判為無關的內容。程式擋下結果，分三批補分類，再請模型重選。後來試過只選直接證據，雖然省去逐段分類，也看不到模型如何處理其餘候選。 [首次實驗](experiments/q_inv_001_20261201T080722Z_e2efb1/README.zh-TW.md) · [只選直接證據的重測](experiments/qinv_direct_retest_20261201T082852Z_5bf15c/README.zh-TW.md)

新版要求每個候選 ID 恰好出現一次。使用同一組 Top 15，模型一次回傳 15 段的分類、理由與限制，共 2 段高度相關、4 段背景、9 段無關。相同候選的前次測試用量為 2,474 tokens，新版為 3,248 tokens，多出 774 tokens，主要來自逐段解釋。其他題目與公司仍待重測。 [原始分類與用量](experiments/qinv-relevance-2026-12-01/01_relevance_response.json)



### 2026-12-01 | Q_INV_001 offline relevance regression

- Expected: retain scoped cash-flow evidence, treat policy and reserves as context, and render a synthetic explicit ending-balance explanation with a citation.
- Actual: p0487 preserved all citation fields and the open cause. Saved p0648 was rated highly relevant, above the expected context. The answer cell could not render either p0648-only or synthetic direct evidence because it requires p0487.
- Evidence: docs/S3-simplified-mvp/experiments/qinv-relevance-regression-2026-12-01.json. Zero new API calls.
- Remaining gap: shared answer rendering and classification boundary need work before running Q_REV_001 through the same flow.


### 2026-12-01 | Dynamic evidence handoff regression

- Expected: render selected passages by ID with original text, source, relevance, reason, limitation and open questions. Verify the boundary between policy and current-period information.
- Actual: AI updated Notebook 57 and ran one classification call on saved candidates, followed by three offline answer replays. Cash-flow and synthetic explicit-cause cases passed. Policy-only rendering succeeded, but the model rated p0648 highly relevant rather than expected context. The raw classification was preserved.
- Evidence: docs/S3-simplified-mvp/experiments/qinv-handoff-2026-12-01/05_regression.json and 04_usage.json.
- Remaining gap: model ranking of period-specific reserve balances for a total inventory cause question. Q_REV_001 was held at the requested regression gate.

- Recorded BC-27 for the p0648 relevance boundary: dated reserve amounts were rated highly relevant to total inventory causation. The answer preserved the gap. Classification remains open.


### 2026-12-01 | Topic-first classification prompt

- Expected: p0648 context, p0487 highly relevant with cash-flow limitation.
- Actual: applied the Project Developer prompt in Notebook 57. One fixed Top 15 replay met both expectations. Usage 2,527 input, 811 output, 3,338 total.
- Evidence: docs/S3-simplified-mvp/experiments/qinv-topic-first-2026-12-01/.
- Remaining gap: cross-question classification and stability remain unverified.


### 2026-12-01 | BC-27 same passages, three questions

- Expected: relevance changes with the question about ending balance, reserve balances or operating cash flow.
- Actual: all six classifications matched expectations across three calls on two saved passages. Total 3,025 tokens.
- Evidence: docs/S3-simplified-mvp/experiments/qinv-same-passages-three-questions-2026-12-01/comparison.json.
- Remaining gap: broader companies and retrieval pools remain unverified.


### 2026-12-01 | Q_REV_001 cross-question replay

- Expected: retrieve and classify the revenue question, preserving consolidated versus segment scope.
- Actual: 15 passages classified, five rendered, and citation metadata verified. SEC MD&A confirms p0407 consolidated explanation; p0437 is international segment detail. Raw output retains the review gap and the separate source review records the verified explanation.
- Usage: 12 embedding tokens, 1,886 LLM input and 945 output.
- Evidence: docs/S3-simplified-mvp/experiments/qrev-cross-question-2026-12-01/.
- Remaining gap: one additional question at the same company; no autonomous semantic verification established.

- Added the previous prompt comparison and three-question replay to the Q_REV_001 report. Verified source links against saved experiment artifacts.

- Organized S3 experiment files: added an index, retained referenced files, and archived 29 intermediate artifacts with a manifest.

- Q_REV_001 reviewed answer replay: expected consolidated explanation with reviewed evidence and an explicit gap with segment evidence only. Both passed offline, including citation metadata equality. The explanation was supplied from the saved source review. No API calls or Graph changes. Evidence: qrev-cross-question-2026-12-01/10_reviewed_answer_replay.json.

- Reordered the S3 experiment report chronologically: prompt comparison, fixed-passage question changes, revenue cross-question test, and reviewed answer replay. Verified section order and local links.

- S3 two-question offline replay: both answers matched saved artifacts through the shared answer builder. Q_INV_001 retained its open cause, Q_REV_001 retained its reviewed consolidated explanation, and citations stayed scoped to their questions. Zero API calls. Saved under experiments/s3-two-question-replay-2026-12-01/.

- S3 live batch: both queries returned 15 classifications; inventory gap and previously reviewed consolidated revenue explanation were retained. Review reuse required matching source URL and exact passage text. Evidence and usage: experiments/s3-two-question-live-2026-12-01/batch-result.json.

- Added the offline and live two-question batch results to the chronological Chinese experiment report; verified source links and token totals.

- S3 batch error isolation: the updated batch loop recorded a simulated classification timeout on inventory while revenue completed, and rejected an incomplete revenue classification while retaining the completed inventory gap. Saved under experiments/s3-batch-error-isolation-2026-12-01/. Zero live API calls.

- S3 selected-question batch: replayed two questions from the saved screening-derived selection. Revenue retained two source signals and ran once; inventory retained its gap. An offline duplicate/error check passed. Evidence: experiments/s3-triggered-selection-replay/. Zero API calls; live integration remains pending.

- Added batch error isolation and screening-driven question replay to sections 7 and 8 of the chronological Chinese experiment report. Verified links and saved statuses.

- Live trigger-selected batch passed on saved Starbucks selection. Both 15-candidate classifications passed; revenue ran once with two signal links, and inventory retained its gap. 25 embedding and 6195 LLM tokens. See experiments/s3-triggered-selection-live/.

- S3 facts-to-answer pilot passed from saved facts through fresh screening, selection and live two-question RAG. Missing-inventory variant passed the offline selection gate. Initial entry failed before API calls due to a missing save binding, corrected before the successful run. Usage: 25 embedding and 6185 LLM tokens. Evidence: experiments/s3-facts-to-answer/.

- Four-question live replay: provenance and all classifications completed. Consolidated operating margin evidence matched SEC MD&A. Debt answer retained a gap; selected passages did not cover actual issuance or repayment. 52 embedding and 12,597 LLM tokens. Evidence: experiments/s3-four-question-live/.

- Recorded S3 BC-28: Q_DEBT_001 missed issuance and repayment lines in Top 15. Cache scan did not find matching labels or amounts; extraction or segmentation cause remains unverified. Linked the saved retrieval and source review.

- BC-28: AI added conservative HTML table row extraction to Notebook 17. SEC source validation matched six displayed issuance/repayment values and rejected a swapped period. 41 chunks, 81 tables pending; original cache reused, separate cache written. Q_DEBT_001 repayment rank 4 and issuance rank 5; 3,304 corpus plus 14 query embedding tokens. No LLM answer tested. See experiments/bc28-html-tables/.

- BC-28 answer replay: both verified table rows selected and cited. Python preserved a USD 7.9m unreconciled difference between carrying amount change and net cash flows. One classification call used 2,734 tokens. See experiments/bc28-answer-validation/.

- S3 debt summary trial: AI prepared and executed one summary call on saved evidence. Figures and USD 7.9m gap were preserved. Scope wording and calculation/gap references need improvement. Usage: 2193 input, 463 output. Evidence: experiments/bc28-summary-trial/.

- BC-29: AI added metric IDs, full scope labels and dual references to the S3 debt summary payload. First replay (3,134 tokens) omitted the net metric and failed validation. Second replay (3,246) passed all seven metric checks and filing references. Other questions remain untested. Evidence: experiments/bc29-summary-metrics/.

- 2026-12-02: Cleanup verification passed. All 129 offline tests passed; removed paths remain absent, both vector caches are present at their audited sizes, and all S3 experiment README links resolve. See docs/repository-cleanup.zh-TW.md.


### 2026-12-02 | Focused development and offline checks

- Expected: document scoped reads, compact output, targeted tests and offline replay in the existing workflow.
- Actual: AI updated AGENTS.md and added an entry point to the S3 experiment README. Seven targeted selection tests and the existing two-question replay passed; both questions retained their signal links and statuses. Zero Agent API calls.
- Evidence: AGENTS.md, docs/S3-simplified-mvp/experiments/README.zh-TW.md, tests/test_s3_question_selection.py and the triggered-selection replay CLI.
- Remaining gap: Codex token savings have not been measured. Full CI remains in place.

- 2026-12-02 | Summary cross-question validation: AI built and validated both payloads offline, then ran one summary per question. Inventory passed; revenue failed three metric checks, using the filing rounded rate and omitting both balances. 3,167 LLM tokens, no embedding calls. See experiments/summary-cross-question-2026-12-02/ and BC-30.


### 2026-12-02 | BC-30 Python metric assembly

- Expected: Python remains authoritative for metric labels, values, units, periods and IDs; management explanations are separate evidence-linked items.
- Actual: added deterministic assembly and three saved-data regressions. Revenue preserves 2.79% alongside the separate reviewed approximately 3% filing statement; inventory keeps p0487's cash-flow limitation and unresolved cause; debt preserves seven metrics and cited financing rows. All three passed. Zero LLM/API calls.
- Evidence: docs/S3-simplified-mvp/experiments/bc30-summary-python-assembly/.
- Remaining gap: regression checks assembly and provenance wiring, not independently verified source facts or semantic correctness of the reviewed management explanation.


### 2026-12-02 | Attach deterministic Summary to saved batch results

- Expected: append Python-owned financial metrics to each saved question result while keeping reviewed disclosures and unresolved items in separate fields.
- Actual: added a shared per-question assembly wrapper. Offline regression on saved Q_REV_001 and Q_INV_001 results preserved 2.79% versus the separate reviewed rounded disclosure, inventory balance values and p0487 limitation, and each question's unresolved items. Four targeted tests passed.
- Evidence: src/financial_analysis_agent/agent/experiments/s3_summary.py; tests/test_s3_summary_assembly.py; tests/test_s3_batch_summary_assembly.py.
- Remaining gap: Q_DEBT_001 was validated by the existing BC-30 metric regression, not this saved batch wrapper. No live Summary model call or text-generation integration was added.

- Extended deterministic BC-30 Summary Assembly regression to Q_DEBT_001. Four targeted tests pass; saved outputs contain 4 revenue, 3 inventory, and 7 debt metric records. No LLM call.


### 2026-12-02 | BC-30 Numerical Discrepancy Handling

- Expected: compare values only with complete source/scope/precision metadata; preserve Python metric as official; separate scope mismatches and retain unresolved differences.
- Actual: added a deterministic classifier for five outcomes and applied it to saved BC-30, Q_DEBT_001 and BC-26 cases. Results: rounding_difference, scope_mismatch, scope_mismatch. Four targeted tests passed; no LLM/API calls.
- Evidence: src/financial_analysis_agent/agent/experiments/s3_summary.py, tests/test_s3_numeric_discrepancy.py and docs/S3-simplified-mvp/experiments/bc30-summary-python-assembly/numeric-discrepancy-regression.json.
- Remaining gap: precision/scope metadata must be verified at extraction. Saved examples are not a full accounting reconciliation or cross-company evaluation.


### 2026-12-02 | BC-30 classification attached to Python Final Assembly

- Expected: make discrepancy classes and unconfirmed state part of final per-question output.
- Actual: Final Assembly now includes numeric_discrepancies and appends unresolved reasons. BC-30 rounded 2.79%/3% is emitted as rounding_difference with Python value retained; debt and inventory scope differences remain unconfirmed. Five numeric tests plus four summary assembly regressions passed. Zero LLM calls.
- Evidence: s3_summary.py, tests/test_s3_numeric_discrepancy.py, tests/test_s3_summary_assembly.py, tests/test_s3_batch_summary_assembly.py, experiment regression JSON.
- Remaining gap: precision, accounting-basis and source metadata are supplied by the application and require validation at ingestion; tests use saved cases.


### 2026-12-02｜上游觸發選題批次回放

- 預期：批次入口直接讀取 Python 篩選與選題結果，逐題回放保存的 RAG 結果；缺少歷史結果的題目明確標示待執行。
- 實際：7 個觸發訊號產生 11 道不重複問題；4 道有保存結果並完成回放，7 道標示待執行。共用營收題保留兩個來源訊號。
- 驗證：離線回放，0 API 呼叫。
- 限制：本次沒有為 7 道新題執行檢索與分類。結果存於 experiments/s3-upstream-selection-replay/。


### 2026-12-02 | Full selected S3 retrieval/classification batch

- Expected: execute every question selected from the 13-signal screening report, with one retrieval and classification per unique question; preserve per-question source-signal links.
- Actual: 7 signals triggered and produced 11 unique questions. All 11 retrieved and classified 15 candidates. Four initial structured responses omitted IDs; raw outputs were retained, missing IDs classified in bounded batches, then complete ID coverage was verified.
- Usage: 144 embedding tokens; 34,378 LLM tokens across 19 classification/recovery calls.
- Evidence: docs/S3-simplified-mvp/experiments/s3-full-live-2026-12-02/.
- Remaining gap: classification only. No 11-question Summary generation, human review, or full-filing completeness evaluation.

- Recorded BC-31 after the full 11-question S3 batch. Evidence classifications included p0487 as highly relevant for ending inventory and p0399 for net margin although their scope may not match. Debt retrieval used the cache without later table chunks. One-company result remains under human review.


### 2026-12-02 | Adopt table-enriched Starbucks vector cache

- Expected: make the existing embedding cache include verified financial table chunks while preserving existing vectors and retaining the original file.
- Actual: replaced the canonical notebook cache with the table-enriched cache. Original 1,094 passages and vectors matched exactly; new cache has 1,135 aligned passages/vectors and the same embedding model. Original retained under experiments/bc28-html-tables.
- Evidence: cache hash and array-prefix comparisons; BC-28 retrieval ranked issuance and repayment table rows 5 and 4.
- Remaining gap: 81 tables remain pending review; only the Starbucks cache was updated. No other company cache or embedding pipeline behavior changed.

- BC-28 canonical table-cache rerun passed retrieval: issuance and repayment table rows ranked 5 and 4 in Q_DEBT_001 Top 15 and were marked highly relevant. Existing cache vectors were reused; query embedding 14 tokens and classifier 2,623 tokens. Summary validation remains separate.

- 2026-12-02: Rebuilt all 1,135 passage embeddings from SEC HTML with Notebook 17 preparation. 41 table rows, 81 tables pending review. 73,857 corpus and 14 query tokens. Debt repayment ranked 4 and issuance ranked 5. Separate cache and evidence under experiments/sbux-full-rebuild-2026-12-02/.

- 2026-12-02: Promoted the full Starbucks FY2025 re-embedding to the canonical Notebook 17 cache path. SHA-256 matched the rebuild artifact. Incremental cache retained under bc28-html-tables; no API calls made.


### 2026-12-02 | S3 Requirement-level Evidence Evaluation foundation

- Added 23 fixed requirements for the 11 currently selected question IDs.
- Added a deterministic Python validator and gap registry. Missing evaluations become not_evaluated; invalid statuses/evidence references are reported; non-supported requirements and Python constraints stay unconfirmed.
- Four focused offline tests passed. Existing 11-question relevance batch was converted to an explicit not_evaluated inventory. It was not treated as ground truth.
- Remaining: add requirement rows to the existing classification call, run live/cache-backed evaluation if available, and connect registry output to Summary Final Assembly.


### 2026-12-02 | Requirement Evaluation batch integration

- Combined passage relevance and fixed per-requirement evaluation in one structured call in the S3 selected-question batch.
- Python validator registered missing/invalid rows and preserved non-supported requirements and Python scope constraints in unconfirmed. The final per-question output carries requirement results and gaps.
- Live 11-question batch: 7 classifications completed; 4 questions returned incomplete passage-ID classification and were recorded as errors with their requirements not_evaluated. Across 23 requirements: 6 supported, 3 partial, 6 unsupported, 8 not_evaluated. Two rows mechanically reached fully_answered based on model status and current Python constraints; this is not semantic ground-truth confirmation.
- 12 targeted offline tests passed. API batch used 31,185 LLM tokens. Full status is in the S3 experiment README and requirement-gap-registry-and-final-output.json.
- Remaining: improve structured-output completeness/recovery for the 4 failed questions, validate Python constraints for more question types, and independently review model judgments before treating fully_answered as substantively correct.

- Created BC-32 for incomplete per-passage classifications in Requirement Evaluation. Four question outputs were rejected by ID coverage validation; requirements remain not_evaluated and gaps are preserved. Cause undetermined.


### 2026-12-02 | BC-32 root cause diagnosis

- Original response lacked finish metadata; cause remains undetermined. Three same-input contrasts returned all 15 IDs with finish_reason=stop.
- Tokens/latency: classification 2710 / 6.818s; full combined 3339 / 8.894s; compact combined 3171 / 6.899s.
- One run per variant; no broad reliability claim. See qca-classification-root-cause-2026-12-02.


### 2026-12-02 | BC-32 diagnostic metadata logging

- Added per-question structured-output diagnostics to the S3 batch runner: configured max output tokens, expected/returned IDs, omissions/duplicates, finish_reason, status, incomplete_details, raw output and usage.
- Syntax validation passed. No API request was made. Existing BC-32 root cause remains undetermined because the original response metadata was not saved.

- BC-32 reproduction: three identical-input combined Prompt/Schema runs returned 15/15 IDs and finish_reason=stop. Original failure metadata was absent, so root cause remains undetermined. Added report and preserved all responses.

- BC-32: indexed structured output and deterministic ID mapping in S3 batch. Four offline mappings and 24 invalid inputs checked; four fixed-input API replays returned 60/60 passages and 8/8 accepted requirements. 11,532 LLM tokens. See experiments/bc32-indexed-retest/.

- Reviewed the four BC-32 indexed replay citations offline. Revenue explanation supported within scope; current assets, interest expense and operating cash flow retain distinct evidence gaps. Zero API calls. See S3 experiments README.

- Audited BC-32 evidence gaps offline. Current-assets and interest-expense source tables are pending parsing; p0487 is indexed but absent from the saved cash-flow Top 15. Zero API calls. Details in the S3 experiments README.

- Validated table unit exception handling on original Starbucks HTML. 50 additional rows; current-assets 6/6 in Top 15 and interest-expense amounts rank 5 with the explanation still rank 1. 2,949 corpus and 26 query embedding tokens. Candidate cache saved under experiments/sbux-table-unit-retest/.

- Adopted the validated 1,185-passage Starbucks cache as the S3 default. All 1,135 original passages and vectors match exactly; 50 table rows were appended. Prior full rebuild remains archived. No API calls. New SHA-256: b1eef85be20a5702c193bc86fc1f26d443aeeaea5467f9e7932626ab90dee040.

- Recorded BC-33 for Q_OCF_001 retrieval coverage. The amount row ranked second, while the indexed management explanation p0487 was absent from the saved Top 15. Single-query ranking bias remains a hypothesis. Evidence links verified.

- Validated Q_CA_001 and Q_INT_001 using saved Top 15 after the table fix. All four requirements passed citation and scope checks, and final gap lists were empty. Two LLM calls, 5,983 tokens; no embedding calls. See experiments/table-requirement-validation/.

- BC-33 current-cache rank replay: original query, amount rank 2, narrative rank 37. Preserved complete ranking. No Requirement Evaluation call because the narrative missed Top 15.

- S3 retrieval A/C: reused baselines, compared expanded queries on the same 1,185-passage cache. Both covered 3/4 labeled requirements; interest amount improved from rank 5 to 2 while OCF explanation remained out of Top 15. Two API requests, 81 tokens.

- Compared requirement-aware RRF retrieval (B) with saved expanded queries (C). Both covered 3/4 labeled evidence requirements. p0487 missed both B candidate lists. B used two API requests and 112 tokens. See experiments/s3-retrieval-bc/.

- BC-32 full indexed batch retest: 11/11 questions completed, 165/165 passage indices mapped, 23/23 requirements evaluated. 17 supported, 4 partial, 2 unsupported; 6 questions retained gaps. 28,335 LLM and 144 embedding tokens. Original historical cause remains unknown.
