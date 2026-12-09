# S2 Development Records

### 2026-11-30 | Financial observation and filing comparison prototype

- Expected: compare the Python direction from the SBUX golden case against a real p0487 passage and two clearly synthetic opposite and absent examples, retaining passage ID and quote.
- Observed: one live run returned supports, possible_conflict and not_mentioned respectively. Three calls used 1,248 tokens total. Exact excerpt and passage ID were checked in Python.
- Evidence: scripts/compare_filing_demo.py and docs/financial-comparison-example.json. The original values came from the local golden case rather than a fresh SEC import. The model judges semantic agreement; one case is not evidence of reliability. This prototype is not connected to the Graph and does not verify accounting comparability.

### 2026-11-30 | Cash-flow observation and filing comparison

- Expected: the official RAG runner compares the Python-computed operating cash-flow direction against each retrieved passage, preserving the calculation ID, input fact IDs, passage ID and excerpt. Missing financial calculations should be unavailable.
- Observed: a structured model comparison is requested before answer generation and returned with pending human review. Offline synthetic checks covered support, missing calculation, rejection of an invented excerpt, and forwarding the result to the answer model. Existing suite passed 119 tests.
- Limitations: live Graph with this change, possible_conflict and not_mentioned model behavior in the integrated flow, and cross-company performance have not been verified. The comparison is currently limited to operating cash-flow direction. Model classification and final numeric claims remain pending review; ID and literal excerpt checks do not establish semantic correctness.

### 2026-11-30 | Attribution review in the formal RAG runner

- Expected: after retrieval, record each relevant factor, outcome, scope, source IDs, excerpt and reason; validate cited IDs and exact excerpts before sending the review to the answer model. Preserve uncertainty and require human review.
- Observed: offline synthetic checks passed for forwarding a joint-factor scope and rejecting unknown IDs, invented excerpts and unsupported relationships with citations. The existing suite passed 119 tests.
- Live runner: SBUX inventory cash-flow question retrieved p0487. The reviewer classified inventory as one of multiple factors and quoted the joint attribution. The answer described the inventory increase as contributing to the operating cash-flow decline. Usage: 12 embedding tokens, 813 attribution-review tokens, 1165 answer tokens.
- Limitations: this isolated runner call supplied no structured financial facts; financial comparison was unavailable and the numeric result remained pending review. The actual Graph with imported facts, unsupported/conflicting cases and cross-company stability remain unverified. ID and exact quote validation do not prove semantic support. Final free-text claims are not deterministically checked against reviewed scopes.

### 2026-11-30 | Claim and attribution review input

- Expected: validate claim attribution IDs and evidence links, then return each claim with the corresponding reviewed attribution records.
- Observed: synthetic single-attribution case passed. Unknown attribution IDs were rejected and editing returned nested evidence IDs did not mutate the input.
- Evidence: direct offline execution of the new Notebook 50 cell with its existing sample and synthetic invalid input. LLM semantic review and formal RAG integration remain unverified.

### 2026-11-30 | Claim scope consistency prototype

- Expected: compare each claim against its referenced attribution scope, distinguishing a one-factor claim from an unsupported sole-primary claim.
- Observed: one live model call returned consistent and inconsistent respectively, using 500 tokens. Python validates complete, distinct claim IDs and nonempty reasons.
- Evidence: Notebook 50 saved example; model execution used the same existing attribution. This does not verify the original scope or citation semantics and is not integrated with formal RAG. Only one pair of synthetic claims was tested.

### 2026-11-30 | Claim scope review integration

- Expected: assign stable per-run attribution IDs and independently review every generated claim against referenced attribution scopes, with failures exposed and uncertain or inconsistent claims marked for review.
- Observed: 119 existing tests passed. Offline synthetic checks flagged an overstated claim and rejected missing reviews and unknown IDs. In one live SBUX runner call, the reviewer classified the cash-flow claim as consistent with one_of_multiple_factors although it said one of the primary factors; conservative wording requires further review. Numeric verification remained pending.
- Evidence: live cached filing runner used 12 embedding, 846 attribution, 1201 answer and 589 claim-review tokens. Structured financial facts were not supplied. No full Graph or cross-company verification was performed. LLM classifications do not prove semantic accuracy.

### 2026-11-30 | Question-level evidence sufficiency integration

- Expected: pass each mandatory question's evidence guidance and answer criteria to RAG; assess coverage after retrieval; retain the resulting answer status and identified gap for answer generation.
- Observed: the formal runner now requests one whole-question assessment and Python maps supported, partial and missing to answered, partial and insufficient. Evidence IDs and required gaps are checked. Missing criteria or an assessment error are marked unavailable. All assessed results require human review.
- Evidence: offline synthetic checks covered the three status outcomes, unknown evidence IDs and absent criteria. The existing 119-test suite passed. No live model or actual 10-K end-to-end run was performed.
- Scope: question-bank evidence_requirements may list alternative sources rather than independent mandatory subrequirements, so they are passed as guidance and not combined as an AND checklist. The model evaluates the complete question as one unit; deterministic aggregation of individually reviewed subrequirements remains future work. Numeric verification remains pending.

### 2026-11-30 | Compound mandatory-question sufficiency evaluation

- Expected: complete direct evidence is supported, one answered component is partial, generic risk alone and unrelated text are missing.
- Observed: one live call per synthetic case returned supported, partial, partial and missing respectively. General liquidity risk was incorrectly treated as partial support without direct period-specific evidence.
- Evidence: formal runner question assessor, lc_financing question and four synthetic single-passage inputs. Usage was 496, 516, 498 and 479 tokens. These were direct assessor calls; no full Graph run or real filing validation was performed. BC-21 records the unresolved gap.

### 2026-11-30 | Full Starbucks Graph run

- Expected: import SBUX facts, plan mandatory questions, retrieve evidence per question, and return each question with citations and review statuses.
- Observed: execution reached multiple per-question retrieval, assessment and attribution calls but stopped inside answer_investigation. A structured attribution review exceeded its 900 output-token limit, raising LengthFinishReasonError. Completed per-question results were not returned by graph.invoke. The three inventory questions cannot be confirmed from this run.
- Evidence: docs/starbucks-graph-run-2026-11-30.log. At least 65,881 LLM tokens and 71 query embedding tokens are visible in the log; failed or otherwise unreported calls may add usage. No changes were made to the core flow during this run.
- Remaining: decide how to isolate per-question structured-output failures, retain successful results and validate end-to-end output. The financial numbers and evidence assessments still require review.

### 2026-11-30 | Isolate per-question model output limits

- Expected: a structured model response exceeding its output limit produces an error for that question, records the failing stage, and allows surrounding questions to complete.
- Observed: offline simulated success, attribution output-limit failure, success returned completed/error/completed in order. The failure included output_limit and attribution_review. Existing 119 tests passed.
- Evidence: direct synthetic execution of run_rag and answer_investigation, without API calls. Limits in financial comparison and answer generation have the same stage tagging, but a live rerun has not yet been performed. The question-level output does not retain intermediate evidence when that question fails. Other error classes are unchanged and may still interrupt execution.

### 2026-11-30 | Output-boundary case recorded

- Expected: document the output-limit failure and a reviewable boundary proposal.
- Observed: BC-22 records the known failure, offline isolation result, proposed three-item cap with explicit omissions and validation cases. The boundary has not been implemented or live-validated.

### 2026-11-30 | Attribution output boundary

- Expected: cap each attribution review at three items, expose omitted relevant topics and isolate malformed or length-limited responses per question.
- Observed: offline checks passed for zero and three items, rejection of four, omission notes and error isolation. The existing 119 tests passed. Three live single-pass reviews used 924, 737 and 550 tokens; both the real p0487 and a synthetic four-factor case reported an omitted factor. The empty-evidence example returned an unestablished relationship.
- Limitation: p0487 review labeled net earnings alone primary despite joint attribution, reopening BC-16. A cap does not guarantee a response fits 900 tokens, and no full Graph or cost comparison was run. Omission detection and semantic correctness remain model judgments requiring review.

### 2026-11-30 | Full Graph run after attribution boundary

- Expected: process all triggered mandatory questions, enforce the attribution boundary and preserve other question results when one question fails.
- Observed: the SBUX Graph returned with 22 imported facts, no missing facts, seven triggered signals, 19 questions and 17 per-question errors. Of the inventory questions, the management-explanation question produced an output; the inventory cash-flow and write-down questions failed validation. No output-limit failure was printed among the returned question errors. This is one live run and does not establish that future output cannot exceed the limit.
- Evidence: docs/starbucks-graph-bounded-run-2026-11-30.log. Logged calls show at least 166386 LLM tokens (including planner) and 320 embedding tokens; unreported failed calls may add usage. Causes included missing comparison rows, invalid exact excerpts, unknown passage IDs and a financial fact ID rejected as a passage citation.
- Remaining: 17 of 19 questions did not yield an answer, so the end-to-end output is not ready for demonstration. Preserve raw outputs and diagnose the validation contracts; do not claim the model findings or financial figures are verified. BC-16 attribution quality remains an evaluation case as requested.

### 2026-11-30 | Full Graph run analysis record

- Expected: record the bounded full-run outcomes, error categories, inventory questions, token usage and remaining evidence gaps.
- Observed: added a Chinese analysis document linked to the saved execution log. It records 19 questions, 17 errors and two answers, while distinguishing logged failures from their unverified causes.
- Evidence: counts and example outputs read from the saved run log. No code or model behavior was changed.

### 2026-11-30 | Resolve attribution sources by evidence ID

- Expected: attribution reviewer returns IDs and judgments while Python retrieves unmodified source records; reject unknown IDs.
- Observed: synthetic offline checks passed for source lookup, copy isolation and unknown-ID rejection. Existing 119 tests passed. One live isolated SBUX inventory write-down question returned insufficient evidence and completed without an attribution excerpt error. Usage was 15 embedding, 1359 question assessment, 1233 attribution review and 1756 answer tokens.
- Limitations: the live isolated call did not include structured financial facts, unlike the failed full Graph run. Seven-question improvement rate is unverified. The separate financial comparison still uses exact excerpts. Source ID validity does not establish semantic support.

### 2026-11-28 | Mandatory question integration review

- Expected: preserve mandatory questions for triggered signals, record unavailable inputs, retain mandatory questions when supplemental generation fails, and preserve the existing path when no question bank is supplied.
- Observed: offline project test suite passed all 119 collected tests; four tests in test_mandatory_questions.py cover mandatory inventory questions, missing signals, duplicate text, simulated generator failure and Graph routing with fake dependencies. The optional no-bank branch is present in planner.py. The question bank contains 13 signals, 42 questions and 28 mandatory draft questions.
- Evidence: python -m pytest -q -p no:cacheprovider passed; Ruff --no-cache on the four integration files reported 15 issues, including duplicate/unused imports and formatting. No project code was changed in this review.
- Remaining gaps: real API and filing retrieval, interpretation of evidence and per-question answer status, semantic duplication, behavior when no signals trigger, malformed question-bank data, and cost at scale have not been established by this review. Broad Exception handling can classify programming or validation errors as supplemental generation failure; inspect and decide scope with the Project Developer. All question-bank entries remain pending reviewer approval.

### 2026-11-29 | Review of planner failure-stage changes

- Expected: keep mandatory questions for generation or validation failure and return the corresponding failure stage; preserve completed behavior on success.
- Observed: offline simulated generation and validation failures both preserved three inventory mandatory questions and returned failed, but neither included supplement_failure_stage. Success returned completed and preserved the three questions. The implementation assigns failure_stage locally but does not add it to result.
- Evidence: three direct plan_investigation calls using the existing test fixture and simulated generators. No real API was invoked. The Project Developer's core changes were left untouched for their review.

### 2026-11-29 | Planner failure-stage field verification

- Expected: retain the three mandatory inventory questions, distinguish generation and validation failures, and keep success completed.
- Observed: offline simulated generation failure returned generation, validation failure returned validation, and success returned completed without a failure-stage field; all three retained the three mandatory items.
- Evidence: three direct plan_investigation calls with existing test fixtures and simulated generators. Real API errors and the scope of broad Exception handling remain unverified. The Project Developer added the result field.

### 2026-11-30 | Attribution prompt two-question test

- Expected: with the same p0487 passage, a contributor question states inventory as one contributor; an overall-change question includes the net earnings decline, inventory increase, and disclosed offsets.
- Observed: overall-change answer preserved the net earnings decline, inventory increase, and offsetting factors. The contributor answer still called inventory a primary driver of the year-over-year change, exceeding the question's narrower scope and the passage's multi-factor attribution. Partial pass.
- Evidence: two live structured-output calls using the same single p0487 passage and updated EVIDENCE_PROMPT. Usage was 763 tokens and 849 tokens. Single pair; no repeatability claim.

### 2026-11-30 | Evidence-status aggregation notebook review

- Expected: validate per-requirement review rows, aggregate only required requirements, and reject malformed inputs.
- Observed: Notebook 49 executes successfully. The sample aggregates to inv_cause=partial, inv_cash_flow=answered, inv_write_down=insufficient. Boundary checks cover unknown question IDs, duplicate requirement IDs, unknown statuses, supported status without evidence, and a question without required requirements.
- Evidence: executed all completed code cells offline from the saved notebook. Formal Graph integration and real LLM-generated requirement reviews remain unverified.

### 2026-11-30 | Inventory example status-aggregation replay

- Expected: apply the Notebook 49 deterministic aggregation to requirement reviews based on the prior SBUX inventory example.
- Observed: p0487-backed cause/cash-flow/category requirements and p0648-backed valuation-policy requirement were marked supported. Stocking strategy, current-period write-down/valuation movement, and inventory timing were marked missing. Aggregated outputs were cause=partial, cash flow=answered, write-down=insufficient, valuation policy=answered, valuation changes=insufficient, composition=partial.
- Evidence: offline replay of Notebook 49 aggregation functions with manually assigned statuses and previously reviewed passage IDs. This checks aggregation only. It does not re-evaluate whether the passages semantically support those statuses or call an LLM.

### 2026-11-30 | Attribution review input check

- Expected: build two unlabeled relationships with p0487 text and allow an empty citation list for an unestablished relationship.
- Observed: all saved code cells executed offline and the two review pairs contain only outcome and factor. Validator rejects the intended empty citation list: evidence_ids must be a nonempty list.
- No model was called. The prompt and validator still disagree on the no-support case if it was rejected.

### 2026-11-30 | Live attribution scope review

- Expected: distinguish inventory as one cash-flow contributor, coffee inventories as the primary inventory driver, and deliberate stocking as unsupported for p0487.
- Observed: one live structured call returned all three expected scopes, preserved the input pairs, cited p0487 for the first two, and returned an empty citation list for the third. Independent ID and pair checks passed. Usage: 819 tokens.
- The edited notebook validator now accepts an empty citation list for an unestablished relationship, but its known-evidence-ID loop is missing. The existing unknown-ID check requires restoring the loop. This run used a standalone runner reading Notebook 50, and did not exercise final answer generation.

### 2026-11-30 | Attribution handoff check

Offline notebook checks passed for invalid scope, unknown citation ID, and empty citations on an unestablished relationship. A single live conclusion call used p0487 and the three previously reviewed scopes. Output and usage: {"answer": "- **Operating cash flow declined in fiscal 2025** partly due to a **net increase in inventories**. The filing says cash provided by operating activities fell to **$4.7 billion from $6.1 billion**, and the change was **primarily due** to lower net earnings and a **net increase of $451.2 million in inventories**.  \n  **Citation:** paragraph ID **0000829224-25-000114-p0487**\n\n- **Inventories increased in fiscal 2025** primarily because of **green and roasted coffee**. The evidence states the inventory increase was **primarily driven by green and roasted coffee, largely due to elevated coffee prices**.  \n  **Citation:** paragraph ID **0000829224-25-000114-p0487**\n\n- The evidence does **not establish deliberate stocking** as the cause of the inventory increase. It only attributes the increase to green and roasted coffee and elevated coffee prices.  \n  **Citation:** paragraph ID **0000829224-25-000114-p0487**", "usage": {"input_tokens": 401, "output_tokens": 219, "total_tokens": 620, "input_token_details": {"audio": 0, "cache_read": 0}, "output_token_details": {"audio": 0, "reasoning": 0}}}

### 2026-11-30 | BC-16 grouped attribution prompt

- Expected: classify an individual factor in a jointly primary group as one_of_multiple_factors, and keep a primary driver associated with its own outcome.
- Observed: three independent p0487 reviews produced the expected two scopes. An additional end-to-end call also produced those scopes and a conclusion describing inventory as one contributor. All calls used the same p0487 case; other examples and production Graph integration remain unverified.
- Evidence: Notebook 50 review prompt updated, three live review calls (836, 840, 834 tokens) plus a review and answer call (840 and 539 tokens). The standalone validation did not save outputs to the notebook.

### 2026-11-30 | Traceable financial value foundation

- Expected: retain structured fact sources, register disclosed amounts as pending review, and calculate a traceable two-period change.
- Observed: offline synthetic checks passed for stable structured records, pending disclosed data, a calculated change with both input IDs, and rejection of reversed periods. The calculation deliberately supports only comparable annual flows.
- Evidence: direct Python calls using synthetic FinancialFact inputs. The source-selected label does not certify accounting correctness; the disclosed candidate has not been checked against its passage. The module is not yet connected to the Graph or final answer, and no number-claim verification is implemented.

### 2026-11-30 | Financial provenance RAG handoff

- Expected: pass imported facts with identifiers, sources and a deterministic cash-flow change to the answer generator, and retain these records in the result.
- Observed: the formal runner receives the context, returns the source records and marks numeric verification pending. Offline checks passed for two-period calculation and missing input; the existing suite passed 119 tests.
- Evidence: synthetic data and local tests; no live API. The model still returns free-text claims, and the new marker does not validate individual numbers. Disclosed figures cannot yet be verified or promoted into the answer. End-to-end numeric enforcement and Starbucks live demonstration remain unverified.

### 2026-11-30 | Company context end-to-end offline verification

- Expected: CLI context and source reach the answer model alongside filing evidence for mandatory questions.
- Observed: all three inventory mandatory answer calls received the configured context, source, and synthetic filing passage.
- Evidence: real CLI, Graph and RAG runner with project screening fixtures, a temporary NPZ and mock SEC, embedding and answer clients. End-to-end wiring passed offline. Live answer quality with sourced company context remains unverified.


### 2026-12-01 | S2 development report

- Expected: create a Chinese report summarizing S2 problems, improvements, actual results and unresolved gaps without replacing original experiment records.
- Actual: added the S2 report with links to existing notebooks, bad cases and saved Graph runs; the original log remains intact.
- Evidence: docs/S2-multi-stage-rag/S2-development-report.zh-TW.md.
- Remaining gap: report synthesis does not reproduce experiments, establish semantic correctness or confirm that every historical raw output is preserved.


### 2026-12-01 | Separate S2 attribution experiments from the formal RAG path

- Expected: retain an independently selectable S2 attribution and claim-scope review path, while the formal runner no longer calls or accepts those two review hooks. Preserve financial comparison and question sufficiency under the formal advanced flag.
- Actual: AI saved the original S2 evidence, Graph and runner under the experiment path; removed attribution and claim-scope execution from the formal evidence and runner; kept the other advanced callbacks and documented the flag change. The Project Developer authorized direct implementation.
- Evidence: 119 existing tests and three new isolation tests passed offline in a staging copy; synthetic tests exercised both review callbacks, result retention, formal isolation and Graph handler selection. See tests/test_s2_isolation.py and docs/S2-multi-stage-rag/attribution-experiment.zh-TW.md.
- Remaining gap: no live API or end-to-end real-filing run; the S2 snapshot shares nodes, planner, financial modules and dependencies. Prompt compliance and semantic/numeric accuracy remain pending human review. The formal --advanced-reviews flag no longer enables attribution or claim-scope review.


### 2026-12-01 | Installed S2 isolation verification

- Expected: installed repository retains S2 experiment entry, formal review isolation and passing tests.
- Actual: all 122 tests passed offline after installation; S2 experiment --help succeeded; formal evidence module and runner contain no attribution or claim-scope review hook names.
- Evidence: .venv Python pytest -p no:cacheprovider -q, experiment --help and source search.
- Remaining gap: no model, real filing or full live Graph call was performed; shared dependencies remain subject to future changes.
