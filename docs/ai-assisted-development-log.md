# AI-Assisted Development Log

This log records the development work on FINAI that AI assisted with, and the decisions, understanding and verification that the Project Developer kept. Its purpose is not to hide AI use, but to show how AI was used deliberately to speed up development while keeping the results credible.

## Logging principles

- Record only work that was actually completed, not plans.
- Distinguish what AI produced, what the Project Developer decided, and how the result was verified.
- Do not treat AI-produced code or analysis as correct by default.
- Core financial logic must be explainable by the Project Developer and verified by tests or manual checks.
- AI collaboration is not autonomous AI decision-making. The Project Developer decides the final scope and whether to adopt a result.

## How AI is used

> I use AI as a development collaborator: to build initial scaffolding, organize documentation and speed up repetitive implementation. I confirm the business problem, scope, the split of responsibility between people and AI, and adoption decisions. All core financial logic and data results still require tests, source checks and human review.

## Entry format

Entries are numbered in chronological order. Each entry uses this format:

```text
### AI-NNN: Title (date, when recorded)

- What was expected or requested.
- What AI did, and what the Project Developer decided or implemented.
- How the result was verified: tests, offline replays, live runs, token usage or estimated cost.
- Known limitations and remaining gaps.
- Related files, reports or commits.
```

## Entries

### AI-001: Initial project scaffold

- AI created the Python `src` layout, basic domain models, a Tool interface, tests, configuration files and GitHub Actions CI.
- The Project Developer set the project direction, required incremental development and ruled out completing the core financial Tools ahead of time.
- Verification: 4 basic tests and the Ruff check passed.
- Limitation: the scaffold was a provisional technical structure, to be adjusted once the MVP was confirmed.

### AI-002: Initial project documentation

- AI drafted the README, requirements, architecture, governance, roadmap and project guide. These documents continued to be revised.
- The Project Developer corrected the development order, required the business problem to be defined first, and focused the main scenario on credit due diligence using public financial filings.
- Verification: the Project Developer confirmed the positioning and development order section by section; the documents were to be updated with later decisions.
- Limitation: the documents do not claim to represent a bank's formal process or legal or regulatory opinion.

### AI-003: Stage presentation content and Canva prompts

- AI turned the confirmed business problem, workflow and division of responsibility into a slide structure and Canva prompts. This work was ongoing.
- The Project Developer decided the main users, analysis focus, slide language, style and final content.
- Verification: each slide was fully confirmed before its prompt was recorded.
- Limitation: Canva output still needs a manual check of wording, layout and overclaiming.

### AI-004: MVP candidate companies and data feasibility

- AI used the official SEC Company Facts and Form 10-K filings to compare Apple, Walmart, Nike and Starbucks on three-year line-item completeness, label consistency, financial changes and availability of evidence.
- The Project Developer confirmed that the first version would use the US market and SEC EDGAR, with Starbucks as the main MVP case.
- Verification: checked official Starbucks 2023–2025 figures for revenue, operating income, net income, operating cash flow, receivables, inventory, current assets and liabilities, debt, interest and capital expenditure.
- Limitation: this check showed that the data was usable. It was not a data-ingestion program or a financial analysis.

### AI-005: SEC official financial data ingestion (2026-11-10)

- The Project Developer explicitly assigned data ingestion to AI to speed up the Agent MVP.
- AI implemented ticker-to-CIK lookup, retrieval of SEC Company Facts, selection of 10-K annual values, and retention of period, unit, accession number, date and source, with tests and usage notes.
- The Project Developer chose the US market, the official SEC source, the Starbucks 2023–2025 case and the earnings-quality review goal, and was to review the value-selection rules.
- Verification: 7 tests passed; 33 annual line-item values were retrieved, and spot checks of revenue, net income and inventory matched the reference case.
- Limitations: the US-GAAP concept mapping covered the Starbucks case only; other companies might need new label mappings and fiscal-year rules. No financial ratios or Agent yet.
- Files: `src/financial_analysis_agent/ingestion/sec.py`, `tests/test_sec_ingestion.py`, `docs/SEC_INGESTION.md`.

### AI-006: First formal financial Tool (2026-11-12)

- The Project Developer wrote the revenue growth formula and zero-base handling in a notebook, and it passed four tests.
- AI reviewed the code, pointed out unreachable leftover code, turned it into a typed `.py` Tool, added formal unit tests and updated the notebook demo.
- Verification: Starbucks 2025 revenue growth was 2.79%; 11 project tests and Ruff passed.
- Files: `notebooks/financial_foundations/02_financial_metrics.ipynb`, `src/financial_analysis_agent/tools/metrics.py`, `tests/test_metrics.py`.

### AI-007: Profitability metrics

- The Project Developer wrote the operating margin and net margin functions and notebook tests; three years of results matched the reference case.
- AI removed an unreachable `raise` after `return`, moved the functions into `tools/metrics.py` and added unit tests.
- The formulas and zero-denominator handling were written by the Project Developer; AI handled formalization and tests.

### AI-008: Cash conversion metrics

- The Project Developer wrote the cash conversion ratio and the net income vs. operating cash flow difference, with tests.
- AI reviewed formulas and edge cases, removed an unreachable placeholder error, formalized the functions and added tests.
- The cash conversion ratio returns None when net income is zero or negative; the difference is not a standardized accrual ratio.

### AI-009: Working capital metrics

- The Project Developer wrote receivables/revenue and inventory/revenue functions, ran tests and a three-year comparison.
- AI reviewed calculations, zero denominators and results, formalized the functions and tests, and removed an unreachable placeholder error.
- These ratios compare period-end balances with full-year revenue. They are screening signals and do not by themselves establish receivable quality or slow-moving inventory.

### AI-010: Solvency metrics

- The Project Developer wrote current ratio, interest coverage and operating cash flow / specified debt functions, with tests.
- AI reviewed formulas, negative values and non-positive denominators, formalized the Project Developer's logic and added unit tests.
- The cash flow / debt denominator includes only the specified current and non-current long-term debt, not all obligations.

### AI-011: First two candidate signals

- The Project Developer wrote screening calculations for falling operating margin and inventory growing faster than revenue in Notebook 12, and they passed case tests.
- AI organized the rules into `tools/signals.py`, adding handling for missing data and non-positive bases, floating-point boundary tolerance and formal tests.
- Verification: 38 project tests and Ruff passed. Thresholds are project assumptions that need more cases; they are not credit conclusions.

### AI-012: Three more candidate signals

- The Project Developer built screening logic in Notebook 13 for falling net margin, revenue–profit divergence and receivables growing faster than revenue.
- AI formalized them and added tests for missing data, non-positive bases and threshold boundaries.
- Thresholds are project assumptions and need wider testing before formal use; the functions return None when a result cannot be determined.

### AI-013: Cash conversion candidate signals

- The Project Developer built signals for weak cash conversion, deteriorating conversion ratio and net income–cash flow divergence, and fixed zero net income handling and the divergence direction.
- AI formalized them with tests for non-finite values, threshold boundaries, missing data and a non-triggered Starbucks scenario.
- Thresholds are project assumptions that need more companies and scenarios; undeterminable cases return None.

### AI-014: Liquidity candidate signals

- The Project Developer wrote functions for a current ratio below one and a deteriorating current ratio, and fixed undeterminable and floating-point boundary handling after discussion.
- AI formalized them and added tests for non-finite values and a Starbucks example.
- Thresholds are project screening assumptions; a ratio below one does not mean the company cannot pay its obligations.

### AI-015: Debt-servicing candidate signals

- The Project Developer completed three debt-servicing signals in Notebook 17, handling non-positive bases and floating-point thresholds, and passed the Starbucks case tests.
- AI moved the shared relative-decline logic into a helper and added formal tests for missing, non-finite, negative and boundary values.
- Interest coverage uses the simplified operating income / interest expense formula; cash flow / debt covers only specified long-term debt. Neither replaces covenant terms or a full credit assessment.

### AI-016: Financial data provenance functions

- In Notebook 19 the Project Developer built unique value lookup, source records and the input sources for two signals, and added filing date and URL tests; the third item used an AI-provided example.
- AI provided the example, reviewed the results, formalized the lookup and source-record functions and added tests for missing and duplicate data.
- `tools/provenance.py` handles individual value lookup and source fields only; full signal assembly and locating filing text were not yet implemented.

### AI-017: Profitability signal integration

- In Notebook 20 the Project Developer wrote three signals with source records, fixed the net income concept and added checks of intermediate values; the signal structure followed an AI example.
- AI assembled the three rules into a formal function and added tests for missing, duplicate, currency, period-end and zero-revenue cases.
- Only three rules were integrated; inputs still depended on the period and version selection of the SEC ingestion component.

### AI-018: Cash conversion signal integration

- In Notebook 21 the Project Developer integrated three signals with source records and status logic; the third followed an AI example, and tests for abnormal inputs were added.
- AI organized this into `tools/cash_flow_screening.py`, adding checks for missing data, units, company identifiers and period consistency, with formal tests.
- Verification: with 2024–2025 Starbucks SEC data, all three signals were not triggered; 63 tests and Ruff passed.
- This integration expects the SEC ingestion component to have selected the right year and filing version. It is not the full 13-signal screening or an Agent.

### AI-019: Working capital signal integration

- In Notebook 22 the Project Developer completed data selection, calculation, status and sources for the receivables and inventory growth signals.
- AI organized this into `tools/working_capital_screening.py`, adding checks for missing, duplicate, company, unit and reporting-period data, with formal tests.
- Verification: on the 2024–2025 Starbucks SEC case, receivables did not trigger and inventory did, each keeping four sources; 66 tests and Ruff passed.
- Inputs still depend on the SEC ingestion component selecting the right year and filing version; the result is not a final credit-risk judgement.

### AI-020: Liquidity signal integration

- In Notebook 23 the Project Developer completed calculation, status and sources for the current ratio level and its deterioration.
- AI organized this into `tools/liquidity_screening.py`, handling missing, duplicate, unit, company, period-end and non-finite values, with tests.
- Verification: with official Starbucks 2024–2025 data, the low current ratio triggered and the year-over-year deterioration did not; 73 tests and Ruff passed.
- The period and filing-version selection of upstream ingestion still needs independent review. Results support human investigation and are not credit decisions.

### AI-021: Debt-servicing signal integration

- In Notebook 24 the Project Developer completed data selection, ratio calculation, status and sources for three signals, and fixed variable names.
- AI organized this into `tools/debt_screening.py`, adding checks for missing, duplicate, company, unit, annual period, period-end and non-finite values, with tests.
- Verification: on the 2024–2025 Starbucks SEC case, low interest coverage did not trigger and the two deterioration signals did; 80 tests and Ruff passed.
- The metrics use operating income and specified long-term debt. They are not a full credit analysis or covenant ratios; upstream filing-version selection still needs review.

### AI-022: Full screening result assembly

- In Notebook 25 the Project Developer merged the five signal groups, classified statuses, checked sources and simulated missing data; some exercises used AI examples.
- AI organized `tools/screening.py` and added checks of company and period-end consistency across groups, with synthetic-data tests.
- Verification: the 2024–2025 Starbucks SEC case had 7 triggered and 6 not triggered; removing 2024 cash flow made 3 undeterminable. 84 tests passed.
- This entry point accepts data already selected upstream. It does not verify every historical SEC version, original accounting meaning or filing selection.

### AI-023: SEC value-selection rules strengthened

- AI reviewed and strengthened the period types for annual flows and period-end balances, included 10-K/A facts available before the cutoff, and prevented arbitrary selection between same-day filings.
- Added synthetic tests: amended filings and cutoff dates, missing period start, balances wrongly carrying a period, and same-day filings.
- Remaining: `years` still selects by calendar year of the period end; picking the latest filing per line item can mix filing versions and does not represent a full restatement; a missing line item still stops ingestion.

### AI-024: Partial data ingestion and missing-signal handling

- AI implemented `annual_facts_partial()`, keeping usable data and a per-line-item reason for anything missing, while keeping the strict `annual_facts()` interface compatible.
- Added tests for missing line items, missing years, ambiguous data, malformed data and synthetic ingestion through screening; ambiguity and request errors still stop the run.
- Value selection still uses the calendar year of the period end rather than a full fiscal-year match, and per-line-item selection may span filing versions. Missing data cannot be assumed to mean undisclosed.

### AI-025: Financial screening Tool interface

- In Notebook 30 the Project Developer built return formats for complete data, partially missing data and input errors; the first and third followed AI examples.
- AI reviewed and organized this into `tools/screening_tool.py`, with interface tests for complete, fully missing, wrong-year and unexpected-error cases.
- The interface accepts already-selected financial data. It does not handle SEC ingestion, document retrieval or Agent decisions; `ok` means all screening rules could be evaluated, not that the company is financially healthy.

### AI-026: Calculation details for the cash-flow signals

- In Notebook 31 the Project Developer organized intermediate values, thresholds and sources for the three cash-flow signals; the third followed an AI example.
- AI reviewed and organized `tools/cash_flow_details.py`, adding ratios, directional rules and original values to the existing screening result, with tests.
- Verification: Starbucks 2024–2025 cash conversion ratios were about 1.62 and 2.56, and none of the three rules triggered; 100 tests and Ruff passed.
- The function was standalone and not yet connected to the 13-signal entry point or an Agent Tool; reporting period and filing version still needed upstream checks.

### AI-027: Signal detail integration

- In Notebook 32 the Project Developer built the logic to merge signals by name, checked statuses and sources, and tested inconsistent sources.
- AI turned this into reusable functions with tests, added checks for missing information and duplicate names, and used deep copies so inputs and outputs do not affect each other.
- Verification: project tests and the style check passed.
- Limitations: source-list comparison is order-sensitive; identical sources do not prove a consistent data snapshot, filing version or cutoff. Only the three cash-flow signals had this detail format, and the function was not yet connected to the Tool interface.
- Files: `tools/attach_details.py`, `tests/test_attach_details.py`, `notebooks/financial_foundations/32_attach_signal_details.ipynb`.

### AI-028: Calculation details for the other ten signals

- After building and verifying the three cash-flow signals, the Project Developer authorized AI to organize the other ten directly.
- AI added rules, calculated values and integration functions for each signal following the existing screening rules, with tests for normal, missing and empty data. The Project Developer kept decisions on financial interpretation, architecture and direction.
- Verification: project tests and Ruff passed. Thresholds are project screening assumptions, not credit ratings or real credit policy.
- Limitations: some calculations were duplicated; the new functions were a separate entry point and did not change the existing Tool interface. Source and missing-data records help tracing but do not guarantee a consistent filing version or snapshot.
- Files: `tools/signal_details.py`, `tests/test_signal_details.py`.

### AI-029: Agreed way of working on the Agent (2026-11-17)

- The Project Developer confirmed that new concepts are first prototyped in English notebooks, then designed together, with the Project Developer taking part in the real core Agent implementation in `.py` files; AI alone must not build the formal architecture.
- AI wrote a bilingual collaboration document and updated the roadmap and architecture documents. The candidate module structure was left for joint design, and no Agent module was created.
- Each batch should contain 2–4 related tasks, with important interfaces and new syntax explained first; reflection exercises get English reference answers. Explicitly delegated AI work continues to be logged with the actual split of work and verification.
- Verification: checked the changes and document links. Documentation only; no features or Agent evaluation.

### AI-030: OpenAI API node preparation (2026-11-19)

- The Project Developer selected the OpenAI API. AI installed langchain-openai and python-dotenv, recorded the development dependencies, added blank environment settings, and prepared Notebook 05 with core implementation tasks for the Project Developer.
- Offline checks: imports, model constructor configuration and pip dependency consistency passed. No model request was sent, and no API response or evaluation result is claimed.
- The Project Developer configures the local key and implements the state, prompt, node and graph. The notebook includes an explicit paid-call gate, output limit and disabled automatic retries; these do not guarantee a monthly spending cap.

### AI-031: OpenAI node prototype

- The Project Developer chose the OpenAI API, set the key locally, completed the State, prompt, node and wiring in Notebook 05, and ran the model request personally.
- AI built the notebook scaffold, provided code examples, helped diagnose a TypedDict field declaration problem and checked the saved result.
- Verification: one model run succeeded with 71 input and 17 output tokens; the basic output check passed.

### AI-032: Formal Graph and financial screening

- The Project Developer implemented the State, request checks, SEC ingestion handoff, data checks and screening wiring in notebooks and formal Python modules.
- AI provided prototypes, scaffolds and reference code, helped fix an outdated graph-building call, field names, a duplicate node registration and a screening node that did not return its State update, and built and updated offline Graph tests.
- Verification: a FakeClient run verified input normalization, ingestion handoff, missing items and routing. After adding screening, the full suite passed with 114 tests. The formal Graph ran up to financial screening.

### AI-033: State output and development notes

- The Project Developer specified which fields to keep and how to print output step by step, and confirmed the documents are for development reference.
- AI updated the Notion architecture notes, created a State reference document and a Python program that prints the full State after each node.
- Verification: with simulated data, the output had 5, 6, 7, 8 and 9 top-level fields in order.

### AI-034: Model input and investigation plan format

- The Project Developer completed Notebook 09, turning all signals and data limitations into model input.
- AI provided the field design and reference answers, reran the checks, and prepared Notebook 10 with structured output and signal-name validation cases.
- Verification: Notebook 09 passed offline validation. Notebook 10 had a scaffold; the LLM planning node in the formal Graph was not yet integrated.

### AI-035: Graphify and evaluation design

- The Project Developer agreed to try Graphify on the existing financial tools first and confirmed five evaluation metrics.
- AI built a local code relationship graph, checked the relationship between two functions, and added Precision, Recall, Leakage, Overkill and Human Review Quality to the roadmap.
- Verification: the graph was checked against navigation cases. Evaluation consisted of Starbucks reference data and an evaluation design.

### AI-036: Structured investigation plan and planning module

- The Project Developer completed the investigation plan fields and signal-name checks in Notebook 10, and integrated the logic of Notebooks 09 and 10 into the formal `agent/planner.py`.
- AI built the notebook and module scaffolds and explained Pydantic validation, the signal-name matching rules and the replaceable plan-generator interface.
- Verification: reran Notebook 10. A simulated generator called the formal planning module and confirmed that three signal statuses pass through, valid and empty plans return, and unknown signal names are rejected.
- Status: the planning module ran standalone; Graph wiring and real model calls were pending.

### AI-037: Planner integration

- The Project Developer added the investigation plan State field and wired the optional Planner path.
- AI corrected the indentation of the Planner registration and edges and extended the offline Graph tests with a nonempty simulated plan.
- Verification: 115 tests passed. The Graph stores the simulated plan and skips planning when scope or data checks block the request.

### AI-038: OpenAI structured investigation plan

- The Project Developer implemented the messages and OpenAI generator in Notebook 11 and saved a structured plan with two simulated-data investigation items.
- AI prepared the notebook scaffold and explained schema enforcement, exact signal-name validation, and token usage metadata.
- The saved output contains the expected signal identifiers. Token counts are absent from the saved output, and the paid-call switch is off.

### AI-039: Investigation planning on real SEC data

- The Project Developer asked to run the Agent on real financial data first, stopping at the investigation-question stage.
- AI used the existing Graph, SEC ingestion and the Notebook 12 OpenAI generator to run Starbucks 2024–2025 once, with a filing cutoff of 2025-11-14.
- Result: 22 line items, 0 missing; 7 of 13 signals triggered and 6 did not. The model proposed two investigation questions on profitability and inventory, and the cited signal names passed validation. Usage: 1,391 input and 197 output tokens, 1,588 in total.
- Limitations: the run stopped at planning; no filing evidence explaining the causes was retrieved or verified. Existing SEC fiscal-year and filing-version selection limitations still applied.

### AI-040: Reusable investigation runner

- The Project Developer requested a standalone script for running the real-data planning workflow.
- AI implemented `scripts/run_investigation.py` using the existing SEC client, Graph, and validated plan schema. The script loads local settings and prints signal counts, token usage, and the investigation plan.
- Offline verification used stubbed SEC and OpenAI responses. The normal path printed the plan and usage, and a blocked request skipped both external calls.

### AI-041: Three-question investigation limit

- The Project Developer chose a maximum of three questions and set the Planner schema limit.
- AI aligned the standalone runner prompt with the schema and checked the resulting validation.
- Offline verification accepted zero through three items and rejected four. All six Graph tests passed.

### AI-042: Filing search prototype and Python tool

- The Project Developer implemented eligibility filtering and keyword search in Notebook 14, verified the flow with Starbucks filing excerpts in Notebook 15, and assembled the reusable Python tool in `tools/filing_search.py`.
- AI prepared the notebook and module scaffolds, checked the SEC filing date and excerpt locators, and performed offline verification of the Python interface.
- Verification: both Starbucks queries retained the section, printed page and URL. An earlier cutoff, a different ticker and an empty query returned no results. The verified search corpus consists of three selected excerpts.

### AI-043: Cached filing embedding retrieval

- The Project Developer implemented ranking and scope filtering in Notebooks 17 and 18, saved the filing vectors, and ran the embedding requests.
- AI prepared the notebook scaffolds, corrected inline HTML spacing in the extraction example, added long-block splitting, and verified the saved cache and row alignment offline.
- The labor passage ranked first in the Notebook 17 embedding run. Notebook 18 reused 1,094 saved passage vectors and embedded only the new question, using 13 tokens. The passage reporting FY2025 restructuring and impairment charges ranked fourth.

### AI-044: Evidence-grounded answer prototype

- The Project Developer assembled the evidence payload, wrote the synthesis prompt and ran Notebook 19 with five previously retrieved passages.
- AI prepared the notebook and citation validation, reran the offline checks, and reviewed the six saved claims against the cited filing passages.
- All citation IDs were valid. Review found a scope error in the USD 137 million claim and a cash-flow reconciliation figure framed too broadly as a restructuring charge. The FY2025 reported total and the plan estimates were kept separate.

### AI-045: Evidence prompt revision

- The Project Developer updated the evidence prompt and reran Notebook 19 with the same question and five filing passages.
- AI reran the offline checks and compared the saved answer with the cited passages. The new answer separates the USD 137 million from the Q4 plan and preserves the USD 713.2 million as a cash-flow reconciliation change.
- Remaining issue: the plan estimate and earlier incurred charges share one claim labelled estimate. Classify these separately when presenting the result.

### AI-046: Retrieval-to-answer integration prototype

- The Project Developer implemented the Notebook 20 handoff and ran a live query over the saved Starbucks FY2025 passage vectors.
- AI prepared the integration notebook and verified the offline handoff, filing cutoff, and saved citations against the retrieved passages.
- The saved run used 20 tokens for the query embedding and retrieved the FY2025 restructuring total passage in second place. Both reported claims cite passages in that run's top five. Chat model token usage was not captured.

### AI-047: Reusable evidence workflow module

- The Project Developer moved the validated retrieval, payload and citation logic from Notebook 20 into the formal evidence module.
- AI prepared the module scaffold and changed the Notebook 20 integration check to import the formal implementation.
- Offline verification used the saved filing vectors, retrieved five passages, validated the cited ID and confirmed the cutoff prevents model calls.

### AI-048: Optional RAG execution in the investigation runner

- The Project Developer implemented the evidence answer node and selected the first planned question as the initial integration scope.
- AI wired the optional Graph branch and bound the saved filing vectors, question embedding, and structured answer generator to the CLI runner.
- Offline verification combined the saved Starbucks cache with simulated SEC and OpenAI responses. The evidence run ranked five passages, validated the cited ID and printed the answer. The default CLI path still stopped at planning. All 115 project tests passed.

### AI-049: Evidence-based liquidity wording and multi-item design

- The Project Developer approved a staged improvement covering cautious liquidity wording, separate handling of each planned investigation, and records of all changes.
- AI updated the runner's Planner instructions to frame a low current ratio as an observation and request supporting context. This prompt change was pending a live model comparison.
- Next steps at the time: prototype per-item retrieval in a notebook, test isolated failures and bounded requests, then integrate after the Project Developer reviews the design. Evaluation would separately examine unnecessary escalation and missed material risks.

### AI-050: Per-item investigation prototype

- The Project Developer implemented the per-item investigation prototype and drafted a liquidity evidence question in Notebook 21.
- AI prepared the prototype scaffold and reviewed the data flow and the saved implementation.
- Offline verification passed for three items, an isolated synthetic ValueError and an empty plan. Production integration and handling of real provider errors remained to be designed.

### AI-051: Multi-question investigation integration

- The Project Developer updated the evidence node to process each planned item and modified the runner to display each question, answer and source.
- AI reviewed the integration and verified ordered output with three simulated results, empty results and the planning-only path.
- Six existing Graph tests passed. Per-item production error isolation and a real multi-question API run remained to be completed.

### AI-052: Citation error isolation

- The Project Developer implemented CitationMismatchError, per-item handling, and runner output for failed investigations.
- AI reviewed the implementation and verified a success-error-success sequence, unknown citation rejection, and propagation of an unrelated ValueError with offline stand-ins.
- Six existing Graph tests passed. The verification used simulated responses; no API request was sent.

### AI-053: Investigation direction knowledge base draft

- The Project Developer requested a reusable investigation direction list for the 13 financial screening signals and a future review process for analyst suggestions in Guide Mode.
- AI drafted the direction list, evidence pointers, uncertainty safeguards, and a proposed human review workflow. The draft is a reference document; integration, validation and automatic learning are not implemented.

### AI-054: Knowledge-guided follow-up experiment

- The Project Developer requested a trial using the investigation knowledge base in the second search. AI prepared Notebook 26 using the existing inventory example and ran one paid planner and embedding comparison.
- The reference passage ranked 33 and 29 for the previous queries and 20 and 27 for the knowledge-guided queries; none reached the top five. The prompt also changed, so this is not a controlled knowledge-only comparison. Production integration and wider evaluation remained open.

### AI-055: Focused evidence-need retrieval trial

- The Project Developer requested a test of one query per evidence need. AI created and executed Notebook 27 using the existing Starbucks case and filing embedding cache.
- The manually drafted cash-flow query ranked reference p0487 second; the prior combined query ranked it 27th. The trial used 66 embedding tokens. One reference passage and manually written queries do not establish a general solution or automated planning.

### AI-056: Retrieval reranking experiment

- The Project Developer requested a larger candidate set and a reranking test. AI created and ran Notebook 28 against the saved Starbucks filing using the previous broad inventory query and a specific cash-flow evidence need.
- The reference p0487 moved from retrieval rank 27 to rerank rank 1 among 30 candidates. The model also selected headings and noisy source text; general quality remains unverified. Usage: 14 embedding tokens and 3,799 LLM tokens (3,557 input, 242 output). No production integration.

### AI-057: Knowledge-based evidence gap prototype

- The Project Developer requested split directions for all 13 signals and model assessment of first-round evidence before follow-up search. AI created a draft JSON knowledge base with 41 directions and Notebook 29; the production Graph remained unchanged.
- One paid trial replayed five previously retrieved SBUX passages. The model selected two searches, deferred the missing cash-flow direction under the limit, and retrieved p0487 fifth for the cause query. It also classified valuation changes as adequate from reserve balances even though its own reason said write-down expense was not quantified; this needs human review. Usage: 1,854 LLM tokens and 48 embedding tokens.

### AI-058: First-round retrieval, reranking and knowledge gap review

- The Project Developer requested first-round top-30 retrieval, reranking against the original question, and knowledge-base assessment using the top 15 passages. AI prepared and ran Notebook 30; no second-round retrieval or production Graph change was made.
- In one SBUX case, p0487 moved from rank 6 to rank 1. The model assessed inventory cause and cash-flow directions as adequate, proposed searches for valuation policy and valuation changes, and deferred inventory composition. Some selected passages are tangential; classifications require human review.
- Usage: 12 embedding tokens; reranker 3,146 LLM tokens; assessment 3,711 LLM tokens. One case is insufficient to establish general quality.

### AI-059: Same-query reranking comparison

- The Project Developer requested use of the original rank-27 search query. AI ran Notebook 31 with the exact Notebook 28 embedding query and its cash-flow reranking evidence need, then assessed the top 15 against the knowledge base.
- The reference ranked 27 before reranking and 1 after. The reranking evidence need was manually specified, and selecting 15 instead of up to five changes the experiment. The model again treated inventory reserve balances as sufficient to answer the combined write-down/reserve-change need, which requires review. Usage: 14 embedding tokens and 6,733 LLM tokens.

### AI-060: Original-question first-round experiment

- The Project Developer requested the exact original first-round inventory question with top-30 retrieval, top-15 reranking, and knowledge-gap assessment. AI created and executed Notebook 32 using the existing scoped SBUX cache. No follow-up search was executed and the production Graph was not changed.
- The original top five matched the saved first-round run. The evaluation reference p0487 ranked 11 before reranking and 1 afterwards. The model marked cash-flow evidence adequate and valuation changes partial, proposed two follow-up searches and deferred inventory composition. Its additional suggestion to review later filings is outside the fixed 2025-11-14 cutoff unless explicitly changed.
- Usage: 40 embedding tokens; reranking 4,656 LLM tokens; knowledge assessment 3,755 LLM tokens. Results require source review and wider evaluation.

### AI-061: Raw vs. reranked evidence sets

- The Project Developer approved comparing raw top 15 and reranked top 15 for the same original SBUX query and scoped candidate set. AI created and executed Notebook 33, reusing the previous saved reranking output and running separate knowledge-gap assessments.
- The groups shared eight passages; p0487 appeared in both (rank 11 raw, rank 1 reranked). The model rated the inventory-cause direction partial for raw and adequate for reranked despite citing shared passages; this alone does not establish the cause of the difference. Source context and repeated evaluation remain necessary.
- Incremental usage: 40 embedding tokens; raw assessment 4,214 LLM tokens; reranked assessment 3,705 LLM tokens (including 2,944 cached input tokens). The prior rerank consumed 4,656 LLM tokens; no new rerank call was made.

### AI-062: S1 evidence trace to preliminary answer

- The Project Developer requested an end-to-end trial tracing p0487. AI created Notebook 34, replayed the Notebook 33 raw-group assessment, reproduced the first-round search, searched the two saved follow-up queries, merged by ID and generated a preliminary answer. The production Graph was not changed.
- p0487 appeared at first-round rank 11, was cited by the saved gap assessment, found again in one follow-up, included in the 12 selected passages, and cited by the answer. The merged set contained 22 unique passages. The answer-ID validation only verifies known citations, not entailment.
- The answer used general risk passages to suggest a case-specific supply-timing explanation and made an overly broad statement about what the filing did not state. Some search hits were headings and irrelevant text. These are unresolved answer-quality defects. Usage: 40 first-round and 48 follow-up embedding tokens; answer 2,420 LLM tokens, excluding the previously saved assessment.

### AI-063: S1 final evidence budget trial

- At the Project Developer's request, AI replayed the 22 saved candidates and tested a five-passage budget with Notebook 35. Four passages went to the answer, which cited p0487. No new embedding requests were needed. Selection used 4,197 tokens and the answer used 1,572.
- The run exposed overconfident coverage labels, unresolved issues classified as reported claims, and omission of the available operating cash-flow link. The outputs were retained for evaluation.

### AI-064: Answer coverage by direction

- The Project Developer approved a replay using the same 22 candidates and a five-passage cap. AI built and ran Notebook 36 with passage-to-direction labels and a required answer row for each priority direction.
- Two passages were selected. The answer cited p0487 for the cash-flow link and left current-period write-down recognition open. Manual review found an overstated direct link from reserve policy to current-period valuation changes and an answered composition row with unresolved aspects. Usage: 4,212 selection tokens, 1,521 answer tokens, and no new embedding tokens.

### AI-065: S1 first-round limit of 30

- AI ran the requested top-30 unreranked trial with the original question, gap assessment, two follow-ups and a five-passage answer cap. The gap review used 7,770 tokens versus 4,214 for the prior raw top 15. The two embedding calls used 87 tokens.
- Original selection validation rejected the outputs. A diagnostic replay removed invalid excerpt links and retained three passages. The first diagnostic answer failed the direct-citation check. A clarified retry passed, with only p0487 and p0648 cited. Some failed calls did not record usage.

### AI-066: S1 top-15 subquestion trial

- At the Project Developer's request, AI replayed the raw top 15 and prior gap review, added model-driven splitting, searched two child targets and produced a diagnostic four-passage answer. Six candidate subquestions were saved in Notebook 38 for review.
- The cause query found no new passages. The valuation query added two candidates, neither cited. Validation required retries and numbered excerpts for diagnostic selection. Total observed use was 28,054 LLM tokens including retries and 14 embedding tokens.

### AI-067: S1 per-subquestion review of first-round evidence (2026-11-28)

- [Notebook 39](../notebooks/agent_development/39_s1_review_before_followup.ipynb) reused the 15 first-round Starbucks passages and the six subquestions from Notebook 38. Results are based on the final live test and a manual check of the original text; an offline replay verified the routing rules.
- Review each subquestion before choosing at most two follow-up searches: met. All six were assessed; follow-ups covered current-period reserve changes or write-downs, and stocking, supply timing or sales velocity. The purchasing-timing and stocking-strategy subquestion was deferred because of the search limit.
- Skip follow-up for subquestions with direct first-round evidence: met. First-round `p0487` already gave management's explanation of the inventory increase; Notebook 38 had searched it again, Notebook 39 skipped it.
- Distinguish reserve balance, reserve coverage and current-period reserve change or write-down: partly met. The model kept the current-period change as a gap but rated "period-end balance and reserve coverage" fully sufficient; the cited `p0648` gives only the period-end balance, and human review rated it partial.
- Second round finds evidence that closes the gaps: not met. The merged set had 22 passages, 7 more than the first round; manual review found no direct evidence for either follow-up subquestion.
- Final five-passage selection, answer and cross-case behaviour: not verified. The run stopped at merging candidates, on one Starbucks case.
- Summary: "review first, then search" worked and avoided re-searching an answered subquestion. Sufficiency was still overestimated, and neither gap was closed.

### AI-068: Standard question bank for the inventory signal (2026-11-28)

- The [question bank JSON](investigation-directions.json) and [Chinese notes](investigation-directions.zh-TW.md) updated `inventory_outgrows_revenue`. The cause of inventory growth, the cash-flow effect and current-period inventory write-downs became mandatory questions, with suggested evidence and analysis categories. Period-end reserve comparison stayed under `inv_valuation_changes` as a supplementary direction, separate from the current-period write-down `inv_write_down`.
- Mandatory questions loaded by Signal ID when triggered: met. Offline synthetic data through the existing inventory screening, then a JSON lookup, returned `inv_cause`, `inv_cash_flow` and `inv_write_down`, each with question text, category and suggested evidence.
- No mandatory questions when not triggered or data is missing: met. The non-triggered case returned zero; removing the 2025 inventory value returned zero and kept the `2025:inventory` gap.
- Compatibility and scope of change: met. All question IDs were unique and other signal entries were unchanged; the S1 Notebook 39 offline replay and the existing 115 tests passed.
- Formal Planner loading mandatory questions and running RAG: not verified; this check covered the question bank and offline lookup.

### AI-069: Supplementary question prototype (2026-11-28)

- Notebook 40 verified the three mandatory questions with simulated outputs. With empty output, exact duplicates and simulated generation failure, all three were kept and exact-duplicate supplementary questions were removed.
- Remaining: semantically similar duplicates with different wording are not detected. Live LLM generation, company background input and formal Planner integration were not verified.

### AI-070: Live supplementary question test on Starbucks (2026-11-28)

- Using Starbucks 2025 inventory growth of 22.97%, revenue growth of 2.79%, coffee-retail background and the three mandatory questions, `gpt-5.4-mini` generated up to three supplementary questions: specific drivers of the inventory increase, whether stock was built deliberately, and changes in inventory composition, reserves and turnover. Usage: 267 tokens.
- Result: partly met. The questions covered investigable directions such as stocking and composition, but the first heavily overlapped the mandatory "how did management explain the inventory increase", and the second overlapped the first. The third combined composition, reserves and turnover, which may need different evidence.
- Limitation: only question content was checked; no filing was searched. Notebook 40's exact-text de-duplication cannot handle these semantic duplicates.

### AI-071: Industry-linked prompt for supplementary questions (2026-11-28)

- Notebook 40's prompt was updated to ask for supplementary questions clearly linked to the financial signal, based on company background and industry. In a live rerun on the same Starbucks 2025 case, all three mandatory questions were kept and the model proposed green coffee purchasing, coffee inventory categories and purchase commitments. Usage: 435 tokens.
- Result: partly met. The questions became specific to coffee retail, but each combined several matters, and the inventory-increase cause still overlapped the mandatory question. Purchasing and similar directions are unverified hypotheses; no filing was searched, and one output does not show a stable improvement.

### AI-072: Merging mandatory and industry questions (2026-11-28)

- Notebook 40 was updated so the model tags related supplementary questions with a mandatory question ID; the program keeps the original question, ID and mandatory flag and attaches the industry question. Offline cases verified merging, standalone questions, unknown IDs and preservation of mandatory questions on generation failure.
- A live Starbucks rerun used 502 tokens, attached coffee-retail inventory categories and purchasing factors to `inv_cause`, kept all three mandatory questions and two standalone questions.
- Result: partly met. Mandatory scope was preserved, but attached questions still mixed inventory category, demand, purchasing and supply evidence needs, and both standalone questions contained several items. Relevance depends on the model; misclassification and semantic duplication were not verified, and retrieval and the formal Planner were not connected.

### AI-073: First-round retrieval for five inventory questions (2026-11-28)

- Using Notebook 40's five fixed questions, vector search took five unique passages each, limited to Starbucks and the 2025-11-14 filing cutoff. The merged set had 24 passages; query embeddings used 142 tokens. [Notebook 41](../notebooks/agent_development/41_inventory_question_retrieval.ipynb) saves rankings and original text.
- `inv_cause`: partly answered. `p0487` says the increase was driven mainly by green and roasted coffee, largely due to higher coffee prices; whether purchasing timing, demand mix or supply disruption contributed was still open.
- `inv_cash_flow`: answered. `p0487` lists the USD 451.2 million net inventory increase as one factor in the lower operating cash flow, alongside other factors.
- `inv_write_down`: insufficient. The top five did not say whether an inventory write-down was recognized; other asset impairments in `p0531` and `p0656` cannot be treated as inventory write-downs.
- `supplement_1`: insufficient. Passages such as `p0408` describe comparable-store sales or transactions but do not link them to the inventory increase or give inventory levels by location.
- `supplement_2`: insufficient. `p0648` mentions the shrinkage reserve policy and period-end reserve but gives no turnover, days of inventory or shrinkage trend.
- Result: partly met. Direct evidence was found for the cause and cash-flow questions; the write-down and both supplementary questions remained insufficient. This reflects only the retrieved passages; no follow-up or final answer was run.

### AI-074: Splitting inventory questions and follow-up searches (2026-11-28)

- Using Notebook 41's 24 first-round candidates, gaps were split manually and two follow-ups chosen: current-period inventory write-downs, and coffee purchasing timing or stocking strategy. Distribution-centre or store inventory, sell-through or seasonal stocking, turnover or days of inventory, and shrinkage trends were deferred by the limit. The cash-flow effect was supported by first-round `p0487` and not searched again. [Notebook 42](../notebooks/agent_development/42_inventory_gap_followup.ipynb) saves queries, rankings, text and assessment.
- Result: partly met. Each query took five passages; the set grew from 24 to 31 (7 new), using 31 embedding tokens. Manual review found that no new passage directly answered the write-down or purchasing/stocking questions; both remained insufficient. The write-down query returned restructuring and lease-exit costs, which are not inventory write-downs.
- Priority reasoning: the original question concerns write-down risk, deliberate stocking and supply-chain timing, and first-round evidence did not establish either, so they used the two searches. Other gaps were deferred and recorded. This order was a manual judgement for this case; other orderings were not compared.
- Splitting reasoning: `inv_write_down` already asks a specific current-period question and was kept. `inv_cause` separated purchasing timing or stocking from the disclosed coffee-price factor, since `p0487` supports price and category but cannot alone prove timing or deliberate stocking. `supplement_1` separated inventory location from sell-through or seasonal stocking, which need different evidence. `supplement_2` separated turnover or days of inventory from shrinkage trends; `p0648`'s reserve policy does not prove either.
- Splitting, prioritization, automatic routing, final selection and answers were manual or unverified.

### AI-075: Follow-up gaps prioritized by current-period earnings quality (2026-11-28)

- Using the same 24 candidates, gaps were ranked manually by their direct link to current-period expense and inventory valuation. The two follow-ups targeted current-period write-down recognition, and slower sell-through or obsolescence risk. Stocking, purchasing timing, location, turnover and shrinkage trends were marked insufficient and low priority, because the first round had not established a direct link to current-period earnings quality, not because they were judged irrelevant.
- Result: partly met. The merged set had 31 passages, 7 new. Neither target found direct evidence and both remained insufficient. The first query repeated Notebook 42's; the second combined sell-through and obsolescence without testing each separately. 34 embedding tokens; ranking and judgement were manual. See [Notebook 43](../notebooks/agent_development/43_earnings_quality_followup.ipynb).

### AI-076: Final five-passage selection and per-question answers (2026-11-28)

- Notebook 44 used Notebook 41's five original questions and Notebook 43's 31 merged candidates; the model chose five passages and answered each question. It chose `p0487`, `p0239`, `p0155`, `p0648` and `p0192`; selection used 4,381 tokens and answering 1,662.
- Result: partly met. Against the Golden Case inventory evidence, the model selected `p0487` and `p0648`, correctly explained the coffee-price factor and the cash-flow effect of inventory, and left the current-period write-down open. The cash-flow answer used "partly" to preserve other factors.
- Gaps: the selection reasoning overstated `p0487`'s inventory factor as the main reason for the whole cash-flow decline, and linked general risk and product background to current-period causes. `supplement_2` treated the reserve policy and balance as a partial answer although they do not address turnover, days of inventory or shrinkage trends; human review judged it insufficient. The final answer omitted inventory and revenue growth rates. Citation-ID validation checks existence, not semantic support. Single run.

### AI-077: Python financial values in the inventory answer (2026-11-28)

- Notebook 45 reused Notebook 44's five questions and five passages, ran the local Golden Case 2024–2025 inventory and revenue values through the existing Python screening to calculate growth rates and the gap, and passed them with periods and sources to the answer model. SEC Company Facts was not downloaded again.
- Result: partly met. The model correctly stated inventory growth of 22.97%, revenue growth of 2.79% and a gap of 20.19 percentage points, and correctly marked the turnover and shrinkage questions insufficient.
- Two status errors remained: the inventory cause question was marked answered despite unresolved parts, and the current-period write-down was marked partial with only reserve-policy background; human review judged them partial and insufficient. `p0155` describes products and suppliers only and cannot support the cause of this period's increase. The prompt and output format also changed, so the effect cannot be attributed to the financial values alone. Usage: 2,294 tokens.

### AI-078: Notebook 46 evidence assessment and status correction (2026-11-28)

- Notebook 45's five questions, five passages and Python values were fixed, with no new retrieval. The LLM split six requirements and classified the five passages for each; Python aggregated statuses from the required items; a separate model call checked claims against citations. [Notebook 46](../notebooks/agent_development/46_evidence_evaluation.ipynb) saves the per-item results.
- Result: partly met. Against the manually reviewed statuses, Notebook 45 scored 3/5 and Notebook 46 5/5: inventory cause partial, write-down insufficient, and the cash-flow and supplementary questions as expected. Four claim–citation pairs were independently checked and 2/4 passed: `p0155` does not support this period's increase, and the cash-flow claim citing `p0487` omitted the net income decline and was rejected. Only claims that passed became candidates; the cash-flow wording still needed correction and re-checking.
- Gaps: the six requirements included compound items; the model labelled every open gap as earnings-quality-related, and the reasoning for purchasing timing and inventory location was indirect. Correct statuses do not mean correct claims. The four completed calls used 11,570 tokens including one retry; an earlier exploratory call did not save usage. Values came from Notebook 45's local Golden Case recalculation.

### AI-079: Wrapping up the earnings-quality analysis (2026-11-28)

- With Notebook 46's five questions, five passages and values fixed, required items were split manually and two claims were corrected. In Notebook 47 an independent LLM citation check supported 2/2, and Python's aggregation matched the human standard on 5/5, with gaps and manual review directions for each question.
- These results depend on manual requirements and labels for one Starbucks case; no retrieval was expanded and no autonomous follow-up was added. The citation check used 939 tokens. System integration, cross-company validation and reliability of LLM semantic checks remained open. The S1 handoff was merged into the [RAG Investigation development summary](RAG_Investigation_development_summary.md).
- Verification: 115 project tests passed; Notebook 47's aggregation and its offline check that unverified citations downgrade to insufficient passed. The summary has the 12 specified sections, old handoff content is kept in an appendix, and no references to old paths remained.

### AI-080: Readable version of the development summary (2026-11-28)

- At the user's request, the RAG development summary was condensed to focus on problems found, main solutions, test progress and design trade-offs. Key figures, fixed-case limitations, the boundary between formal system and notebooks, and entry points to notebooks and the full log were kept. Documentation only; no model or program behaviour changed.

### AI-081: Comparison of three strategies (2026-11-28)

- At the user's request, the summary gained a side-by-side comparison of raw vector retrieval plus LLM reranking, the original S1 strategy, and standard mandatory questions plus LLM industry questions. Each stage records the flow, the Starbucks result, open problems and why the next stage followed.
- The comparison separates Notebook 33's same-query comparison from Notebook 41's different queries, and does not read different ranks as a ranking change for the same query.

### AI-082: Did each strategy step solve the original problem? (2026-11-28)

- The summary was corrected against the experiment records for reranking, S1 and mandatory-plus-industry questions: S1 only partly verified that core evidence reached the answer, and misuse of general risk text remained; mandatory questions were partly met in the inventory prototype but not connected to the formal Planner; the industry-question stage still had selection and citation problems, and Notebook 47 improved this only for a fixed case with manual intervention. Rankings from different queries were not treated as improvement on the same query.

### AI-083: Question bank for all 13 signals (2026-11-28)

- The existing directions for the 13 signals were expanded into 42 structured questions: 28 mandatory drafts and 14 supplementary drafts. Each kept its Question ID and gained question text, analysis category, suggested evidence, three answer criteria and manual review directions. The Chinese notes and shared-evidence directions across signals were updated.
- Result: partly met. Offline, using the existing screening, all 13 Signal IDs mapped, all 42 Question IDs were unique, every signal had at least one mandatory draft, and the Chinese tables included each question. Notebook 39's offline replay and the existing 115 tests passed.
- The new mandatory flags and question scope were organized by AI from drafts and stage goals and still need reviewer approval; answer criteria are shared principles, and compound questions need item-by-item judgement. Cross-company cases, completeness, automatic Planner loading and cross-signal de-duplication were not verified.

### AI-084: English question bank for the Agent (2026-11-28)

- The 42 questions, suggested evidence, evidence needs, answer criteria and review directions in `investigation-directions.json` were translated into English, and the Chinese question field was removed from the JSON. The Chinese knowledge base keeps per-question explanations. The 13 Signal IDs, 42 Question IDs, 28 mandatory flags and pending-review status were preserved.
- Result: met. Offline checks confirmed the JSON format, fields, IDs, flags and the mapping to the Chinese document; Notebook 40's inventory merge and failure-recovery replay passed, and the existing 115 tests passed. The English content remains a draft pending review; Planner loading and cross-company effect were not verified.

### AI-085: Optional mandatory-question path and manual practice handoff (2026-11-28)

- Before the user proposed manual practice, AI had modified `planner.py`, `graph.py` and the runner to add an optional path that uses a draft knowledge base only when `--question-bank` is given. Triggered signals load mandatory questions with Question IDs and suggested evidence; signals with missing data record the gap. If LLM supplementary generation fails, mandatory questions are kept and the failure is marked; only exact-text duplicate supplementary questions are removed. Without a question bank, the existing call is unchanged.
- Offline result: partly met. Multi-signal, missing-data, generation-failure and duplicate tests passed; a synthetic Graph test confirmed inventory mandatory questions reached RAG; 119 tests passed.
- Remaining: the bank is a draft; semantic duplicates, a real API run and retrieval cost at scale were not verified; Ruff reported existing and new formatting issues in the touched files. This change was implemented by AI, without the Project Developer's core-code practice; at the user's later request, further manual practice was handed to the Project Developer, with AI explaining, reviewing and debugging.

### AI-086: Mandatory question integration review (2026-11-28)

- Expected: preserve mandatory questions for triggered signals, record unavailable inputs, retain mandatory questions when supplemental generation fails, and preserve the existing path when no question bank is supplied.
- Observed: offline project test suite passed all 119 collected tests; four tests in test_mandatory_questions.py cover mandatory inventory questions, missing signals, duplicate text, simulated generator failure and Graph routing with fake dependencies. The optional no-bank branch is present in planner.py. The question bank contains 13 signals, 42 questions and 28 mandatory draft questions.
- Evidence: python -m pytest -q -p no:cacheprovider passed; Ruff --no-cache on the four integration files reported 15 issues, including duplicate/unused imports and formatting. No project code was changed in this review.
- Remaining gaps: real API and filing retrieval, interpretation of evidence and per-question answer status, semantic duplication, behavior when no signals trigger, malformed question-bank data, and cost at scale have not been established by this review. Broad Exception handling can classify programming or validation errors as supplemental generation failure; inspect and decide scope with the Project Developer. All question-bank entries remain pending reviewer approval.

### AI-087: Review of planner failure-stage changes (2026-11-29)

- Expected: keep mandatory questions for generation or validation failure and return the corresponding failure stage; preserve completed behavior on success.
- Observed: offline simulated generation and validation failures both preserved three inventory mandatory questions and returned failed, but neither included supplement_failure_stage. Success returned completed and preserved the three questions. The implementation assigns failure_stage locally but does not add it to result.
- Evidence: three direct plan_investigation calls using the existing test fixture and simulated generators. No real API was invoked. The Project Developer's core changes were left untouched for their review.

### AI-088: Planner failure-stage field verification (2026-11-29)

- Expected: retain the three mandatory inventory questions, distinguish generation and validation failures, and keep success completed.
- Observed: offline simulated generation failure returned generation, validation failure returned validation, and success returned completed without a failure-stage field; all three retained the three mandatory items.
- Evidence: three direct plan_investigation calls with existing test fixtures and simulated generators. Real API errors and the scope of broad Exception handling remain unverified. The Project Developer added the result field.

### AI-089: Industry context input notebook scaffold (2026-11-29)

- Expected: provide an offline, English notebook for the Project Developer to assemble a simulated mandatory-question payload with company context and evidence.
- Observed: Notebook 48 contains two TODOs and structural assertions; notebook JSON was verified. The exercises and actual model behavior remain unverified until completed. No API calls or production integration were performed.

### AI-090: Industry-context input review (2026-11-29)

- Expected: the Project Developer assembles an offline synthetic payload with a question, company context and evidence.
- Observed: Notebook 48 has the required fields and saved assertion output reports Input structure verified. This review inspected the saved notebook output and did not rerun a model or call an API.
- Remaining: actual source verification, answer behavior and Graph integration remain untested.

### AI-091: Industry-context messages review (2026-11-29)

- Expected: compose system instructions and a human message containing the question, synthetic company context and evidence as JSON.
- Observed: Notebook 48 saved output contains both messages and all payload fields. Evidence and context are distinguished in the prompt.
- Evidence: reviewed the saved notebook source and output; no model or API call was made. Model behavior and integration remain unverified.

### AI-092: Optional company context payload verification (2026-11-29)

- Expected: preserve the existing question and evidence payload by default, and include company context with its source when provided.
- Observed: both offline assertions passed against the Project Developer's build_evidence_payload implementation in agent/evidence.py. Evidence remains limited to its id and text fields.
- Evidence: two direct calls through the project virtual environment using synthetic inputs. The run_rag forwarding path and model behavior remain outside this check.

### AI-093: RAG company context forwarding review (2026-11-29)

- Expected: pass optional company context with its source to the answer generator and preserve existing payload, retrieval query and return shape when the option is omitted.
- Observed: both simulated run_rag calls passed direct assertions on the received payload, original embedding query and returned cited answer. The new argument is optional but also accepts positional use.
- Evidence: offline run using one synthetic passage and test functions in the project virtual environment. Formal runner integration and live answer behavior remain unverified.

### AI-094: RAG runner context forwarding (2026-11-29)

- Expected: the three-argument runner forwards configured company context or None to run_rag.
- Observed: both offline cases passed with a synthetic cache and mocked model clients and run_rag. No API calls were made. The CLI caller still omits context.

### AI-095: CLI integration for company context (2026-11-29)

- Expected: read sourced company context from UTF-8 JSON, forward it to the existing RAG runner, and keep filing evidence as the basis for period claims.
- Observed: offline CLI checks passed for context supplied, context omitted, invalid JSON, and invalid objects. The full suite passed with 119 tests. The answer prompt now identifies the role of sourced industry context.
- Evidence: mocked CLI runner and local pytest execution without API calls. Live integration and answer behavior with verified company profiles remain unverified.

### AI-096: Company context end-to-end offline verification (2026-11-30)

- Expected: CLI context and source reach the answer model alongside filing evidence for mandatory questions.
- Observed: all three inventory mandatory answer calls received the configured context, source, and synthetic filing passage.
- Evidence: real CLI, Graph and RAG runner with project screening fixtures, a temporary NPZ and mock SEC, embedding and answer clients. End-to-end wiring passed offline. Live answer quality with sourced company context remains unverified.

### AI-097: Starbucks sourced context live answer (2026-11-30)

- Expected: a mandatory inventory cash-flow answer uses sourced business background as context and accurately preserves the filing's attribution.
- Observed: one live runner call retrieved and cited p0487 for the reported figures and coffee inventory driver. It omitted the earnings decline and described inventory as the primary reason for the entire cash-flow change. The answer did not explicitly attribute or distinguish the supplied business context. Partially met.
- Evidence: FY2025 Starbucks Form 10-K Item 1 business context, cached SBUX filing, inv_cash_flow question, cutoff 2025-11-14. Usage: 12 embedding tokens and 908 answer tokens. Isolated runner test; no context-free control or full live CLI run.

### AI-098: Fixed-passage company-context comparison (2026-11-30)

- Evidence: two live model requests with the same complete p0487 passage and prompt, varying only the supplied business context (Starbucks FY2025 Form 10-K, Item 1). No retrieval or embedding calls; one passage was chosen to isolate answer behaviour. Human review of attribution remains required.
- Without context: one claim, that the USD 451.2 million net inventory increase, driven mainly by green and roasted coffee and elevated coffee prices, reduced operating cash flow. 644 tokens (560 input, 84 output).
- With context: two claims with the same content, split into the cash-flow effect and management's explanation of the increase. 758 tokens (646 input, 112 output).
- Review outcome: both answers attributed the inventory movement to operating cash flow without calling inventory the sole or primary cause of the entire decline. Neither used business context beyond facts already in p0487. Context benefit remains unverified in this one-passage, one-pair experiment; no repeat runs or context-dependent question were evaluated.

### AI-099: Attribution prompt two-question test (2026-11-30)

- Expected: with the same p0487 passage, a contributor question states inventory as one contributor; an overall-change question includes the net earnings decline, inventory increase, and disclosed offsets.
- Observed: overall-change answer preserved the net earnings decline, inventory increase, and offsetting factors. The contributor answer still called inventory a primary driver of the year-over-year change, exceeding the question's narrower scope and the passage's multi-factor attribution. Partial pass.
- Evidence: two live structured-output calls using the same single p0487 passage and updated EVIDENCE_PROMPT. Usage was 763 tokens and 849 tokens. Single pair; no repeatability claim.

### AI-100: Evidence-status aggregation notebook review (2026-11-30)

- Expected: validate per-requirement review rows, aggregate only required requirements, and reject malformed inputs.
- Observed: Notebook 49 executes successfully. The sample aggregates to inv_cause=partial, inv_cash_flow=answered, inv_write_down=insufficient. Boundary checks cover unknown question IDs, duplicate requirement IDs, unknown statuses, supported status without evidence, and a question without required requirements.
- Evidence: executed all completed code cells offline from the saved notebook. Formal Graph integration and real LLM-generated requirement reviews remain unverified.

### AI-101: Inventory example status-aggregation replay (2026-11-30)

- Expected: apply the Notebook 49 deterministic aggregation to requirement reviews based on the prior SBUX inventory example.
- Observed: p0487-backed cause/cash-flow/category requirements and p0648-backed valuation-policy requirement were marked supported. Stocking strategy, current-period write-down/valuation movement, and inventory timing were marked missing. Aggregated outputs were cause=partial, cash flow=answered, write-down=insufficient, valuation policy=answered, valuation changes=insufficient, composition=partial.
- Evidence: offline replay of Notebook 49 aggregation functions with manually assigned statuses and previously reviewed passage IDs. This checks aggregation only. It does not re-evaluate whether the passages semantically support those statuses or call an LLM.

### AI-102: Attribution review input check (2026-11-30)

- Expected: build two unlabeled relationships with p0487 text and allow an empty citation list for an unestablished relationship.
- Observed: all saved code cells executed offline and the two review pairs contain only outcome and factor. Validator rejects the intended empty citation list: evidence_ids must be a nonempty list.
- No model was called. The prompt and validator still disagree on the no-support case if it was rejected.

### AI-103: Live attribution scope review (2026-11-30)

- Expected: distinguish inventory as one cash-flow contributor, coffee inventories as the primary inventory driver, and deliberate stocking as unsupported for p0487.
- Observed: one live structured call returned all three expected scopes, preserved the input pairs, cited p0487 for the first two, and returned an empty citation list for the third. Independent ID and pair checks passed. Usage: 819 tokens.
- The edited notebook validator now accepts an empty citation list for an unestablished relationship, but its known-evidence-ID loop is missing. The existing unknown-ID check requires restoring the loop. This run used a standalone runner reading Notebook 50, and did not exercise final answer generation.

### AI-104: Attribution handoff check (2026-11-30)

- Offline notebook checks passed for invalid scope, unknown citation ID, and empty citations on an unestablished relationship.
- A single live conclusion call used p0487 and the three previously reviewed scopes. The answer stated that operating cash flow declined partly because of the USD 451.2 million net inventory increase, that the increase was driven mainly by green and roasted coffee and elevated prices, and that the evidence does not establish deliberate stocking. Each point cited p0487. Usage: 620 tokens (401 input, 219 output).

### AI-105: Bad case organization (2026-11-30)

- Expected: group similar output-quality problems, document major RAG gaps and use Chinese for the case narrative.
- Observed: reorganized existing BC-01 through BC-16, retained existing identifiers and preventive labels, and added BC-17 through BC-20 for context, risk attribution, write-down evidence and status consistency. Content was condensed; detailed experiment outputs remain in the referenced notebooks and prior collaboration log.
- Evidence: UTF-8 file readback and case-ID checks. No model or API validation was run.

### AI-106: BC-16 grouped attribution prompt (2026-11-30)

- Expected: classify an individual factor in a jointly primary group as one_of_multiple_factors, and keep a primary driver associated with its own outcome.
- Observed: three independent p0487 reviews produced the expected two scopes. An additional end-to-end call also produced those scopes and a conclusion describing inventory as one contributor. All calls used the same p0487 case; other examples and production Graph integration remain unverified.
- Evidence: Notebook 50 review prompt updated, three live review calls (836, 840, 834 tokens) plus a review and answer call (840 and 539 tokens). The standalone validation did not save outputs to the notebook.

### AI-107: Financial number provenance requirement (2026-11-30)

- Expected: record the Project Developer requirement that all three financial fact types retain traceable sources.
- Observed: requirements.md now specifies source and verification metadata for structured, disclosed and derived facts, including both operating modes.
- Evidence: documentation update. Data models, source validation and end-to-end enforcement remain to be implemented and verified.

### AI-108: Traceable financial value foundation (2026-11-30)

- Expected: retain structured fact sources, register disclosed amounts as pending review, and calculate a traceable two-period change.
- Observed: offline synthetic checks passed for stable structured records, pending disclosed data, a calculated change with both input IDs, and rejection of reversed periods. The calculation deliberately supports only comparable annual flows.
- Evidence: direct Python calls using synthetic FinancialFact inputs. The source-selected label does not certify accounting correctness; the disclosed candidate has not been checked against its passage. The module is not yet connected to the Graph or final answer, and no number-claim verification is implemented.

### AI-109: Financial provenance RAG handoff (2026-11-30)

- Expected: pass imported facts with identifiers, sources and a deterministic cash-flow change to the answer generator, and retain these records in the result.
- Observed: the formal runner receives the context, returns the source records and marks numeric verification pending. Offline checks passed for two-period calculation and missing input; the existing suite passed 119 tests.
- Evidence: synthetic data and local tests; no live API. The model still returns free-text claims, and the new marker does not validate individual numbers. Disclosed figures cannot yet be verified or promoted into the answer. End-to-end numeric enforcement and Starbucks live demonstration remain unverified.

### AI-110: MVP comparison scope decision (2026-11-30)

- Expected: record the Project Developer decision to treat 10-K figures as already checked in the first version and defer detailed automated period, unit and accounting-meaning validation.
- Observed: roadmap records the decision, source preservation and intended comparison outcomes. This is a scope decision; the comparison flow is not yet implemented or verified.

### AI-111: Financial observation and filing comparison prototype (2026-11-30)

- Expected: compare the Python direction from the SBUX golden case against a real p0487 passage and two clearly synthetic opposite and absent examples, retaining passage ID and quote.
- Observed: one live run returned supports, possible_conflict and not_mentioned respectively. Three calls used 1,248 tokens total. Exact excerpt and passage ID were checked in Python.
- Evidence: scripts/compare_filing_demo.py and docs/financial-comparison-example.json. The original values came from the local golden case rather than a fresh SEC import. The model judges semantic agreement; one case is not evidence of reliability. This prototype is not connected to the Graph and does not verify accounting comparability.

### AI-112: Cash-flow observation and filing comparison (2026-11-30)

- Expected: the official RAG runner compares the Python-computed operating cash-flow direction against each retrieved passage, preserving the calculation ID, input fact IDs, passage ID and excerpt. Missing financial calculations should be unavailable.
- Observed: a structured model comparison is requested before answer generation and returned with pending human review. Offline synthetic checks covered support, missing calculation, rejection of an invented excerpt, and forwarding the result to the answer model. Existing suite passed 119 tests.
- Limitations: live Graph with this change, possible_conflict and not_mentioned model behavior in the integrated flow, and cross-company performance have not been verified. The comparison is currently limited to operating cash-flow direction. Model classification and final numeric claims remain pending review; ID and literal excerpt checks do not establish semantic correctness.

### AI-113: Attribution review in the formal RAG runner (2026-11-30)

- Expected: after retrieval, record each relevant factor, outcome, scope, source IDs, excerpt and reason; validate cited IDs and exact excerpts before sending the review to the answer model. Preserve uncertainty and require human review.
- Observed: offline synthetic checks passed for forwarding a joint-factor scope and rejecting unknown IDs, invented excerpts and unsupported relationships with citations. The existing suite passed 119 tests.
- Live runner: SBUX inventory cash-flow question retrieved p0487. The reviewer classified inventory as one of multiple factors and quoted the joint attribution. The answer described the inventory increase as contributing to the operating cash-flow decline. Usage: 12 embedding tokens, 813 attribution-review tokens, 1165 answer tokens.
- Limitations: this isolated runner call supplied no structured financial facts; financial comparison was unavailable and the numeric result remained pending review. The actual Graph with imported facts, unsupported/conflicting cases and cross-company stability remain unverified. ID and exact quote validation do not prove semantic support. Final free-text claims are not deterministically checked against reviewed scopes.

### AI-114: Claim and attribution review input (2026-11-30)

- Expected: validate claim attribution IDs and evidence links, then return each claim with the corresponding reviewed attribution records.
- Observed: synthetic single-attribution case passed. Unknown attribution IDs were rejected and editing returned nested evidence IDs did not mutate the input.
- Evidence: direct offline execution of the new Notebook 50 cell with its existing sample and synthetic invalid input. LLM semantic review and formal RAG integration remain unverified.

### AI-115: Claim scope consistency prototype (2026-11-30)

- Expected: compare each claim against its referenced attribution scope, distinguishing a one-factor claim from an unsupported sole-primary claim.
- Observed: one live model call returned consistent and inconsistent respectively, using 500 tokens. Python validates complete, distinct claim IDs and nonempty reasons.
- Evidence: Notebook 50 saved example; model execution used the same existing attribution. This does not verify the original scope or citation semantics and is not integrated with formal RAG. Only one pair of synthetic claims was tested.

### AI-116: Claim scope review integration (2026-11-30)

- Expected: assign stable per-run attribution IDs and independently review every generated claim against referenced attribution scopes, with failures exposed and uncertain or inconsistent claims marked for review.
- Observed: 119 existing tests passed. Offline synthetic checks flagged an overstated claim and rejected missing reviews and unknown IDs. In one live SBUX runner call, the reviewer classified the cash-flow claim as consistent with one_of_multiple_factors although it said one of the primary factors; conservative wording requires further review. Numeric verification remained pending.
- Evidence: live cached filing runner used 12 embedding, 846 attribution, 1201 answer and 589 claim-review tokens. Structured financial facts were not supplied. No full Graph or cross-company verification was performed. LLM classifications do not prove semantic accuracy.

### AI-117: Question-level evidence sufficiency integration (2026-11-30)

- Expected: pass each mandatory question's evidence guidance and answer criteria to RAG; assess coverage after retrieval; retain the resulting answer status and identified gap for answer generation.
- Observed: the formal runner now requests one whole-question assessment and Python maps supported, partial and missing to answered, partial and insufficient. Evidence IDs and required gaps are checked. Missing criteria or an assessment error are marked unavailable. All assessed results require human review.
- Evidence: offline synthetic checks covered the three status outcomes, unknown evidence IDs and absent criteria. The existing 119-test suite passed. No live model or actual 10-K end-to-end run was performed.
- Scope: question-bank evidence_requirements may list alternative sources rather than independent mandatory subrequirements, so they are passed as guidance and not combined as an AND checklist. The model evaluates the complete question as one unit; deterministic aggregation of individually reviewed subrequirements remains future work. Numeric verification remains pending.

### AI-118: Compound mandatory-question sufficiency evaluation (2026-11-30)

- Expected: complete direct evidence is supported, one answered component is partial, generic risk alone and unrelated text are missing.
- Observed: one live call per synthetic case returned supported, partial, partial and missing respectively. General liquidity risk was incorrectly treated as partial support without direct period-specific evidence.
- Evidence: formal runner question assessor, lc_financing question and four synthetic single-passage inputs. Usage was 496, 516, 498 and 479 tokens. These were direct assessor calls; no full Graph run or real filing validation was performed. BC-21 records the unresolved gap.

### AI-119: Full Starbucks Graph run (2026-11-30)

- Expected: import SBUX facts, plan mandatory questions, retrieve evidence per question, and return each question with citations and review statuses.
- Observed: execution reached multiple per-question retrieval, assessment and attribution calls but stopped inside answer_investigation. A structured attribution review exceeded its 900 output-token limit, raising LengthFinishReasonError. Completed per-question results were not returned by graph.invoke. The three inventory questions cannot be confirmed from this run.
- Evidence: docs/starbucks-graph-run-2026-11-30.log. At least 65,881 LLM tokens and 71 query embedding tokens are visible in the log; failed or otherwise unreported calls may add usage. No changes were made to the core flow during this run.
- Remaining: decide how to isolate per-question structured-output failures, retain successful results and validate end-to-end output. The financial numbers and evidence assessments still require review.

### AI-120: Isolate per-question model output limits (2026-11-30)

- Expected: a structured model response exceeding its output limit produces an error for that question, records the failing stage, and allows surrounding questions to complete.
- Observed: offline simulated success, attribution output-limit failure, success returned completed/error/completed in order. The failure included output_limit and attribution_review. Existing 119 tests passed.
- Evidence: direct synthetic execution of run_rag and answer_investigation, without API calls. Limits in financial comparison and answer generation have the same stage tagging, but a live rerun has not yet been performed. The question-level output does not retain intermediate evidence when that question fails. Other error classes are unchanged and may still interrupt execution.

### AI-121: Output-boundary case recorded (2026-11-30)

- Expected: document the output-limit failure and a reviewable boundary proposal.
- Observed: BC-22 records the known failure, offline isolation result, proposed three-item cap with explicit omissions and validation cases. The boundary has not been implemented or live-validated.

### AI-122: Attribution output boundary (2026-11-30)

- Expected: cap each attribution review at three items, expose omitted relevant topics and isolate malformed or length-limited responses per question.
- Observed: offline checks passed for zero and three items, rejection of four, omission notes and error isolation. The existing 119 tests passed. Three live single-pass reviews used 924, 737 and 550 tokens; both the real p0487 and a synthetic four-factor case reported an omitted factor. The empty-evidence example returned an unestablished relationship.
- Limitation: p0487 review labeled net earnings alone primary despite joint attribution, reopening BC-16. A cap does not guarantee a response fits 900 tokens, and no full Graph or cost comparison was run. Omission detection and semantic correctness remain model judgments requiring review.

### AI-123: Full Graph run after attribution boundary (2026-11-30)

- Expected: process all triggered mandatory questions, enforce the attribution boundary and preserve other question results when one question fails.
- Observed: the SBUX Graph returned with 22 imported facts, no missing facts, seven triggered signals, 19 questions and 17 per-question errors. Of the inventory questions, the management-explanation question produced an output; the inventory cash-flow and write-down questions failed validation. No output-limit failure was printed among the returned question errors. This is one live run and does not establish that future output cannot exceed the limit.
- Evidence: docs/starbucks-graph-bounded-run-2026-11-30.log. Logged calls show at least 166386 LLM tokens (including planner) and 320 embedding tokens; unreported failed calls may add usage. Causes included missing comparison rows, invalid exact excerpts, unknown passage IDs and a financial fact ID rejected as a passage citation.
- Remaining: 17 of 19 questions did not yield an answer, so the end-to-end output is not ready for demonstration. Preserve raw outputs and diagnose the validation contracts; do not claim the model findings or financial figures are verified. BC-16 attribution quality remains an evaluation case as requested.

### AI-124: Full Graph run analysis record (2026-11-30)

- Expected: record the bounded full-run outcomes, error categories, inventory questions, token usage and remaining evidence gaps.
- Observed: added a Chinese analysis document linked to the saved execution log. It records 19 questions, 17 errors and two answers, while distinguishing logged failures from their unverified causes.
- Evidence: counts and example outputs read from the saved run log. No code or model behavior was changed.

### AI-125: Resolve attribution sources by evidence ID (2026-11-30)

- Expected: attribution reviewer returns IDs and judgments while Python retrieves unmodified source records; reject unknown IDs.
- Observed: synthetic offline checks passed for source lookup, copy isolation and unknown-ID rejection. Existing 119 tests passed. One live isolated SBUX inventory write-down question returned insufficient evidence and completed without an attribution excerpt error. Usage was 15 embedding, 1359 question assessment, 1233 attribution review and 1756 answer tokens.
- Limitations: the live isolated call did not include structured financial facts, unlike the failed full Graph run. Seven-question improvement rate is unverified. The separate financial comparison still uses exact excerpts. Source ID validity does not establish semantic support.

### AI-126: Simplified MVP execution path (2026-11-30)

- Expected: with a question bank, retain triggered mandatory questions and answer from retrieved filings and Python financial context, including optional sourced company background. Keep experimental reviews available separately.
- Observed: the CLI skips supplemental question generation by default when a bank is supplied and turns off the additional model reviews unless --advanced-reviews is specified. Offline synthetic checks verified three inventory questions, a skipped supplement, and preservation of company context. The existing 119 tests passed.
- Evidence and limits: planner, Graph and CLI integration checked with fake dependencies. No live API or full end-to-end evaluation was run. Without a question bank the original LLM planner path remains. The question sufficiency status and semantic/numeric claim verification are not part of the simplified path, and figures remain pending review. The original advanced implementation remains available through the explicit flag.

### AI-127: S3 follow-up decision scaffold (2026-11-30)

- Expected: provide an English notebook for the Project Developer to implement the decision after an initial evidence assessment, using one follow-up query at most and two final explanation states.
- Observed: Notebook 51 contains synthetic inputs, validation and routing TODOs, and a verification cell. Notebook JSON was read back successfully. The Project Developer has not completed the functions; behavior, real model decisions and Graph integration remain unverified.
- Evidence: notebook structure check only. No model or API call was performed.

### AI-128: S3 follow-up routing verification (2026-11-30)

- Expected: route sufficient reviews to answer, partial reviews with a query to one follow-up, and partial reviews without a query to answer with a gap; reject invalid status and missing gap.
- Observed: all Notebook 51 code cells executed offline and the three routes and two boundary checks passed.
- Evidence and limitations: synthetic inputs only; the assessment model, search budget enforcement and production Graph integration remain unverified.

### AI-129: S3 first-round retrieval scaffold (2026-11-30)

- Expected: provide an English notebook for reusing the existing scope, ranking and deduplication functions to retrieve at most 15 first-round passages.
- Observed: Notebook 52 contains a retrieval function TODO, synthetic verification and an optional guarded embedding call using a predefined question and local filing cache. Notebook structure was read successfully.
- Limitations: the Project Developer has not implemented the function; behavior and the real filing output remain unverified. No API request was made.

### AI-130: S3 first-round retrieval review (2026-11-30)

- Expected: filter filing scope, rank all eligible passages, deduplicate to at most 15 and retain duplicate records without changing inputs.
- Observed: the Project Developer implemented the function. Synthetic notebook checks passed, and a company with no eligible passages raised ValueError.
- Evidence and limits: offline execution of Notebook 52 cells and a synthetic boundary case. The saved real-filing cell was disabled; real embeddings and Graph integration remain unverified.

### AI-131: S3 first-round saved output review (2026-11-30)

- Expected: the real filing retrieval returns at most 15 deduplicated passages, retaining passage IDs and source URLs.
- Actual: Notebook 52 saved output shows 15 passages and 12 embedding tokens; p0487 appears at rank 3. No notebook error output was saved.
- Evidence: notebooks/agent_development/52_s3_first_round_retrieval.ipynb, real-retrieval cell (execution 5).
- Remaining gap: retrieval ranking alone does not establish that a passage answers the question; evidence selection and answer sufficiency have not been verified by this check.

### AI-132: S3 question bank restructuring (2026-12-01)

- Expected: 13 signals with five focused draft questions each; preserve existing mandatory flags where IDs remain.
- Actual: 65 questions; 24 new IDs; 1 removed IDs: ['inv_valuation_policy']; 28 retained mandatory flags.
- Evidence: docs/investigation-directions.json and docs/investigation-directions.zh-TW.md, version 4.
- Remaining gap: reviewer approval, industry applicability, full semantic review, retrieval cost, historical question mapping and new supplemental coverage are not yet validated. Splits of mandatory compound questions do not automatically make new questions mandatory.

### AI-133: Question bank validation (2026-12-01)

- Expected: 13 signals, five unique questions per signal, and the existing mandatory-planner tests pass.
- Actual: 65 unique draft IDs across 13 signals, with at least two mandatory flags per signal; four mandatory-question tests passed.
- Evidence: JSON structural assertions and `python -m pytest tests/test_mandatory_questions.py -p no:cacheprovider -q`.
- Remaining gap: these checks do not establish accounting accuracy, question suitability, semantic uniqueness, coverage of split mandatory topics, or real retrieval quality.

### AI-134: Repository development instructions (2026-12-01)

- Expected: update AGENTS.md using the Project Developer's guidance while preserving existing acceptance-log requirements and strategy independence.
- Actual: updated the repository instructions and retained the original logging requirements; no source code or strategy implementation changed.
- Evidence: AGENTS.md and verification of its indexed paths.
- Remaining gap: future adherence to the instructions is not established by this documentation change.

### AI-135: S1 development report revision (2026-12-01)

- Expected: rewrite the cross-stage report around S1 problems, attempted solutions and observed limitations, and list S2 research issues separately.
- Actual: the report was revised using the existing S1 records; the original cross-stage report was preserved before replacement.
- Evidence: docs/RAG_Investigation_development_summary.md and docs/S1-early-development/RAG-development-summary-before-s1-rewrite.md.
- Remaining gap: this is a synthesis of recorded experiments, not a new experiment or proof that all original outputs were saved or results generalize.

### AI-136: S2 development report (2026-12-01)

- Expected: create a Chinese report summarizing S2 problems, improvements, actual results and unresolved gaps without replacing original experiment records.
- Actual: added the S2 report with links to existing notebooks, bad cases and saved Graph runs; the original log remains intact.
- Evidence: docs/S2-multi-stage-rag/S2-development-report.zh-TW.md.
- Remaining gap: report synthesis does not reproduce experiments, establish semantic correctness or confirm that every historical raw output is preserved.

### AI-137: Separate S2 attribution experiments from the formal RAG path (2026-12-01)

- Expected: retain an independently selectable S2 attribution and claim-scope review path, while the formal runner no longer calls or accepts those two review hooks. Preserve financial comparison and question sufficiency under the formal advanced flag.
- Actual: AI saved the original S2 evidence, Graph and runner under the experiment path; removed attribution and claim-scope execution from the formal evidence and runner; kept the other advanced callbacks and documented the flag change. The Project Developer authorized direct implementation.
- Evidence: 119 existing tests and three new isolation tests passed offline in a staging copy; synthetic tests exercised both review callbacks, result retention, formal isolation and Graph handler selection. See tests/test_s2_isolation.py and docs/S2-multi-stage-rag/attribution-experiment.zh-TW.md.
- Remaining gap: no live API or end-to-end real-filing run; the S2 snapshot shares nodes, planner, financial modules and dependencies. Prompt compliance and semantic/numeric accuracy remain pending human review. The formal --advanced-reviews flag no longer enables attribution or claim-scope review.

### AI-138: Installed S2 isolation verification (2026-12-01)

- Expected: installed repository retains S2 experiment entry, formal review isolation and passing tests.
- Actual: all 122 tests passed offline after installation; S2 experiment --help succeeded; formal evidence module and runner contain no attribution or claim-scope review hook names.
- Evidence: .venv Python pytest -p no:cacheprovider -q, experiment --help and source search.
- Remaining gap: no model, real filing or full live Graph call was performed; shared dependencies remain subject to future changes.

### AI-139: Shared-question bank initial design draft (2026-12-01)

- Expected: create a separate draft with centrally defined question IDs, mappings for the existing 13 signals, and distinction between direct and conditionally considered questions without changing the formal planner.
- Actual: AI drafted 17 shared questions and 13 signal mappings; references and exact signal names passed local structural checks. Low interest coverage has no drafted direct narrative question; triggers, applicability and historical question coverage remain pending review. The Project Developer directed the design and requested the draft.
- Evidence: docs/S3-simplified-mvp/question-bank-s3-draft.json and question-bank-s3-draft.zh-TW.md. Existing bank and production code were not changed.
- Remaining gap: no semantic, accounting, industry or real-case validation; no approval of mandatory scope, automatic conditional activation, complete legacy ID mapping or integration.

### AI-140: Inventory signal question mapping review (2026-12-01)

- Expected: record the Project Developer's confirmation of two direct and two conditional inventory signal question associations, without approving other signals or activating conditional questions.
- Actual: inventory mapping marked confirmed pending implementation; other mappings and question definitions remain draft. Chinese review note added.
- Evidence: docs/S3-simplified-mvp/question-bank-s3-draft.json and question-bank-s3-draft.zh-TW.md.
- Remaining gap: conditional activation, evidence interpretation, retrieval quality, other signals and production integration are unverified.

### AI-141: Shared-question selection prototype scaffold (2026-12-01)

- Expected: record the approved same-company, same-period ID-based question reuse rule and prepare an English notebook for Project Developer implementation.
- Actual: AI created Notebook 53 with sample data, an unfinished selection function, acceptance checks and reference reflection; existing Planner was inspected and rejects duplicate mandatory IDs rather than merging them. The Project Developer approved the proposed selection approach.
- Evidence: notebooks/agent_development/53_s3_shared_question_selection.ipynb and src/financial_analysis_agent/agent/planner.py.
- Remaining gap: implementation, boundary checks and production integration are not completed or verified; receivables mapping is an unapproved example, and conditional activation is excluded.

### AI-142: Shared-question selection review (2026-12-01)

- Expected: select direct questions for triggered signals, merge shared IDs without losing signal links, reject missing references, and preserve inputs.
- Actual: Project Developer implemented Notebook 53; saved cells replayed offline and all assertions passed. Additional empty list, duplicate signal and unavailable signal checks passed. AI converted three comments to English to follow notebook language preference.
- Evidence: notebooks/agent_development/53_s3_shared_question_selection.ipynb and offline replay.
- Remaining gap: only synthetic single-company-period inputs were checked; conditional activation, real question-bank mapping, reporting of unavailable signals and production integration remain unverified.

### AI-143: Unavailable signal notebook review (2026-12-01)

- Expected: return unavailable signal data with signal_id and missing keys, and pass the saved assertions.
- Actual: Project Developer's function finds the unavailable signal and its missing data but returns the key name instead of signal_id; the saved expected-output assertion fails. The empty-input assertion has not run after that failure.
- Evidence: notebooks/agent_development/53_s3_shared_question_selection.ipynb, saved execution cells and AssertionError.
- Remaining gap: key naming must be corrected and all assertions rerun; integration and real data remain unverified.

### AI-144: Unavailable signal fix verified (2026-12-01)

- Expected: retain unavailable signal IDs and missing data, including empty inputs.
- Actual: Project Developer changed the output key to signal_id; saved assertions and an additional two-signal synthetic case passed offline.
- Evidence: notebooks/agent_development/53_s3_shared_question_selection.ipynb and offline replay.
- Remaining gap: real screening integration and combined question-selection output remain unverified.

### AI-145: Combine direct questions and unavailable signals (2026-12-01)

- Expected: return selected direct questions and unavailable signal gaps together while excluding conditional questions and preserving source inputs.
- Actual: AI added a notebook wrapper using the Project Developer's existing two functions; an offline synthetic replay passed existing assertions, mixed-status, empty-input, conditional-exclusion and missing-list isolation checks.
- Evidence: notebooks/agent_development/53_s3_shared_question_selection.ipynb, combined selection section and offline replay.
- Remaining gap: real question-bank input, conditional activation, cross-company scoping and formal Planner integration are not validated. The new notebook cell has not been executed in the user's notebook session.

### AI-146: Load real draft question bank in prototype (2026-12-01)

- Expected: load the S3 draft JSON, use the Project Developer-confirmed inventory mapping and return its two direct questions without activating conditional ones.
- Actual: AI added an offline notebook cell and replayed the notebook against the local draft; it returned Q_INV_001 and Q_REV_001, with no unavailable signals.
- Evidence: notebooks/agent_development/53_s3_shared_question_selection.ipynb and docs/S3-simplified-mvp/question-bank-s3-draft.json.
- Remaining gap: individual question definitions and other mappings remain draft; conditional selection, real financial screening, retrieval and production integration were not tested. The new cell has not been executed in the Project Developer's session.

### AI-147: Signal mapping review gate prototype (2026-12-01)

- Expected: reject triggered signals with unknown or unconfirmed question mappings, accept the confirmed inventory mapping, and retain data gaps for unavailable signals even if their mapping is draft.
- Actual: AI added an offline notebook wrapper and replayed saved cells; all three cases passed using the local draft bank.
- Evidence: notebooks/agent_development/53_s3_shared_question_selection.ipynb; offline replay of the draft and confirmed mappings.
- Remaining gap: this validates mapping status only; individual question wording and the global bank remain draft. No production integration, real screening or retrieval was tested. The new notebook cell has not been run in the Project Developer's session.

### AI-148: Receivables mapping confirmation and shared-question check (2026-12-01)

- Expected: record the Project Developer's confirmation of receivables and revenue direct questions, then merge the shared revenue question for two confirmed signal mappings.
- Actual: mapping marked confirmed pending implementation; AI added a notebook example. Offline staged execution returned three unique questions, with Q_REV_001 linked to both inventory and receivables. The draft-rejection example now uses an unconfirmed operating-margin mapping.
- Evidence: docs/S3-simplified-mvp/question-bank-s3-draft.json, Chinese review note and notebooks/agent_development/53_s3_shared_question_selection.ipynb.
- Remaining gap: confirmed mappings do not approve the whole bank; real screening, filing search, cross-period scoping and production integration remain unverified. The new cell has not been run in the Project Developer's notebook session.

- Post-install check: all Notebook 53 code cells replayed offline using the updated local draft bank; confirmed/draft mapping and three-question shared-ID assertions passed. No model or filing retrieval was called.

### AI-149: Conditional-question proposal simulation (2026-12-01)

- Expected: demonstrate candidate proposals using synthetic source passages and hand-authored model stand-ins; reject unknown candidate IDs, unknown evidence IDs and proposals without evidence.
- Actual: AI created Notebook 54 and executed its cells offline; the supported and no-support examples behaved as expected and invalid references were rejected. A deliberately unrelated but valid evidence ID passed structural validation, demonstrating the semantic limitation.
- Evidence: notebooks/agent_development/54_s3_conditional_proposal_simulation.ipynb, offline synthetic replay. Project Developer requested AI-run simulation.
- Remaining gap: no LLM, actual filing, retrieval, real source verification or production integration was performed; syntactically valid IDs do not establish semantic support. Notebook output cells have not been run in the Project Developer's session.

### AI-150: Real cached filing passage manual handoff example (2026-12-01)

- Expected: demonstrate a traceable conditional-question proposal using an existing real filing paragraph without a model or new retrieval call.
- Actual: AI manually selected SBUX FY2025 p0487 from the local cache and manually proposed Q_OCF_002; the prototype accepted the known IDs and retained the cited filing source and pending-human-review status.
- Evidence: notebooks/agent_development/54_s3_conditional_proposal_simulation.ipynb and the local sbux_2025_embeddings.npz cache; offline replay.
- Remaining gap: the paragraph and proposal were handpicked; this is not an independent model decision, a retrieval test or a semantic validation. No API or live filing request was made, and the new cell was not executed in the Project Developer's session.

### AI-151: Conditional-question model trial on retrieved Starbucks passages (2026-12-01)

- Expected: retrieve up to 15 passages using the confirmed direct inventory question, then let the model evaluate both draft conditional questions without specifying a target passage or answer.
- Actual: AI ran one live embedding request and one structured model call. Q_OCF_002 was proposed citing p0487 (retrieval rank 4); Q_INV_002 was not proposed and cited p0648 and p0192. Query embedding used 13 tokens; model used 2324 input and 152 output tokens.
- Evidence: docs/S3-simplified-mvp/experiments/conditional-candidate-2026-12-01/ including full candidates, source records, input, model output and usage.
- Remaining gap: the proposed candidate directions were supplied by the draft bank, not independently discovered; p0192 is a truncated risk passage. The inventory write-down activation guidance references a concern while the model reason references recognized charges; this distinction and completeness remain unresolved. One company, one query and one run do not establish reliability. No second retrieval or full S3 Graph was executed.

### AI-152: Record S3 conditional-criteria discrepancy (2026-12-01)

- Expected: preserve the observed mismatch between inventory write-down activation guidance and the model's stated reason without claiming an unproven missed decision.
- Actual: AI recorded S3 BC-24 as pending confirmation, linked the experiment and cross-referenced existing BC-17 for truncated context. The Project Developer authorized direct recording of future relevant bad cases.
- Evidence: docs/S3-simplified-mvp/bad-cases/bad-cases.zh-TW.md and saved conditional-candidate experiment.
- Remaining gap: contextual source review, interpretation of the concern criterion and a reproducible evaluation are pending; no correction or live retest was performed.

### AI-153: S3 question-selection decision and bad-case writing style (2026-12-01)

- Expected: record the S3 question-selection direction confirmed by the Project Developer, rewrite BC-24 in plain language, and have later bad cases follow the same style.
- Actual: AI added a plain-language requirement to AGENTS.md and updated BC-24. It recorded the design decision that Python selects questions from confirmed signal mappings and that the LLM activation judgement for this item is dropped, keeping the original experiment and the evidence limits still to be confirmed.
- Evidence: AGENTS.md, docs/S3-simplified-mvp/bad-cases/bad-cases.zh-TW.md and the linked experiment record.
- Remaining gap: a design and documentation update only. The formal flow was not changed and the new strategy was not verified, so model evidence understanding, the write-down question and passage context cannot be claimed as fixed.

### AI-154: Working-capital screening to shared-question prototype (2026-12-01)

- Expected: use the existing screening function on synthetic financial facts, merge shared questions for two confirmed triggered signals, and retain missing-data gaps without selecting questions for unavailable signals.
- Actual: AI added a Notebook 53 example and executed all cells offline in a staged copy. Both synthetic signals triggered, the revenue question was shared once, and the missing current receivables fact was retained as an unavailable signal.
- Evidence: notebooks/agent_development/53_s3_shared_question_selection.ipynb, synthetic screening integration section.
- Remaining gap: no real SEC ingestion, full 13-signal screening, retrieval, LLM or formal Planner integration was tested. The new cell has not been executed in the Project Developer's notebook session; question definitions remain draft.

### AI-155: Remaining 11 signal-to-question mappings confirmed (2026-12-01)

- Expected: update the 13 signal mappings as confirmed by the Project Developer. Revenue–profit divergence selects only the profit questions that actually declined; low interest coverage first shows the Python value.
- Actual: AI recorded all mappings as confirmed. The selection and value output for those two rules were not yet implemented, so the notebook prototype stops explicitly when either triggers, rather than selecting wrongly or treating an empty question list as done. Other signals select questions from the confirmed mappings.
- Evidence: docs/S3-simplified-mvp/question-bank-s3-draft.json, the Chinese notes and Notebook 53; all notebook code ran offline in a staged copy and the relevant assertions passed.
- Remaining gap: the two rules were pending; question wording, data accuracy, real SEC data and formal Planner integration were not verified. LLM activation of conditional questions was not adopted; earlier candidate data remains as a historical draft.
- Post-install verification: all 13 mappings are marked confirmed; all Notebook 53 code cells passed offline with the live draft bank, including the pending-rule safeguards. No API was called.

### AI-156: Signal-specific S3 selection notebook scaffold (2026-12-01)

- Expected: prepare an English notebook for the Project Developer to implement profit-divergence question selection and a traceable low-interest-coverage observation using existing screening and calculation tools.
- Actual: AI created Notebook 55 with two unfinished functions, synthetic scenarios, expected outputs and reference reflection. Its setup and three triggered divergence scenarios passed offline; no implementation assertions were run.
- Evidence: notebooks/agent_development/55_s3_signal_specific_rules.ipynb; offline synthetic setup replay.
- Remaining gap: both functions, failure boundaries, combined-selection integration, true financial facts and formal Graph remain unimplemented or unverified. No model or external data call was performed.

### AI-157: Signal-specific rule notebook review (2026-12-01)

- Expected: select revenue plus only declining profit measures; calculate low-interest coverage using current-year sources and preserve provenance.
- Actual: Project Developer completed both Notebook 55 functions. Offline replay passed three divergence cases and the 2.0 coverage example; missing, duplicate and non-triggered source cases were rejected, and source-copy isolation passed.
- Evidence: notebooks/agent_development/55_s3_signal_specific_rules.ipynb and offline synthetic boundary checks.
- Remaining gap: prototype assumes trusted existing screening output, has not been connected to shared selection or the formal Planner, and was not tested on real filings or all malformed numeric inputs.

### AI-158: Special-signal handoff scaffold (2026-12-01)

- Expected: prepare one consistent handoff for additional question IDs or traceable financial observations, reusing the Project Developer's two completed functions.
- Actual: AI added an English TODO and acceptance checks to Notebook 55; example syntax was checked offline. No handoff implementation was written or executed.
- Evidence: notebooks/agent_development/55_s3_signal_specific_rules.ipynb, section 3.
- Remaining gap: Project Developer implementation, tests, shared-selection merging, real data and production integration remain unverified.

### AI-159: Special-signal handoff review (2026-12-01)

- Expected: reuse existing functions to return selected question IDs for revenue-profit divergence and a financial observation for low interest coverage, rejecting unsupported and unavailable signals.
- Actual: Project Developer completed the wrapper; all Notebook 55 cells replayed offline, and unavailable-state checks for both signal types passed.
- Evidence: notebooks/agent_development/55_s3_signal_specific_rules.ipynb and offline synthetic replay.
- Remaining gap: handoff is not connected to the shared-selection workflow or production Planner; no real financial data, model or filing retrieval was tested.

### AI-160: S3 unified question-selection experiment (2026-12-01)

- Expected: combine notebook-tested direct selection and special-signal handoff for one scoped screening report, without changing production Planner or activating conditional questions.
- Actual: AI organized the Project Developer's Notebook 53 and 55 functions into an S3-only experimental module and added a controller. Seven offline synthetic tests passed in staging for shared questions, three divergence patterns, low coverage, missing data and selected invalid inputs.
- Evidence: src/financial_analysis_agent/agent/experiments/s3_question_selection.py, tests/test_s3_question_selection.py and docs/S3-simplified-mvp/selection-prototype.zh-TW.md.
- Remaining gap: real SEC data, real retrieval, malformed numeric inputs, all 13 signals in an integrated case and production Planner integration remain unverified. The bank wording is draft; source scope checks do not certify accounting correctness.

- Post-install check: all 129 repository tests passed offline, including seven new S3 selection cases. No model or external data call was made.

### AI-161: Starbucks saved facts to S3 question-selection replay (2026-12-01)

- Expected: screen 13 signals from saved traceable SBUX financial facts, select and deduplicate direct questions, and retain an unavailable signal when a fact is deliberately removed.
- Actual: AI replayed 22 saved 2024/2025 facts offline: seven signals triggered, six did not, and 11 unique questions were selected; the revenue question retained two signal links. Both profit measures declined and their questions were selected. Low interest coverage did not trigger. Removing 2025 inventory as a synthetic variation produced one unavailable signal and preserved the missing fact.
- Evidence: docs/S3-simplified-mvp/experiments/sbux-screen-selection-2026-12-01/ contains source input, results, scripts, draft bank and selection module snapshots.
- Remaining gap: source facts came from a previous saved log and were not independently rechecked against SEC; no live SEC, LLM, retrieval, true low-coverage triggered case, production Graph or cross-company verification was performed. The removed fact is simulated, not an actual missing SEC fact.

### AI-162: Starbucks question-selection report by signal (2026-12-01)

- Expected: organize the questions selected by each of the seven triggered signals, keeping shared-question links.
- Actual: AI updated the Chinese run report from the saved screening and selection JSON, checking the seven signals and 11 unique Question IDs.
- Evidence: docs/S3-simplified-mvp/experiments/sbux-screen-selection-2026-12-01/README.zh-TW.md and the result JSON in the same folder.
- Remaining gap: existing results only; no filing retrieval or answer verification. The Chinese text is a translation of question meaning.

### AI-163: Question bank size and selection counts (2026-12-01)

- Expected: state the bank size, the number of signal–question links and the de-duplicated result in the run report.
- Actual: AI checked 17 questions, 13 links and 11 questions after de-duplication against the saved bank snapshot and result JSON, and added them to the Chinese report.
- Evidence: README, question-bank-snapshot.json and s3_real_screening_trial_result.json under docs/S3-simplified-mvp/experiments/sbux-screen-selection-2026-12-01/.
- Remaining gap: organization of existing data; selection, retrieval and answers were not retested.

### AI-164: S3 Q_INV_001 single-question RAG experiment (2026-12-01)

- Expected: using the specified Starbucks 2025 10-K and existing Python period-end inventory and growth values, retrieve up to 15 passages, classify and select evidence, search at most once more if evidence is insufficient, and produce a traceable answer that does not over-infer.
- Actual: AI built and ran the English Notebook 56. The first round returned 15 passages; the model initially classified only 4 and selected an unrelated passage, which the program blocked; the rest were classified in three batches and evidence was reselected. The first answer cited a background passage and was blocked. One follow-up returned 5 passages; the same p0487 moved from background to direct evidence, and the final answer passed structural checks. AI's preliminary review judged that extending a cash-flow adjustment into a cause of the period-end balance should not be adopted directly; Project Developer review was pending. A single negative control with only policy background kept the gap.
- Usage: two embedding calls, 55 tokens; 9 LLM calls with 9,230 input and 1,518 output tokens, including reclassification, reselection, answering and the negative control.
- Evidence: Notebook 56; complete inputs, sources, raw outputs, usage, program checks and AI's preliminary review under docs/S3-simplified-mvp/experiments/q_inv_001_20261201T080722Z_e2efb1/. S3 BC-25 and BC-26 record the problems.
- Remaining gap: one question, one company. The full 10-K and source values had not been rechecked by the Project Developer, so it cannot be determined whether the company did not disclose, retrieval missed it, or the model misjudged. Classification meaning, the final answer and financial figures were not human-verified; the formal Graph and question bank were unchanged.
- Post-apply check: Notebook 56 reruns offline with API calls disabled by default; saved results confirm 15 first-round passages, one follow-up and 3 final passages. This verifies files and flow only, not model semantics.

### AI-165: Q_INV_001 direct-evidence retest (2026-12-01)

- Expected: reuse the saved top 15 without a new search; the model selects only evidence that directly explains the change in the period-end inventory balance, otherwise keeps the gap.
- Actual: AI made one gpt-5.4-mini call; the model selected no direct evidence and did not select p0487; the program returned insufficient and made no answer call. 2,207 input and 92 output tokens (2,299 total); no new embedding calls.
- Evidence: Notebook 57 and the input, raw response and usage under docs/S3-simplified-mvp/experiments/qinv_direct_retest_20261201T082852Z_5bf15c/.
- Remaining gap: one run on one set of passages; the full 10-K was not rechecked and cross-case stability not verified. This does not prove there is no other disclosure or that BC-25 and BC-26 are fully resolved. The formal Graph and question bank were unchanged.

### AI-166: Offline context scan for the inventory question (2026-12-01)

- Expected: independently scan the existing filing cache for passages on the inventory change that could support later human review, without changing the top-15 retest result.
- Actual: AI used a simple keyword filter over the 1,094 in-scope cached passages and found 6 candidates, including p0487 and p0648. No model was called.
- Evidence: offline-context-scan.json and the report in docs/S3-simplified-mvp/experiments/qinv_direct_retest_20261201T082852Z_5bf15c/.
- Remaining gap: keywords may miss tables, synonyms and split context; the full original 10-K was not checked manually, so neither non-disclosure nor a retrieval miss can be concluded.

### AI-167: Q_INV_001 independent Golden Case rerun (2026-12-01)

- Expected: separate cash-flow inventory movement from period-end balance causation and search once more only if needed.
- Actual: AI checked the SEC filing before running the model. Top 15 included p0487 at rank 4. The model selected it as direct, skipped follow-up, and made a balance-sheet cause claim despite acknowledging the evidence gap. Golden Case failed; BC-26 reproduced.
- Evidence: docs/S3-simplified-mvp/experiments/qinv-golden-2026-12-01/ contains the reference, ranked passages and live outputs. Embedding 13 tokens; LLM 2,632 input and 174 output.
- Remaining gap: one company and question; this run did not exercise follow-up because of the incorrect initial selection.

### AI-168: Q_INV_001 source scope and answer consistency (2026-12-01)

- Expected: classify the verified cash-flow passage as context and suppress unsupported causal claims.
- Actual: AI updated Notebook 57 and replayed the saved Top 15. The model still proposed p0487 as direct; the Python source-scope rule excluded it. Final result insufficient, with no cause claims. One LLM call: 2,406 input and 68 output tokens; no embedding calls.
- Evidence: docs/S3-simplified-mvp/experiments/qinv-scope-fix-2026-12-01/.
- Remaining gap: the guard covers the explicitly reviewed passage. Model classification alone still failed BC-26.

### AI-169: S3 relevance classification replay (2026-12-01)

- Expected: classify every cached candidate and keep accounting scope distinct from causation.
- Actual: AI updated Notebook 57. All 15 IDs were returned in one call; p0487 was highly relevant with a cash-flow limitation. Python rendered sourced balances, reviewed disclosure and the open cause separately.
- Evidence: docs/S3-simplified-mvp/experiments/qinv-relevance-2026-12-01/. Same Top 15 comparison: prior 2,406 input / 68 output; now 2,345 input / 903 output.
- Remaining gap: single case; verified source scope and answer rendering are specific to this experiment.

- Answer output follow-up: joined relevance, reason and limitation from the saved classification by evidence ID. Offline replay verified field equality and preserved the unresolved cause. No API call.

- Documentation follow-up: consolidated BC-25 and BC-26 into case histories, retaining links to the initial failure, Golden Case, scope guard and relevance replay. Case-level retest passed; broader regression remains pending. BC-24 was retained.

- BC-25 was removed from the S3 bad-case list. It was an execution problem (classification output missing passages, and format checks) and belongs in the development log. Its number is kept for traceability.

### AI-170: Q_INV_001 offline relevance regression (2026-12-01)

- Expected: retain scoped cash-flow evidence, treat policy and reserves as context, and render a synthetic explicit ending-balance explanation with a citation.
- Actual: p0487 preserved all citation fields and the open cause. Saved p0648 was rated highly relevant, above the expected context. The answer cell could not render either p0648-only or synthetic direct evidence because it requires p0487.
- Evidence: docs/S3-simplified-mvp/experiments/qinv-relevance-regression-2026-12-01.json. Zero new API calls.
- Remaining gap: shared answer rendering and classification boundary need work before running Q_REV_001 through the same flow.

### AI-171: Dynamic evidence handoff regression (2026-12-01)

- Expected: render selected passages by ID with original text, source, relevance, reason, limitation and open questions. Verify the boundary between policy and current-period information.
- Actual: AI updated Notebook 57 and ran one classification call on saved candidates, followed by three offline answer replays. Cash-flow and synthetic explicit-cause cases passed. Policy-only rendering succeeded, but the model rated p0648 highly relevant rather than expected context. The raw classification was preserved.
- Evidence: docs/S3-simplified-mvp/experiments/qinv-handoff-2026-12-01/05_regression.json and 04_usage.json.
- Remaining gap: model ranking of period-specific reserve balances for a total inventory cause question. Q_REV_001 was held at the requested regression gate.

- Recorded BC-27 for the p0648 relevance boundary: dated reserve amounts were rated highly relevant to total inventory causation. The answer preserved the gap. Classification remains open.

### AI-172: Topic-first classification prompt (2026-12-01)

- Expected: p0648 context, p0487 highly relevant with cash-flow limitation.
- Actual: applied the Project Developer prompt in Notebook 57. One fixed Top 15 replay met both expectations. Usage 2,527 input, 811 output, 3,338 total.
- Evidence: docs/S3-simplified-mvp/experiments/qinv-topic-first-2026-12-01/.
- Remaining gap: cross-question classification and stability remain unverified.

### AI-173: BC-27 same passages, three questions (2026-12-01)

- Expected: relevance changes with the question about ending balance, reserve balances or operating cash flow.
- Actual: all six classifications matched expectations across three calls on two saved passages. Total 3,025 tokens.
- Evidence: docs/S3-simplified-mvp/experiments/qinv-same-passages-three-questions-2026-12-01/comparison.json.
- Remaining gap: broader companies and retrieval pools remain unverified.

### AI-174: Q_REV_001 cross-question replay (2026-12-01)

- Expected: retrieve and classify the revenue question, preserving consolidated versus segment scope.
- Actual: 15 passages classified, five rendered, and citation metadata verified. SEC MD&A confirms p0407 as the consolidated explanation; p0437 is international segment detail. Raw output retains the review gap, and a separate source review records the verified explanation.
- Usage: 12 embedding tokens, 1,886 LLM input and 945 output tokens.
- Evidence: docs/S3-simplified-mvp/experiments/qrev-cross-question-2026-12-01/.
- Remaining gap: one additional question at the same company; no autonomous semantic verification established.
- Follow-up: added the previous prompt comparison and three-question replay to the Q_REV_001 report, and verified source links against saved artifacts.

### AI-175: S3 experiment file organization (2026-12-01)

- Added an index to the S3 experiments, kept referenced files, and archived 29 intermediate artifacts with a manifest.

### AI-176: Q_REV_001 reviewed answer replay (2026-12-01)

- Expected: a consolidated explanation with reviewed evidence, and an explicit gap when only segment evidence is present.
- Actual: both cases passed offline, including citation metadata equality. The explanation came from the saved source review. No API calls or Graph changes.
- Evidence: qrev-cross-question-2026-12-01/10_reviewed_answer_replay.json.
- Follow-up: reordered the S3 experiment report chronologically (prompt comparison, fixed-passage question changes, revenue cross-question test, reviewed answer replay) and verified section order and local links.

### AI-177: S3 two-question batch, offline and live (2026-12-01)

- Offline replay: both answers matched saved artifacts through the shared answer builder. Q_INV_001 kept its open cause, Q_REV_001 kept its reviewed consolidated explanation, and citations stayed scoped to their questions. Zero API calls. Saved under experiments/s3-two-question-replay-2026-12-01/.
- Live batch: both queries returned 15 classifications; the inventory gap and the previously reviewed consolidated revenue explanation were retained. Reusing a review required a matching source URL and exact passage text. Evidence and usage: experiments/s3-two-question-live-2026-12-01/batch-result.json.
- Both results were added to the chronological Chinese experiment report; source links and token totals were verified.

### AI-178: S3 batch error isolation and trigger-driven selection (2026-12-01)

- Error isolation: the updated batch loop recorded a simulated classification timeout on inventory while revenue completed, and rejected an incomplete revenue classification while keeping the completed inventory gap. Saved under experiments/s3-batch-error-isolation-2026-12-01/. Zero live API calls.
- Selected-question batch: replayed two questions from the saved screening-derived selection. Revenue kept two source signals and ran once; inventory kept its gap. An offline duplicate/error check passed. Evidence: experiments/s3-triggered-selection-replay/. Zero API calls.
- Both were added to sections 7 and 8 of the Chinese experiment report; links and saved statuses were verified.
- Live trigger-selected batch on the saved Starbucks selection passed: both 15-candidate classifications passed, revenue ran once with two signal links, and inventory kept its gap. 25 embedding and 6,195 LLM tokens. See experiments/s3-triggered-selection-live/.

### AI-179: S3 facts-to-answer pilot (2026-12-01)

- Passed from saved facts through fresh screening, selection and live two-question RAG. A missing-inventory variant passed the offline selection gate.
- The first attempt failed before any API call because of a missing save binding, which was corrected before the successful run. Usage: 25 embedding and 6,185 LLM tokens. Evidence: experiments/s3-facts-to-answer/.

### AI-180: Four-question live replay and BC-28 (2026-12-01)

- Four-question live replay: provenance and all classifications completed. The consolidated operating margin evidence matched SEC MD&A. The debt answer kept a gap; the selected passages did not cover actual issuance or repayment. 52 embedding and 12,597 LLM tokens. Evidence: experiments/s3-four-question-live/.
- Recorded S3 BC-28: Q_DEBT_001 missed the issuance and repayment lines in the top 15. A cache scan did not find matching labels or amounts; whether extraction or segmentation caused it was not verified. Linked the saved retrieval and source review.

### AI-181: BC-28 HTML table rows and answer replay (2026-12-01)

- AI added conservative HTML table-row extraction to Notebook 17. SEC source validation matched six displayed issuance/repayment values and rejected a swapped period. 41 chunks were added and 81 tables remain pending; the original cache was reused and a separate cache written. Q_DEBT_001 repayment ranked 4 and issuance 5; 3,304 corpus plus 14 query embedding tokens. No LLM answer was tested. See experiments/bc28-html-tables/.
- Answer replay: both verified table rows were selected and cited. Python preserved a USD 7.9m unreconciled difference between the carrying-amount change and net cash flows. One classification call used 2,734 tokens. See experiments/bc28-answer-validation/.

### AI-182: S3 debt summary trial and BC-29 (2026-12-01)

- AI prepared and ran one summary call on saved evidence. Figures and the USD 7.9m gap were preserved; scope wording and calculation/gap references needed improvement. Usage: 2,193 input, 463 output. Evidence: experiments/bc28-summary-trial/.
- BC-29: AI added metric IDs, full scope labels and dual references to the debt summary payload. The first replay (3,134 tokens) omitted the net metric and failed validation; the second (3,246 tokens) passed all seven metric checks and filing references. Other questions were untested. Evidence: experiments/bc29-summary-metrics/.

### AI-183: Repository cleanup verification (2026-12-02)

- All 129 offline tests passed; removed paths remain absent, both vector caches are present at their audited sizes, and all S3 experiment README links resolve. See docs/repository-cleanup.zh-TW.md.

### AI-184: BC-30 Python metric assembly (2026-12-02)

- Expected: Python remains authoritative for metric labels, values, units, periods and IDs; management explanations are separate evidence-linked items.
- Actual: added deterministic assembly and three saved-data regressions. Revenue preserves 2.79% alongside the separately reviewed "approximately 3%" filing statement; inventory keeps p0487's cash-flow limitation and unresolved cause; debt preserves seven metrics and cited financing rows. All three passed. Zero LLM/API calls.
- Evidence: docs/S3-simplified-mvp/experiments/bc30-summary-python-assembly/.
- Remaining gap: the regression checks assembly and provenance wiring, not independently verified source facts or the semantic correctness of the reviewed management explanation.
- This entry was merged on 2026-12-09 from a log misplaced in the repository root; its content is unchanged.

### AI-185: Batch replay from upstream question selection (2026-12-02)

- Expected: the batch entry point reads the Python screening and selection results directly and replays saved RAG results per question; questions without saved results are explicitly marked pending.
- Actual: 7 triggered signals produced 11 unique questions; 4 had saved results and were replayed, 7 were marked pending. The shared revenue question kept two source signals.
- Verification: offline replay, 0 API calls.
- Limitation: no retrieval or classification was run for the 7 new questions. Results are in experiments/s3-upstream-selection-replay/.
- This entry was merged on 2026-12-09 from a log misplaced in the repository root.

### AI-186: Focused development and offline checks (2026-12-02)

- Expected: document scoped reads, compact output, targeted tests and offline replay in the existing workflow.
- Actual: AI updated AGENTS.md and added an entry point to the S3 experiment README. Seven targeted selection tests and the existing two-question replay passed; both questions kept their signal links and statuses. Zero Agent API calls.
- Evidence: AGENTS.md, docs/S3-simplified-mvp/experiments/README.zh-TW.md, tests/test_s3_question_selection.py and the triggered-selection replay CLI.
- Remaining gap: token savings from this workflow were not measured. Full CI remains in place.

### AI-187: Summary cross-question validation (2026-12-02)

- AI built and validated both payloads offline, then ran one summary per question. Inventory passed; revenue failed three metric checks, using the filing's rounded rate and omitting both balances. 3,167 LLM tokens, no embedding calls. See experiments/summary-cross-question-2026-12-02/ and BC-30.

### AI-188: Deterministic Summary attached to saved batch results (2026-12-02)

- Expected: append Python-owned financial metrics to each saved question result while keeping reviewed disclosures and unresolved items in separate fields.
- Actual: added a shared per-question assembly wrapper. Offline regression on saved Q_REV_001 and Q_INV_001 results preserved 2.79% versus the separately reviewed rounded disclosure, the inventory balances and p0487 limitation, and each question's unresolved items. Four targeted tests passed.
- Evidence: src/financial_analysis_agent/agent/experiments/s3_summary.py; tests/test_s3_summary_assembly.py; tests/test_s3_batch_summary_assembly.py.
- Follow-up: extended the deterministic BC-30 Summary Assembly regression to Q_DEBT_001. Four targeted tests pass; saved outputs contain 4 revenue, 3 inventory and 7 debt metric records. No LLM call.
- Remaining gap: no live Summary model call or text-generation integration was added.

### AI-189: BC-30 numerical discrepancy handling (2026-12-02)

- Expected: compare values only with complete source/scope/precision metadata; keep the Python metric as official; separate scope mismatches and keep unresolved differences.
- Actual: added a deterministic classifier with five outcomes and applied it to the saved BC-30, Q_DEBT_001 and BC-26 cases. Results: rounding_difference, scope_mismatch, scope_mismatch. Four targeted tests passed; no LLM/API calls.
- Evidence: src/financial_analysis_agent/agent/experiments/s3_summary.py, tests/test_s3_numeric_discrepancy.py and docs/S3-simplified-mvp/experiments/bc30-summary-python-assembly/numeric-discrepancy-regression.json.
- Remaining gap: precision and scope metadata must be verified at extraction. The saved examples are not a full accounting reconciliation or cross-company evaluation.

### AI-190: BC-30 classification in the Python final assembly (2026-12-02)

- Expected: make discrepancy classes and the unconfirmed state part of the final per-question output.
- Actual: Final Assembly now includes numeric_discrepancies and appends unresolved reasons. The BC-30 rounded 2.79%/3% case is emitted as rounding_difference with the Python value kept; debt and inventory scope differences remain unconfirmed. Five numeric tests plus four summary-assembly regressions passed. Zero LLM calls.
- Evidence: s3_summary.py, tests/test_s3_numeric_discrepancy.py, tests/test_s3_summary_assembly.py, tests/test_s3_batch_summary_assembly.py and the experiment regression JSON.
- Remaining gap: precision, accounting-basis and source metadata are supplied by the application and need validation at ingestion; tests use saved cases.

### AI-191: Full selected S3 retrieval and classification batch (2026-12-02)

- Expected: run every question selected from the 13-signal screening report, with one retrieval and classification per unique question, keeping per-question source-signal links.
- Actual: 7 signals triggered and produced 11 unique questions. All 11 retrieved and classified 15 candidates. Four initial structured responses omitted IDs; raw outputs were kept, missing IDs were classified in bounded batches, and complete ID coverage was then verified.
- Usage: 144 embedding tokens; 34,378 LLM tokens across 19 classification/recovery calls.
- Evidence: docs/S3-simplified-mvp/experiments/s3-full-live-2026-12-02/.
- Remaining gap: classification only. No 11-question Summary generation, human review or full-filing completeness evaluation.

### AI-192: Table-enriched Starbucks vector cache adopted (2026-12-02)

- Expected: make the embedding cache include verified financial table chunks while preserving existing vectors and keeping the original file.
- Actual: replaced the canonical notebook cache with the table-enriched cache. The original 1,094 passages and vectors matched exactly; the new cache has 1,135 aligned passages and vectors with the same embedding model. The original is kept under experiments/bc28-html-tables.
- Verification: cache hash and array-prefix comparisons. BC-28 retrieval on the canonical cache ranked the issuance and repayment rows 5 and 4 in the Q_DEBT_001 top 15, marked highly relevant; query embedding 14 tokens and classifier 2,623 tokens.
- Full rebuild: all 1,135 passage embeddings were rebuilt from SEC HTML with the Notebook 17 preparation: 41 table rows, 81 tables pending review, 73,857 corpus and 14 query tokens; repayment ranked 4 and issuance 5. The rebuild was then promoted to the canonical Notebook 17 cache path after its SHA-256 matched the rebuild artifact; no API calls for the promotion. Evidence under experiments/sbux-full-rebuild-2026-12-02/.
- Remaining gap: 81 tables pending review; only the Starbucks cache was updated.

### AI-193: Requirement Evaluation batch integration (2026-12-02)

- Combined passage relevance and fixed per-requirement evaluation in one structured call in the S3 selected-question batch.
- The Python validator registered missing or invalid rows and kept non-supported requirements and Python scope constraints as unconfirmed. The final per-question output carries requirement results and gaps.
- Live 11-question batch: 7 classifications completed; 4 questions returned incomplete passage-ID classification and were recorded as errors with their requirements not_evaluated. Across 23 requirements: 6 supported, 3 partial, 6 unsupported, 8 not_evaluated. Two rows mechanically reached fully_answered from the model status and current Python constraints; this is not semantic ground-truth confirmation.
- 12 targeted offline tests passed. The API batch used 31,185 LLM tokens. Full status is in the S3 experiment README and requirement-gap-registry-and-final-output.json.
- Remaining: improve structured-output completeness and recovery for the 4 failed questions, validate Python constraints for more question types, and independently review model judgements before treating fully_answered as substantively correct.

### AI-194: BC-31 and BC-32 recorded (2026-12-02)

- BC-31, after the full 11-question S3 batch: evidence classifications rated p0487 highly relevant for ending inventory and p0399 for net margin although their scope may not match. Debt retrieval used the cache without the later table chunks. The one-company result remains under human review.
- BC-32: incomplete per-passage classifications in Requirement Evaluation. Four question outputs were rejected by ID-coverage validation; their requirements remain not_evaluated and gaps are kept. Cause undetermined.
- This entry was merged on 2026-12-09 from a log misplaced in the repository root.

### AI-195: BC-32 root cause diagnosis (2026-12-02)

- The original response lacked finish metadata, so the cause remains undetermined. Three same-input contrasts returned all 15 IDs with finish_reason=stop.
- Tokens and latency: classification 2,710 / 6.818 s; full combined 3,339 / 8.894 s; compact combined 3,171 / 6.899 s.
- One run per variant; no broad reliability claim. See qca-classification-root-cause-2026-12-02.

### AI-196: BC-32 diagnostics, indexed output and retests (2026-12-02)

- Added per-question structured-output diagnostics to the S3 batch runner: configured max output tokens, expected and returned IDs, omissions and duplicates, finish_reason, status, incomplete_details, raw output and usage. Syntax validation passed; no API request.
- Reproduction: three identical-input combined prompt/schema runs returned 15/15 IDs with finish_reason=stop. The original failure metadata was absent, so the root cause remains undetermined. A report was added and all responses kept.
- Indexed structured output with deterministic ID mapping: four offline mappings and 24 invalid inputs checked; four fixed-input API replays returned 60/60 passages and 8/8 accepted requirements; 11,532 LLM tokens. See experiments/bc32-indexed-retest/.
- Offline review of the four indexed-replay citations: the revenue explanation is supported within scope; current assets, interest expense and operating cash flow keep distinct evidence gaps. Zero API calls.
- Offline audit of those gaps: the current-assets and interest-expense source tables were pending parsing; p0487 is indexed but absent from the saved cash-flow top 15. Zero API calls.

### AI-197: Table unit handling and the 1,185-passage cache (2026-12-02)

- Validated table unit exception handling on the original Starbucks HTML: 50 additional rows; current assets 6/6 in the top 15, and interest-expense amounts rank 5 with the explanation still rank 1. 2,949 corpus and 26 query embedding tokens. Candidate cache saved under experiments/sbux-table-unit-retest/.
- Adopted the validated 1,185-passage cache as the S3 default. All 1,135 original passages and vectors match exactly; 50 table rows were appended. The prior full rebuild remains archived. No API calls. New SHA-256: b1eef85be20a5702c193bc86fc1f26d443aeeaea5467f9e7932626ab90dee040.
- Validated Q_CA_001 and Q_INT_001 on the saved top 15 after the table fix: all four requirements passed citation and scope checks and final gap lists were empty. Two LLM calls, 5,983 tokens; no embedding calls. See experiments/table-requirement-validation/.

### AI-198: BC-33 and retrieval comparisons (2026-12-02)

- Recorded BC-33 for Q_OCF_001 retrieval coverage: the amount row ranked second, while the indexed management explanation p0487 was absent from the saved top 15. Single-query ranking bias remains a hypothesis. Evidence links verified.
- Rank replay on the current cache: original query, amount rank 2, narrative rank 37; the complete ranking was kept. No Requirement Evaluation call, because the narrative missed the top 15.
- Retrieval A vs. C: reused baselines and compared expanded queries on the same 1,185-passage cache. Both covered 3/4 labelled requirements; the interest amount improved from rank 5 to 2 while the OCF explanation stayed out of the top 15. Two API requests, 81 tokens.
- Requirement-aware RRF retrieval (B) vs. saved expanded queries (C): both covered 3/4 labelled evidence requirements; p0487 missed both B candidate lists. B used two API requests and 112 tokens. See experiments/s3-retrieval-bc/.

### AI-199: BC-32 full indexed batch retest (2026-12-02)

- 11/11 questions completed, 165/165 passage indices mapped and 23/23 requirements evaluated: 17 supported, 4 partial, 2 unsupported; 6 questions kept gaps. 28,335 LLM and 144 embedding tokens. The original historical cause remains unknown.

### AI-200: Stage 6B cross-company numeric validation prototype (2026-12-03)

- The Project Developer authorized work on the cross-company financial-value validation gap. AI implemented an isolated prototype and checked the original statements for three companies' fixed FY2025 filings and SEC Company Facts, independently of retrieval rank.
- Numeric requirements passed 18/18, the 15/15 values known from Stage 6A were kept, and the merger reported overflow and unmet requirements. The Starbucks parser fallback was tested. [Acceptance report](S3-simplified-mvp/experiments/s3-stage6b-cross-company/README.zh-TW.md)
- Supplementary check with the API disabled: Starbucks 6/6, Apple 1/6, Walmart 0/6; the cross-company parser fallback did not yet pass.
- Fallback retest: the isolated version adjusted the original-table unit and date-header formats. With the API disabled, the three companies improved from 7/18 to 18/18, and 63 period values matched the API path.
- Remaining: other filing versions and the semantic explanation were not verified.

### AI-201: Stage 6C integration, steps 2–6 (2026-12-03)

- Steps 2–3: with the Project Developer's authorization, AI implemented an isolated adapter and replayed the numeric and merger acceptance: 18/18 numeric cases and 15/15 protected rows kept, overflow/unresolved checks passed. R2, cross-company end-to-end and holdout were pending. [Acceptance record](S3-simplified-mvp/experiments/s3-stage6c-integration/README.zh-TW.md)
- Steps 4–6: completed the 36 paired evaluations on three fixed companies and a Microsoft holdout; overall Partial. Numeric protection was achieved; the R2 comparison with the original final answer was not complete. Holdout API 5/6, parser 0/6; raw failure data kept. [Report](S3-simplified-mvp/experiments/s3-stage6c-integration/e2e/README.zh-TW.md)

### AI-202: Stage 6C final acceptance (2026-12-03)

- 18 paired questions, judged Partial. R1 evaluation 11/18 vs. 18/18; the inventory-scope block worked; final answers still had missing values and unreviewed citations. [Final report](S3-simplified-mvp/experiments/s3-stage6c-integration/final/README.zh-TW.md)
- Offline replay of the fixed Python value assembly passed 18/18; Starbucks inventory kept both periods' amounts, growth and the R2 gap. Remaining claims were not reviewed one by one. [Replay report](S3-simplified-mvp/experiments/s3-stage6c-integration/final/assembly/README.zh-TW.md)
- Independent source review of both R2 arms on the 18 fixed questions: 10/18 vs. 11/18. Also recorded mixing of current and non-current items, and a strategic goal mistaken for a current-period factor. Overall Partial. [Source review](S3-simplified-mvp/experiments/s3-stage6c-integration/final/source-review.zh-TW.md)
- Item-by-item review of 36 answers: fully passing A15 2/18 vs. integrated 11/18; reliable answers that keep gaps 4/18 vs. 17/18. Corrected the attribution for Walmart's inventory comparison period not being passed. Still Partial. [Review](S3-simplified-mvp/experiments/s3-stage6c-integration/final/claim-audit/README.zh-TW.md)
- Close-out: corrected the Walmart Q_OPM scope and re-verified the original citations and values: reliable-with-gaps 18/18, complete answers 11/18. [Handoff](S3-simplified-mvp/experiments/s3-stage6c-integration/final/HANDOFF.zh-TW.md)

### AI-203: Microsoft fact boundaries and Costco holdout (2026-12-03)

- Microsoft receivables row: with authorization, AI fixed fact selection in the isolated version; the original three companies stayed 18/18 on both the API and parser paths, and Microsoft receivables were verified. Q_CA still failed because an intermediate subtotal was counted twice. [Record](S3-simplified-mvp/experiments/msft-fact-boundary/README.zh-TW.md)
- Microsoft current-assets subtotal: with the Project Developer's authorization, AI fixed the isolated summation, tested mismatched subtotals and reran four companies. Microsoft API 6/6; the original three companies 18/18 on both paths. [Result](S3-simplified-mvp/experiments/stage7-current-subtotal/README.zh-TW.md)
- Microsoft parser: with authorization, AI fixed statement names and date headers in the isolated version. With the API disabled, Microsoft 6/6; the original three 18/18 on both paths, matching value by value. [Report](S3-simplified-mvp/experiments/stage7-parser-statements/README.zh-TW.md)
- Stage 7 Costco holdout: with the parsing rules frozen as instructed, AI validated Costco offline from an SEC snapshot: 6/6 on both paths, 19 period values and citations consistent; the existing four companies 24/24 per path. [Report](S3-simplified-mvp/experiments/stage7-costco-holdout/README.zh-TW.md)

### AI-204: S3 inventory entry point and entry regression (2026-12-03)

- AI built an optional offline entry point and completed a one-question Starbucks acceptance. Expected: both periods' values, original-table citations and the cause gap all kept; achieved. The online entry and the other 17 questions were not verified. [Report](S3-simplified-mvp/experiments/s3-stage6c-integration/inventory-entry-pilot/README.zh-TW.md)
- Entry regression as instructed: 18/18 offline regression, 15/15 protected rows consistent, and one live Starbucks inventory evaluation. Both periods' values, citations and the R2 gap met expectations. [Acceptance](S3-simplified-mvp/experiments/s3-stage6c-integration/entry-regression/README.zh-TW.md)

### AI-205: R2 ranking comparisons (2026-12-03)

- R2 paired evaluation: the Project Developer asked to compare Evaluator output under two rankings. AI ran 10 evaluations on five saved candidate sets; both arms were supported on all five questions, with a citation difference on Walmart REV. One run per arm, no independent blind review. [Result](S3-simplified-mvp/experiments/r2-evaluator-comparison/README.zh-TW.md)
- Semantic ranking and final answers: with authorization, AI ran two questions × two rankings × two runs per arm (8 evaluations and answers). The core explanations for Starbucks OCF and Walmart REV were kept; one Walmart evaluation added a background citation. Small sample. [Report](S3-simplified-mvp/experiments/ranking-answer-ab/README.zh-TW.md)
- Walmart p0443 source check: AI confirmed that the working-capital passage links increases in inventory and receivables to sales growth, a specific partial lead; the existing working-capital keyword rule that excludes the whole passage is too conservative. The rule was not changed or verified. [Check](S3-simplified-mvp/experiments/wmt-inventory-p0443-review/README.zh-TW.md)

### AI-206: Stage 6C Evaluator and Guard experiments (2026-12-03)

- Claim Evaluator: with authorization, AI extended the isolated same-call schema and tested four fixed inputs. 4/4 schemas parsed, but p0443 did not keep partial and an unknown period could not pass the Guard; status Fail, integration not allowed. [Report](S3-simplified-mvp/experiments/stage6c-claim-evaluator-integration/README.zh-TW.md)
- Guard ablation: offline A/B/C comparison on four saved original Evaluator outputs. The original Guard removed p0443's partial; disabling the Guard let p0487's wrong supported close completely. C keeps the pending-review constraint and does not claim semantic verification. Three unit tests passed; 0 new model calls. [Report](S3-simplified-mvp/experiments/stage6c-guard-ablation/README.md)
- Structured reasoning A/B: with authorization, the isolated B version added accounting-alignment fields. Schema 3/3, but the Walmart offset direction, the Starbucks cash-flow partial and an R1 citation mismatch remained; B added 4,789 tokens and was not integrated. [Experiment](S3-simplified-mvp/experiments/stage6c-structured-reasoning-ab/README.zh-TW.md)
- Requirement evidence binding and Python R1 original-table citations, tested in isolation as instructed: two rounds, six calls, 6,487 tokens. The Walmart retest kept partial; the Starbucks cash-flow case was still wrongly partial. Not integrated. [Report](S3-simplified-mvp/experiments/stage6c-requirement-evidence/README.zh-TW.md)

### AI-207: Stage 6C source-basis and evidence-span experiments (2026-12-03)

- Source-basis regression: AI verified different line-item name mappings for two companies and four quotation decisions. Walmart partial was kept and the Starbucks cash-flow mismatch was blocked. Sources were marked as pre-checked; automatic recognition was not verified. 0 new calls. [Record](S3-simplified-mvp/experiments/stage6c-source-basis-replay/README.zh-TW.md)
- Source-basis blind test: five questions with authorization; basis matched the original text 5/5, but support level and quotation sufficiency still had gaps. 5 calls, 5,025 tokens; the formal flow stayed isolated. [Report](S3-simplified-mvp/experiments/stage6c-basis-recognition/README.zh-TW.md)
- Evidence span: only the isolated excerpt prompt was changed. On the same five questions the three main excerpt targets were met; role misclassification remained. 5 new calls, 5,541 tokens. [Experiment](S3-simplified-mvp/experiments/stage6c-span-test/README.zh-TW.md)
- Support role: five questions rerun with authorization; role accuracy still 3/5, status–citation consistency 3/5 to 5/5; Walmart was downgraded and the Starbucks cash-flow case was still wrongly partial. [Report](S3-simplified-mvp/experiments/stage6c-support-role/README.zh-TW.md)
- Decision tree: five isolated questions as instructed; 1/5 passed, the model mainly misjudged alignment, and the Costco quotation was rejected. 5 calls, 5,474 tokens; the Guard was not replaced. [Result](S3-simplified-mvp/experiments/stage6c-decision-tree/README.zh-TW.md)
- Sentence index: the same five questions rerun with authorization: 5/5 verbatim excerpts, the three key fragments complete, basis recognition 4/5. Five calls, 5,290 tokens. [Report](S3-simplified-mvp/experiments/stage6c-sentence-index/README.zh-TW.md)

### AI-208: Stage 6C expanded regression and stability (2026-12-03)

- The Project Developer specified reusing the existing prompt, schema, Guard and fixed candidates. AI retested 18 questions with each of two models and added three repeats of five control cases. Expected: better original support judgements on fixed input while keeping complete output.
- Actual: Mini 18/18 and Sol 16/18 completed; two Sol responses hit the output limit. On commonly completed cases, requirement statuses matched 30/32 and 32/32. Decision consistency on the five controls was 3/5 and 4/5; Sol once more listed a cash-flow inventory change as a partial cause of period-end inventory.
- 56 new calls, estimated at list price USD 0.64093. Source labels were still provisional and final answers were not verified; Sol was not adopted as the default. [Per-question results and report](S3-simplified-mvp/experiments/stage6c-expanded-model-ab/README.zh-TW.md)

### AI-209: Stage 6C output limit test (2026-12-03)

- The Project Developer asked AI to rerun Starbucks operating margin and revenue once each, raising only the output limit from 2,600 to 5,200. Expected: no truncation and correct citations.
- Actual: 2/2 finished normally, 4/4 requirements matched the provisional source review, and 17/17 quotations passed text and source-location checks; the existing Guard still kept operating margin unresolved. Two new calls, estimated USD 0.04738. Formal S3 unchanged. [Report](S3-simplified-mvp/experiments/stage6c-output-token-budget/README.zh-TW.md)

### AI-210: Stage 6C end-to-end regression (2026-12-04)

- The Project Developer ended the model and token-limit experiments and kept Mini as the default. AI replayed fixed evidence for 18 questions through the Mini Evaluator, existing Guard and Registry, and ran Final Answer 18 times with the original prompt.
- R1 value assembly 18/18, gaps kept 15/15; the Guard blocked 8 of 11 sufficient R2 results; two questions had three generated claims needing correction. New API cost estimated at list price USD 0.07802. Source review was provisional; quality acceptance partly passed; formal S3 unchanged. [Report and per-question results](S3-simplified-mvp/experiments/stage6c-e2e-regression/README.zh-TW.md)

### AI-211: Stage 6C Guard coverage audit (2026-12-04)

- The Project Developer asked for an offline check of eight over-blocked questions. AI checked 39 current-asset/current-liability rows against the original 10-Ks, plus the Starbucks OPM and Walmart REV source text.
- The isolated 18-question regression restored 8 questions to Supported; three inventory questions kept their gaps. The provisional partial citations for Walmart OPM covered only strategy or another financial basis and stayed Unresolved. 0 new API calls; Final Answer was not rerun. [Report and per-question results](S3-simplified-mvp/experiments/stage6c-guard-coverage-audit/README.zh-TW.md)

### AI-212: Stage 6C evidence authorization (2026-12-04)

- As specified by the Project Developer, AI limited Final Answer evidence using the offline source review. 18/18 succeeded, keeping 90 R1 metrics and 7 Registry gaps. The earlier Walmart OPM misattribution did not recur; the Apple OPM citation role and Walmart OCF period range still needed work. 18 API calls, estimated USD 0.04767. [Report](S3-simplified-mvp/experiments/stage6c-final-authorization/README.zh-TW.md)

### AI-213: Stage 6C automatic semantic review (2026-12-04)

- With authorization, AI tested 12 questions and the p0443 control case. Sol's raw judgements matched the offline reference 12/12, and 11/12 after the Guard; Apple REV's valid partial was excluded. The six CA/CL questions kept Python results. 13 new calls, estimated USD 0.09577. [Report](S3-simplified-mvp/experiments/stage6c-semantic-review/README.zh-TW.md)

### AI-214: Stage 6C conditional escalation (2026-12-04)

- Offline replay of 12 saved cases, zero new API calls. The inventory mismatch trigger fired on 2/12; pairing it with unknown basis fired on 5/12 and caught all three updated reference errors. [Report](S3-simplified-mvp/experiments/stage6c-router-replay/README.zh-TW.md)

### AI-215: Router holdout (2026-12-04)

- Frozen triggers were replayed on 12 cases, then tested on five fixed Microsoft cases. T3 selected 1/5 and raised accuracy from 3/5 to 4/5; full escalation scored 3/5. Ten new API calls, estimated USD 0.03004. [Report](S3-simplified-mvp/experiments/stage6c-router-holdout/README.zh-TW.md)

### AI-216: Stage 6C Final Answer refinement (2026-12-04)

- AI ran only Apple OPM and Walmart OCF. Both passed the targeted checks and kept verified metrics and Registry gaps. Two new calls, estimated USD 0.0049845. [Report](S3-simplified-mvp/experiments/stage6c-final-output-refinement/README.zh-TW.md)

### AI-217: Stage 6C MVP integration (2026-12-04)

- AI replayed 23 archived cases with B2 routing and objective validation; eight Final Answer calls, estimated USD 0.02199. All 10 Registry gaps were kept; R2 correct 22/23, false supported 0/10. Apple REV claim-level issues remained. [Report](S3-simplified-mvp/experiments/stage6c-mvp-integration/README.zh-TW.md)

### AI-218: Stage 6C Apple REV evidence scope (2026-12-04)

- Isolated Mini retest, one new call estimated USD 0.002616. Regional scope, R1 metrics and the R2 gap were kept; p0203 was excluded. BC-34 updated. [Report](S3-simplified-mvp/experiments/stage6c-evidence-scope/README.zh-TW.md)

### AI-219: Stage 6C live integration (2026-12-04)

- AI added the runnable S3 MVP entry point and kept the legacy rollback entry. NVIDIA FY2025 live: four questions completed, B2 invoked Sol once, and all numeric citations and gaps were kept. A consolidated revenue driver existed outside the top 15; partial acceptance. Estimated API cost USD 0.03765. [Validation and handoff](S3-simplified-mvp/experiments/stage6c-mvp-live/README.zh-TW.md)

### AI-220: S3 MVP v1 baseline (2026-12-04)

- AI recorded the version fingerprints and a retrieval audit. NVIDIA p0387 reconstructed at rank 110 with exact agreement with the live top 15; Walmart p0443 had earlier fallen from paragraph rank 8 to cross-encoder rank 26. Retrieval unchanged. [Audit](S3-simplified-mvp/experiments/stage6c-mvp-retrieval-audit/README.zh-TW.md)

### AI-221: S3 fiscal-year metadata (2026-12-05)

- AI validated current and prior SEC annual cover tags for NVDA, MSFT, WMT and TGT and added fiscal-year provenance, mismatch detection, a manual fallback, and use in the query and final context. The NVIDIA query and final flow were tested offline. Full per-company period and retrieval regressions were pending. [Report](S3-simplified-mvp/experiments/s3-fiscal-metadata/README.zh-TW.md)

### AI-222: S3 hybrid retrieval comparison (2026-12-05)

- AI compared five fixed strategies on NVDA, WMT and a reserved MSFT case. Each kept only 1/2 reviewed direct passages and 0/1 partial; precision unknown. No LLM calls; 170,564 embedding tokens. Current retrieval kept. [Report](S3-simplified-mvp/experiments/s3-hybrid-retrieval-test/README.zh-TW.md)

### AI-223: S3 evidence sufficiency (2026-12-05)

- AI replayed the Walmart partial and Starbucks supported controls, updated the scoped gap wording, and ran three NVIDIA questions through the live S3 entry point. Registry gaps and financial values were kept; one Mini evaluation reason remained overbroad. Estimated API cost USD 0.01961. [Report](S3-simplified-mvp/experiments/s3-gap-validation/README.zh-TW.md)

### AI-224: NVIDIA p0428 offline router diagnosis (2026-12-05)

- AI replayed the saved Mini output. The R2 link used net_sales despite describing segment operating income, so T2 and T3 did not trigger. p0428 entered authorization and the Final Answer payload but was not cited. No API calls or code changes. [Report](S3-simplified-mvp/experiments/s3-p0428-router-diagnosis/README.zh-TW.md)

### AI-225: S3 evaluator prompt consistency (2026-12-05)

- Four fixed inputs, four Mini calls, estimated USD 0.01488375. NVIDIA p0428 was excluded from R2 authorization despite its highly_relevant label; Apple partial and Starbucks OCF supported were kept. Isolated test only. [Report](S3-simplified-mvp/experiments/s3-evaluator-consistency/README.zh-TW.md)

### AI-226: S3 prompt regression (2026-12-05)

- 21 Mini calls with frozen candidates; six CA/CL objective cases were excluded from model calls. Microsoft OPM produced an unsupported partial with the wrong basis and failed to escalate, so the old prompt was kept. Estimated USD 0.1149045. [Report](S3-simplified-mvp/experiments/s3-prompt-regression/README.zh-TW.md)

### AI-227: S3 one-click validation (2026-12-05)

- AI added ticker discovery and ran six fixed questions for NVDA FY2026 with the retained Mini prompt. All completed; four R2 gaps were kept. Estimated API cost USD 0.04344. Signal-driven selection, a unified report and full independent answer review were pending. [Report](S3-simplified-mvp/experiments/s3-prompt-regression/ONE_CLICK.zh-TW.md)

### AI-228: Source basis comparison (2026-12-05)

- AI tested five fixed cases with expanded basis and relation schemas. B routes two incompatible cases for review; C wrongly treats three incompatible cases as partially aligned. Ten Mini calls, estimated USD 0.05187525; no Sol calls. Neither was accepted for integration. [Report](S3-simplified-mvp/experiments/s3-source-basis-comparison/README.zh-TW.md)

### AI-229: S3 entailment test (2026-12-05)

- AI tested D1 and D2 on five fixed cases: ten Mini calls, estimated USD 0.05966175. Both kept false partials and produced non-verbatim OCF quotes, so this optimization direction was stopped for the MVP. [Report](S3-simplified-mvp/experiments/s3-entailment-test/README.zh-TW.md)

### AI-230: S3 MVP delivery (2026-12-05)

- AI integrated the existing 13-signal screening, de-duplicated question selection and Python report. A Coca-Cola live run with weak cash conversion selected Q_OCF_003. The first response confused the OCF change with the cash reconciliation; unmapped questions now keep a review gap and no causal conclusion, and a second live run passed this check. Eight existing tests passed. [Report](S3-simplified-mvp/experiments/s3-mvp-delivery/README.zh-TW.md)

### AI-231: S3 question coverage audit (2026-12-05)

- AI reviewed the 15 signal-triggerable questions and the archived Coca-Cola filing. Six R1 adapters existed; nine questions had unmapped R1. Identified a Q_DEBT_001 R3 omission and the difference between consolidated and parent-attributable net income. No API calls or production code changes. [Audit](S3-simplified-mvp/experiments/s3-question-coverage-audit/README.zh-TW.md)

### AI-232: Question coverage integration (2026-12-05)

- AI verified the Coca-Cola cash-flow reconciliation (ProfitLoss 13.137B to OCF 7.408B), 16 screening facts and explicit R3 gaps. A KO live run selected Q_OCF_003; both requirements were supported by 11 original statement rows; 3 signals unavailable. Eight existing tests passed. [Report](S3-simplified-mvp/experiments/s3-question-coverage-integration/README.zh-TW.md)

### AI-233: Six R1 mappings (2026-12-05)

- AI added NET, OPI, NPM, AR, CA_002 and CL_002 with original iXBRL anchors, explicit parent-attributable net income and three draft requirement definitions. Coca-Cola offline verified six R1 calculations and gaps; zero denominators and mismatched periods were rejected. Eight existing tests passed; zero LLM calls. [Report](S3-simplified-mvp/experiments/s3-six-r1-mapping/README.zh-TW.md)

### AI-234: KO interest diagnosis (2026-12-06)

- AI confirmed that Company Facts selects InterestExpense but the original income-statement row is InterestExpenseNonoperating, so exact-concept statement verification rejects both years. Added an offline regression: one pass, one strict expected failure. No mapping or R1 changes. [Report](S3-simplified-mvp/experiments/ko-interest-statement-diagnosis/README.zh-TW.md)

### AI-235: Concept discovery (2026-12-06)

- AI added source-bound pending review, explicit human decision records and original-statement revalidation. Coca-Cola's two interest candidates remained pending. A test-only approval recovered both interest coverage signals; no real approvals, API calls or threshold changes. [Report](S3-simplified-mvp/experiments/s3-concept-discovery/README.zh-TW.md)

### AI-236: Q_INT_001 R1 (2026-12-06)

- After the Project Developer's approval, AI wired the approved concepts into the existing two-period mapper. Offline KO regression confirmed USD 1,656M to USD 1,654M, −USD 2M, −0.12077%, and both interest signals not_triggered. One pass and one expected failure for the unapproved original concept. No model/API calls. R1 coverage 14/15. [Report](S3-simplified-mvp/experiments/s3-six-r1-mapping/README.zh-TW.md)

### AI-237: KO debt audit and Q_DEBT_001 (2026-12-06)

- AI audited KO debt offline, confirmed R3 Registry coverage and documented BC-40: USD 1,080M unreconciled. [Diagnosis](S3-simplified-mvp/experiments/ko-debt-diagnosis.md)
- Q_DEBT_001: added source-bound label discovery, recurring diagnostics and R1/R3 integration. Four KO candidates remained pending. Simulated approvals reproduced the USD 1,080M residual; zero API calls. [Report](S3-simplified-mvp/experiments/s3-debt-implementation/README.zh-TW.md)

### AI-238: S3 acceptance preparation (2026-12-06)

- AI checked the S3 implementation and open bad cases, recorded deferred R3 follow-up, ran 145 offline tests, and captured the code and artifact fingerprints. [Acceptance preparation](S3-simplified-mvp/experiments/s3-final-acceptance-prep/README.zh-TW.md)

### AI-239: Hybrid scope discovery scanner (2026-12-07)

- The Project Developer specified metadata-first location for Hybrid Scope Discovery; AI built an isolated scanner. Expected: recover CAT's verified definition and test three location layers.
- Actual: CAT Golden 1/1 recovered; Apple and Walmart lacked manually verified Golden sets; FilingSummary was only tested with simulations. pytest 3 passed, zero LLM calls. Raw results, limitations and open items: [Scanner record](S3-simplified-mvp/experiments/hybrid-scope-extraction-2026-12-07/INGESTION-SCANNER.zh-TW.md).

### AI-240: Candidate reduction (2026-12-07)

- The Project Developer specified an offline comparison of candidate reduction. AI replayed saved candidates for three companies; option C cut CAT from 400 to 125 candidates and kept the only verified MP&E definition. Apple and Walmart had no complete Golden set; the scanner's table and cross-paragraph context gaps remained. Five offline tests passed, no LLM calls. [Experiment](S3-simplified-mvp/experiments/hybrid-scope-extraction-2026-12-07/CANDIDATE-REDUCTION.zh-TW.md)

### AI-241: TextBlock tables and context (2026-12-07)

- The Project Developer asked to cover TextBlock tables and context; AI built an isolated prototype and compared B and C offline. Expected: keep paragraphs, tables and continuations.
- Actual: B and C both found the seven representative source texts across three companies; 33 table events went to pending review; pytest 7 passed. Real cross-paragraph definitions and independent human approval were not done, so this is not full acceptance. Zero LLM calls. [Experiment record](S3-simplified-mvp/experiments/hybrid-scope-extraction-2026-12-07/TEXTBLOCK-COMPLETENESS.zh-TW.md)

### AI-242: Preparing Sol scope recognition (2026-12-07)

- The Project Developer asked to prepare Sol scope recognition; AI built an isolated Context Builder, a seven-item manual review list and draft requests. Three offline tests passed, no LLM calls.
- An o200k proxy estimated USD 0.89298 for three inputs, above the remaining shared budget; the model's tokenizer mapping and actual API tokens were not confirmed. [Preparation record](S3-simplified-mvp/experiments/hybrid-scope-extraction-2026-12-07/SCOPE-CONTEXT-PREPARATION.zh-TW.md)

### AI-243: On-demand scope recognition (2026-12-07)

- The Project Developer specified on-demand scope recognition; AI built an offline index, preloading of existing rules and draft batches. For CAT MP&E the exclusion clause was found and Sol was skipped, but the existing rule only proves extraction and was marked provisional; a fictitious unknown scope kept its gap.
- The simulated request was 746 o200k proxy tokens; 3 offline tests passed, zero model calls. Semantic retrieval, formal persistence and human verification were not done. [Prototype record](S3-simplified-mvp/experiments/hybrid-scope-extraction-2026-12-07/ON-DEMAND-SCOPE.zh-TW.md)

### AI-244: Scope recognition in the Evaluator (2026-12-07)

- The Project Developer asked to connect scope recognition; AI built an isolated Evaluator adapter, replayed CAT's saved output offline, and 4 tests passed.
- Mini's original schema has no scope name; the semantic fallback and the formal flow were not connected. One live Sol test was rejected by the validator because the source-location format did not match, so end-to-end integration was not completed. [Result](S3-simplified-mvp/experiments/hybrid-scope-extraction-2026-12-07/EVALUATOR-ON-DEMAND.zh-TW.md)

### AI-245: Scope data flow (2026-12-07)

- The Project Developer asked to complete the scope data flow; AI built an isolated candidate_id and schema wrapper. 7 tests passed; the CAT saved-output replay excluded p0342 and kept p0323; Sol's single-question index matched the citations, with status unknown.
- The formal Mini, semantic fallback and end-to-end flow were still not connected; not accepted. [Result](S3-simplified-mvp/experiments/hybrid-scope-extraction-2026-12-07/SCOPE-FLOW-V3.zh-TW.md)

### AI-246: S3 MVP core review; advanced scope work paused (2026-12-07)

- The Project Developer asked to converge the S3 MVP and pause advanced scope research. AI checked formal authorization and saved cases: 146 offline tests and 5 core checks passed; CAT, Apple and KO were recalculated with current functions, and Starbucks was checked from saved output only.
- No API calls or formal code changes. Automatic semantic correctness and full formal acceptance were still to be confirmed. [Core record](S3-simplified-mvp/experiments/hybrid-scope-extraction-2026-12-07/MVP-CORE-REVIEW.zh-TW.md), [post-MVP backlog](S3-simplified-mvp/experiments/hybrid-scope-extraction-2026-12-07/POST-MVP-SCOPE-BACKLOG.zh-TW.md)

### AI-247: Lightweight scope review preparation (2026-12-07)

- The Project Developer asked to prepare a lightweight Scope Review. AI checked the Mini, B2, Sol and authorization interfaces and organized six saved cases with a budget estimate.
- Expected: first build manually verified references and prepare an out-of-sample comparison. Actual: the cases only list expectations pending human approval; Apple and Microsoft context, and samples genuinely uninvolved in scope development, were still insufficient.
- No formal code changes and no paid API calls. [Preparation record](S3-simplified-mvp/experiments/lightweight-scope-review-prep/README.zh-TW.md)

### AI-248: Limited scope review, before approval (2026-12-07)

- The Project Developer asked for a limited Scope Review. AI organized six source texts with expectations pending approval, added parser sections to saved files and proposed IBM as an out-of-sample candidate; its independence still needed human confirmation.
- An isolated USD 0.15 budget gate passed two simulated tests but was not yet connected to the calling runner. No LLM calls; execution waited for human approval. [Pre-approval record](S3-simplified-mvp/experiments/lightweight-scope-review-prep/LIMITED-VALIDATION-PREP.zh-TW.md)

### AI-249: Frozen v2 scope inputs (2026-12-07)

- The Project Developer revised the scope expectations. AI checked the SEC sources, froze v2 inputs with periods and context plus independent expectations, and built an isolated runner with a fixed index and shared/per-round spending caps.
- Expected: nine candidates in seven groups stay traceable. Three gate tests and an index simulation passed. The formal model comparison, human approval of the concrete v2 inputs and the final authorization comparison were not done; zero LLM calls. [Freeze notes](S3-simplified-mvp/experiments/lightweight-scope-review-prep/FROZEN-GOLDEN-REVIEW-v2.zh-TW.md)

### AI-250: Sol scope review v2 (2026-12-07)

- After the Project Developer approved v2, AI ran one Sol Scope Review. Expected: keep supported partial evidence and reduce wrong authorizations.
- Actual: scope classification matched expectations 7/9; in replays of the four comparable authorizations, all three strategies had 0 wrong authorizations and 1 wrong rejection, so no improvement was seen. 7 calls, estimated USD 0.04006 at local rates; option A was only an after-the-fact offline simulation, not a formal end-to-end run. [Test record](S3-simplified-mvp/experiments/lightweight-scope-review-prep/limited-scope-review-v2/RESULTS-v2.zh-TW.md)

### AI-251: Cross-company out-of-sample preflight (2026-12-07)

- The Project Developer asked for cross-company out-of-sample acceptance. AI first reused the formal path offline on saved SEC 10-Ks and Company Facts: PEP 8/13 and JNJ 2/13 signals were computable.
- The original statement showed that the interest item used for PEP was "net interest and other", whose accounting equivalence was unproven; this was recorded as BC-46 and the affected question paused. Model and citation semantics were not tested. The Project Developer allowed a fixed-question supplementary test for JNJ, but the paid plan still needed approval. [Acceptance preparation](S3-simplified-mvp/experiments/mvp-cross-company-holdout-preflight/HOLDOUT-PREFLIGHT.zh-TW.md)

### AI-252: Conditional acceptance diagnosis (2026-12-07)

- With the Project Developer's conditional approval, AI confirmed that PEP's "net interest and other" includes cash interest-rate effects and differs from a standalone interest expense; the mapping was not changed.
- Unavailable signals in the four companies shared common causes: concepts, locating the original statement, and insufficient aliases. Rejected CAT evidence existed in the JSON but not in the report, and a simulated local passage carrying consolidated wording reproduced a direct-evidence risk; these were recorded as BC-47 and BC-48.
- References for seven questions awaited human approval; no paid model calls this round. [Diagnosis](S3-simplified-mvp/experiments/mvp-cross-company-holdout-preflight/CONDITIONAL-ACCEPTANCE-DIAGNOSIS.zh-TW.md), [seven-question check](S3-simplified-mvp/experiments/mvp-cross-company-holdout-preflight/GOLDEN-REVIEW.zh-TW.md)

### AI-253: Cross-company out-of-sample acceptance (2026-12-07)

- The Project Developer approved the seven references and paid execution. AI ran five PEP and two JNJ questions with the original Mini/B2/authorization and frozen SEC sources; an isolation layer paused the PEP interest signals.
- Expected: cited financial information or a reasonable gap. Actual: 14 requirements were 5 supported, 1 partial and 8 unsupported; the five semantic R2 requirements were unsupported, and no LLM financial-cause claims were generated.
- Problems kept open: PEP `p0276` and JNJ `p0224` missed the top 15, the report did not list rejected evidence, and PEP section metadata was inherited wrongly. Ledger conservative estimate USD 0.04281747. This was not a full automatic end-to-end run; Final Answer semantic accuracy could not be observed. [Acceptance report](S3-simplified-mvp/experiments/mvp-cross-company-holdout-preflight/ACCEPTANCE-REPORT.zh-TW.md)

### AI-254: BC-46 interest expense basis fix (2026-12-07)

- The Project Developer asked to fix the interest expense basis first. AI added a conservative row-label check to the existing original-statement validation, keeping diagnostics and sources.
- Expected: PEP's net amount does not enter the signals and KO's standalone interest does not regress. Actual: both PEP interest signals became unavailable and Q_INT was not selected from them; the approved KO regression passed; formal pytest 155 passed.
- Valid but unrecognized labels may be conservatively rejected; the earlier acceptance baseline needed updating. [Fix record](S3-simplified-mvp/experiments/mvp-cross-company-holdout-preflight/BC46-INTEREST-FIX.zh-TW.md)

### AI-255: BC-47 unauthorized scope evidence in the report (2026-12-07)

- The Project Developer asked to show unauthorized scope evidence. AI added a human-review section to the existing Markdown report.
- Expected: Final Answer authorization unchanged, with source text, source, section and reason shown. Saved CAT/PEP/JNJ data showed 1/5/1 items; original evidence and Final Answer inputs were unchanged; formal pytest 159 passed.
- Candidates filtered earlier by accounting basis or period, which never entered the scope record, were not yet covered. [Fix record](S3-simplified-mvp/experiments/mvp-cross-company-holdout-preflight/bc47-scope-review-report/BC47-REPORT-FIX.zh-TW.md)

### AI-256: BC-48 limited validation (2026-12-07)

- The Project Developer asked for limited validation of BC-48. AI called the real Mini and Final Answer once each on a simulated passage. Mini nominated partial and the original authorization let it through; Final Answer did not fabricate a consolidated cause, but R2 became partial too early.
- After adding a conservative check for unknown local scope, the same Mini output replayed as unconfirmed with a gap, and an explicit contribution control stayed partial. Formal pytest 167 passed; ledger estimate USD 0.00350775. Different wording in real companies remained to be verified. [Validation record](S3-simplified-mvp/experiments/mvp-cross-company-holdout-preflight/bc48-validation/BC48-VALIDATION.zh-TW.md)

### AI-257: BC-49 section metadata fix (2026-12-07)

- The Project Developer asked to fix BC-49. AI corrected section inheritance using verifiable table-of-contents anchors and indentation in the original filing.
- Expected: PEP's two specified paths are correct and passage identity is unchanged. Actual: ID and text hashes were unchanged for PEP (785 passages), CAT (806), Apple (446) and JNJ (817); CAT and other control paths did not regress; the roles of nine saved authorizations were unchanged offline; formal pytest 173 passed.
- 484 PEP metadata entries changed and were not individually reviewed; old caches need a metadata refresh. [Fix record](S3-simplified-mvp/experiments/mvp-cross-company-holdout-preflight/bc49-section-metadata/BC49-SECTION-FIX.zh-TW.md)

### AI-258: JNJ cash-flow statement verification (2026-12-07)

- The Project Developer asked to continue the S3 MVP, reusing saved inputs first. AI fixed shared original-statement location so a paginated consolidated cash-flow statement can verify operating cash flow.
- Expected: JNJ's two-period amounts and anchors match the original statement, with a gap kept when ambiguous. Achieved offline: Q_OCF_001 structured R1 passed, FY2024 USD 24,266M (f-388) and FY2025 USD 24,530M (f-387), both verified against the original statement in formal screening.
- JNJ was still 2/13 signals computable with 0 questions selected automatically; the PEP control stayed at five questions with both interest coverage signals unavailable. Four new unit regressions cover pagination, title mismatch, context mismatch and multiple candidates. Zero new SEC, embedding or model calls. Revenue R1, cash-flow R2, Final Answer semantics and formal acceptance were pending. [Handoff](S3-simplified-mvp/experiments/stage6c-mvp-live/HANDOFF.md#jnj-現金流量表離線驗證)

### AI-259: JNJ revenue R1 and automatic selection (2026-12-07)

- AI used the saved JNJ 10-K and Company Facts to verify revenue R1, fixing location of a consolidated income statement without an operating income subtotal. Q_REV_001's two-period amounts and anchors passed; operating margin stayed unconfirmed.
- After parent-attributable net income verification was restored, offline screening selected three questions. The net income starting point for Q_OCF_003 still needed a basis check; the PEP control stayed at five questions. pytest 177 passed, 0 new API calls. [Handoff](S3-simplified-mvp/experiments/stage6c-mvp-live/HANDOFF.md#jnj-營收-r1-與自動選題離線驗證)

### AI-260: Final Answer minimal acceptance check (2026-12-07)

- AI checked the minimal Final Answer case. CAT Q_OCF_001's saved real result has two claims, both citing the consolidated passage p0323; p0342 stays in the rejection record.
- The serialized request was intercepted locally with the current schema and saved payload: 9,903 bytes, output limit 2,600 tokens, an estimated reservation of USD 0.02224725 under the existing gate. The first interception missed the SDK's httpx2 transport and the connection failed at DNS; after the fix interception succeeded, and neither attempt produced a model response or usage.
- The readable historical ledger snapshot is not the current shared balance; no new formal acceptance round was completed.

### AI-261: Sol scope override, offline replay (2026-12-07)

- With the Project Developer's authorization, AI replayed nine Scope Review cases and the BC-48 control in isolation. One Microsoft case recovered valid consolidated revenue evidence, with simulated scope marked llm_verified_scope; no new wrong authorizations were found, and existing Direct/Partial and accounting, period and scope protections held.
- IBM lacked Mini output and BC-48 lacked Sol output, so full model pairs could not be verified. 19 related pytest tests passed; 0 API calls, USD 0. Not connected to the formal flow. [Results](S3-simplified-mvp/experiments/sol-scope-override-offline/README.zh-TW.md)

### AI-262: Sol scope override, final four cases (2026-12-07)

- At the Project Developer's request, AI prepared the final four cases from saved SEC 10-Ks, freezing model inputs, human criteria and fingerprints separately. Probing existing Python with Direct returned insufficient recognition for all four, without hitting BC-48; actual Mini nominations were still to be tested.
- A read-only check showed USD 0.23499113 left in the shared budget; the four model runs were estimated at USD 0.0777, with a proposed round cap of USD 0.15. 0 new API calls. [Freeze and budget](S3-simplified-mvp/experiments/sol-scope-override-final-validation/README.zh-TW.md)
- The Project Developer then confirmed the run with a USD 0.50 secondary cap. AI called Mini four times and Sol once on the frozen inputs; the real Microsoft model pair recovered Scope Direct. All three negative cases were stopped by earlier gates, so no wrong authorizations were added, but Sol's negative acceptance was insufficient. In the CAT mixed passage, Mini's reason once wrongly claimed an explicit cause; Partial kept the rejection. Shared ledger estimate USD 0.012376; 19 related pytest tests passed. Formal authorization and Final Answer were not connected. [Results](S3-simplified-mvp/experiments/sol-scope-override-final-validation/RESULTS.zh-TW.md)

### AI-263: Sol scope override fault injection; BC-50 (2026-12-07)

- AI injected only a Mini link-role change from Partial to Direct into three existing negative scope cases. Cat Financial was still blocked by unknown basis/T3; the Microsoft product case was blocked by a real Sol Partial; the Caterpillar mixed passage produced a wrong simulated authorization because the real Sol returned Aligned. This was recorded as BC-50 and the experiment stopped.
- 2 new Sol calls, 0 Mini calls; ledger estimate USD 0.012530. The formal architecture was kept and no Final Answer was generated. [Experiment](S3-simplified-mvp/experiments/sol-scope-override-fault-injection/RESULTS.zh-TW.md)

### AI-264: Final Answer step 5 acceptance (2026-12-07)

- The Project Developer decided to end the Sol Scope Override work; the three rounds and BC-50 are kept as a record of a rejected architecture.
- AI froze the formal content fingerprints; the full 177-test regression passed. After checking sections and original statements for the saved CAT and Apple evidence, it called the current Final Answer once for each. The two model claims (CAT consolidated OCF Direct and Apple Americas Partial) passed sentence-by-sentence citation and scope review; p0342 appears only in CAT's human-review section, and Apple's consolidated cause kept its gap.
- Shared ledger estimate USD 0.004614; zero new embedding, Mini evaluation or Sol calls. Step 5 complete; step 6 awaited confirmation. [Acceptance results](S3-simplified-mvp/experiments/final-answer-step5/RESULTS.zh-TW.md)

### AI-265: Step 6 financial data diagnosis (2026-12-07)

- The Project Developer asked to run S3 step 6. AI replayed saved 10-Ks and Company Facts and found that PEP OCF failed at paginated title location (with the original statement supplied in isolation, both periods verified), and JNJ revenue failed at the signal's concept mapping.
- Receivables, current long-term debt notes, interest row labels and missing operating income were also checked, keeping accounting-basis and source limitations. PEP 6/13 and JNJ 5/13 signals computable; 0 new API calls. Step 5's 60 hashes and 177-test regression record were consistent; no fix was implemented. [Root causes by line item and signal dependencies](S3-simplified-mvp/experiments/step6-financial-data-diagnosis/RESULTS.zh-TW.md)

### AI-266: Two minimal close-out fixes for S3 (2026-12-07)

- With the Project Developer's authorization, AI recognized the company, year and unit lines between the cash-flow statement title and table in the existing paginated location, and in the S3 screening entry reused a standard revenue concept only when both periods passed verification against the same filing's Company Facts and the consolidated original statement.
- Existing revenue data and human approval records take priority, and both periods are again verified against the original statement; CIK keeps SEC's ten-digit format. Verified with saved filings through the formal CLI up to pre-model screening and selection; 0 new API calls. No new candidate version was frozen and no paid end-to-end run was made. [Handoff](S3-simplified-mvp/experiments/stage6c-mvp-live/HANDOFF.md)

### AI-267: PEP one-click candidate acceptance (2026-12-07)

- The Project Developer authorized one PEP run with a separate USD 2.00 end-to-end ledger and a USD 0.50 per-round cap. AI froze the candidate fingerprints; the full 181-test regression passed.
- The one-click run computed 9/13 signals and completed five automatically selected questions. Original-statement values and six rejection records were checked; none of the three narrative questions had an authorized cause, so Final Answer was not triggered. The p0276 retrieval gap and human-review items were kept.
- 16 API calls, ledger estimate USD 0.03000742, no retries; no other companies were started. [Acceptance report](S3-simplified-mvp/experiments/pep-one-click-candidate-acceptance/RESULTS.zh-TW.md)

### AI-268: KO one-click acceptance and unified retrieval evaluation (2026-12-07)

- AI confirmed the same formal candidate fingerprint as PEP and ran one KO FY2025 one-click acceptance. KO had 10/13 signals computable and selected only the Python question Q_OCF_003; 11 reconciliation rows verified USD 7,408M.
- A unified PEP/KO evaluation gave PEP a provisional strict recall of 0/2 and inclusive recall of 5/11, identifying unindexed tables and missed ranking of indexed passages. KO had no narrative question, so neither company produced model claims this round. KO's 8 embedding calls were estimated at USD 0.00219252; formal retrieval was not rerun or changed. [Unified evaluation](S3-simplified-mvp/experiments/ko-e2e-retrieval-evaluation/RESULTS.zh-TW.md)

### AI-269: Final retrieval ablation (2026-12-07)

- Using the frozen PEP ground truth and the CAT positive control, AI ran a last round of retrieval diagnosis. Fixed-depth Dense + BM25 RRF dropped PEP inclusive recall from 5/11 to 0/11 and moved CAT p0323 from rank 2 to 4; a table prototype added PEP table 14 and raised known index coverage from 10/11 to 11/11.
- Saved data lacked compatible passages and query vectors, so B and C produced no verifiable ranking. 0 API calls, USD 0; the formal version stayed Dense and nothing was integrated. [Ablation report](S3-simplified-mvp/experiments/final-retrieval-ablation/RESULTS.zh-TW.md)

### AI-270: Retrieval B/C supplementary test (2026-12-08)

- The Project Developer authorized a supplementary test of retrieval B and C. AI rebuilt the saved PEP and CAT vectors with the formal embedding; all four Dense top-15 lists matched history.
- B moved PEP table 14 to rank 10 for the revenue question, replacing one Partial: PEP strict recall 0/2 → 1/2, inclusive still 5/11. A and C regressed, and p0276 did not enter the list. 40 new candidates were independently reviewed with no new positives; tables can be traced back to their rows and columns, but the serialized form cannot be treated as original text.
- 14 embedding calls, ledger estimate USD 0.00240288; formal version unchanged. [Supplementary report](S3-simplified-mvp/experiments/final-retrieval-ablation-bc/RESULTS.zh-TW.md)

### AI-271: Analytical table R2 bypass proof of concept (2026-12-08)

- At the Project Developer's request, AI replayed an analytical-table R2 bypass in isolation. PEP revenue selected table 14's Total row and kept the original five Partials; operating income and parent-attributable net income were not wrongly included. PEP, CAT and BC-33 Starbucks kept 75/75 original passages.
- Verbatim original-table citations and 16 dynamic schemas passed; a synthetic Mini nomination was still judged unconfirmed by the current scope check, and Final Answer was not enabled. PEP R1 replayed consistently and the signal snapshot was unchanged; 0 new API calls. Recommendation: postpone paid model validation. [Bypass PoC](S3-simplified-mvp/experiments/analytical-table-bypass-poc/RESULTS.zh-TW.md)

### AI-272: Analytical table scope evidence chain (2026-12-08)

- With the Project Developer's authorization, AI re-verified the consolidated-scope evidence chain for the analytical table from the saved PEP 10-K. The p0275 cross-reference, table 14's Total and six segments, table 12 in the same section and R1 original-statement amounts cross-checked.
- Seven negative controls (the six segment rows and a Total without the cross-reference) were all rejected. The isolated proof checks scope only; the formal Scope Gate rejection was kept; 0 new API calls; not integrated. [Offline evidence chain](S3-simplified-mvp/experiments/analytical-table-scope-proof/RESULTS.zh-TW.md)

### AI-273: Analytical table scope proof handoff (2026-12-08)

- With the Project Developer's authorization, AI replayed the scope-proof handoff in isolation. The proof rebuilt from raw saved data was consistent, and 18 cases behaved as expected.
- The GAAP 2% observation for PEP's Total could be verified; wrong row, wrong period, an organic column passed off as GAAP, and unsupported causation all stayed rejected or as gaps. The historical 75/75 passages and PEP R1 were kept; 12 BC-47/48 pytest tests passed; 0 new API calls; formal Scope not connected. [Handoff validation](S3-simplified-mvp/experiments/analytical-table-scope-handoff/RESULTS.zh-TW.md)

### AI-274: Analytical table Mini validation (2026-12-08)

- With the Project Developer's authorization, AI ran one isolated PEP Mini validation on the saved 15 passages plus one flattened original table. Mini rated table 14 highly_relevant/Partial and quoted the whole table verbatim, but did not bind the consolidated claim to the Total row's GAAP column; the current scope check returned unconfirmed.
- No Sol or answer composition; formal fingerprints consistent. Separate ledger estimate USD 0.00664725. [Validation report](S3-simplified-mvp/experiments/analytical-table-mini-validation/RESULTS.zh-TW.md)

### AI-275: Row-level Mini comparison (2026-12-08)

- As instructed, AI ran the single row-level Mini comparison, keeping the original 15 passages, model, prompt and schema. The column header plus the Total row made the quotation land exactly on the original row, but Mini still rated it Context/Partial and the existing candidate threshold excluded it, so no verifiable consolidated cause resulted.
- One Mini call, ledger estimate USD 0.00629925; no Sol, Final Answer or retries. Per the stop condition, the recommendation was to pause automatic authorization and keep human review of the original table. [Result](S3-simplified-mvp/experiments/analytical-table-mini-total-validation/RESULTS.zh-TW.md)

### AI-276: Starbucks one-click source replay regression (2026-12-08)

- As confirmed by the Project Developer, AI used the saved SEC source text for a single Starbucks FY2025 one-click source-replay regression. 22/22 screening facts and 13/13 signals checked out, and 11 questions were selected automatically.
- Two Final Answers with three claims and five citations passed source checks; OCF/interest scope rejections and a revenue ranking gap were kept. 31 API calls, estimated USD 0.11408709; 60 formal file fingerprints consistent; not rerun. [Acceptance report](S3-simplified-mvp/experiments/sbux-source-replay-e2e/RESULTS.zh-TW.md)
- Follow-up at the Project Developer's request: added the nine-question strict/inclusive retrieval table, macro/micro averages and N/A rationale to the Starbucks report body, and added the Evaluation Scorecard to the S3 acceptance and comparison report rules in AGENTS.md. Saved outputs reused; 0 new API calls.

### AI-277: Investigation Report Composer v1 (2026-12-08)

- With the Project Developer's authorization, AI implemented a standalone pure-Python Investigation Report Composer v1. Source replay for five companies produced separate JSON/Markdown for 19/19 questions; 5/5 authorized claims, 2/2 reconciliations and 45/45 review sources could be checked, and no new causal claims were added.
- Full pytest 187 passed; the 60 formal core hashes were consistent; 0 API calls; no new end-to-end run. [Acceptance and full reports](S3-simplified-mvp/experiments/investigation-report-composer-v1/RESULTS.zh-TW.md)

### AI-278: Migration to LangGraph Company Graph and Question Subgraph (2026-12-08)

- With the Project Developer's authorization, AI migrated the formal S3 one-click entry point to a compiled Company Graph with a per-question Question Subgraph. Shared stages serve both the sequential CLI and the Graph; formulas, prompts, schemas and evidence rules were unchanged.
- Offline acceptance was equivalent for 17 Starbucks/PEP/KO questions plus no-signal and missing-data cases; single document indexing, routing, the Composer and the original reports checked out. Full pytest 192 passed; 0 new API calls; the old ledger was not written; no paid end-to-end run. [Graph, nodes and validation](S3-simplified-mvp/experiments/langgraph-modular-integration/README.zh-TW.md)

### AI-279: Formal LangGraph end-to-end run on Starbucks (2026-12-08)

- With the Project Developer's authorization, AI ran one formal LangGraph end-to-end run on a locked Starbucks SEC snapshot. Before and after migration, 22/22 financial facts, 13/13 signals, 11 selected questions and known retrieval recall matched; the filing was indexed once.
- A new Sol citation for OPM omitted the consolidated scope and the original Gate rejected known valid evidence; a differential replay reproduced it, recorded as BC-51. One new claim and three citations passed, and the Composer completed.
- 30 API calls, USD 0.11023359; fingerprints consistent; not fixed or rerun. [Acceptance](S3-simplified-mvp/experiments/sbux-final-langgraph-e2e/RESULTS.zh-TW.md)

### AI-280: Report presentation v2 (2026-12-08)

- With the Project Developer's authorization, AI improved the Composer's user summary, original-statement number formatting, evidence de-duplication and rejection reasons. Saved results for 22 questions (latest Starbucks Graph and pre-migration CLI) were checked one by one, keeping all original review statuses and authorizations.
- OCF p0327 merged into one card; DEBT kept the USD 7.90 million difference and other gaps. Formal judgements, retrieval, prompts and the Graph were unchanged; 0 new API calls. [Report comparison](S3-simplified-mvp/experiments/investigation-report-presentation-v2/RESULTS.zh-TW.md)

### AI-281: Q_REV_001 Mini support diagnosis; BC-52 (2026-12-08)

- At the Project Developer's request, AI analysed read-only the 15 saved Starbucks Graph Q_REV_001 passages and the Mini output, and confirmed that the consolidated change fact and segment causes were overrated as Supported as a whole.
- All three were rejected by the current scope check and there was no Final Answer; recorded as BC-52 (P2), pending acceptance on five unseen companies. The Composer's existing separation was sufficient to present this; no code changes, 0 API calls. [Diagnosis](S3-simplified-mvp/experiments/q-rev-mini-support-diagnosis/RESULTS.zh-TW.md)

### AI-282: Dynamic scope two-stage comparison (2026-12-08)

- With the Project Developer's authorization, AI fixed seven source definitions and nine authorization controls and compared Glossary, Scanner and Vector independently. Vector found CAT p0414 (rank 15) but Mini did not nominate it; both verified proposals were already discoverable by the existing Scanner, and no target candidate passed full applicability.
- Authorization was 1 TP, 0 FP, 6 TN, 2 FN for both groups. One query embedding and one Mini call, estimated USD 0.00505359; the formal flow was unchanged and the work ended per its stop condition. [Report](S3-simplified-mvp/experiments/dynamic-scope-two-stage/RESULTS.zh-TW.md)

### AI-283: MDLZ held-out end-to-end run (2026-12-09)

- The Project Developer confirmed the Golden criteria and approved a single MDLZ round of USD 0.50 only. AI froze the criteria and candidate version, and the formal one-click Graph source replay completed 7 questions in one run.
- 16/16 original-statement screening facts, 10/13 signals computable, and 4/4 claims and 7/7 citations checked out. CA/CL kept an original-statement composition gap, recorded as BC-53. Estimated cost USD 0.09157681; not rerun, and UNP/ORCL not started. [Acceptance](S3-simplified-mvp/experiments/mdlz-holdout-e2e/RESULTS.zh-TW.md)

### AI-284: BC-53 current subtotal boundaries (2026-12-09)

- Codex completed BC-53 using the original statement's main headings and the unique current subtotal. Claude's independent review found that groupings outside the first column could be skipped; after the Project Developer confirmed, Codex added a full-row blank check with positive and negative tests.
- Downstream replays of MDLZ's two objective questions both reached Answered. The runtime fingerprint and source pending review were saved; new API cost USD 0; no new end-to-end run. [Validation record](S3-simplified-mvp/experiments/bc53-current-subtotal-boundaries/RESULTS.zh-TW.md)
- Claude's second read-only review of BC-53 passed: offline counterexamples for spanning columns, `<th>`, `$`-only rows and blank separator rows behaved as expected; with the API blocked, the MDLZ objective-question replay was byte-identical to the saved artifacts; the 67 runtime files, compressed snapshot and tree hash all matched.
- The Project Developer agreed to freeze runtime SHA-256 `db64f0fd…` and assigned Claude to do it. Claude only updated the fingerprint status, recorded the acceptance artifact hashes and synced the handoff documents; runtime files unchanged, formal end-to-end not verified, 0 API calls. [Frozen fingerprint](S3-simplified-mvp/experiments/bc53-current-subtotal-boundaries/reviewed-candidate-fingerprint.json)

### AI-285: BC-53 close-out (2026-12-09)

- At the Project Developer's request, Claude closed out BC-53. The fingerprint gained 67 line-ending-normalized hashes and their tree hash `8c593f08…`, each checked against its Git blob; the freeze identifier `db64f0fd…` is unchanged.
- The RESULTS and bad-case text on duplicate subtotals and non-current items was rewritten.
- With the Project Developer's consent, the 2026-12-02 entries in the root-level `ai-assisted-development-log.md` were merged into this file unchanged and that file was removed. The root-level `diagnose_qca_output.py` was byte-identical to the copy in the experiment folder and was also removed.
- Runtime unchanged; 0 API calls.

### AI-286: UNP and ORCL offline preflight (2026-12-09)

- With Codex temporarily unavailable, the Project Developer had Claude take over the UNP and ORCL preflight. Result: partly met.
- With the Project Developer's consent, both companies' SEC Company Facts, submissions and FY2024 10-K were downloaded, with URLs and hashes recorded; the User-Agent was not written to any file.
- The frozen version `db64f0fd…` replayed the first half of the formal path offline, with 0 model and embedding calls. UNP fully met: facts 12/12, signals 5/5, 5 questions selected; BC-54 was judged not to affect the formal path. ORCL partly met: a different revenue concept, two-period candidates pending human approval (BC-55), 3 signals unavailable, selection unaffected.
- Corrected Codex's "12/12" claim and moved BC-54 after BC-53. Implemented by the same AI without independent review. [Results](S3-simplified-mvp/experiments/unp-orcl-offline-preflight/RESULTS.zh-TW.md)

### AI-287: BC-55 equivalent revenue concepts (2026-12-09)

- The Project Developer first approved ORCL's two revenue candidates, then adopted BC-55 automatic acceptance of same-value equivalent revenue concepts and refroze as `ddeed15d…`. Result: met.
- Implementation, A/B replay and freezing were done in another Claude session: full pytest 212 passed; UNP, MDLZ, SBUX and PEP first-half results were identical; ORCL's two-period revenue was accepted automatically.
- This session checked the fingerprint, confirmed the runtime files were consistent, and synced the handoff, log, index and bad cases. It also stopped a duplicate regression writing to the same path, so it would not overwrite the hashed regression.xml. 0 API calls; no independent review. [Validation](S3-simplified-mvp/experiments/bc55-equivalent-concepts/RESULTS.zh-TW.md)

### AI-288: Three-company frozen end-to-end runs (2026-12-09)

- With the Project Developer's approval, Claude ran formal end-to-end runs for MDLZ, UNP and ORCL in sequence on the frozen `ddeed15d…` with a shared runner. All three completed, and criteria facts and signals all matched; total USD 0.1026.
- Result: partly met. Answer content awaited human scoring and had no independent review. [Results](S3-simplified-mvp/experiments/three-company-frozen-e2e/RESULTS.zh-TW.md)

### AI-289: Evaluation Scorecard and BC-56 diagnosis (2026-12-09)

- Claude completed the Evaluation Scorecard offline from the saved three-company outputs and traced why each narrative question had no answer. It found an authorization rule miss (BC-56) and corrected the narrative count to 2/8.
- Result: partly met. Claim accuracy awaited human scoring, the retrieval sample was small, and there was no independent review. [Scorecard](S3-simplified-mvp/experiments/three-company-frozen-e2e/SCORECARD.zh-TW.md)

### AI-290: BC-56 company-level MD&A authorization (2026-12-09)

- As instructed, Claude implemented BC-56, adding company-level MD&A section authorization in `s3_scope.py`, with positive and negative offline replays: 8/8 improved, wrong authorizations 0/14.
- The Project Developer chose a paid re-recording of SBUX (USD 0.13) for the replay test, then agreed to freeze `ac22c780…` and rerun the three companies (USD 0.1192). Narrative answers 2/8 → 3/8; values and signals all correct.
- Result: partly met. The criteria were labelled by the implementer, there was no independent review, and human scoring was not complete. [Results](S3-simplified-mvp/experiments/three-company-bc56-e2e/RESULTS.zh-TW.md)

### AI-291: Human scoring and independent review package (2026-12-09)

- The Project Developer completed human scoring of the three-company runs. Result: met. Wrong authorizations 0, and every question with claims had correct citations; narrative coverage remains an MVP limitation.
- Claude wrote the scores into the Scorecard and traced UNP Q_OCF_001's partial mark to p0212 being blocked by the BC-56 heading list. Claude also built an independent review package (112 files with MANIFEST hashes); no API calls. [Scorecard](S3-simplified-mvp/experiments/three-company-bc56-e2e/SCORECARD.zh-TW.md)
- Claude then added the human scores and review records to the package and repacked it (117 files, MANIFEST verified). It also diagnosed UNP Q_OCF_003 and MDLZ Q_OPI_001 offline and proposed minimal fixes without changing the runtime; 0 API calls. Result: met (diagnosis); fixes not implemented. [Diagnosis](S3-simplified-mvp/experiments/post-ac22c780-diagnosis/RESULTS.zh-TW.md)

### AI-292: Workbench M1 (2026-12-10)

- On the Project Developer's instruction to start M1, Claude implemented M1 of the Streamlit Workbench on `feature/web-ui`: Overview, Investigation, Cached Demo, a startup fingerprint check and a Fluent-inspired light theme.
- Result: met (offline). AC1–AC5 and the automated tests for design sections 12.6, 12.7 and 9.4 all passed; 53 new tests, no API key needed. The runtime stayed at `382dd147` with no differences in `scripts/` or `src/`. The Cached Demo packages only the files the UI reads (about 1.6 MB), and local paths were removed from `settings.json`.
- Partly met: screenshots were only viewed in the built-in browser and not saved. No independent review; 0 API calls. [M1 results](S3-simplified-mvp/productization/M1-RESULTS.zh-TW.md)

### AI-293: M1 follow-up confirmations and M2 (2026-12-10)

- The Project Developer conditionally approved M1 and asked for six follow-up confirmations before M2. Result: met (offline).
- Follow-ups: the Cached Demo became 7 separately selectable saved results, adding the original SHW and VZ held-out runs (`bb9bd377`) unchanged; cited passages became readable offline in full, with the SEC link kept as a second option; a unified `.venv-app` environment runs core tests and AppTest together; Playwright driving local Edge saved 13 real Streamlit screenshots; a full metadata comparison table was produced (pending confirmation); 8 sensitive-information rules and their test results were documented.
- M2 delivered the Review Center (per-question decisions, Reviewer Notes, Report Approval Gate), append-only SQLite storage, an Audit Trail with a hash chain and SQLite anchor, and Reports with three downloads.
- AC6–AC10 added 30 tests, all passing; the full suite passed in the unified environment. The runtime stayed at `382dd147` (`fingerprint.py --check` ok), with no differences in `scripts/`, `src/`, `pyproject.toml` or experiment records.
- Limitations: tests not run in CI (Linux, Python 3.11); interactive AppTest excludes the header (a Streamlit test-tool limitation); download buttons were not clicked in a browser. No independent review; 0 API calls. Work stopped after M2 to wait for approval of M3. [M2 results](S3-simplified-mvp/productization/M2-RESULTS.zh-TW.md)

### AI-294: Workbench M3, controlled Live Analysis (2026-12-10)

- The Project Developer approved the M2 features and asked for M3 (metadata still pending independent confirmation). Claude implemented controlled Live Analysis against nine requirements. Result: met offline.
- Live runs the frozen one-click engine as a separate process and reuses the engine's own spending gate, with a hard cap of USD 0.20 per run; the estimated cost (USD 0.001–0.087, for reference only) and the hard cap are shown separately.
- Pre-run checks: Live switch, runtime, operator access code, one run at a time, no duplicate submission within 10 minutes, daily budget. States: running, succeeded, failed, timed out (stops the whole process tree), stopped at budget, interrupted.
- Cached Demo and Live results, run records and review data are separated; review data is isolated per reviewer workspace; Azure Easy Auth was kept as an interface only. A MOCK engine went through the real spending gate with the network blocked; 0 API calls.
- Also added the missing M2 browser download test (Playwright and Edge) and Windows/Linux CI workflows. The Audit Trail is always called tamper-evident, and self-entered names are labelled unverified.
- Full suite 461 passed (core 340, app 121), 0 skipped; ruff, demo-data and fingerprint (`382dd147`) passed; no differences in `scripts/`, `src/`, `pyproject.toml` or experiment records. 10 real M3 screenshots saved.
- Partly met: Linux CI not actually run (no remote or WSL), Azure interface not verified, real Live (paid API) not run. No independent review. Work stopped after M3 to wait for approval of M4. [M3 results](S3-simplified-mvp/productization/M3-RESULTS.zh-TW.md)

### AI-295: Push preparation and M4 run 1 (2026-12-10)

- The Project Developer conditionally approved M3 (actual Linux CI kept as an open acceptance item) and approved M4.
- Push preparation (not pushed): scanned all 2,156 blobs in Git history and found no real `.env` values, real keys or personal email; the only committers were the local Claude and Codex identities. Anomaly: 42 historical experiment records contain a local user folder path; they are original records, left unchanged pending a decision. `ci.yml` was changed to run only the Python 3.11 core tests, dropping repository-wide lint (the frozen runtime has 6,617 historical issues); a local Python 3.11 simulation passed 340 core tests. See [PUSH-PLAN](S3-simplified-mvp/productization/PUSH-PLAN.zh-TW.md).
- The metadata confirmation table ([METADATA-CONFIRMATION](S3-simplified-mvp/productization/METADATA-CONFIRMATION.zh-TW.md)) matched the JSON word for word.
- M4 run 1 (ORCL, real engine, through the Workbench in Edge): succeeded in 69 seconds with 0 model requests and an actual cost of USD 0.0000. The cause was verified: SEC's latest filing was the FY2026 10-K, none of the 13 signals triggered, and 0 questions were selected; the gate was not bypassed.
- Two Live display bugs found during the run (source label, cost seconds) were fixed with regression tests; 121 app tests passed; fingerprint `382dd147` ok.
- Result: partly met. Neither the paid API path nor the Live review flow was exercised (0 questions). Run 2 awaited the Project Developer's decision. No independent review. [M4 results](S3-simplified-mvp/experiments/m4-live-orcl/RESULTS.zh-TW.md)

### AI-296: M4 run 2 on SBUX (2026-12-10)

- The Project Developer approved M4 run 2 (SBUX, latest annual report, automatic selection; USD 0.20 per run, USD 0.40 total), the 0-question report approval, ignoring `.claude/`, and the CI fix on `main`.
- `main` commit `204ea26` brought in only `ci.yml` and `.gitignore`, without merging the Workbench; `feature/web-ui` also ignores `.claude/`. Not pushed.
- 0-question report approval: the reviewer must tick a confirmation statement and acknowledge each uncomputable signal, recorded in the audit; the screen and report list not-triggered and uncomputable signals separately. 126 app tests passed.
- Free screening (USD 0): SBUX FY2026 selected 5 questions, 3 of them RAG questions.
- Paid run: succeeded, engine 44 seconds, 12 model requests, actual cost USD 0.01127487. All 12 ledger entries matched a recalculation from usage; M4 total USD 0.01127.
- Live review: all 5 questions and the report were approved, the audit hash chain passed, and all 3 downloads were verified. Fingerprint `382dd147` ok; no differences in `scripts/`, `src/`, `pyproject.toml`. Choosing a historical fiscal year was recorded as a later feature.
- Result: met (real API). Observation: none of the 3 RAG questions had an authorized explanation, an engine judgement not addressed here. The actual OpenAI bill was left for the Project Developer to check. No independent review. M4 complete; waiting for UI/UX Refinement instructions. [M4 results](S3-simplified-mvp/experiments/m4-live-orcl/RESULTS.zh-TW.md)

### AI-297: Live launcher (2026-12-10)

- The Project Developer asked not to have to type PowerShell commands. Claude added `Start S3 Workbench (Live).cmd` and `app/tools/start_live.ps1`: on first launch it asks for the access code and stores only its SHA-256 in `.s3-live-code.sha256` (git-ignored), then opens Live Analysis with the real engine at http://localhost:8501. A desktop shortcut "S3 Workbench (Live)" was added.
- Verified with a test code on port 8599 (health 200), then shut down. Met (offline launch check; no paid run).

### AI-298: UI/UX Refinement phases 1–3 (2026-12-10)

- The Project Developer approved M4 and asked for UI/UX Refinement phases 1–3 in order.
- Phase 1 (`4534b87`): Evidence Decision Trace with 6 stages, question and evidence levels and 7 states, reading only existing records without inference or LLM; a reserved, fully disabled Human-supplied Evidence section; historical filing selection (latest or a specified year) through the existing graph entry, checking company, year and accession after a real run.
- Phase 2: expected a blue header (#0078D4), a more compact layout, question navigation and a tabbed trace; done. Acceptance found two layout problems, both fixed: text overlapping the component below after spacing was tightened (pointed out by the Project Developer), and crowded bars in two-row charts.
- Phase 3: full offline regression 479 passed; app 139 passed; fingerprint `382dd147` ok; no differences in `scripts/`, `src/`, `pyproject.toml`; demo data up to date. Edge browser acceptance (MOCK) covered all four pages and copies of the Cached Demo and the real M4 SBUX result; review, audit chain and the 3 downloads passed; AI JSON was byte-identical to the saved file; MOCK parameters for a specified SBUX FY2025 run were correct.
- Result: met (offline and MOCK). A real API run for a specified year was not verified. No paid API, not pushed, no independent review. [Results](S3-simplified-mvp/productization/ui-refinement/RESULTS.zh-TW.md)

### AI-299: Direct Answer (2026-12-10)

- The Project Developer approved the Direct Answer in principle and asked to resolve consistency problems first. Claude changed the display layer only.
- Added `app/s3_ui/answer.py` and `pages/answer_view.py`: each question starts with a direct answer assembled from fixed templates using only saved results. Numbers are the engine's original values, cause sentences are the engine's authorized claims, and gaps come from the recorded requirement statuses and reasons. Engine statuses are unchanged.
- VZ Q_CA_001: the original output was checked; all 5 rows shown were verified row by row. R1 was partial because 3 rows could not be verified and their names existed only in the reason text; R2 by engine rule requires R1 to pass, and the original record was generic RAG text. The screen now lists verified rows, unverifiable rows and unconfirmed checks separately.
- MDLZ Q_OPI_001: the partial answer's gap now quotes the engine's `open_questions` verbatim, fixing a wrong mapping in the mockup.
- Objective questions (CA, CL, OCF_003) now use financial-verification wording instead of RAG refusal text. Fixed metric matching in change questions (OPM used revenue YoY; NPM mixed in revenue).
- Check of all saved questions: of 31 saved questions (9 question types), 2 had engine-level inconsistency, both VZ CA. The other 8 question types had no saved output and were tested with synthetic data only. Core issues C1–C3 were recorded pending approval and not changed.
- Tests: 13 new, 1 existing assertion changed (an intentional behaviour change). Full regression 492 passed, app 152 passed; fingerprint `382dd147` ok; no differences in `scripts/`, `src/`, `pyproject.toml`.
- Result: partly met. Display-layer consistency was achieved; the 3 core issues await a decision. No API, not pushed, no independent review. [Results](S3-simplified-mvp/productization/ui-refinement/direct-answer/RESULTS.zh-TW.md)

### AI-300: Markdown report and V1.0 release preparation (2026-12-10)

- The Project Developer specified Markdown as the V1.0 report format (PDF and report design deferred), then freezing the application scope and preparing the release.
- Added `app/s3_ui/report_md.py`; `export.markdown_report` now has three parts: review status; a review edition with the same `answer.build()` Direct Answer as the page plus numbers and sources, authorized explanations, evidence assessment, decisions and notes, limitations and audit information; and the original AI report as a byte-identical appendix. AI JSON is unchanged, and the review package contains the same report.
- Tests: 16 new; full offline regression 508 passed. Real browser (MOCK): approval and downloads passed on all four pages for the Demo and the M4 Live copy; the report inside the package differs from the standalone download only in the audit event count.
- Application scope frozen as `9d2ef7cea150` (128 files) at commit `478f0e3`. Core `382dd147` ok; protected paths unchanged since M4; the 3 sensitive-information scan hits were all false positives.
- Result: met (offline and MOCK). No API, not pushed, not merged, no tag, no independent review. [Release preparation](S3-simplified-mvp/release-app-v1/RELEASE-PREP.zh-TW.md)

### AI-301: MSFT and NVDA Cached Demo (2026-12-10)

- The Project Developer asked to add MSFT and NVDA as primary Cached Demo companies, with free screening before any paid run. Claude ran M4's `screen_free.py` (frozen engine, spending cap of 1 nanodollar): 0 calls and USD 0 for both. MSFT FY2026 triggered 1 signal and selected Q_INV_001 and Q_REV_001; NVDA FY2026 triggered 3 signals and selected Q_OPM_001, Q_INV_001, Q_REV_001, Q_CA_002 and Q_CL_002. Estimated total USD 0.07–0.13. [Screening record](S3-simplified-mvp/productization/demo-msft-nvda/SCREENING.zh-TW.md)
- After the Project Developer approved the paid runs, Claude ran both through the `live_entry.py` one-click path (frozen core 382dd147, USD 0.20 cap per run): 27 calls in total, USD 0.052964, with the same selection as the free screening. All 7 questions had R1 supported and R2 unsupported, with no Answered; saved as is.
- Cached Demo: MSFT (default) and NVDA appear first in the menu with role `primary_demo`; the original 7 entries are unchanged. Verification: full offline regression 512 passed; Edge confirmed the default, menu order and 5 pages; the sensitive-information scan of new files had 0 hits. The application freeze was regenerated as `e28996c0836c` (153 files) at commit `c30fc36`. Met; not pushed. [Results](S3-simplified-mvp/productization/demo-msft-nvda/RESULTS.zh-TW.md)

### AI-302: Post-freeze bad case BC-64 (2026-12-10)

- As instructed, BC-64 (XBRL interest expense concept mapping) was recorded as a post-freeze bad case: MSFT and NVDA use `InterestExpenseNonoperating`, similar to Coca-Cola BC-39. Status: Open / Deferred to V1.1.
- `bad-cases.zh-TW.md` gained a "Found after V1.0 freeze" section, separate from pre-freeze bad cases, and `07-KNOWN-LIMITATIONS` gained a line. Documentation only; no code or API. Met.

### AI-303: Repository scope and deployment inventory (2026-12-10)

- Read-only, before pushing. Claude classified the 2,123 tracked files (about 107 MB) with `git ls-files`. `.env`, `.venv*`, `var/`, `*.sqlite`, `live-*/` and `.claude/launch.json` are all ignored, with 0 tracked.
- An additional scan of the 176 blobs after `df4bfe5` found no API key or SEC User-Agent values, only model names, which are not secrets. About 220 files needed for Docker were listed.
- No files deleted, moved or rewritten; not pushed. Met. [Inventory](S3-simplified-mvp/release-app-v1/REPOSITORY-SCOPE.zh-TW.md)
- The Project Developer approved the repository scope and accepted keeping the 42 historical records containing a local path as they are (private repository only). Existing documents keep their original language, with English standardization deferred to a future public portfolio repository; all tracked files and Git history are kept; the frozen core and app are unchanged, and post-freeze bad cases are deferred to V1.1. After the repository URL was available, the plan was to push per PUSH-PLAN, verify Windows and Linux CI, stop after CI, and get approval again before merging into main.

### AI-304: First push and CI fixes (2026-12-10)

- First push to the private repository: `ci.yml` passed on Linux; `app-ci.yml` failed on both platforms before tests ran. Linux: `ubuntu-latest` was already 26.04, which the pinned Playwright 1.55 does not support. Windows: `build_demo_data --check` needed git-ignored raw outputs.
- With the Project Developer's approval, only `app-ci.yml` was changed: Linux pinned to `ubuntu-24.04`, and the demo check switched to `app_freeze.py --check`. Core and app unchanged.
- Rerun on `0b6814e`: `ci.yml` (Linux) passed; `app-ci.yml` (ubuntu-24.04, windows-latest) passed runtime fingerprint, app freeze, lint and pytest. Tests depending on git-ignored saved data are skipped in CI; the Linux progress bar showed about 50 skips, but the exact passed/skipped counts could not be read from GitHub's log viewer and are unverified.
- Result: met (CI green). Not merged into main, awaiting approval.

### AI-305: Docker packaging (2026-12-10)

- As instructed, Docker packaging (part of V1.0 productization). The `deploy/docker-v1.0` branch was created from `1a55b80`, adding a `Dockerfile` (non-root user, HEALTHCHECK, `/data` volume), an allow-list `.dockerignore` (221 files, 3.14 MB), `deploy/requirements-runtime.txt`, `deploy/container_check.py` and `.github/workflows/docker.yml`.
- The allow-list simulation passed locally (runtime ok, demo pages working, data persisted). Docker was not installed locally, so `docker build` was not run and is unverified. Frozen core and app unchanged. Partly met. [Docker documentation](zh-TW/deploy/DOCKER.zh-TW.md)
- After the Project Developer approved pushing `deploy/docker-v1.0`, the GitHub Actions Docker acceptance (ubuntu-24.04) passed: build succeeded, 662 MB image running as non-root; the health check became healthy; inside the container the frozen core, 9 demo entries (default MSFT) and all four pages worked; no secrets or development files in the image; after deleting the container and creating a new one on the same volume, review decisions and audit records were still there. Met (in CI, not locally).

### AI-306: Azure deployment plan and read-only checks (2026-12-10 to 2026-12-11)

- Azure deployment plan (`deploy/azure/`), no resources created: Container Apps (Consumption, 0–1 replica) + GHCR + Azure Files (`nobrl`) + Log Analytics (capped) + budget, estimated USD 0.2–4 per month. Azure CLI was not installed locally; the commands were written but not run, pending approval.
- Read-only Azure check (Azure CLI 2.94.1), with no resources created or changed: allowed regions were eastasia, centralindia, malaysiawest, uaenorth and japaneast; Southeast Asia was not allowed, so East Asia was chosen. Spending limit on; cost this month 0. Three resource providers were unregistered, and the Container Apps environment quota showed 0 for an undetermined reason. The tenant does not allow users to register apps, so access control switched to an IP allow-list. The plan was updated to v2. Partly met: quota and budget creation unconfirmed.
- 2026-12-11, with the Project Developer's approval: registered Microsoft.App, Microsoft.OperationalInsights and Microsoft.Storage (all Registered). The quota re-read showed ManagedEnvironmentCount 0/1 in both East Asia and Japan East, so one environment could be created. No resources created. Met.

### AI-307: Public demo and password-protected Live access model, V1.0.1 (2026-12-11)

- At the Project Developer's request, a Public Demo + password-protected Live access model was proposed (`deploy/azure/ACCESS-MODEL-PLAN.zh-TW.md`). It found that `review.py` uses SQLite WAL, which is unsuitable on Azure Files (SMB). Proposal stage only.
- With the Project Developer's approval ("approved, implement and freeze V1.0.1"), it was implemented: new `app/s3_ui/access.py`; changes to review.py, live_runner.py, shell.py and pages/live.py. `S3_REVIEW_WRITES=session` keeps visitors' review writes in a per-session temporary sandbox, outside var. A PBKDF2 password unlocks the session server-side (`S3_ACCESS_TTL_S`), with lockout after 5 wrong attempts per IP or 30 in total within 15 minutes; writes after unlocking go to var/uat; Live requires an unlocked session on the backend; a monthly cap `S3_LIVE_MONTHLY_USD` (default 5); and `S3_SQLITE_JOURNAL` (DELETE in deployment). Without these environment variables, behaviour is the same as V1.0.
- Verification: 15 new tests; full offline regression 527 passed; ruff passed. Application freeze V1.0.1: app tree `ed668cbf377b` (154 files), previously e28996c0836c; core `382dd147` ok. `create_app.ps1` dropped the IP allow-list and sets the public-mode environment variables. Met (offline); Docker and cloud acceptance pending.

### AI-308: BC-65 recorded (2026-12-11)

- At the Project Developer's request, BC-65 was recorded: a consolidated revenue question retrieved product-level evidence (MSFT FY2026 LinkedIn). Added to the post-freeze section of the bad cases with a line in 07-KNOWN-LIMITATIONS. Documentation only; deployment not interrupted. Met.

### AI-309: Azure public demo deployment and cloud acceptance, East Asia (2026-12-11)

- East Asia, V1.0.1, Live off; recorded in `deploy/azure/CLOUD-ACCEPTANCE.zh-TW.md`. Public HTTPS and health check 200; the header showed 382dd147 verified with MSFT as default; container_check passed in the cloud; visitor writes went only to the session sandbox; Azure Files persistence held after a restart, with the DELETE journal in effect; a USD 10 budget was created (via REST). Largely met.
- Scale-to-zero acceptance, recorded afterwards: an HTTP scale rule was added and `create_app.ps1` updated. After the Project Developer closed all tabs, replicas dropped to 0 at 04:35 UTC; cold start took 36.7 seconds with a 200 response. An open tab keeps a replica running, recorded as a cost risk. Met.

### AI-310: V1.0.1 merged into main and tagged (2026-12-11)

- With the Project Developer's approval ("approved, merge into main and tag v1.0.1"): `deploy/docker-v1.0` (3b2c571) was merged into main with `--no-ff`, producing `38dfc24`; the merged tree is identical to the deploy branch. App freeze ed668cbf377b ok; core 382dd147 ok.
- Annotated tag `s3-workbench-v1.0.1` points to 38dfc24; main and the tag were pushed; `s3-mvp-v1` and `s3-workbench-v1.0` unchanged. Met.
- GitHub Actions on main (38dfc24): CI #16 and Workbench CI #14 (ubuntu-24.04 and windows) passed. The Docker and GHCR workflows run only on deploy/**, so they do not run on main. Met.

### AI-311: Live (mock) cloud security and cost-control acceptance (2026-12-11)

- With the Project Developer's approval, without paid API calls. L1–L8 all passed: refusal when locked, running after unlocking, one run at a time, duplicate requests blocked, UAT write isolation, session expiry, monthly cap, lockout after wrong guesses, and no secrets exposed.
- The Project Developer stored the password as a secret with `set_access_password.ps1`; it did not pass through Claude. After acceptance Live was turned off again and settings returned to defaults (revision 0000007).
- Three limitations recorded: mock costs are written to the ledger, Live history is visible to visitors, and lockout is per IP. Met.

### AI-312: Profile + PIN proposal, cancelled; V1.0.2 (2026-12-11)

- At the Project Developer's request, a Profile + six-digit PIN access model was proposed (`deploy/azure/PROFILE-PIN-PLAN.zh-TW.md`), not implemented. It found that Live history was visible to all visitors and could be opened directly with `?live=<run_id>`. A merge into main was interrupted by the Project Developer before it happened; only read-only git commands had run.
- As instructed, Profile + PIN was cancelled. Local commit f5178cc was reverted with git revert (315ff3e); it had never been pushed or deployed, so no data was affected.
- V1.0.2 instead removes only the Live operator name from all front-end output; the backend status.json and audit keep it. 533 tests passed; core unchanged; local acceptance met. Record: deploy/azure/V1.0.2-ACCEPTANCE.zh-TW.md.
- With the Project Developer's approval, V1.0.2 was deployed to Azure (revision 0000008, image 0600a2a43f25). Opening a Live run in the cloud as a visitor showed the result but not the operator name (neither in the page text nor the HTML); the backend status.json still keeps the operator; Live stayed off. Met.

### AI-313: V1.0.2 merged into main and tagged (2026-12-11)

- With the Project Developer's approval. The 4 workflows on f6bc958 (GHCR #9, Docker acceptance #11, CI #21, Workbench CI #19) and the 4 on 0600a2a all passed first.
- Merged with --no-ff, main = 499fa8d; tag s3-workbench-v1.0.2 points to 499fa8d. After merging, app freeze f025897932ec and core 382dd147 checks passed.
- CI on main (499fa8d): CI #23 and Workbench CI #21 passed. Met.

### AI-314: Real Live engine enabled in the cloud; ORCL acceptance (2026-12-11)

- With the Project Developer's approval. Result: succeeded in 68 seconds, 0 model calls, USD 0. ORCL triggered no investigation questions, so the OpenAI call path was not actually verified.
- No key in the logs. Live stays on (revision 0000010). Partly met: SEC retrieval and the run flow met; OpenAI calls unverified.

### AI-315: MSFT real Live acceptance failure (2026-12-11)

- Cause: OpenAI returned 403 "Country, region, or territory not supported"; East Asia (Hong Kong) is not in OpenAI's supported regions.
- Cost: settled USD 0, with USD 0.0017 marked as reserved in flight. Not met; the Project Developer needed to decide whether to move to a supported region.

### AI-316: Move to Japan East; MSFT real Live acceptance (2026-12-11)

- With the Project Developer's approval. The subscription allows only one environment, so the East Asia app and environment were deleted first after /data was fully copied (59 files).
- Three problems were handled: a CLI delete timeout, a variable-name case conflict in the configure script, and a failed first revision start.
- MSFT: succeeded, 10 model calls, USD 0.0106; no 403, key or hash in the logs. The new URL is under icystone-9425405e.japaneast; Live is on. Met. The East Asia storage and Log Analytics were not yet deleted.

### AI-317: Japan East merged into main; East Asia resources kept (2026-12-11)

- As instructed, the Japan East deployment scripts and the real Live acceptance records were merged into main with --no-ff, main = b1daeb4. After merging, app freeze f025897932ec and core 382dd147 checks passed. No code changed, so no new tag.
- Per the Project Developer's decision, the East Asia rg-s3-workbench (sts3wbpgo9ih original /data backup, law-s3-workbench) is kept for two weeks; on 2026-12-25 the Project Developer will be asked whether to delete it.
- CI on main (b1daeb4): CI #29 and Workbench CI #27 passed. Met.

### AI-318: FINAI rebrand (app V1.0.3), README and screenshots (2026-12-11)

- As instructed, the brand changed to FINAI (app V1.0.3), the README was rewritten and screenshots were retaken.
- UI (`app/s3_ui/shell.py`, `app/streamlit_app.py`): the header brand is "FINAI", the subtitle "Due Diligence Workbench", and the browser tab title "FINAI · Financial Due Diligence Workbench". The subtitle was first "Financial Due Diligence Workbench", but screenshots showed it wrapping and being clipped in the header, so it was shortened. No behaviour, identifiers, file names or core runtime changed; core fingerprint 382dd147 ok.
- App freeze: f025897932ec updated to 31e56833c7d2 (154 files, version 1.0.3), with a refreshes entry added.
- Tests: ruff check and format passed; full pytest 533 passed after the first change, and 533 passed again after the subtitle was shortened; app freeze 31e56833c7d2 ok, core 382dd147 ok.
- Screenshots: taken locally from the Cached Demo (review data written to a temporary folder, no model calls) in `docs/S3-simplified-mvp/productization/screenshots/finai-v1.0.3/`: a cropped hero image, Overview, Investigation, Review Center and Reports.
- README: README.md rewritten as FINAI; README.zh-TW.md became a summary; a new docs/README.md documentation index; docs/architecture.md gained a "Current architecture" section.
- Other documents: "S3 Workbench" in the titles of 13 documents became "FINAI". Not changed, because they record actual file names or history: the development log, the launcher file name `Start S3 Workbench (Live).cmd`, and the internal release name kept in the README.
- Result: met locally. Not committed or deployed; Azure still runs V1.0.2.

### AI-319: Annotated screenshots (2026-12-11)

- As instructed (option A: annotate in the browser at capture time; all 5 screenshots; keep the originals).
- New tool `docs/S3-simplified-mvp/productization/screenshots/finai-v1.0.3/annotate.py` adds numbered outlines and labels only in the screenshot browser, with space above each region for its label; the app is not modified. Colours match the README architecture diagram: blue deterministic, orange retrieval/LLM, grey dashed information gap, green human. Each screenshot is saved both as the original and as `-annotated.png`.
- Two problems fixed: the original capture tool's `/overview` path opened a "Page not found" dialog, so the Overview is now captured from the home URL and its original was retaken; the Review Center's "Human decision" matched a table column header, so matching is now limited to section headings.
- The README uses the annotated screenshots with numbered legends and links to the originals. Captured locally from the Cached Demo, with review data in a temporary folder and no model calls. Met locally; not committed.

### AI-320: Evidence Decision Trace screenshot (2026-12-11)

- As instructed, an Evidence Decision Trace screenshot for MDLZ Q_OPI_001 was added (original and annotated). `annotate.py` gained `trace()`: it switches to the Evidence Decision Trace tab, expands both sections and crops to the findings area, with 7 annotations coloured by Python or LLM. All 6 screenshot sets were retaken for consistency.
- Correction found through the trace: the README example said "no authorization result was saved for the candidate passages", which was imprecise. The trace shows that MINI rated p0347 and p0352 Supported; Python routing escalated the question to SOL because of T3 (unknown source basis); SOL found that the passages state the decline without explaining it and rated them Unsupported, so they were not passed to authorization. The README was corrected; the recorded result (Partially answered) is unchanged. Met locally; not committed.

### AI-321: README layout, full Chinese README and new opening (2026-12-11)

- As instructed, the README screenshot section became a thumbnail layout (option A): a large Evidence Decision Trace image, three-column thumbnails for Overview, Review Center and Reports, and no collapsed section.
- As instructed, `README.zh-TW.md` was rewritten from a short summary into a full Chinese version of the English README: 13 sections and 5 images, with the same figures, limitations and held-out results as the English version, and section anchors using Chinese headings. Link check: 0 broken.
- The opening of both READMEs was replaced with the version confirmed by the Project Developer, in three paragraphs: the core challenge of financial analysis; FINAI's role (screening signals and linking them to 10-K explanations, and stating gaps explicitly instead of inferring); and its methods and goals. It sits below the title and above the badges. "Improving efficiency" is stated as an aim, not a measured result. Met locally; not committed.

### AI-322: README section 5 rewritten as three diagrams (2026-12-11)

- As instructed, section 5 of both READMEs became three diagrams. 5.1 Company Graph and 5.2 Question Subgraph were drawn from a read-only check of `scripts/s3_workflow/company.py`, `question.py` and `routing.py`; for readability, `r2_registry`, `r3` and `registry_finalize` were merged, and the cash-flow reconciliation path and evaluation-error branch are described in the caption instead of drawn.
- 5.3 Data flow was checked against the actual behaviour of `run_s3_mvp.py`, `app/s3_ui/live_runner.py` and `review.py`: passages, the question and verified figures (as context) are sent to OpenAI; per-run cost is recorded in `runs/<id>/ledger.sqlite` and daily/monthly limits in `budget.sqlite`; the audit trail is in `/data/audit`.
- Two descriptions corrected: the Question Subgraph was described as "dispatched" to each question, but it is a loop that runs one question at a time; the final answer was described as "template-based, not model text", but the `final_answer` node has gpt-5.4-mini write claims from authorized evidence only, citation IDs are checked, and the deterministic report composer then assembles the report. README sections 4 and 6 and `docs/architecture.md` were corrected.
- Checks: the Mermaid diagrams were rendered in a local browser with mermaid@11, and all 8 (4 per language) had no syntax errors. Left-to-right diagrams were about 2,400 px wide and would shrink to unreadable size on GitHub, so all three were changed to top-down layout with rounded boxes instead of decision diamonds. Link check: 0 broken. Met locally; not committed.

### AI-323: Planned features added to the README roadmap (2026-12-11)

- As instructed, three items were added to "Proposed future opportunities" in section 11 of both READMEs: Guide Mode, Human-supplied evidence, and reusable investigation directions.
- The content follows `docs/requirements.md`, `docs/roadmap.md` and the planned tab in `app/s3_ui/pages/trace_view.py`, and is clearly marked as designed but not implemented, with scope and release undecided. Met locally; not committed.

### AI-324: Development log reorganized in English (2026-12-11)

- As instructed, this log was translated into English and every entry was converted to one format: a numbered `AI-NNN` heading with the date where recorded, followed by short bullets. Entries are numbered in chronological order; the earlier reverse-ordered entries were put in order.
- Removed as not belonging in a development log: the "interview disclosure" and "presentation disclosure" fields, the principle about presentations, the outdated list of "items to record once completed" (RAG, LangGraph, Streamlit and Azure have since been done), and the old Chinese entry template, which is replaced by the format above. Raw JSON outputs in two entries were replaced by summaries of their results.
- Facts, figures, costs, failures and limitations were kept; related entries recorded on the same day were grouped, and loose follow-up bullets were given their own entries. No other files changed.

### AI-325: Signals and questions reference (2026-12-11)

- As instructed, added `docs/signals-and-questions.md`, an English reference of the 13 screening signals (formula, threshold, questions selected) and the 15 automatically selectable investigation questions with their evidence requirements, plus the two conditional questions that are never auto-selected.
- Content was read from the frozen code and data only: `signals.py` for formulas and thresholds, the S3 question bank JSON for mappings and requirements, and `s3_question_selection.py` for the two special cases (`revenue_profit_divergence` adds operating-income or net-income questions only for the item that fell; `low_interest_coverage` records a financial observation and selects no question). No code was changed.
- The documentation index linked "Question bank" to the older v3 investigation directions, which use pre-S3 question IDs; it now points to the new reference. Both READMEs gained a short list of the 13 signals with thresholds in section 4 and a link in section 12.
- Checks: link check on the new page, both READMEs and the documentation index. Met locally; not committed.

### AI-326: Archived Cached Demo results hidden from the selector (2026-12-12)

- As instructed, the four development and re-run results (UNP, ORCL, and the SHW and VZ re-runs on `1c7a5f6b`) are hidden from the saved-result selector by default; no demo file was deleted. The selector lists 5 results: MSFT, NVDA, MDLZ and the original SHW and VZ Held-out results.
- Change: `build_demo_data.py` marks the four entries `archived`, and `catalog.json` was regenerated with that flag (only the flag changed). The header selector in `shell.py` filters archived entries unless the new "Archived" checkbox is ticked or an archived result is already open, so a direct link such as `?run=ORCL-1c7a5f6b` still works. The MOCK engine, tests, screenshots and metadata that reference these results are unchanged.
- Verification: in the browser (Cached Demo only, no model calls) the menu showed 5 results by default and 9 with the box ticked, and the direct link opened ORCL. `build_demo_data.py --check` reports up to date. All 193 tests in `tests/app` ran without a failure; a later full run (engine and app) recorded **533 passed**, 0 failed, 0 skipped. Ruff is not installed in this environment, so lint was not run.
- App freeze refreshed from `31e56833c7d2` to `4c39de76a2d3` (154 files, version 1.0.3, refresh reason recorded); `scripts/`, `src/` and `pyproject.toml` unchanged. Not committed or deployed; Azure still runs V1.0.2.

### AI-327: Pre-commit documentation refresh (2026-12-12)

- As instructed, corrected four documents that no longer matched the current state before committing.
- `docs/architecture.md`: separates the repository version (V1.0.3, app freeze `4c39de76a2d3`) from the deployed V1.0.2, and describes the Question Subgraph as running one question at a time.
- `docs/S3-simplified-mvp/S3-HANDOFF.zh-TW.md`: added a "current state (2026-12-12)" section with the deployment, freeze, Cached Demo behaviour and open items; the older sections are marked as history.
- Both READMEs: the Cached Demo row describes the default selector list and the "Archived" checkbox.
- `docs/roadmap.md`: added a current status section and removed the outdated note that Agent and evidence retrieval were future work. The original plan below it is unchanged.
- Checks: full offline suite 533 passed; links in the edited documents resolve. Met locally; not yet committed at the time of writing.

### AI-328: README restructured as a portfolio page (2026-12-12)

- As instructed (after commit `8cbc322`), rewrote `README.md` and `README.zh-TW.md` around the hiring-reviewer reading path: concise opening, highlights with a validation snapshot that states the failures, business value, one investigation example, walkthrough, capabilities, design decisions, one high-level architecture diagram, evaluation findings, governance, stack, getting started and limitations. Detailed diagrams, stage traces, legends and release checks moved into collapsible sections.
- Example correction: in cached run `MDLZ-da2f8ed9` the driver passages p0349 and p0350 were retrieved; the second review did not accept them. The limitation shown is therefore evidence assessment, not retrieval. The statement that the MD&A does contain the drivers rests on the Project Developer's review of an earlier run (`ac22c780`). A fully answered case (`Q_OPM_001`) from the same cached run was added.
- "17 passages vs top 15" is explained: top 15 plus 2 passages added after a causal lead-in (BC-58). MINI, SOL, R1–R3 and evidence authorisation are now defined.
- Related edits: signal 3 area label changed from "Earnings quality" to "Profitability" in `docs/signals-and-questions.md`; removed the interview-slide wording from the chapter plan in `docs/roadmap.md`.
- Result: default visible prose (rendered text, diagrams excluded) is about 30% shorter in English and 32% shorter in Chinese; total content is about 8–14% shorter. No code, evaluation record or deployment configuration was changed.
- Checks: 39 local links and anchors per README resolve; `<details>` tags balanced; all 10 Mermaid diagrams render with mermaid@11 locally (GitHub rendering not yet checked); live health endpoint returned 200 after a 31.9 s cold start. Not committed or pushed, pending the Project Developer's review.

### AI-329: V1.1 cross-company robustness review (2026-12-12)

- As instructed, reviewed architecture and bad cases before any BC-59/60 implementation. New document: `docs/S3-simplified-mvp/V1.1-CROSS-COMPANY-ROBUSTNESS-REVIEW.zh-TW.md`. No application or engine code, bad-case status, evaluation record or deployment changed; no paid model call; nothing committed or pushed.
- Reproduced offline on saved filings (temporary copies and in-memory patches only). BC-59: the SHW title "STATEMENTS OF CONSOLIDATED INCOME" is not recognised, and `verified_revenue_fallback` compares amounts as strings ('23574300000.0' against '23574300000'); addressing both in the probe recovered revenue and net income and selected Q_AR_001 and Q_REV_001. BC-60: `CONSOLIDATED` in `s3_scope.py` does not match "consolidated operating revenues".
- New finding, not yet in the bad-case log: SHW passage p0260 (Paint Stores Group sales) would be authorised as company-level if nominated as direct. Model nomination was not tested.
- Recommendation: no LLM statement-mapping fallback in V1.1 unless a no-cost extraction evaluation on new companies shows material residual failures; concept reuse only through a reviewed, versioned registry that is re-validated per filing.
- Limits: probes cover SHW and VZ; scope replay covers 41 saved decisions; no end-to-end narrative run; BC-01 to BC-23 were classified from their records, not retested.

### AI-330: LLM-assisted statement identification assessed (2026-12-12)

- Request: evaluate a conditional LLM fallback for primary-statement identification only, with concept mapping deferred; update the V1.1 review and roadmap; no code, paid calls, commit or push.
- Read-only probe of public SEC pages for 10 saved filings: `FilingSummary.xml` statement classification plus concept overlap located all 30 primary statements without title matching or a model. It agreed with the current finder on the 27 it locates uniquely and resolved SHW income and KO's two ambiguous statements. Record: `docs/S3-simplified-mvp/experiments/statement-role-probe-2026-12-12/RESULTS.zh-TW.md`.
- Recommendation: add the declared classification to the enhanced deterministic version; build the LLM fallback only if unresolved statements on unseen companies reach the proposed threshold.
- Limits: none of the 10 companies is held out; no human-verified statement reference was built; KO's two selections are unverified.

### AI-331: V1.1 documents committed and baseline sampling rule drafted (2026-12-12)

- As instructed, corrected the README wording "0/4 answered" to "0/4 answered validly" (VZ net income produced an answer that was wrongly authorised), then committed the README rewrite, V1.1 review, probe record and roadmap locally on `deploy/docker-v1.0`. Not pushed.
- Wrote `docs/S3-simplified-mvp/experiments/v1.1-baseline/SAMPLING-RULE.zh-TW.md` before drawing any company; status is pending the Project Developer's confirmation. No new company filing was read.

### AI-332: V1.1 baseline sample drawn and reduced to five (2026-12-12)

- Drew 10 diagnostic and 9 confirmation companies with seed `62ed4fa`; ExxonMobil was replaced because its current CIK has no 10-K. Only SEC submissions metadata was read.
- As instructed, reduced the current diagnostic run to five before reading any filing: MSI, WST, RCL, RTX, DVN (same hash order, one per sector; the sector condition was added after the names were known). The other five stay reserved. No extraction run yet; list not yet committed.

### AI-333: V1.1 baseline restored to ten companies (2026-12-12)

- As instructed, restored the ten diagnostic companies (the five-company reduction no longer applies) and limited this round to financial value extraction. Committed locally before reading any filing; not pushed.

### AI-334: V1.1 baseline extraction on ten unseen companies (2026-12-12)

- Location: `docs/S3-simplified-mvp/experiments/v1.1-baseline/`. Frozen engine, extraction stages only, no model calls, no engine change.
- Expected: 11 metrics for two periods per company (220 values, including items a company may not report). Actual: 91 obtained; 7 of 10 runs completed; 37 of 130 signals computable.
- Three companies stopped entirely: NOC (prior cover date `12/31/2024` unsupported), ED (combined filing, subsidiary CIK taken), TKO (Company Facts CIK is a string). WST and GIS revenue was dropped by the string amount comparison already noted under BC-59.
- Status: results recorded; values and missing-value causes await the Project Developer's verification; nothing fixed; not committed or pushed. Raw downloads are about 110 MB.

### AI-335: V1.1 baseline preserved, Bad Cases registered and remediation plan drafted (2026-12-12)

- Restored two sections missing from the working copy of the sampling rule (present in `6c9ed39`; who removed them is unknown).
- Added MANIFEST.json, FAILURES.json and reviewer columns to VALUES.csv; separated raw retrieval rate (91/220) from verified coverage and accuracy (both not yet available). Re-retrieved the NOC prior 10-K, which the run had not saved.
- Registered BC-66 to BC-75; added notes to BC-59 and BC-64 without changing their status. Designated the ten companies as the Diagnostic Set.
- Wrote `docs/S3-simplified-mvp/V1.1-REMEDIATION-PLAN.zh-TW.md`. No engine change, model call, deployment or push. Implementation needs separate approval.

### AI-336: Invalid company-count amendments removed from the sampling rule (2026-12-12)

- The Project Developer had removed the two amendments about reducing and restoring the company count and confirmed they are invalid. Claude had restored them in AI-335; removed them again, together with the reference in the company list. The sample stays at ten companies. Earlier versions remain in commit `6c9ed39`.

### AI-337: V1.1 solution design restated around four principles (2026-12-13)

- The Project Developer set four principles: deterministic code before LLM; filing structure before keyword lists; abstain rather than state uncertain facts; regression after every fix. Rewrote `docs/S3-simplified-mvp/V1.1-REMEDIATION-PLAN.zh-TW.md` accordingly; stages now tighten authorisation before loosening it.
- Offline read-only probe: SHW's XBRL segment members name all three business groups found in its text, so BC-75 can be addressed without a "Group" keyword. VZ short forms, generic member names (MSI, UNP) and filings without members (DVN, RCL) limit it to an additional veto.
- Planning only: no engine change, model call, deployment or commit. Segment-veto and line-label rules are untested.

### AI-338: Fifth principle added: consider the LLM for semantic problems (2026-12-13)

- The Project Developer asked that semantic problems be assessed for an effective LLM solution instead of adding more Python. Added section 2.1 to the V1.1 remediation plan: scope and metric attribution become a shadow-mode experiment with keep/reject thresholds; the line-label rule for BC-60 is dropped in favour of it.
- Flagged that this would change the existing control that a model cannot overturn a Python refusal (BC-50), for the two semantic check types only; it needs explicit approval. Concept mapping stays deferred.
- Planning only; no engine change or model call.

### AI-339: Shadow-mode design for LLM semantic judgement (2026-12-13)

- The Project Developer approved, subject to shadow-mode evaluation, letting the LLM override rejections that come solely from semantic keyword rules, with eight conditions. Updated the V1.1 remediation plan: overridable versus hard checks, structured output, escalation, dataset (about 216 items), acceptance criteria and estimated cost (about USD 12-14, stop at USD 25; not measured).
- Recommended keeping BC-61 unconfirmed-basis and filing-glossary subset rejections hard in this phase. Nine further companies proposed for semantic held-out; the nine confirmation companies stay reserved.
- Planning only; no paid call, engine change or commit.

### AI-340: Ten-item semantic shadow pilot (2026-12-13)

- Approved with a USD 0.5 cap. `docs/S3-simplified-mvp/experiments/v1.1-semantic-shadow/pilot.py` called Mini and Sol once on ten saved items: 20/20 calls succeeded, estimated USD 0.071 at unofficial list rates.
- Not an accuracy evaluation (no prior labels). On two items with earlier adjudications (CAT p0342, MDLZ p0349) Sol agreed and Mini answered `aligned`, which would not trigger escalation.
- Harness limit: the lead-in context was empty for 9 of 10 items because only saved candidates were searched. No engine change or commit.

### AI-341: Shadow-mode evaluation plan revised to four architectures (2026-12-13)

- After the pilot, revised section 9 of the V1.1 remediation plan: Mini only, Sol only, Mini-to-Sol on aligned and uncertain, and independent evaluation with disagreement unauthorised. All four derive from one blind Mini and Sol call per item. Added labels fixed before model runs, quotas for positive and negative cases, full paragraph context and filing definitions, hard constraints, a simplest-architecture tie-break, and costs (about USD 15 lean, 19 full; not measured).
- Corrected the previous version: the confidence bound may use held-out negatives only.
- Planning only; no paid call, engine change or commit.

### AI-342: Budget-limited shadow experiment (2026-12-13)

- The Project Developer rejected the USD 15-19 estimate and set a USD 2 target and USD 3 hard limit. Redesigned section 9: 100 labelled cases (30 development, 70 held out), one blind Mini and Sol call per case, 12 high-risk cases repeated, about 376 API calls and USD 1.72 expected (about 2.8 high), enforced by the existing pre-dispatch budget gate.
- Framed as architecture screening; about 40 held-out negatives only bound false authorisation near 7%.
- Offline worst case: with per-passage calls at 10 links, only Mini at typical size stays within USD 0.20 per analysis, so production needs batched or budget-bounded judging that can only reduce authorisations.
- No paid call or engine change.

### AI-343: Development cases prepared for human labelling (2026-12-13)

- Added `build_dev_cases.py`, `dev-cases.json`, `DEV-CASES.zh-TW.md`, `LABEL-GUIDE.zh-TW.md` and a blank `DEV-LABELS.csv`: 30 cases (12 historical bad-case passages, 12 saved nominations, 6 authored fictional). No label pre-filled, no model call; the case file shows no rule or model result.
- Two older cases (CAT p0342, AAPL p0287) have no saved filing, so no neighbouring paragraphs; the CAT MP&E definition was copied from earlier experiment records.
- Plan and pilot records committed locally, not pushed.

### AI-344: Development-round runner prepared, paid run not executed (2026-12-13)

- The Project Developer approved the budget-limited design (USD 2 target, USD 3 limit). Added `experiments/v1.1-semantic-shadow/run_shadow.py`: one blind Mini and Sol call per development case through the unchanged budget gate (ledger cap USD 2.9), no repeat of finished calls, four architectures derived by script.
- Offline checks with a fake transport passed (60 calls, no repeat, gate stops before dispatch, scoring on a constructed example). `--run` refuses because 30 of 30 labels are blank. No paid call.
- Not yet applied: deterministic hard controls and current-rule comparison (model-level scores only). Uncommitted.

### AI-345: Development labels recorded (2026-12-13)

- The Project Developer reviewed and approved the 30 development labels and had Codex enter them (8 authorise, 22 reject). Recorded in `DEV-LABELS.csv` with the Project Developer as labeller; the file Codex produced is kept as `DEV-LABELS-CODEX-ENTRY.csv`.
- Correction: an earlier version of this entry (commit 44bbbd6) described them as an AI draft accepted unchanged; the Project Developer corrected this.
- The first paid run was interrupted by the Project Developer: 3 calls settled (about USD 0.015 at gate rates), 1 Sol call left in flight (USD 0.079 reserved, billing unknown).

### AI-346: Semantic shadow development round (2026-12-13)

- Resumed the interrupted run on the Project Developer's instruction: 30 cases, one Mini and one Sol call each. Model-level results: Mini 5 false authorisations of 22 (all answered `aligned`), Sol none; no false rejection of 8 positives by any design. Ledger USD 0.349 plus USD 0.079 reserved for the interrupted call.
- Fixed three defects in the grounding check found after seeing results, and rescored saved answers without new calls; one Mini false authorisation (D27) had been blocked only by the defect.
- Development data, one run, Codex-entered labels approved by the Project Developer; hard controls and rule comparison not yet applied. Results in `DEV-RESULTS.zh-TW.md`. Uncommitted.

### AI-347: Hard constraints, rule comparison and freeze (2026-12-13)

- `hard_controls.py` replays the engine's own rule functions offline. On the 30 development cases: current rules 6 false authorisations and 3 false rejections; with hard constraints Mini 4 and 1, Sol, cascade and independent 0 and 1. The one shared rejection (D20) is a label that conflicts with the BC-61 accounting-basis constraint; label unchanged.
- Added 20 regression tests for the citation check (all pass) and froze prompt v1, schema, model settings and grading code (`FREEZE.json`).

### AI-348: Held-out candidates prepared, unlabelled (2026-12-13)

- Reproduced the confirmed baseline lists with the same seed, then drew NFLX, TJX, HRL, WMB, CVS, LUV, FFIV, BALL and FE (HONA skipped) and downloaded their latest 10-K (34.7 MB, git-ignored). Retrieval and Mini nomination used the engine's own functions: 27 calls, 43 quotes, 3 not verbatim and excluded.
- 50 cases (36 natural, 14 authored after the freeze), below the planned 70; `HELDOUT-LABELS.csv` left blank. No judge model run on them. Label guide now states that net income means attributable to parent.
- Spend so far at most about USD 0.65 (gate ledger plus pilot), within the USD 3 limit. No core engine change or deployment.

### AI-349: Held-out semantic evaluation (2026-12-13)

- On the Project Developer's instruction, committed the developer's 50 labels and the fixed inputs, then ran 148 calls (0 errors). System results (34 negatives, 16 positives): current rules 9 false authorisations and 11 false rejections; Mini 13 and 3; Sol, cascade and independent 1 and 4.
- No architecture passed the preset gate of zero false authorisations, so the plan keeps the current rules. Not done: manual evidence review and hard-constraint injection test.
- Found two false-rejection behaviours in existing deterministic controls: `prior_only_disclosure` on a current-year sentence that names only the prior year, and unqualified net income rejected when the statement has no noncontrolling-interest line. Spend at most about USD 1.41. No engine change.

### AI-350: Confusion matrices from saved answers (2026-12-13)

- Added `confusion.py` and `CONFUSION-MATRICES.zh-TW.md`: raw Mini and Sol verdicts (no Python check), then rules and four designs after the citation check and hard constraints. Offline; no API call, prompt or engine change.
- Held-out: Sol raw TP 15, TN 31, FP 3, FN 1; Sol system TP 12, TN 33, FP 1, FN 4. Hard constraints corrected H14 and H16 and wrongly rejected H05, H33 and H34. Results and matrices committed locally, not pushed.

### AI-351: Recorded the cascade-cost finding (2026-12-13)

- Added `V1.1-ARCHITECTURE-DECISIONS.zh-TW.md` (ADR-V11-001) with data, calculation, sensitivity and limits; linked it from the held-out results, remediation plan and the decision table in `docs/architecture.md`; added a short finding to both READMEs.
- Figures recomputed from saved answers: USD 0.0070 against 0.0061 per judgement, escalation 39/50, break-even about 62%. At the budget gate's conservative rates the gap is about 2%. Scoped to the tested policy and workload. No API call or engine change. Uncommitted.

### AI-352: README engineering decision section; Sol Only as development candidate (2026-12-13)

- Replaced the short finding in both READMEs with a section comparing rules and four designs on the 50 held-out cases, separating system-level from raw model results and stating that the cost figures cover one judgement, not a full analysis.
- Recorded the Project Developer's decision (ADR-V11-002) to keep Sol Only as the primary development candidate; not adopted, engine unchanged. No API call. Uncommitted.

### AI-353: Cost breakdown table in README; rounding correction (2026-12-13)

- Added a per-passage cost breakdown (Sol only against Mini → Sol, break-even, price sensitivity, latency) to both READMEs.
- Corrected the cascade cost from USD 0.0071 to 0.0070 (computed 0.007043; the earlier figure summed rounded parts) in the READMEs, decision record, held-out report and log. The 16% difference is unchanged. Uncommitted.

### AI-354: Evidence review sheet prepared (2026-12-13)

- Added `HELDOUT-EVIDENCE-REVIEW-SHEET.zh-TW.md`: the 15 should-authorise held-out cases that Sol authorised, for the Project Developer to check field evidence. Review not yet done. Uncommitted.

### AI-355: Recorded the AI-assisted evidence review (2026-12-13)

- All 15 should-authorise cases Sol authorised marked as supported, as supplied by the Project Developer, with the stated grounding rationale. Recorded as AI-assisted and awaiting human confirmation, so the pre-set human-review criterion is not yet met.
- No score, label, prompt or engine change. Uncommitted.

### AI-356: Evidence review attribution corrected (2026-12-13)

- The Project Developer clarified that they did the review themselves and used AI only to write up their reasoning. AI-355's "AI-assisted, awaiting confirmation" status is superseded: reviewer is the Project Developer, 15/15 supported, so the evidence criterion is met for Sol (and the cascade, which uses Sol's evidence). Not reviewed for Mini-based designs. Overall gate still fails (H32). Uncommitted.

### AI-357: Hard-control injection test and H32 analysis (2026-12-13)

- Added `hard_injection_test.py` (offline). Expected: every injected violation rejected. Actual: 10 of 12; a quote about another company and a quote about a year older than the prior period were authorised. Gate criterion failed for all model designs. Company identity is not checked per sentence, and `prior_only_disclosure` covers only the prior year (from code reading, not reproduced in a live analysis). Status: open.
- H32: the quote is a bare lead-in ending in a colon. A candidate veto on colon-ending quotes hits 4 of 100 saved cases, all negatives. Post-hoc, not implemented, needs new held-out data.
- No API call, engine or frozen-file change. Uncommitted.

### AI-358: Evidence authorisation redesign plan (2026-12-13)

- Added `V1.1-AUTHORIZATION-REDESIGN.zh-TW.md`: the Project Developer's proposal checked against the engine (reuse, changes, redundant heuristics, phases, cost, regressions, acceptance). Proposed only, not approved.
- Open decisions: splitting the injection criterion, the H49 standard, and skipping assessment instead of aborting when budget runs short. Cost figures are unmeasured estimates.
- Read-only review of code and saved answers; no API call, engine change or deployment. Uncommitted.

### AI-359: Gate prototype, criteria frozen (2026-12-13)

- The Project Developer adopted all three open decisions and set a spending ceiling read as USD 3 for the new paid experiments (per-analysis USD 0.20 unchanged).
- Added `experiments/v1.2-authorization-gate/` (criteria, six-dimension format and batched payload, deterministic gate with affordability check, 27 offline tests passing). Fake model answers only; semantic behaviour untested.
- Finding: the engine's gate would reserve about USD 0.09 to 0.14 per batched call (estimated from rebuilt requests), so under USD 0.20 later questions would often go unassessed. Status: open.
- No API call, engine change or deployment. Uncommitted.

### AI-360: P2 batched six-dimension run failed the gate (2026-12-13)

- 60 paid Sol calls on existing cases (ledger USD 0.73, cap raised by the Project Developer from 1.00 to 1.50 before the first call). Frozen before running.
- Expected: no false authorisation and at most half of the current rules' false rejections. Actual on the 50 held-out: TP 9, TN 33, FP 1 (H11), FN 7; worse recall than v1.1 Sol Only (TP 12, FN 4). Status: failed.
- The deterministic gate changed no decision. Design defect: the gate requires an aligned period although the criteria say an unstated year is not a conflict. Relaxing it offline adds a false authorisation (H20).
- H11 needs re-adjudication as an evidence set. No engine change or deployment. Uncommitted.

### AI-361: Workbench CI lint fix and public links (2026-12-14)

- Expected: green badges on the now public repository. Actual: `Workbench CI` failed on one 106-character line in `app/s3_ui/shell.py` (present since 8cbc322). Split the line and refreshed the app freeze from `4c39de76a2d3` to `5e511e3973ba`; core runtime unchanged, nothing deployed.
- Same day: the Project Developer made the repository and the GHCR package public and removed the registry credential from the Azure app, so the pull token no longer matters; the demo answered 200 afterwards.

### AI-362: FINAI V1.0.3 deployed to Azure (2026-12-14)

- On the Project Developer's approval, updated the container app image to `0107367d7888` (revision `s3-workbench--0000003`), from `0600a2a43f25` (V1.0.2). No new resource, no model call.
- Checked: revision Healthy, health 200, title and header show FINAI, runtime 382dd147 verified, Live on, Overview and Investigation of the default cached result render with no console errors. Not re-run: full cloud acceptance (password unlock, Live run, review persistence, report download).
- Updated both READMEs, architecture notes and the handoff. Rollback image: `0600a2a43f25`.

### AI-363: Live per-run limit raised to USD 0.50 (2026-12-14)

- On the Project Developer's instruction, set `S3_LIVE_PER_RUN_USD=0.50` on the Azure app (revision `s3-workbench--0000004`); daily USD 1.00 and monthly USD 5.00 unchanged. The command was interrupted while running; a read-only check showed it had applied.
- Cause: a run stopped with committed USD 0.0838 and next reservation 0.1238, over the 0.20 limit. The message "USD 1.00 gate" is fixed text in the engine, not the limit in force. Not yet re-run.

### AI-364: SBUX FY2025 packaged as the default Cached Demo (2026-12-14)

- Developer approved. Copied their Live run `live-SBUX-20261214T045724Z-ba928e` (real engine, `382dd147`, 34 calls, USD 0.1192) from the Azure Files share with read-only downloads; source kept under `experiments/demo-sbux/` (run folder git-ignored).
- Claude compared the answered questions with their cited quotes; no mismatch seen (not an independent review). Name, email and key scan of the source found nothing; the output path is removed when packaging.
- Added as `SBUX-382dd147`, first in the catalog. Labelled as chosen after seeing the result, development company. MDLZ-as-default was drafted locally and dropped before commit.
- Offline: full suite had one failure (saved-link count 34 -> 45), fixed and that file rerun; ruff, app freeze (`5e511e3973ba` -> `1b6e45d81e1d`) and demo-data checks pass. Deployment recorded separately.

### AI-365: Docker acceptance fix for the SBUX default (2026-12-14)

- Docker acceptance failed on `03d38fcb960b`: `deploy/container_check.py` still expected 9 results and MSFT as default, which Claude missed in AI-364 (the local suite does not run this script). The GHCR image for that commit was published anyway and was not deployed.
- Updated to 10 results and `SBUX-382dd147`. Run locally, every condition holds except the excluded-paths one, which is expected outside a container. No app or runtime file changed.

### AI-366: Deployed the SBUX default to Azure (2026-12-14)

- Docker acceptance, CI, Workbench CI and GHCR publish passed for `1b897c9497ec`; deployed as revision `s3-workbench--0000005` (Healthy). Rollback image `0107367d7888`.
- Checked in the built-in browser: health 200, default SBUX FY2025 with 5 answered / 2 partial / 1 partial reconciliation / 3 insufficient, Overview and Investigation render, no console errors. Not re-checked after deploy: password unlock, Live run, review persistence, report download.

### AI-367: Offline retrieval granularity comparison (2026-12-14)

- Developer approved; embedding cap USD 0.05, spent USD 0.0024 (MDLZ and MSFT FY2026 paragraphs, query vectors). No LLM calls, frozen engine unchanged, nothing deployed.
- 8 filings, 16 queries, 40 labelled positives (13 direct); labels frozen before ranking (`65e331b061be`). 18 labels are Claude's (SBUX and MSFT FY2026 revenue), pending developer review. SBUX inventory passage excluded (accounting basis).
- Direct recall@15: A vector 8/13, B BM25 3/13, C RRF 7/13, D1 +-1 neighbours 11/13 (tokens +122%, segment-like exposure 34 -> 82), D2 same token budget 10/13 but partial recall 16 -> 12/40.
- 3 of 13 direct positives sat next to a retrieved passage (SBUX, MSFT FY2026); 2 of those after a standalone heading. Headings took 19 of 240 A slots.
- Post-hoc, not preregistered: replacing retrieved headings with the next paragraph (D3) gave 10/13 direct, 18/40 inclusive, tokens +6%. Self-fitted; needs new held-out data. Report: experiments/v1.2-retrieval-granularity/RESULTS.zh-TW.md.

### AI-368: Review of heading-aware retrieval options (2026-12-14)

- Free offline check while reviewing the developer's Option A/B: 16 of 19 heading slots are period headings matching the query's period suffix; `paragraphs()` emits headings of 7+ words as passages although they are already in `section_path`. Dropping headings without replacement: direct 9/13, inclusive 17/40 (recovers SBUX p0279, not MSFT p0311). Post-hoc; added to RESULTS section 8. No API calls.

### AI-369: 2x2 query-period x heading experiment (2026-12-14)

- Developer approved, cap USD 0.01; spent USD 0.0000018 (7 period-free query vectors). Same corpus, document vectors, labels and Top 15; no LLM, engine unchanged.
- Period-free query: direct 8 -> 11/13, inclusive 16 -> 29/40, MRR 0.376 -> 0.496, heading slots 19 -> 4, passages naming an older year 64 -> 9, historical-only 0 -> 1 (WMT), unlabelled segment-like 34 -> 43. No positive lost in any arm. Without Claude labels: direct 8 -> 9/10, inclusive 14 -> 20/22.
- Heading exclusion or replacement adds no recall once the period text is removed. NVDA BC-35 unchanged (rank 110). Temporal checks read `fiscal_metadata`, not the query. Diagnostic data only; needs fresh-company validation. Report section 9.

### AI-370: Fresh-company validation plan for A/B/D (2026-12-14)

- Plan only, no API calls: VALIDATION-PLAN.zh-TW.md in experiments/v1.2-retrieval-granularity. Companies from the saved V1.1 baseline set; 7 fixed questions; labels and a per-paragraph heading check frozen before ranking; preregistered criteria; embedding cap proposed USD 0.02.
- Free offline check: heading rule (text equals its own section label) flags 212 of 5,634 paragraphs in the 8 diagnostic corpora, 0 of them labelled evidence; same result with the any-ancestor rule. Not yet human-reviewed.

### AI-371: Fresh-company A/B/D validation on MSI, WST, RCL (2026-12-14)

- Developer approved: 3 companies by the sampling key (MSI, WST, RCL), 7 questions each, embedding cap USD 0.02; spent USD 0.003598. No LLM, engine unchanged, nothing deployed or committed.
- Frozen before ranking: FRESH-FREEZE.json (48fef95f0147), labels.fresh.frozen.json (c25db5591bdb; 81 positives, 9 Direct; Claude labels pending developer review), headings.fresh.audit.json (b01dd17bd45b; 100 flagged paragraphs, all titles, 0 substantive).
- Expected: B and D keep or improve recall without losing Direct evidence. Actual: Direct A 8/9, B 9/9, D 9/9; inclusive 18/20/20 of 81; MRR .627/.726/.726; heading slots 21/5/0; tokens 20,985/23,048/23,492.
- Preregistered criteria: D vs B passes all four. B vs A passes recall and loss checks; historical-only (3 -> 8) and unlabelled segment-like (8 -> 24) exposure exceed 25% and are listed as risks. Post-hoc: prior-vs-older comparison paragraphs A 18, B 26, mostly MSI.
- Parser finding: MSI MD&A uses "Item 7:" and is not recognised as Item 7. Status: report only; recommendation is an offline test of a target-year-only query before any engine change. Report FRESH-RESULTS.zh-TW.md.

### AI-372: Six-configuration query-period x heading experiment; BC-76 (2026-12-14)

- Developer approved: same 3 companies and frozen labels; arms A-F (full / none / target-year-only query x headings kept / excluded); extra embedding cap USD 0.001; spent USD 0.0000022 (7 shared E/F query vectors). Diagnostic, because E was designed after seeing these companies. Held-out companies untouched; no LLM, engine unchanged, nothing deployed.
- Expected: target-year-only keeps the recall gain without the exposure increase. Actual: E vs A: Direct 8/9 both, inclusive 18 -> 25/81, MRR .627 -> .759, no positive lost, historical-only 3 -> 0, unlabelled segment 8 -> 7 (of 315 slots); exploratory prior-period comparison 18 -> 27 (mostly MSI), reported separately, not as a criterion. E misses the MSI revenue Direct that B finds (rank 19; A rank 36).
- Heading exclusion, evaluated per query (A->C, B->D, E->F): 0 misflagged, 0 positives lost; tokens +6.1% / +1.9% / +4.5% (A->C exceeds the 5% cost line); recall +0 / +0 / +1 Partial.
- WST Q_NET_001: no Direct; Partial p0237 ranks 13 (A), 18 (B), 11 (E), a boundary shift.
- Registered BC-76 (MSI "Item 7:" not recognised). Offline replay: restoring the Item 7 root changes 3 of 234 MD&A authorization results, including the OCF Direct p0412 (unconfirmed -> company_level_section).
- Recommendation: E as the sole candidate, to be confirmed on the next sampled companies with frozen criteria before any engine change; heading exclusion safe but not shown to help, so not adopted now. Report FRESH6-RESULTS.zh-TW.md.

### AI-373: Confirmation plan for A/C/E/F on RTX, DVN, CF (2026-12-14)

- Developer approved preparing a preregistered plan with four configurations (A, C, E, F). Plan only: no embeddings, no rankings, no LLM, engine and parser unchanged, nothing deployed.
- Companies RTX, DVN, CF are the next eligible in the sampling-key order (NOC skipped: prior year unverified). Held-out companies untouched.
- Draft labels by Claude (fresh2/labels.draft.json a092a3ee3913): 86 positives, 13 Direct, 15 of 21 questions with positives. Heading audit draft (fresh2/headings.draft.json 714256c5aeda): 104 flagged, none judged substantive; 9 DVN risk-factor assertion titles flagged for developer review.
- Preregistered: prior-period comparison exposure (risk at > +10 passages vs A, reject at > +21 of 315 slots), small-base rule for relative changes, decision rule that ends retrieval tuning with one frozen configuration. Estimated embedding cost USD 0.0043; proposed cap USD 0.006.
- Observation: RTX section labels misplaced (2025 Raytheon text under '2024 Compared with 2023'); noted for the BC-76 parser task. Plan VALIDATION-PLAN-2.zh-TW.md; awaiting approval.

### AI-374: Confirmation run A/C/E/F on RTX, DVN, CF; F selected (2026-12-14)

- Developer approved the plan, labels, heading judgements and cap. Frozen in fresh2/FRESH2-FREEZE.json (d8c850444f8b) before embedding or ranking. Spent USD 0.004336 of 0.006; E/F reused cached query vectors. No LLM, engine and parser unchanged, nothing deployed, held-out untouched.
- Expected: E meets Q1-Q3 without Q6; heading exclusion meets H1-H3. Actual: Direct A 6/13, E 7/13; Partial 17 -> 23/73; questions with any positive 12 -> 13/15; MRR .529 -> .616; no question regressed; historical-only 1 -> 1, unlabelled segment 17 -> 17, prior-period comparison 31 -> 29 (of 315). A->C and E->F: 0 misflagged, 0 lost, tokens +2.3% / +1.1%, segment +0 / +1.
- Decision rule selects F (target-year query, standalone headings excluded); retrieval tuning stops here. Limitations: 6 of 13 Direct are outside Top 15 in every arm (company-level revenue explanations phrased by segment), E uses 13.6% more tokens than A.
- Next: paired end-to-end test plan; needs approval for an engine change and paid LLM calls. Report fresh2/FRESH2-RESULTS.zh-TW.md.

### AI-375: F frozen; paired end-to-end validation plan A vs F (2026-12-14)

- Developer approved freezing F and ending retrieval optimization. Committed locally as b7efc57 (plan, frozen labels and headings, scripts, results, SELECTED-RETRIEVAL-CONFIG.json, AI-373/AI-374); not pushed; *.npz caches excluded.
- Plan only (v1.2-e2e-paired/PLAN.zh-TW.md), no paid calls: isolated runpy wrapper that serves saved filings, reuses cached vectors (no embedding calls), swaps only question_retrieval for F, and gates invoke with the existing acceptance budget ledger; free preflight must reproduce the offline A/F Top 15 lists.
- Scope: forced 21 questions on RTX/DVN/CF per arm; natural-trigger runs only confirm no effect (no retrieval-dependent question is triggered for these companies). Held-out untouched.
- Preregistered: S1-S3 safety (0 false authorization, 0 unsupported inference, 100% citation fidelity), N1-N3 non-inferiority with rerun of differing questions, cost C1 (<= +20%) and latency C2 (<= +25%) for developer judgement, stage-by-stage evidence conversion tracing. Estimate about USD 0.65; proposed cap USD 1.00. Awaiting approval.

### AI-376: Paired A/F wrapper, free preflight and draft explanation factors (2026-12-14)

- Developer approved the AI-375 plan and USD 1.00 cap. Wrote v1.2-e2e-paired/run_paired.py: runpy-loads the unmodified engine and replaces fetch (saved filings), embed (cached vectors; aborts on any uncached text), question_retrieval (F only) and invoke (budget gate over a JSON ledger).
- Preflight with every LLM call refused: expected the 42 A/F Top 15 lists to equal the offline fresh2 lists with identical inputs per company and no API calls; actual 42/42 identical, identical input and fiscal-metadata SHA for RTX, DVN and CF, 0 embedding and 0 LLM calls. Passed.
- Drafted 67 explanation factors for the 15 questions with positives (factors.draft.json, FACTORS-REVIEW.zh-TW.md); every frozen positive maps to at least one factor (checked). Paid runs wait for factor approval.

### AI-377: Paired end-to-end A vs F run and results (2026-12-15)

- Developer clarified factor scoring (count once, consolidated causal vs segment and level-only contextual coverage, credit only for correct statements backed by the cited text, annotation not independently validated) and approved paid execution capped at USD 1.00. Rebuilt the factors as factors.frozen.json (79: 55 consolidated causal, 1 consolidated contextual, 23 segment contextual), revised the plan (initial results primary; reruns reported separately; any safety failure counts) and froze both in E2E-FREEZE.json before paid calls.
- Ran 21 forced questions per arm on RTX/DVN/CF: 65 LLM calls, USD 0.4611 at billing rates (gate 0.5981), 0 embedding calls; all 42 completed and all Top 15 lists matched the offline run.
- Expected F to raise supported coverage without safety loss. Actual: S1-S3 pass for both arms (2 authorized spans, both true positives; 0 unsupported inference; citations faithful); ratings identical per question (2 supported answers, 19 correct insufficiency statements per arm), so no reruns were needed; consolidated causal factors covered 3/55 in both arms. F's 8 newly retrieved positives stopped at authorization (4, all unconfirmed_financial_scope: heading allow-list or a "segments" mention, including Sol-confirmed RTX OPI Direct p0305) or at nomination (4 segment paragraphs, correctly not nominated). Input tokens +8.3%, cost -1.9%, median latency +6.4%.
- Natural trigger: RTX and CF select no questions and A/F outputs are identical; DVN stopped at the cached-vector guard because Q_CA_001/Q_CL_001 still run question_retrieval (the plan wrongly said they do not). Not completed; awaiting the developer's choice.
- Status: F passes the frozen safety and non-inferiority criteria but shows no end-to-end benefit under the current scope authorization. Recommended separate investigation of scope-authorization false negatives. Judgements are Claude's, pending developer review.

### AI-378: DVN natural trigger completed, report corrected, authorization false-negative root causes and replay plan (2026-12-15)

- Developer approved embedding the four uncached DVN natural-trigger queries within the USD 1.00 budget. Added run_natural_dvn.py (run_paired.py unchanged); 4 queries, 100 tokens, USD 0.0000021; aborted first outputs kept as *-aborted. Expected and actual: both arms select only Q_CA_001/Q_CL_001, no LLM calls, identical registry/evidence/metrics/gaps; only unused retrieval candidates differ.
- Corrected RESULTS.zh-TW.md: the 19 abstentions per arm split into 7 appropriate (no valid consolidated causal evidence) and 12 failures (A: retrieval 2, nomination 4, R2 not supported 2, authorization false negative 4; F: 2, 3, 2, 5); causal vs segment-only vs level-only evidence separated.
- Root causes (v1.2-authorization-replay/PLAN.zh-TW.md): all seven reviewed rejections are wrong. RTX p0305 by the LOCAL_SCOPE_TERM veto on a consolidated statement (same type as BC-60); DVN p0287/p0289 by heading hierarchy loss (BC-49 class); RTX p0422/p0423 by the RTX section misplacement plus heading form (p0422 also the segment term); CF p0410/p0430 because the repeated page header "CF INDUSTRIES HOLDINGS, INC." replaced "Consolidated Results of Operations" (new parser case, not BC-76). Sol marked prior-year p0306 as period-matching; the deterministic prior-only veto stopped it.
- Proposed candidate authorization: recover only unconfirmed_financial_scope spans with no deterministic hard conflict, MD&A location, Sol direct/partial with period match and basis equal to a consolidated target basis, and an independent Mini nomination; role = lower of the two. Offline 2x2 replay (A0/F0/A1/F1) with replay fidelity gate, historical false-authorization controls (BC-61, BC-62, BC-75, BC-50 if replayable) and false-negative controls (BC-60, UNP p0212). No paid calls. Awaiting approval.

### AI-379: Offline 2x2 authorization replay (A0/F0/A1/F1) (2026-12-15)

- Developer approved the candidate recovery rule and the offline replay with added requirements (model agreement necessary but not sufficient; iXBRL membership vs unreliable section paths; all replayable V1.1 and injection controls; per-decision reporting; parser issues recorded separately). Appended them to the plan and froze plan and replay.py (FREEZE.json) before reading results. No API calls; engine, parser and prompts unchanged; held-out not read.
- replay.py runs the engine's own R1-to-authorization stages with saved candidates and saved Mini/Sol outputs. Expected exact baseline reproduction; actual 127/144 records reproduced (primary 42/42); 17 older-engine records differ and 10 could not be replayed, all listed with reasons.
- Expected changes only for p0305 (F), p0287, p0289, p0430. Actual: exactly these 5 decisions (A1: 2 spans/2 questions; F1: 3 spans/3 questions), all judged correct, quotes verbatim, every existing authorization unchanged; segment-heading safeguard rejected no valid evidence. BC-61 VZ p0263 and BC-62 MDLZ p0349 stay rejected. 16/16 applicable injections behaved as expected, including a real Sol period error (p0306).
- Risks recorded: BC-75 full-passage variant would be authorized if both models misjudged scope (no saved SHW model output); an H32-type lead-in (RTX p0317) is authorized by the existing rule, not the candidate; BC-50 and V1.1 shadow cases are schema-incompatible. Parser causes (CF page header, DVN hierarchy, RTX misplacement) documented separately. Not a basis for deployment; paid end-to-end validation would need a separate plan.

### AI-380: Register BC-77 to BC-80 and plan the section counterfactual and Mini-to-Luna evaluation (2026-12-16)

- Developer reprioritized: register the new Bad Cases, run a zero-cost section-metadata counterfactual, evaluate Mini-to-Luna replacement before broader parser work, then reassess whether the candidate semantic authorization is still needed. Parser, model and authorization changes must stay experimentally separable.
- Registered BC-77 (CF repeated page header used as a section heading), BC-78 (DVN heading hierarchy loss), BC-79 (RTX liquidity/cash-flow passages under SEGMENT REVIEW) and BC-80 (H32-type lead-in RTX p0317 authorized by the existing rule). The authorization replay results remain unchanged in `v1.2-authorization-replay/` (commit `c9ba42b`).
- Wrote `experiments/v1.2-section-counterfactual/PLAN.zh-TW.md`: manually annotated section paths for every Top 15 passage in the 42 primary records, frozen before replay; original authorization as the primary comparison; MSI rule-level only (no saved model output). Pre-registered prediction from the code: only CF p0410/p0430 recover (explicit_consolidated); DVN p0287/p0289 and RTX p0422 remain rejected because the deepest heading still fails COMPANY_LEVEL_HEADING.
- Wrote `experiments/v1.2-luna-replacement/PLAN.zh-TW.md`: Mini + Sol vs Luna + Sol with Retrieval F, current parser, original authorization and identical prompts; Luna replaces both Mini roles (review and final). Arms B0 (saved), L1, L2, B1; estimated USD 0.5-0.85, requested cap USD 1.00. Official docs checked: `gpt-6-luna` USD 0.10/0.50 per 1M tokens, alias only (no dated snapshot), no published comparison of semantic ability with Mini.
- Expected vs actual: expected documentation and plans only; actual matches. No paid API calls, no engine/parser/prompt changes, no deployment, no push, no held-out access.
- Status: Bad Cases registered; both plans await developer approval (model choice, B1 arm, USD 1.00 cap for the Luna plan).

### AI-381: Section-metadata counterfactual replay (2026-12-16)

- Developer approved the zero-cost counterfactual. `annotate.py` encodes per-filing format-to-level judgments (bold/italic/underline/case) for CF, DVN and RTX Item 7; `manual-paths.json` (sha `be3f46c3…`) and an addendum of predictions were frozen in `FREEZE.json` before `counterfactual.py` was written or run.
- Annotation findings: CF repeated page header parsed as a level-2 heading (BC-77 confirmed); DVN "Results of Operations" and its apparent sub-sections have identical markup and no index, so 7 candidates were marked ambiguous (BC-78 corrected: format does not establish the hierarchy); RTX headings that share a `<div>` with the following table are skipped by `paragraphs()` (BC-79 root cause).
- Fidelity: original paths reproduced all saved decisions (42/42); passage texts given to the models were unchanged in all 42 records.
- Primary result (original authorization, manual paths), per arm: CF p0410 and p0430 recovered via explicit_consolidated (+2); RTX p0311, an existing true-positive authorization, lost (-1) because its correct deepest heading "Interest Expense, Net" fails `company_level_section`; 0 new false authorizations. All seven frozen predictions matched.
- Secondary (candidate authorization with manual paths): adds DVN p0289 (A) / p0287 and RTX p0305 (F), same as the earlier A1/F1 replay; does not restore p0311 because Sol's target_basis `interest_expense_net` does not start with "consolidated".
- Rule-level: RTX p0317 (BC-80) is no longer authorized under its correct path.
- Expected vs actual: expected CF-only recovery; actual matches, plus the predicted loss of p0311. Conclusion: parser fixes and `company_level_section` cannot be improved independently; the CF page-header fix is low risk on its own.
- Limits: single annotator; saved model outputs were produced with the wrong paths; retrieval not rerun; 45 candidates outside Item 7 not annotated; authorization only, no final answers.
- No paid API calls, no engine/parser/prompt changes, no deployment, no push, no held-out access. Status: complete; Luna evaluation awaits the developer's decisions.

### AI-382: Freeze the Mini-to-Luna PoC plan for the evidence-review stage (2026-12-19)

- Developer agreed to limit the PoC to the evidence-review (nomination) stage, with RTX Q_OPI_001 as the showcase question, and asked for a frozen plan before any paid call.
- Wrote `experiments/v1.2-luna-replacement/poc/PLAN.zh-TW.md` and `FREEZE.json`: 7 questions on saved Retrieval F inputs (RTX Q_OPI_001, CF Q_REV_001, CF Q_INT_001, DVN Q_NET_001, RTX Q_INT_001, RTX Q_OCF_001, CF Q_OPM_001); `question_mini` only, no Sol or final answer; Luna x3 and Mini x2 new runs plus the saved Mini run; deterministic scoring against the frozen labels; pre-registered pass rules (no schema failures, recall not lower, traps not higher, no-answer question not worse, lower cost).
- Added RTX Q_OCF_001 and the Mini reruns compared with the earlier proposal; estimated USD 0.10, cap USD 0.20.
- Confirmed with the engine's `prior_only_disclosure()` that the passages Mini nominated in the saved runs (RTX p0306, p0312, p0425) are prior-year only; they serve as traps.
- Expected vs actual: expected plan only; actual matches. No paid API calls, no engine/parser/prompt changes, no deployment, no push, no held-out access.
- Status: awaiting developer approval of the PoC plan, the gpt-6-luna model and the USD 0.20 cap.

### AI-383: Revise and refreeze the Luna PoC plan (v2) per developer requirements (2026-12-19)

- Developer approved the evidence-review PoC in principle (cap USD 0.20) and required, before any paid call: failure cases in the test set, model-average acceptance criteria with improvement/inconclusive/regression classes, a BC-75-type financial-scope control, fresh Mini samples, and separate documentation of any extra labels.
- Case list (8): replaced CF Q_INT_001 and DVN Q_NET_001 (Mini already correct) with DVN Q_REV_001 and DVN Q_OPI_001 (saved Mini nomination failures) and CF Q_OPI_001 (R2 not supported, decided by the review step alone since Sol did not run); kept RTX Q_OPI_001, RTX Q_INT_001, RTX Q_OCF_001, CF Q_REV_001, CF Q_OPM_001.
- BC-75-type control found in the engine's own input format: RTX p0359, p0371 and p0384 describe segment operating profit without naming the segment (headings lost to BC-79); p0305 and p0398 contribute to the consolidated explanation. Classification derived from frozen factor scopes. The original SHW passage has no saved review input or cached embeddings and is not used.
- Acceptance criteria: primary comparison of fresh-run averages (Luna x3 vs Mini x3), run-to-run range as secondary context; explicit regression rules (Direct loss, segment-as-direct, prior-year traps, recall drop, schema failure), improvement rules and an inconclusive class. Cost is decision context, not a criterion.
- `additional-labels.json` holds prior-year trap lists (read and confirmed; DVN p0286 excluded although `prior_only_disclosure()` flags it), segment classification and failure attribution; frozen labels and factors are unchanged. Label caveat recorded for DVN p0287/p0296.
- Cost: estimate USD 0.15 (Mini USD 0.137, Luna USD 0.016) for 48 calls; cap USD 0.20 with a worst-case pre-call gate and round-robin ordering.
- Expected vs actual: expected plan revision only; actual matches. No paid API calls, no engine/parser/prompt changes, no deployment, no push, no held-out access.
- Status: v2 frozen; awaiting developer approval for paid execution.

### AI-384: Run the Luna vs Mini evidence-review PoC (2026-12-19)

- Developer approved plan v2 (8 questions x 3 fresh runs per model, cap USD 0.20, no Sol). `run_poc.py` loads the frozen engine through the frozen replay module, rebuilds the review input from saved Retrieval F candidates, and calls only `question_mini` with the model under test; freeze hashes are asserted at start.
- Preflight: all 8 rebuilt review inputs identical to the saved `mini_input`. Compatibility: `gpt-6-luna` structured output parsed on the first call. 48 calls completed, 0 structured-output failures, 0 non-English outputs; actual cost USD 0.1559 (Luna USD 0.0169, Mini USD 0.1390).
- Scores (`score.py`, deterministic): Direct retained 4/4 in every run for both models; segment-only passages given direct 0 for both; consolidated recall Luna 6.33/12 vs Mini 8.0/12; prior-year traps Luna 1.67 vs Mini 3.0; traps plus other errors Luna 2.33 vs Mini 5.67; no-answer question Luna 0 nominations (R2 unsupported 3/3) vs Mini 1 (R2 partial 3/3); computed Sol need Luna 2.67 vs Mini 4.33. Luna avoided RTX p0306 and p0425 in all runs but nominated CF p0401 twice; both nominated RTX p0312.
- Failure cases: fresh Mini recovered CF Q_OPI_001 3/3 (the saved failure was random), DVN Q_REV_001 and Q_OPI_001 1/3 each; Luna 2/3 on CF Q_OPI_001 and 0/3 on the DVN questions, whose labels are disputed.
- Verdict under the frozen rules: inconclusive (no regression; no improvement beyond thresholds: error-total difference 3.33 vs threshold 4; recall difference 1.67 vs threshold 2 passages). Luna review cost is about 1/8 of Mini; median latency 5.6 s vs 4.3 s.
- Expected vs actual: expected a classification under the frozen rules; actual inconclusive. Not a basis for switching the primary model.
- No Sol calls, no engine/parser/prompt changes, no deployment, no push, no held-out access. Status: complete; a larger review-only comparison (21 questions, about USD 0.40) is suggested pending developer approval and label review of DVN p0287/p0296.

### AI-385: Plan the 21-question Luna vs Mini review comparison (2026-12-19)

- Developer asked for a plan for the 21-question review comparison after the inconclusive PoC.
- Wrote and froze `experiments/v1.2-luna-replacement/review21/PLAN.zh-TW.md`, `FREEZE.json` and a separate `additional-labels.json`: all 21 forced questions (7 with Direct evidence, 6 Partial-only, 8 with no positive in Top 15), review stage only, Retrieval F inputs, same engine, prompts, schema and parameters as the PoC.
- Sets: 7 Direct, 20 consolidated positives, 10 segment-only passages (BC-75-type control), 35 prior-year trap passages over 14 questions; RTX p0321, p0424 and DVN p0366 newly read and confirmed as prior-year only; DVN p0286 still excluded. Disputed DVN p0287/p0296 kept in the primary analysis, with a sensitivity analysis excluding them.
- Acceptance rules carried over from the PoC (fresh-run averages primary, range-based thresholds), plus a secondary question-level tally, a no-answer improvement criterion, pre-written follow-up directions and pre-registered predictions.
- Options: A (recommended) reuses the PoC's 3 runs for its 8 questions and runs the other 13 fresh, 78 calls, about USD 0.23, cap USD 0.30; B reruns all 21, 126 calls, about USD 0.39, cap USD 0.45. Risk of A (alias drift of gpt-6-luna) mitigated by checking returned model names and reporting reused and new questions separately.
- Expected vs actual: expected plan only; actual matches. No paid API calls, no engine/parser/prompt changes, no deployment, no push, no held-out access.
- Status: awaiting developer choice of option and cap.

### AI-386: Run the 21-question Luna vs Mini review comparison (2026-12-19)

- Developer approved option A (reuse the PoC's 3 runs for its 8 questions; 13 new questions x 3 runs per model; cap USD 0.30; no Sol). `run_review21.py` reuses `run_poc.py` unchanged with this folder's question list, ledger and cap; `score21.py` scores deterministically against the frozen plan.
- Preflight: 21/21 rebuilt review inputs identical to the saved ones. 78 calls completed, 0 structured-output failures, 0 non-English outputs, no gate stop; actual cost USD 0.2439 (Luna USD 0.0273, Mini USD 0.2166; estimate was USD 0.23).
- Primary result (21 questions, 3-run means): Direct retained 7/7 for both in every run; segment-only passages given direct 0 for both; consolidated recall Luna 12.3/20 vs Mini 14.0/20 (gap 1.67, regression threshold 4); traps plus other errors Luna 7.67 vs Mini 18.3 (threshold 6); no-answer nominations Luna 4.33 vs Mini 11.0 (threshold 5); computed Sol need 7.33 vs 9.33; question tally 9 better, 6 worse, 6 same.
- Verdict under the frozen rules: clear improvement. Sensitivity excluding disputed DVN p0287/p0296: clear improvement. Reused 8 alone: inconclusive (as in the PoC); new 13 alone: clear improvement with equal recall (6.0 vs 6.0). Returned model names and Luna per-call cost were identical across both batches.
- Error types: Mini nominated lead-in sentences as direct (RTX p0317, CF p0408) and segment passages in a no-answer question; Luna did not. Luna nominated RTX p0303/p0398 for the net income question in all runs (not frozen positives; label gap or error, for review) and missed RTX p0398, RTX p0423 and CF p0438 more often.
- Expected vs actual: all four pre-registered predictions held. Covers the review stage only; Sol, authorization and Luna's final-answer role are untested, so not a basis for deployment.
- No Sol calls, no engine/parser/prompt changes, no deployment, no push, no held-out access. Status: complete; next step per plan section 7.4 is a Luna + Sol end-to-end plan, pending developer approval.

### AI-387: Plan the Luna + Sol end-to-end validation (2026-12-19)

- Developer approved writing the end-to-end plan that follows the 21-question review result.
- Design point: with the current parser and original authorization only 2 of 21 questions reached the final answer in the paired run, so an end-to-end run alone would barely test Luna's final-answer role. The plan therefore has two parts.
- Part 1 (end-to-end, RTX/DVN/CF 21 questions): reuse each model's saved review outputs from replicates r1 and r2 and run the engine downstream: real Sol calls where routed, deterministic authorization, final answer by the model under test; 2 runs per model; the saved paired F arm as reference only.
- Part 2 (final answer on identical inputs): 18 saved `final_input` payloads in the current format, one per company x question (latest git commit time), from 10 non-held-out companies (`final-cases.json`); Luna x3 and Mini x3 fresh; deterministic checks (schema, citation ids, authorized evidence only, numeric fidelity, open questions, language) plus a blinded rubric review by Claude with a sealed key.
- Decision rules aim at model selection: regression (false authorization, citation/number errors, unsupported causal claims, fewer supported answers, schema failure) versus non-inferiority with lower total cost; otherwise inconclusive.
- Cost: about USD 0.57, cap USD 0.70; economy option (Part 1 single run) about USD 0.38, cap USD 0.50.
- Expected vs actual: expected plan only; actual matches. No paid API calls, no engine/parser/prompt changes, no deployment, no push, no held-out access.
- Status: frozen; awaiting developer choice of option and cap.

### AI-388: Label revision rev1 for DVN and RTX net-income questions (2026-12-19)

- Developer reviewed four passages and approved two label changes: DVN Q_NET_001 p0296 Partial -> background (per-BOE G&A only, no amount or stated effect on net earnings); RTX Q_NET_001 p0303 not positive -> Partial (consolidated Other income change with amounts and causes, consistent with labelled p0308 and p0311). DVN p0287 kept Partial; RTX p0398 kept not positive.
- Saved as `experiments/v1.2-retrieval-granularity/fresh2/labels.fresh2.rev1.json` with base SHA and change reasons; the frozen `labels.fresh2.frozen.json` is unchanged, so earlier results remain reproducible.
- Expected vs actual: expected a new revision file only; actual matches. Results already reported (paired experiment, PoC) still use the frozen labels; any rescoring with rev1 must be reported alongside the original scores.
- No paid API calls, no engine/parser/prompt changes, no deployment, no push.

### AI-389: English versions of the public-facing documents (2026-12-25)

- Developer asked for AGENTS.md, CLAUDE.md and the other important public documents in English, with the Chinese kept in a Chinese folder, and approved a branch from `main` with a pull request. Documentation only; no code, prompt, engine or experiment data was changed. AI-367 to AI-388 belong to V1.2 work that is not on `main` yet.
- AGENTS.md and CLAUDE.md are now English (same rules, no rule added or removed). Seven bilingual documents under `docs/` are now English only: architecture, requirements, roadmap, governance, development-collaboration, SEC_INGESTION and golden-case-starbucks.
- New English translations: scorecard, methodology, known limitations, V1.1 architecture decisions, V1.1 held-out results, confusion matrices, Docker, Azure plan and V1.0.2 acceptance. Each states that the Chinese original applies if they differ. The S3 bad-case log has an English index (50 cases with recorded status), not a full translation.
- 16 Chinese documents are now under `docs/zh-TW/` with their original subfolders. Four generated records stay in place because scripts write them there: scorecard, methodology and known limitations (`mvp-v1-deliverables/build.py`) and confusion matrices (`confusion.py`). Relative links to and from the moved files were updated, including link paths in existing records; their other content is unchanged.
- README.md and docs/README.md link to the English versions. One outdated anchor in architecture.md was corrected (README section 5 to section 6).
- Check: for the nine translations, numbers, inline code and table row counts match the originals (one difference, "第 1 次" written as "first"). The move added no broken relative links; 110 links that were already broken were not changed. Translation wording was not independently reviewed.
- Known limitation: rerunning `build.py` would write the old bad-case link into the Chinese known-limitations record.
- Expected vs actual: met. Status: submitted for developer review.

### AI-390: Bring the English documents into the V1.2 branch (2026-12-25)

- After pull request 1 was merged, `main` was merged locally into `deploy/docker-v1.0`. The only conflict was this log; all entries from both sides were kept. Links between V1.2 records and documents moved to `docs/zh-TW/` were updated.
- The English bad-case index now also lists BC-76 to BC-80 (55 cases), matching the Chinese log on this branch.
- Documentation only; no code, prompt, engine or experiment data was changed. Status: complete locally; not pushed.

### AI-391: Luna + Sol end-to-end validation executed (2026-12-25)

- Developer approved the recommended option (estimate USD 0.57, cap USD 0.70). 147 paid calls, USD 0.584, no failed call. Files are in `experiments/v1.2-luna-replacement/e2e/` (`RESULTS.zh-TW.md`).
- Free preflight first: 18/18 final-answer inputs identical, and the saved Retrieval F arm was reproduced for 21/21 questions.
- Part 1 (21 questions x 2 runs per model): both models had 0 wrong authorizations and 2 grounded answers per run. Sol was needed for 7 and 7 questions with Luna, 8 and 9 with Mini. Cost for both runs USD 0.219 vs 0.475. Changing the model did not increase the number of answered questions; every authorization rejection was `unconfirmed_financial_scope`.
- Part 2 (18 identical inputs x 3 runs per model): 0 structured-output, citation or number errors for both. Blinded review by Claude: unsupported statements 0 (Luna) vs 4 (Mini); Luna added a correct limitation sentence inside the claim in 26 of 54 answers.
- Verdict under the frozen rules: not inferior. Luna is recommended as the main-model candidate for the parser investigation. Same verdict with label revision rev1.
- Deviation found before the paid run: 16 of the 18 saved inputs are git-ignored and had no commit time, so the planned "latest commit" selection became path order for them. The frozen list was used as is and both models received identical inputs.
- Expected vs actual: expected a decision on the main model; actual matches. Limits: 3 companies in part 1, only 2 answered questions, imperfect blinding, no independent reviewer.
- No engine, parser, prompt or authorization change, no deployment, no push. Status: complete offline experiment; adoption awaits the developer's decision.

### AI-392: Parser section-structure investigation plan (2026-12-25)

- Developer agreed to use Luna as the main model for later experiments (production stays on Mini) and asked for a parser improvement plan only.
- Plan: `experiments/v1.2-parser-investigation/PLAN.zh-TW.md`. Three structural parser candidates (repeated page headers, Item punctuation, headings sharing a node with a table) and one paired authorization candidate (ancestor headings), added one at a time so parser and authorization effects stay separable.
- Nine locally saved filings are sealed for one-time validation. They were used in the V1.1 semantic test but not to study heading structure. The nine final held-out companies are not read.
- Predictions and acceptance rules are written before any code. BC-78 (DVN) is out of scope because the filing's format gives no hierarchy.
- No code written, no paid API call, no engine or parser change. Status: approved by the developer on 2026-12-26 (zero-cost investigation, local commits only).

### AI-393: Parser section-structure investigation executed (2026-12-26)

- Zero-cost run of the frozen plan; results in `experiments/v1.2-parser-investigation/RESULTS.zh-TW.md`. No paid API call, no engine, parser, prompt or authorization change; the nine final held-out companies were not read.
- Safety conditions passed for the full candidate (S3): paragraph ids and texts identical in 29 filings, 211/211 saved decisions reproduced at baseline, 0 correct authorizations lost, 0 wrong ones added, and the 65 existing section and scope tests passed with the candidate loaded. CF revenue and interest evidence was recovered in every replay.
- Generalization failed: on nine sealed companies exact section paths stayed at 34 of 99. 64 of the 65 remaining errors are unseen italic sub-headings or lost parent levels, which P1 to P3 do not address.
- Whole-MD&A injection found that the Item punctuation fix alone would authorize subsidiary-only text in a combined filing (ED). The authorization candidate gained safeguards before the freeze.
- The annotation outline tool was corrected once after the sealed filings were opened (it missed `<b>` headings); the candidate and scoring code did not change after the freeze.
- Expected vs actual: expected the candidate to improve unseen companies; it did not. Decision under the frozen rules: do not adopt now. Proposed next: format-based heading levels (P4), validated with the paired authorization rule on newly selected companies.
- Correction after the first commit: one borderline passage (WST p0217, company R&D cost that relates entirely to one segment) is newly authorized in the injection test. It was seen before the freeze but neither handled nor reported; the results now disclose it.
- Status: investigation complete; next step awaits the developer's decision.

### AI-394: Architectural feasibility of financial scope authorization (2026-12-26)

- The developer asked, before any P4 work, whether complete heading reconstruction is the best way to improve evidence authorization. Zero-cost study in `experiments/v1.2-scope-feasibility/FINDINGS.zh-TW.md`.
- Heading paths: 531 of 703 annotated passages have a wrong path, but correcting it leaves the authorization unchanged for 421. On 126 saved question records, perfect paths recover nothing beyond P1.
- P1 alone: 65 tests pass, no authorization lost, and only CF changes in the 29-filing injection. New side effect found: running headers that Retrieval F excludes today would re-enter the candidate pool in DVN (37) and RCL (35).
- Number anchor (diagnostic only): amounts in the sentence that names the metric equal the company's undimensioned iXBRL change, or its current and prior values. It raises questions with authorized evidence from 2 to 5-6 of 21 in replay, was right on scope for all 66 matched passages and accepted 0 of 42 negative controls. The conditions were tuned on these filings, so this is not independent validation.
- Sol already returns a usable scope label but gave none for 8 of the 16 company-level cases; model agreement alone remains insufficient.
- Recommendation: pause P4, use a hybrid design, and next freeze and validate the number anchor on six locally stored filings not used here.
- Expected vs actual: the parser was expected to be the main bottleneck; narrow heading lists and keyword vetoes matter more. No paid API call, download, engine, parser or prompt change, deployment or push. Status: findings submitted; uncommitted pending approval.

### AI-395: Numerical anchoring, frozen offline validation (2026-12-26)

- Scope: offline steps 1-3 only. No paid API call; no change to the engine, prompts, retrieval or parser; the nine final held-out companies were not accessed.
- Added `docs/S3-simplified-mvp/experiments/v1.2-number-anchor/`: frozen plan and rule, replay adapter, fault injection, real-coincidence test, independently selected population, labels, evaluation, results.
- Consolidated amounts must come from a primary statement titled as consolidated; the absence of iXBRL dimensions is not accepted as proof. Two strengths are reported separately: LEVELS (current and prior) and CHANGE (change only).
- Rule, predictions and criteria were hashed before AAPL, CAT, COST, INTC, JNJ and WMT were opened. They are rule-specific validation data, not unseen filings. Labels were hashed before the rule ran.
- Expected: no scope error, 35-50% of company-level causal passages, at least 4 of 6 filings. Actual: 0 scope errors in 4 accepted passages (3 LEVELS, 1 CHANGE); 4/12 (33%); only 1 of 6 filings (CAT). Criterion G5 failed.
- Faults: 0 wrong authorizations in 1,474 (validation) and 7,859 (development) cases. Replay: 211/211 reproduced, 0 existing authorizations changed; CF p0379 is still vetoed by the accounting-basis check.
- Found after unsealing: the population missed three JNJ "worldwide sales" passages; counting them gives 4/14 (29%), below the 30% criterion. AAPL was effectively untested.
- Status: safe on this small sample but coverage too low. Not adopted, and no paid answer test. Not committed.

### AI-396: Layer 1 financial statement reader, offline fallback validation (2026-12-26)

- The developer approved committing AI-394 and AI-395 locally (`c1536a0`, not pushed; AI-395 still says "Not committed") and a zero-cost validation of an alternative statement reader as a fallback. No paid API call; no change to the engine, prompts, retrieval or parser; the nine final held-out companies were not accessed.
- Added `docs/S3-simplified-mvp/experiments/v1.2-statement-reader/`: plan, engine baseline (the engine's own functions, network disabled), fallback reader, combination rule, hand-copied answers for CF, DVN and SHW (hashed before the reader existed), comparison, fault injection, engine replay, results.
- Expected: the income statements of CF, DVN and SHW are found, no engine value changes, MSFT is not found by the fallback. Actual: as expected. 377/377 engine-verified values unchanged, 355/355 shared values equal, 0 real conflicts; 2,130 simulated disagreements were all flagged with no value selected.
- Recovered values: 23 in filings with saved Company Facts (CF 8, RTX 6, DVN 4, SHW 4, MSI 1), all equal to Company Facts. The 160 fallback-only values in HTML-only filings are not counted as recovered, because the engine lacked its Company Facts input there.
- Fault injection failed at first (76 suspected leaks in 9,296; six real defects). After fixes and an extended test of every printed line: 0 in 34,016. Tests and fixes used the same filings, so this is a development result.
- Replay with the fallback only locating the table: 27 of 38 outputs identical, no value lost, 20 new values verified by the engine's own checks, 14 R1 statuses changed from Unresolved to Pass.
- `InterestExpenseNonoperating` stays in review because BC-39 requires accounting approval. TKO stays refused (BC-68).
- Checks: 55 related engine tests passed; app freeze `1b6e45d81e1d` unchanged.
- Status: offline validation complete; not integrated. Independent validation on new filings is still needed. Numerical anchoring remains not adopted. Committed locally with this entry; not pushed.

### AI-397: Layer 3 presentation design and offline sample report (2026-12-26)

- The developer approved committing Layer 1 locally (`369eed1`, not pushed), then writing the Layer 3 design and offline samples. No paid API call; no change to the engine, prompts, retrieval, parser or authorization rules; the nine final held-out companies were not accessed.
- Added `docs/S3-simplified-mvp/experiments/v1.2-presentation-layer/`: design, sample page for CF, DVN, RTX and SHW, the classification into four categories (fact, calculation, explanation, gap), a line-by-line split of printed totals, checks and fault injection.
- Expected: saved results can be sorted without a model call and no explanation is gained or lost. Actual: as expected. Of 23 saved questions, 19 show a verified number (11 in the current report); all 8 extra come from the Layer 1 fallback, which is not integrated. Supported explanations stay at 2 questions.
- Found: 12 of 47 items in the current "verified facts" section are calculated percentages, and the current "authorized explanations" show model paraphrases instead of the filing text.
- The split requires an exact sum in every printed year and a single solution. Over the 34 comparable Layer 1 filings, 150 of 160 totals could be split; the other 10 are refused.
- Fault injection failed at first: in 52 of 502 cases the split fell back to a coarser subtotal without telling the reader (the amounts were correct). After the fix: 0 wrong amounts, 52 labelled. Tests and fixes used the same data, so this is not independent validation.
- Checks: all sample checks passed; app freeze unchanged.
- Status: design and samples await the developer's review; nothing is integrated. Committed locally with this entry; not pushed.

### AI-398: Production implementation plan for Layer 1 and Layer 3 (2026-12-26)

- The developer approved committing the Layer 3 design locally (`9981202`, not pushed) and asked for an implementation plan only. No production code changed, no paid API call, no download, deployment or push; the nine final held-out companies were not accessed.
- Added `docs/S3-simplified-mvp/experiments/v1.2-production-plan/`: the plan (scope, file-level changes, switches that default to off, regression tests, acceptance criteria, independent validation, rollback, attribution, three decisions with recommendations) and two offline measurements.
- Approach A keeps `verified_rows.py` unchanged: the fallback is connected around `company_validation`, where every statement lookup happens. The four-category report is a new file; the saved `investigation-report.json` stays as it is, so existing reviews remain valid.
- Expected: Layer 1 does not affect question selection or explanations. Actual: automatic selection changes from 64 to 65 questions over 20 filings (DVN +1), and the net income basis check could authorize more passages, but only when a statement proves there is no noncontrolling interest; none of the 11 filings that use the fallback does. The Layer 3 design's "no extra cost" is therefore not fully accurate for Layer 1 and is corrected in the plan.
- A first version of the basis measurement matched no saved passage; it was replaced by an exhaustive check of the engine's own rule instead of being reported as "no effect". A draft that named V1.0.2 as the deployed version was corrected to V1.0.3.
- Status: the developer agreed to all three recommendations and approved implementing phase 1 (Layer 1) on a new local branch, with the switch off by default. Committed locally with this entry; not pushed.

### AI-399: Layer 1 statement fallback connected to the engine, off by default (2026-12-26)

- The developer agreed to the three decisions in AI-398 and approved implementing phase 1 on a new local branch, including the change to the frozen core. Branch `feature/v1.2-layer1-statement-fallback`. No paid API call, download, deployment or push; the nine final held-out companies were not accessed.
- Added `scripts/s3_components/statement_reader.py` (finds tables, returns no amounts) and `statement_fallback.py` (connection rule, switch, record); two lines in `scripts/run_s3_mvp.py`. `verified_rows.py` is unchanged. The switch is `S3_STATEMENT_FALLBACK=on`; every other value is off.
- Two deviations from the plan: only the table-finding half of the validated reader was copied, so the fallback cannot supply a value; and the reader runs in its own process with a 60-second limit, so it can be stopped.
- Expected: no change when off; the same result as the offline replay when on. Actual: off 38/38 filings identical to the engine; on, 377 earlier values unchanged and 20 new, as in the replay (see A2 below for five filings that differ); a crashing, slow or wrong reader gives the engine's own result in 18/18 runs; 211 saved question records replayed with 0 changed authorizations.
- Integrated fault injection: 0 wrong amounts in 480 faults on reduced filings (every printed amount changed once, plus structural faults) and in 69 structural faults on the complete filings. The reader's own 34,016 faults were repeated with 0 leaks and the same counts as the saved record.
- Leak found during acceptance and fixed: where SEC Company Facts has no value, the engine checks a row against the same table again. With a false copy of a statement inserted and Company Facts missing (or without this filing), the first version of the fallback let 53 wrong lines be marked Verified in 7 of 69 faults; the engine alone had 2 lines in 1 fault. The fallback now needs Company Facts to confirm the table's core lines in both years and to contradict no amount. After the fix it equals the engine alone in all four Company Facts conditions. The engine's own case is recorded as BC-81 and was not changed.
- Consequence for the plan's criterion A2: the plan expected 11 filings to use the fallback; now 6 do. The other five (CAT, BALL, HRL, TJX, NFLX) are saved without Company Facts, so nothing can confirm the table and their result equals the engine alone. 33/38 filings equal the replay; with the check skipped, all 38 do. The 20 new values are unaffected.
- The first version of the integrated test was stopped after 11 minutes (too slow, single amounts only sampled). The second version did not count amounts for items that were not verified before the damage; the rule was tightened and everything was run again.
- The runtime is now `d87ce72d` (73 files) and the app `020f0cdeea08`; the record of `382dd147` is unchanged. Three existing test expectations were updated for the new version (hash, path, 71 to 73 files); no test was removed or relaxed.
- Full test suite: 582 passed. The 535 earlier tests have the same results; 47 are new.
- Docker is not available on this computer. The image check passed on a folder copied from the allow list, not in a real container.
- BC-59, BC-70, BC-71 and BC-72 have follow-up notes; they stay open until the independent validation.
- Status: implemented on the local branch, off by default. Offline acceptance passed except A2 as worded in the plan (above) and A9, which was only simulated. Development data only; no independent validation.

### AI-400: Four-category report connected to the workflow and the Workbench, off by default (2026-12-26)

- The developer approved implementing phase 2 of the plan in AI-398 on the same local branch. No paid API call, download, deployment or push; the nine final held-out companies were not accessed.
- Added `scripts/s3_presentation.py` and `scripts/s3_statement_split.py`; `s3_workflow/company.py` calls the step after the report is written. The Workbench shows Verified Financial Facts, Calculated Financial Insights, Supported Management Explanations, and Evidence Gaps and Review Items; page and Markdown render the same blocks. The switch is `S3_REPORT_VIEW=four`; every other value keeps the classic report. No model is called, and model wording appears only in the technical record.
- Expected: the classic report unchanged, nothing lost, no wrong item shown, the same number of supported explanations. Actual: 27 saved and 51 recomposed reports byte-identical; 256 questions of 49 saved runs with 0 classification errors; 960 numbers and 356 passages all placed; supported explanations 45 before and after; the full workflow replayed offline for two companies adds one file and changes none.
- Fault injection (5,314 faults) first showed 91 differences. Part of them was a real leak: an amount with two different readings was still listed as a fact when it was not one of the question's own metrics. Fixed. The rest were true statement lines of a finer or coarser breakdown; the check now compares lines with the undamaged filing and still counts an undisclosed coarser breakdown as an error. After that: 0 wrong items. The checker found 43 of 43 deliberately damaged outputs.
- Other defects found and fixed: growth gap rounded to one decimal (looked like a wrong subtraction), a non-GAAP note missing from the Markdown block, missing links for lines that are "-" in both years.
- Differences from the plan: `presentation.json` is written only when the switch is on; 19 of the 23 sample questions have a calculation instead of the expected 18 (one correct extra figure for DVN); 8 questions in an old format have no saved scope check, so their passages are shown in block 4.
- Browser check: 44 questions at three widths, no overflow or page error. A console message from the existing signal charts ("Unrecognized data set") appeared for 3, 4 and 1 of 44 questions in three runs, not always the same ones; under one identical procedure the previous commit shows it too (3 and 3 of 44, against 1 and 1 now), and all 46 charts are drawn. Not changed in this phase.
- On the fixed 23 questions, verified numbers rise from 11 to 19 through Layer 1 only; supported management explanations stay at 2. Layer 3 improves presentation, not AI-generated explanations.
- The runtime is now `9b006963` (75 files) and the app `cae6ea39108f` (186 files); the record of `d87ce72d` is unchanged. Three existing test expectations were updated for the new version (hash, path, 73 to 75 files); no test was removed or relaxed. Full test suite: 643 passed; the 582 earlier tests have the same results, 61 are new.
- Both rollback levels were rehearsed locally. Docker is not available on this computer; the image check passed on a folder copied from the allow list, not in a real container.
- Status: implemented on the local branch, off by default, not committed. B1 to B9 passed offline on development data; B10 (the developer reads four reports) is pending. No independent validation.

### AI-401: B10 review of the four-category report: four defects investigated and corrected (2026-12-26)

- The developer read the four sample reports, approved the four categories in principle and reported four problems; B10 stays pending. Boundaries: presentation fixes only, no change to Layer 2 authorization, prompts or schemas, no paid API call, download, deployment, push or commit; the nine final held-out companies were not accessed.
- Presentation defects, fixed on the local branch: saved authorizations were reused without repeating rules added later (BC-82, Verizon net income predates BC-61); a passage that explains a related measure was shown under the question (BC-84); "See block 4" was fixed text that could point to an empty block (BC-85).
- Authorization defect, not fixed: the current engine still authorizes a sentence that only restates the change when only the first model reviewed it (BC-83). Its `role` field means relevance, not cause, and the saved records cannot separate the two reliably. `LAYER2-PROPOSAL.zh-TW.md` proposes sending such passages to the second model first; nothing was implemented.
- Added `scripts/s3_authorization_recheck.py`: the engine's own authorization functions decide again on the saved model output, without a model call and without company exceptions. The result can only lower a passage. Anything that cannot be checked again is not shown as supported. The report file records the hashes of the rule files, and the app does not use it when a rule has changed.
- Expected: some earlier explanations would be lowered. Actual: 45 became 17 (13 supported, 4 partial). The other 28 are in block 4: 21 have no second review, 5 explain a related measure, 1 is on another accounting basis, 1 fails the metric check. By my reading, 13 of the 21 do state a cause, so this rule holds back real explanations; the developer has not confirmed that reading.
- My mistake: I chose a Verizon result that predates the BC-61 fix as a sample and presented its explanation as supported.
- Readability: a short summary with the primary change, largest arithmetic contributions and the confirmed excerpt; numbered review items; five states for a missing amount; collapsed details; rounding notes. No model call was added.
- Checks: 256 questions with 0 classification errors and 842 references that all lead to an item; 5,380 faults with 0 wrong items shown, and 52 of 52 damaged outputs found; classic reports identical; 44 questions at three widths in the browser without a problem.
- Tests: 697, of which 54 are new. The first full run had one failure, caused by my own change to build the demo data in parallel. After the fix all app and report tests (310) were run again and passed; the other 387 were not repeated because their code did not change. Putting each old behaviour back makes 7, 9, 4 and 3 tests fail.
- The runtime is now `75c5a225` (76 files) and the app `10ef637a4ab7` (186 files). They replace `9b006963` and `cae6ea39108f` in AI-400, which were never committed.
- Status: not committed; both switches stay off by default. The classic report still shows the old decisions. Development data only; no independent validation.

### AI-402: Small paid check of the second review for restated changes (2026-12-26)

- The developer approved 18 calls to the second model (Sol) on saved development passages, cap USD 0.30, without changing production code. Question: does it separate "how much changed" from "why it changed" (BC-83)?
- Added `docs/S3-simplified-mvp/experiments/v1.2-layer2-second-review/`: plan, labels, criteria and input hashes frozen before the first call; a runner with a worst-case reservation before each call; the engine's own model, prompt, schema and authorization rules.
- Correction to the proposal: one Sol call reviews a whole question, so the six passages belong to only five questions. The sixth input is a second saved run of the MDLZ revenue question.
- Expected: most real reasons kept and most restated changes refused. Actual: 0 of 9 change-only decisions authorized, 15 of 15 real reasons authorized, the same result in all three repeats of every passage, no additional passage authorized, no failed call.
- Cost: USD 0.157 at the official standard price (USD 0.178 at the stricter rate used for the cap), computed from tokens, not a bill. Mean 6 seconds per call.
- Limits: five questions of development data; the "reason" and "change only" labels are mine, written before the calls, and await the developer. Not tested: passages about a related measure (BC-84) and sentences that only point to other text.
- Status: supports option A (send every passage the first model accepts to the second model). Not implemented; needs separate approval. The phase 2 changes and B10 are unaffected. Nothing committed.

### AI-403: Second review before an explanation is used, off by default (2026-12-26)

- The developer approved implementing the Layer 2 condition on the local branch with a switch that is off by default, tested with saved data. No paid API call, download, commit, push or deployment; the nine final held-out companies were not accessed.
- With `S3_SECOND_REVIEW=on`, a passage that the current rules would authorize on the first model's word alone sends the question to the existing second review (BC-83). `scripts/run_s3_mvp.py` tries the engine's own authorization on a copy; `scripts/s3_workflow/routing.py` reads the result. Models, prompts, schemas and authorization rules are unchanged.
- Narrower than the proposal: passages that the rules reject anyway are not sent. Over the 49 saved runs this means 24 additional calls instead of 42.
- Expected: nothing changes when off; when on, only questions whose passage lacked a second review change. Actual: as expected. Full workflow replays of SBUX, MDLZ and UNP with the 18 paid answers change 2, 1 and 1 questions in all three repeats; the other 19 records are identical and no explanation is used without a second review. Over 49 saved runs, 60 questions have such a passage: 35 were already routed, 25 are sent by the new condition, none is missed.
- First version corrected before acceptance: it also wrote the new field for questions that were reviewed anyway.
- Defect found and fixed: when a review failed, the four-category report said the passages were checked and nothing was found (BC-86).
- Cost: at most two more calls in a saved run. The Live spending gate reserves the worst case; at USD 0.20 per run, 12 of 33 saved runs would already need more, 15 with the switch on (highest USD 0.262). The limit was not changed; it is the developer's decision.
- Tests: 719 passed, 22 of them new; the 697 earlier tests have the same results. An intermediate run had one timeout in the browser download test while other heavy checks were running; it passed three times alone and in the final full run. The phase 2 acceptance scripts were repeated: 0 classification errors, 0 wrong items in 5,380 faults, 44 questions without a problem in the browser. The four B10 sample reports are byte-identical.
- Limits: development data only. The final answer after a changed evidence set was replaced by the saved one, so its wording is untested. Passages about a related measure (BC-84) are not improved.
- The runtime is now `4b4bd462` (76 files, record in `v1.2-layer2-integration/`) and the app `18966c11c339`; the phase 2 record `75c5a225` is unchanged.
- Status: implemented on the local branch, off by default, not committed. B10 is still pending.

### AI-404: B10 accepted; phase 2 and Layer 2 committed separately (2026-12-26)

- The developer read the revised sample reports and accepted B10, and approved two local commits without a push.
- First commit: the four-category report (runtime `75c5a225`, app `10ef637a4ab7`). Second commit: the paid check of the second review and its implementation (runtime `4b4bd462`, app `18966c11c339`). The content of each commit was exported and checked on its own before committing.
- Both switches stay off by default. Not pushed, merged or deployed. Open decision: the Live spending limit per run (AI-403).

### AI-405: One paid Starbucks run with the second review and the four-category report on (2026-12-27)

- The developer approved one local run with a limit of USD 0.27. Same filing as the saved run (FY2025 10-K), committed code `2398ba5` unchanged, criteria and scoring script frozen before the run. The scoring script was first tried on the old run and found its two known problems. The Live limit was not changed; nothing was deployed, committed or pushed.
- Expected: the restated revenue change is not used as a reason, the cash flow reason is kept, and the new final answers match their evidence. Actual: as expected. 11 questions completed in 151 seconds, 35 calls, USD 0.151 at the gate's rates (about USD 0.120 at the standard price, from tokens, not a bill). The run needed up to USD 0.245, so it would have stopped at a limit of USD 0.20 (the default at that time; the public demo uses USD 0.50, see AI-407).
- Criteria: G1 and G3 to G7 passed. G2 failed in the script because it compares file bytes and SEC pages end with a script address that changes per download; all 631 passages and all verified amounts are the same. The frozen script was not changed. G8 (reading) passed in my view and awaits the developer.
- Correction: I had said that this run would test final answers after a changed evidence set. It did so only for operating cash flow; revenue had no authorized evidence, so no answer was written. A question that keeps one passage and loses another (MDLZ revenue) is still untested.
- Found: the filing does explain the revenue growth (p0279). It was not retrieved (known problem, a heading takes a slot), and the earlier-year rule would also exclude it, because the sentence names only its base year (BC-87, new). Better retrieval alone would not be enough.
- Status: run and documents complete; not committed. Fixing BC-87 needs approval.

### AI-406: BC-87: can the saved model outputs already tell which year a passage is about? (2026-12-27)

- The developer advised against more year-pattern rules: check first whether the existing structured outputs are enough, let the model understand the role of a year, and let Python verify and authorize. Offline check of saved data only; no model call, download or change to the engine.
- Expected: `period_matches` of the second review might be used directly. Actual: not yet. None of the 69 saved second-review requests states the target year, and 7 of the 8 excluded RTX quotes (2024 versus 2023, target year 2025) were marked as matching. Trusting the field as it is would authorize one wrong RTX explanation (interest expense, both saved runs). The first review (Mini in production; Luna only in experiments, same schema) has no period field.
- More patterns would not solve it: "increased over fiscal 2024" (Starbucks, about 2025) and "increased in 2024" (RTX, about 2024) both name only the prior year. In 21 development filings the current rule excludes 84 of 2,898 MD&A passages; 9 of them are about the target year (my labels, for the developer to spot-check).
- Proposed, not implemented: give the second review the verified target and prior year as input; Python rejects only an explicit conflict; a passage that names only the prior year needs a confirmed `period_matches`. No change to the output schema or the prompt text. Replaying saved answers: all 8 RTX quotes stay excluded, no additional authorization, no additional call.
- Not verified: whether the second review judges correctly once it knows the year. A paid check of 21 calls is proposed (cap USD 0.35). BC-87 alone does not answer the Starbucks revenue question; the passage must also be retrieved.
- Added `docs/S3-simplified-mvp/experiments/v1.2-period-role-check/`. Status: awaiting the developer's decision; not committed.

### AI-407: Default Live limit raised to USD 0.27 per run; earlier statement corrected (2026-12-27)

- The developer agreed to raise the per-run limit. Changed the default in `app/s3_ui/live_runner.py` from USD 0.20 to 0.27 (the highest need of the saved runs is 0.262 with the second review on). `start_live.ps1` now prints the limit in force. Daily USD 1.00 and monthly USD 5.00 are unchanged.
- Correction: AI-403, the commit message of `2398ba5` and my reports called USD 0.20 "the Live limit". That was only the code default, used for local starts. The Azure app has been set to USD 0.50 since AI-363; a read-only query on 2026-12-27 confirmed it. It therefore did not need raising, and it was not changed.
- Expected: only the default changes; an environment variable still overrides it. Actual: as expected, covered by a new test; 315 app and presentation tests passed (a comment line was shortened afterwards for the style check). The engine is unchanged (`4b4bd462`); the app is now `abc0b0c47ee3`. The tests of the engine do not use the changed files and were not repeated.
- Also corrected: README (English and Chinese), which named only USD 0.20.
- Status: local only, not committed, not deployed.

### AI-408: Paid check: the second review recognises the year of a passage once its input states the target year (2026-12-27)

- The developer approved two local commits (`5160738` limit, `b4f8cd0` documents) and 21 calls to Sol, cap USD 0.35. Plan, readings, criteria, script and input hashes were frozen before the first call; the scoring was first tried on made-up good and bad answers. Production code, prompt and output schema were not changed.
- The only difference from the engine's own input is one field, `comparison_period`, with the verified target and prior year.
- Expected: Starbucks p0279 ("over fiscal 2024", about 2025) accepted, RTX passages about 2024 refused, target-year controls unchanged. Actual: all six criteria passed. p0279 3/3 accepted and authorized; RTX p0268 ("in 2024", no earlier year named) 0/3 accepted; three other RTX passages 0/9, which the second review had marked as matching before; controls 12/12 accepted; no other passage authorized; the same result in all three repeats.
- Python stays necessary: with a made-up model that always says "matches", the explicit-conflict rule stops three of the four RTX passages but not p0268.
- Cost: USD 0.263 at the rate used for the cap, about USD 0.238 at the standard price, from tokens, not a bill. No failed call.
- Limits: seven development questions; all prior-year passages come from one company; p0268 also differs in measure (organic growth); the heading above p0279 names both years; p0279 was put into the candidates by hand because retrieval does not find it. My readings await the developer.
- Status: supports implementing the BC-87 design together with the retrieval change, each behind a switch that is off by default. Not implemented; the documents are not committed.

### AI-409: Year judgement (BC-87) and retrieval F implemented locally, both off by default (2026-12-27)

- The developer approved committing the validation documents (`63c903f`) and implementing both changes on the local branch with saved data. Not approved: paid calls, push, deployment, committing the code before review.
- Year judgement, under the existing `S3_SECOND_REVIEW=on`: the second model's input states the verified target and prior year; a quote that names only the prior year can be used when that model confirms the period; Python still excludes a quote that names an even earlier year and not the target year. Prompt, output schema and number of calls per review are unchanged.
- Found while implementing: the trial that decides what is sent to the second review applied the same year rule, so a passage accepted only by the first model would never have reached it. The trial now lets such a passage through. Also, a saved second review never saw the years, so checking a saved run again uses the older, stricter rule for it.
- Retrieval F, new switch `S3_RETRIEVAL_F=on`: the query names the target year only, and a passage that is just the heading of its own section gives its place to the next one (the configuration frozen on 2026-12-14).
- Expected: off changes nothing; on, the Starbucks revenue passage p0279 is retrieved and can be used. Actual: 745 tests passed (the 719 of AI-403 unchanged, 25 new here, 1 from AI-407); 100 four-category reports from 50 saved runs identical before and after; no saved decision changes. The engine builds exactly the input that was paid for and reaches the same 30 decisions. Retrieval F equals the paired experiment on 21 questions; on Starbucks p0279 ranks fourth and the four passages used in the paid run stay among the candidates. With both switches on the report states a cause for Starbucks revenue; if the second model says the period does not match, it does not.
- Limit: in that last test the first review and the final answer are made up, because none exists for the new candidates. Only a paid run can confirm it.
- Cost: retrieval F selects longer passages (+15% in the earlier experiment, +32% on Starbucks). The highest need of the saved runs is then about USD 0.29 to 0.32, above the USD 0.27 default for local starts and below the USD 0.50 of the Azure app. The default was not changed.
- Correction during the work: the first full run reported 726 passed but had skipped 19 cases, because my new script for splitting slow test files found no cases in them. The comparison with the earlier list of tests showed it; the 19 were then run and passed. The script now stops when it finds no case.
- Engine `32158384` (was `4b4bd462`), app `c13414b1efa6`. Status: local, not committed, awaiting the developer's review.

### AI-410: Paid Starbucks run with the year judgement and retrieval F: revenue answered, net margin wrong (2026-12-27)

- The developer approved committing the implementation (`5ae9ca0`) and one paid local run, cap USD 0.35. Plan, criteria and script were frozen before the run; the scoring was first tried on the earlier paid run, which failed the two new criteria as expected.
- Expected: the revenue passage p0279 is retrieved, authorized and shown; the four passages authorized in the earlier run stay authorized; no wrong explanation is added.
- Actual: criteria G1 to G8, checked by program, passed. p0279 ranks fourth, both reviews accept it, and the revenue answer states its two drivers and the offset. The four earlier passages stay authorized, and the other nine questions are consistent with the earlier run.
- Reading (G9) failed: the net margin answer says the margin declined "because total net revenues increased 3%". Management did not say so; net income fell from USD 3.76 to 1.86 billion. The requirement of this question also accepts "calculation inputs", so the second review gave revenue passages partial support while noting that they do not establish how net margin changed; the rules accepted "partial" and the final answer turned it into a cause. Registered as BC-88.
- The requirement text and the route are older than this change, but the new candidates came with a different first review, which sent the question to the second review. One run cannot tell whether the candidates or normal model variation caused that. None of the 12 earlier saved runs authorized anything for this question.
- Cost: 39 calls, USD 0.211 at the gate's rates (about USD 0.16 at standard prices, not a bill), 164 seconds; highest need USD 0.316, which would not fit the USD 0.27 default for local starts.
- Correction by the Project Developer: AI first recorded that higher revenue was not a reason for the lower margin and proposed to stop accepting revenue passages. Revenue is the denominator, so it is one of the arithmetic reasons (about -0.28 of -5.40 points, against about -5.12 from lower net income). The record now names the two real errors: the relation is attributed to management, and the main factor is missing. The passages should be kept and labelled, not dropped.
- Status: BC-87 confirmed on one development filing. Both switches should stay off until BC-88 is fixed. The Project Developer approved committing the results locally.

### AI-411: Investigate the net margin attribution (BC-88) without cost and propose a fix (2026-12-27)

- The Project Developer approved committing the paid run's documents (`40da018`) and asked for a proposal that keeps revenue as an arithmetic factor instead of dropping it.
- Expected: find a way to tell the arithmetic effect, explanations of related measures and explanations of net margin itself apart.
- Actual: the change in net margin splits exactly into a net income part and a revenue part in all 15 saved records (2 companies). The size of each part depends on the order of the two steps (Ball Corporation: revenue -3.53 or -0.80 points), so a report has to state the order.
- A word search in 64 development filings of 29 companies found no passage that explains why net margin changed; Ball Corporation only describes what the ratio includes. A word search can miss other wordings. A first version of this search treated different years of one company as duplicates; duplicates are now detected by file content.
- In the Starbucks run, the operating margin and revenue questions already hold confirmed explanations that a report can refer to without another model call.
- The final prompt already asks to keep figures, management explanations and interpretation apart, and the model still mixed them, so another prompt rule is not proposed.
- Proposal: show the three kinds separately in the four-category report (offline), and change the requirement text of this one question after a small paid check (30 calls, estimated USD 0.27, proposed cap USD 0.35). Real positive examples are missing, so that check would use two made-up sentences and could not prove recognition in real filings.
- Status: approved by the Project Developer on 2026-12-27 with both recommended decisions (a passage that explains net income counts as a related explanation; revenue is calculated first). At this point there is no engine or app change and no paid call. Files: `docs/S3-simplified-mvp/experiments/v1.2-net-margin-attribution/`.

### AI-412: Net margin report with three kinds of information, and a paid check of a stricter requirement (BC-88) (2026-12-27)

- The Project Developer approved the proposal of AI-411 with both recommended decisions: commit it locally (`1f17136`), implement step 1 offline, and run the paid check (cap USD 0.35).
- Step 1, four-category report of the net margin question only: an exact split of the change into a net income and a revenue part, with both orders; the explanations that the same run confirmed for operating margin, operating income, net income and revenue, under their own names; and explanations of net margin itself. A passage accepted under the present requirement, which also allows the inputs of net margin, is no longer shown as an explanation of net margin.
- Expected: only this question changes. Actual: in 51 saved runs the other 265 questions are identical in data and page text; the 13 net margin questions change, their effects add up exactly in both orders, and no passage is lost. One passage is no longer shown as an explanation (Starbucks p0272). 759 tests passed (the 745 of AI-409 unchanged, 14 new).
- Paid check, criteria frozen before the first call, 30 calls, none failed: all five criteria passed. With the present requirement Sol repeats the Starbucks error 3 of 3 times; with the new text 0 of 3. The revenue and net income passages of Ball Corporation are refused 3 of 3 times. Two made-up sentences that do explain net margin are accepted 6 of 6 times.
- Limits: the positive examples were written by AI, so recognition in real filings is not shown. Sol called one Ball passage about how the ratio is calculated partial support 2 of 3 times; the existing scope rule refused it, not the new text.
- Corrections before the first call: criterion V2 looks at Sol's own answer, because the existing scope rule already refuses these Ball passages and the criterion could not have failed; one made-up sentence was reworded because the accounting basis rule refused it before any model judgement could be tested.
- Correction during the work: the engine freeze record was first meant for the folder of the paid check, where `freeze.json` and the check's `FREEZE.json` are the same file on Windows. The script stopped before writing; the record now has its own folder.
- Cost: USD 0.238 at the gate's rates (about USD 0.22 at standard prices, not a bill).
- Not done: the engine does not use the new requirement yet, so the original report format can still show the wrong sentence. That is step 2 and needs approval.
- Engine `8e00c622` (was `32158384`), app `38fdb92dd115`. Files: `v1.2-net-margin-report/`, `v1.2-net-margin-attribution/`. Status: the Project Developer approved committing it locally and implementing step 2 on the local branch.

### AI-413: The net margin question asks for an explanation of net margin itself (BC-88, step 2) (2026-12-27)

- The Project Developer approved committing step 1 and the paid check locally (`3d7841f`) and implementing step 2 on the local branch: off by default, offline tests only, review before commit.
- Change, `scripts/run_s3_mvp.py` only: with `S3_SECOND_REVIEW=on`, R2 of `Q_NPM_001` uses the text of the paid check of AI-412 instead of the question bank text, which also accepts the inputs of net margin. The question bank file, other questions, prompts, models, output schemas, retrieval and authorization are unchanged. No new switch.
- Expected: the wrong Starbucks sentence no longer appears and nothing else changes. Actual, offline replay of the complete workflow with saved paid answers: in 4 of 4 complete runs (graph and command line) the net margin question ends as insufficient evidence in the original report and the four-category report, and the other 10 questions equal the paid run. When the question is forced to the second review, Sol's saved answers refuse every passage (3 of 3). Made-up sentences that do explain net margin still pass (6 of 6).
- The input of the first review in the replay equals the input of the paid check exactly, so its saved answers apply.
- 770 tests passed: the 759 of AI-412 unchanged (one has a new name because its name holds the requirement text), 11 new.
- Limits: one company in the replay; the positive sentences and their final answers are made up; no complete paid run with the new text yet. With the switch off the old text stays in use and the error remains possible.
- Engine `af90c736` (was `8e00c622`), app `40d185418d2b`. Files: `v1.2-net-margin-requirement/`, `tests/test_s3_net_margin_requirement.py`. Status: the Project Developer approved a local commit once all tests passed; not pushed.

### AI-414: Paid Starbucks run with the new net margin requirement (BC-88) (2026-12-27)

- The Project Developer approved one paid run of the complete workflow, cap USD 0.35. Program `3a15ffb` (engine `af90c736`), second review, retrieval F and the four-category report on. Criteria frozen before the run; run once, not repeated.
- Expected: the net margin question no longer names a reason that management did not give (no passage of this filing speaks about net margin), and no other question gets worse. Actual: all 11 criteria judged by program passed. The net margin question ends as insufficient evidence, without a final answer; the report shows the arithmetic effects (-5.12 and -0.28, total -5.40 points) and lists the operating margin and revenue explanations under their own names. The five questions with an answer keep the same authorized passages as in the run before.
- Reading by Claude: 11 of 13 final sentences match the cited passages in full; one leaves out a side remark of the filing (627 closures late in the year) and one is worded unclearly ("lower net earnings of $1.9 billion" for a decrease of that amount), both as in the run before. The Project Developer has not confirmed the reading yet.
- Differences from the run before, not caused by the change: with the same input the first review now links a cash flow passage to net income, and the existing accounting basis rule refuses it; in the debt question two passages were replaced by word-for-word copies from another place in the filing, and the first review did not ask for a second review this time. Neither question has an answer in either run.
- Limits: in this run the first review already refused the net margin passages, so the second review was not asked; its behaviour with the new text is known only from the paid check of AI-412 (3 of 3). One development company, one run, no real positive example.
- Correction before the run: the Layer 3 checks of an earlier experiment do not know the net margin effects and stopped with an error in the free dry run. They were not changed; the new script leaves the effects out for these checks and checks them on its own.
- Cost: 36 calls, USD 0.169 at the gate's rates; highest reserved need USD 0.275.
- Files: `v1.2-sbux-net-margin-live/`. Status: results local, not committed. Both switches stay off by default; no push, no deployment.

### AI-415: Plan for the independent validation with new filings (2026-12-28)

- The Project Developer approved a local commit of the results of AI-414 (`a093786`, not pushed) and asked for a validation plan only: no downloads, no paid calls, no push.
- The plan replaces section 6 of the production plan, which covers only the statement fallback. It judges each of the four switches on its own, freezes the program and the criteria first, and then draws companies in an order nobody can choose. The nine final held-out companies stay untouched.
- Stages: 40 filings for the numbers (free); 10 companies with nine fixed questions for the explanations (paid, cap USD 2.50); 3 to 5 filings that really explain net margin (paid, cap USD 0.60); an optional comparison with all switches off (cap USD 2.00), to be decided later.
- Expected: a random sample would also contain filings that explain a change of net margin. Actual: a free text scan of the 38 development filings (35 companies) found two companies that name net margin at all, in a table or a definition, and none that says why it changed. With 95% confidence fewer than about 8% of such companies do. The plan therefore looks for these filings on purpose, by a fixed full-text search, and does not use this group for any rate.
- Limits stated in the plan: the answer key is written by Claude and only spot-checked by the Project Developer; ten companies without an error still allow an error rate of up to 26%. Whether the SEC full-text search and the statement pages of the SEC can be used as planned has not been checked, because nothing was downloaded.
- Files: `v1.2-independent-validation/` (plan, `net_margin_scan.py`, `net-margin-scan.json`). Status: draft, not committed; three decisions of the Project Developer are open. No engine or app file changed.

### AI-416: Demo video and four images made from the public demo (2026-12-28)

- The Project Developer asked what can be shown now. Checked on the day: the live demo V1.0.3 and the public repository answer, the last CI runs on `main` passed. V1.2 is not part of the material, because it is not validated independently.
- Made a 60-second video (1080 x 1350, 30 frames per second, no sound) and four images from real screens of the public Cached Demo (Mondelez). No sign-in, no reviewer name, no Live run, no paid call.
- Expected: every frame is encoded. Actual: the first frame was lost, because a line of the new script failed while it read the colour information; fixed. The final file has all 1,800 frames, was decoded and compared with the drawn frames (largest mean difference 1.03 of 255) and has the right length and size according to Windows.
- The material states the limits: 0 of 4 valid explanations on the two held-out companies, small evaluation, AI-assisted scoring, not investment advice.
- Observed: the address `/overview` of the live demo shows a "Page not found" message, because the overview is the home page. Links should use the home address. Not changed.
- Files: `var/linkedin-kit/` (not in Git). Status: local; nothing was published. No engine, app or website change.

### AI-417: What the 0 of 4 consists of, and whether V1.2 changes it (2026-12-28)

- Question of the Project Developer: is the 0 of 4 on image 4 an old result, and does the latest development solve it? Checked without paid calls, on the saved filings and saved model outputs.
- Expected: the statement fallback and the second review help. Actual: none of the four gets a valid answer yet.
  - Sherwin-Williams, two questions: with the fallback the income statement is found and revenue is verified, but the questions are still not selected. `verified_revenue_fallback` compares amounts as text (`23574300000.0` and `23574300000`, BC-69). With a comparison by value, in memory only, both questions are selected. For the receivables question the filing gives no reason, so the correct result is no answer.
  - Verizon revenue (p0224): still rejected with `unconfirmed_financial_scope`. The second review only checks passages that the rules accept, so it cannot recover this one.
  - Verizon net income (p0263): now rejected (BC-61); the fix is also in the online version.
- The official held-out result stays 0 of 4. Both companies are known now, so a fix cannot be counted as a new held-out result.
- Image 4 now shows the parts: 2 never asked, 1 refused, 1 wrong and since fixed.
- Status: image changed locally, nothing published. No engine change; BC-69 is not fixed.

### AI-418: Revenue compared as an amount (BC-69), and a proposal for the scope judgement (2026-12-28)

- The Project Developer decided: fix first, then a new end-to-end run on new companies, then deploy, then decide what to show. Approved now: the BC-69 fix on the local branch with offline tests, and a written proposal for the scope judgement. Not approved: commit, push, deployment, paid calls.
- BC-69: `verified_revenue_fallback` compares the verified revenue with the SEC value as amounts (`Decimal`), not as text. One condition changed. It has no switch, so it also acts with all four V1.2 switches off.
- Expected: only filings that print revenue with decimals change. Actual, 23 saved filings with the statement fallback off and on: revenue is recovered for GIS, WST and (fallback on) SHW, six amounts, all equal to the SEC file; 0 earlier amounts changed or lost, 0 questions lost; 35 of 46 comparisons unchanged, 6 stopped earlier by the engine (ED, NOC, TKO).
- Side effect found: the SHW revenue question can now be selected, so the wrong authorization of BC-75 can really occur. It is part of the proposal.
- Scope proposal, from 171 saved records: 36 passages are refused only because the scope is not confirmed; by Claude's reading 12 are company-wide with a reason. Sol saw 11 of the 36 and judged all 11 correctly; Python checks alone would let 15 of 20 segment passages through. So the safety rests on Sol, and a paid check with fixed criteria comes before any code (46 calls, cap USD 0.75, not approved yet).
- Mistakes corrected on the way: the first version of the simulation counted 8 unread passages as segment passages, 4 of them are company-wide; a test failure was first put down to machine load, but it depends on the test order.
- That test (`test_demo_matches_sources_when_available`) failed whenever a page test ran before it, since 263f3f8; GitHub skips it. Only the test was changed.
- 783 tests passed (770 before, 13 new). Engine `03490359` (was `af90c736`), app `3549c371d307`. Files: `v1.2-bc69-revenue-amount/`, `v1.2-scope-review/`, `tests/test_s3_revenue_fallback_bc69.py`. Status: reviewed and approved by the Project Developer on the same day for a local commit, together with the three decisions of the proposal and the paid check; not pushed.

### AI-419: Paid check of the scope judgement: the scope answers are right, two criteria fail (2026-12-28)

- Approved by the Project Developer: the three decisions of the scope proposal, a local commit of BC-69 and the proposal (8e4bf0a, not pushed), and 46 calls to the second model with a cap of USD 0.75.
- Setup: 23 questions of known companies, twice each. New answer field (`whole_company` / `part_of_company` / `unclear`), new input line, and the proposed rule live only in `run_check.py`; the engine is unchanged. Inputs, readings and scoring were frozen before the calls. With made-up perfect answers the scoring gives the wanted result for every passage; with always-wrong scope answers 15 segment passages get through, so the check can fail.
- Correction of AI-418 before the calls: 2 of the 12 "refused" company-wide passages (NVIDIA p0442, p0451) come from older runs that saved no headings; with today's headings they are already accepted. So 10 right passages are refused today, and at most 7 questions (not 9) could gain an explanation.
- Expected: all of S1-S6. Actual: S1 segment passages accepted 0 of 46 (pass), S2 passages without a reason accepted 1 of 8 (fail), S3 12 of 13 right passages accepted both times (pass), S4 authorizations that must stay 7 of 10 (fail), S5 0 of 2 (pass), S6 USD 0.549 charged at the conservative rate (pass). 46 of 46 calls succeeded.
- The scope answer was right in all 84 answers that gave one, and the same in both runs. 9 of the 10 right passages refused today are recovered; the reverse check refuses the two Sherwin-Williams segment passages 4 of 4 times (BC-75).
- The two failures are not scope errors. DVN p0281: the model changed its answer on the period between the two runs. SBUX p0280: refused by the reverse check, announced before the calls. SBUX p0273: "partial" once, "none" once; all 7 different earlier saved answers accepted it (6 "partial", 1 "direct"), so an effect of the new field cannot be ruled out.
- No reading was changed after the results. As agreed, nothing is implemented because not every criterion passed. Next step proposed, not approved: 12 calls (with and without the new field, 6 each) on the SBUX operating income question, cap USD 0.25.
- Reviewed by the Project Developer: the result stays 4 of 6, and no frozen reading or criterion is changed afterwards. The implementation and the 12-call comparison are on hold until the evidence standard is defined (AI-420).
- Files: `v1.2-scope-review-validation/`. Status: approved for a local commit; not pushed.

### AI-420: Evidence standard: eight disputed passages, policy overview and impact, offline (2026-12-28)

- The Project Developer kept the result of AI-419 (4 of 6), put the implementation and the paid p0273 comparison on hold, and asked for eight offline tasks. Agreed adjustments: define A-D first, judge the passages without seeing model answers or suggestions, show related information separately, and check new admission criteria on new passages.
- Written in `v1.2-evidence-standard/`: `POLICY.zh-TW.md` (draft A-D definitions, the six existing dimensions, seven gaps), `CASES.zh-TW.md` (evidence only, English text copied by a program), `ANALYSIS.zh-TW.md` (model answers, suggestions, impact, admission criteria).
- Finding 1: the criteria approved on 2026-12-13 already cover metric, scope, period, causality, accounting basis and source. The gaps are in the code and in how questions are worded, not in missing dimensions.
- Finding 2: BC-84 and BC-88 are inconsistent. The net margin question refuses evidence about related measures; the operating income question does not say so, and p0273 was accepted in 8 of 9 answers.
- Finding 3: the second model already states what a passage is about (`basis`) and what the question asks (`target_basis`), and Python does not compare them. In 83 older answers all 29 differing claims are segments or related measures, and 4 of them were accepted. On the 46 new answers comparing the two fields gives 13 of 23 questions with an A or B explanation, the same as the new field, and lets 1 instead of 4 related passages through. Limit: those 46 answers were given with the new field present.
- Own mistakes recorded: criterion S4 of AI-419 used earlier acceptance as the right answer; the suggestion for DVN p0281 (B) differs from the frozen reading, which stays unchanged.
- BC-89 registered (unstable period and causality answers, DVN p0281), without a company-specific rule.
- Recommendation: do not run the p0273 comparison. Waiting for the developer's labels on the eight passages. No paid call, download, engine, prompt or rule change. Status: local, not committed.

### AI-421: Reassessment with the developer's labels, five ways to authorize, offline (2026-12-28)

- Labels decided by the Project Developer: 1A 2C 3C 4D 5C 6C 7C 8B, with confirmed definitions of A-D. They differ from Claude's earlier suggestion in one case (DVN p0281: D, not B). The paid result stays 4 of 6; the freeze, the frozen readings and that conclusion are unchanged.
- Expected: the existing field `basis` can replace the proposed field `scope`. Actual, on the 46 saved answers and 50 labelled passages (8 confirmed, 42 read by Claude only): wrongly authorized in at least one answer: today 4, scope 5, equal strings 2, names 2 of 34; authorized in both answers: 6, 15, 15, 13 of 16. Adding `scope` to the name comparison changes nothing.
- Found: equal strings are not enough, because the model also writes the asked measure itself. DVN p0287 and p0289 explain net income before noncontrolling interests; if they do not count, scope and equal strings authorize them in every answer and the name comparison does not. Registered as BC-90.
- p0273 and p0281 are still accepted once in every scheme, so a code change alone does not meet the admission criteria; clearer requirement texts need approval and a paid check.
- Policy: label B for UNP p0212 conflicts with the approved period criterion. The policy was not relaxed; B and D are both computed (no effect on questions).
- S2-S4 read again with the new labels: S2 still fails, S3 passes, S4 passes, and related evidence counted as an explanation would fail (4 passages). For reference only.
- The name comparison was tested on 67 names not in the data: the first batch found 1 error, fixed, then 0 wrong.
- No paid call, download, engine, prompt or rule change. Status: local, not committed; waiting for the developer.

### AI-422: Final labels, policy update and the validation plan for the name comparison, offline (2026-12-28)

- Decided by the Project Developer: UNP p0212 is C (was B; the period policy is not relaxed), DVN p0287 and p0289 are C, RTX p0311 is C; the definition of C now includes another accounting basis and another object or comparison of the same measure. Direction agreed: validate the existing field `basis` before any new field `scope`. Approved: offline work only.
- `v1.2-evidence-standard/`: `labels-v2.json` holds the new version with date and reason of every change; version 1, the freeze and the paid result (4 of 6) are unchanged, and the numbers of version 1 are reproduced byte for byte. Recomputed (13 passages to authorize, 37 to refuse), authorized in both answers / wrongly authorized at least once: today 6 / 4, scope 13 / 7, equal strings 13 / 4, names 13 / 2, names and scope 13 / 2.
- BC-91 registered: the income statement of Devon is not found. Checked by changing copies in memory: a usual title or an operating income row is enough, and the fallback reader reads it correctly. The first version of the row test had changed no tag inside the statement and was discarded. The parser is not changed.
- `v1.2-basis-validation/`: plan, shared name comparison (MATCH, MISMATCH, UNKNOWN; 9 question types supported, 8 keep today's behaviour), requirement text for step 2, 27 questions with 66 passages from saved prior-year reports, labelling document without model answers or suggestions, and the program for check, replay, freeze, paid run and scoring.
- Expected: exact text comparison is enough to find unseen passages. Actual: it is not, because reports repeat their wording every year. The check now ignores figures and compares runs of eight words; 8 passages were replaced or left out. 21 of the 66 remain between 30 and 60 percent and are reported separately.
- Found while testing: the replay did not pass the comparison period (own mistake, fixed); a model that writes "attributable to parent" by itself counted as proof of the accounting basis (closed: only the text or the statement can show it).
- Offline results: 64 names and 6 accounting basis cases, 0 wrong; 7 kinds of explicit conflicts on all 66 passages, 0 let through; replay of the 46 saved answers: 13 of 13 right passages, nothing lost, wrongly authorized 4 -> 2 (p0273, p0281); scoring agrees with a result worked out by hand.
- Cost: 108 calls, estimated USD 1.33, cap USD 1.70. This is more than the earlier estimate of USD 0.6-0.7 and needs approval. The program refuses to freeze, and so to call a model, while a label is missing.
- No paid call, download, engine, prompt, schema or parser change; the nine held-out companies were not used. Status: local, not committed; waiting for the labels and the approval.

### AI-423: Submitted labels recorded and checked offline, ten candidates added (2026-12-28)

- The Project Developer submitted labels for the 66 passages (A 20, B 6, C 39, one open) and stated that they are AI-assisted suggestions until confirmed. `labels.json` stores them with the status `suggested`, the kind of every C and the history. Freezing now requires the status `confirmed` for every passage, so a paid run is still impossible. Earlier labels, freezes and results are unchanged.
- Open passage 30 (NOC p0331): the row is "Net earnings", the filing mentions no noncontrolling interest, total assets equal liabilities plus shareholders' equity in both years, and earnings divided by diluted shares give the reported 28.34. Recorded as A by the rule the developer set; still to be confirmed.
- Context the model receives for passages 5, 13, 41 and 54 supports the labels.
- Own mistake found: the labelling document defined interest expense as before capitalized interest, and gave the wrong row name for WST. Interest expense in the income statement is already after capitalized interest, and the approved rule of the engine (BC-46) accepts it. The document is kept as it was; the correction is in `LABEL-REVIEW.zh-TW.md`. Suggested: passages 58 and 61 become A. Not changed, waiting for the decision. Registered as BC-92. A first draft said the row check stops RCL online; the saved run showed an earlier cause (SEC tag not mapped, BC-64), so the text was corrected.
- Ten more passages (figures only, definitions, general statements, unclear comparison) in `LABELLING-2.zh-TW.md`, without suggestions; no C label was changed to fill the distribution. Now 29 questions, 76 passages, 71 distinct texts, 116 calls, estimated USD 1.43, cap USD 1.70.
- Known before any call: passages 11, 18 and 30 are right evidence that other rules refuse, so the best possible share is 24 of 27 (88.9%; the criterion is 80%). The rules were not changed for them, because the labels are already known.
- Scoring additionally reports distinct texts, the five texts asked under two measures, and category D on its own. The plan now defines "better" for the choice between the two steps (at least two more right passages); waiting for approval.
- Checks: 7 kinds of conflicts on 76 passages, 0 let through; scoring agrees with the hand calculation; replay unchanged (13 of 13, nothing lost, wrong 4 -> 2); engine and app fingerprints ok; freezing refused.
- No paid call, download, engine, prompt, schema or parser change; the nine held-out companies were not used. Status: local, not committed; waiting for the developer.

### AI-424: Text for the first LinkedIn posts (2026-12-28)

- The Project Developer paused the validation and asked for the material of a first LinkedIn post. No label, plan or program of the validation was changed.
- `var/linkedin-kit/POST-KIT.zh-TW.md` (not in Git): text of the first post in English and Chinese for the existing 60-second video, a second post for the four images, alternative texts, a project entry, likely questions and a checklist. Only the online version V1.0.3 is described; V1.2 is not mentioned as an improvement.
- Checked on the day: the public demo answered after 29 seconds, the repository is public, the last runs of the automated tests on `main` passed, the video decodes completely (60 seconds, 1080 x 1350) and its figures agree with the README. The website field of the GitHub repository is empty.
- The texts state the limits: 0 of 4 valid answers on two unseen companies, small evaluation, AI-assisted scoring, built with AI assistance, not investment advice.
- Changed on request: the first post now has four parts (what was built, intended value, shortcomings, open problems). The value is described as design goals that have not been measured.
- Status: local; nothing was published.

### AI-425: Small test of a clearer requirement text, prepared without a paid call (2026-12-28)

- Question of the Project Developer: why does the second model call a passage "partial" when its reasons are given for the operating margin and the question asks about operating income, and can a clearer prompt help? The saved answers show that the model sees the difference: its own reason says that management does not attribute the dollar decline to these drivers. "Partial" is not defined as "part of the change in the asked measure" in the prompt.
- Correction of an earlier statement in the conversation: the comparison of names does not reliably stop this case. In the accepted answer the model wrote the asked measure into `basis`, so the comparison lets it pass (p0273 is one of the two errors left in the replay).
- Prepared in `v1.2-prompt-clarity-test/`: three sentences added to the requirement text (what partial means, reasons for a ratio do not count for an amount and the reverse, `basis` names the measure the reason explains); four questions on development filings, among them the same Starbucks passage asked about the amount and about the margin; criteria fixed before any call. The 76 validation passages and the nine held-out companies are not used.
- Free checks: only the requirement differs between the two arms; made-up right answers pass all criteria and made-up wrong answers fail the criteria they should.
- 28 calls, estimated USD 0.39, cap USD 0.50. Status: local, not committed; waiting for the approval of the paid calls. System prompt, schema, engine and parser are not changed.

### AI-426: Small paid test: a clearer requirement stops the ratio-for-amount error (2026-12-28)

- The Project Developer saw the wording and approved the run, cap USD 0.50. Plan, criteria, program and inputs were frozen before the first call.
- Expected: with the clearer text the second model never accepts the Starbucks passage p0273 for operating income and still accepts every right passage. Actual, over the 24 calls made: p0273 accepted 4 of 4 times with today's text and 0 of 4 with the clearer text; the same passage is still accepted for operating margin (2 of 2); the right passages of Mondelez and RTX are accepted 5 of 5 times.
- With today's text the model writes "operating income" into `basis`, so the comparison of names lets the error pass 4 of 4 times. With the clearer text it writes "operating margin" 4 of 4 times, so the program can compare. The two steps support each other.
- Not completed as planned: 4 of 28 calls were not made, because the gate stopped before the cap. They were not repeated. The frozen scoring expects 28 answers, so `score_completed.py` counts the calls made; the frozen program is unchanged.
- Own mistake in the estimate: the mean output of all question types (603 tokens) was used, although operating income questions had needed 1,188 in the earlier check. Actual cost USD 0.446 for 24 calls (estimate USD 0.385 for 28). Weighted by question type, the validation run would cost about USD 1.50 instead of 1.43; a cap of USD 1.90 is suggested instead of 1.70.
- Limits: three development filings, few repetitions, one type of error; the first model was not tested; two Mondelez readings are not confirmed by the developer.
- Status: local, not committed. System prompt, schema, engine and parser are not changed.

### AI-427: The first LinkedIn post lists only problems without a known solution (2026-12-29)

- Expected by the Project Developer: the problems in the post are those for which no solution is known, not those that already have a tested one. Before: the draft also listed "too strict", "matching the measure, period and scope" and "AI or fixed rules", which have a tested or planned improvement.
- Changed in `var/linkedin-kit/POST-KIT.zh-TW.md` (not in Git), English and Chinese: the section now lists the same model judging the same passage differently (Devon, BC-89), no way to know whether a missing explanation is absent from the report or was missed, and no way to tell whether management's explanation is complete or true. The result on new companies (0 of 4) and the size of the evaluation stay in the post, because the online version still has these limits.
- The first problem is recorded in saved answers. The second and third follow from how the system works and were not measured. The previous text is kept in `var/linkedin-kit/work/`.
- Status: local; nothing was published. No program change.

### AI-428: The first LinkedIn post explains the limits of the system with earlier cases (2026-12-29)

- Requested by the Project Developer: describe the boundaries of the system through problems that were met, such as scope or a passage that was not selected. This replaces the list of AI-427.
- Changed in `var/linkedin-kit/POST-KIT.zh-TW.md` (not in Git), English and Chinese: four limits. Retrieval (NVIDIA FY2025 revenue, BC-35: the passage ranks 102 to 110 in the saved tests, the model reads 15), scope (Verizon revenue, BC-60: accepted by the first model, refused by the rules as `unconfirmed_financial_scope`; one of the four questions on new companies), changing judgements (Devon, BC-89), and management's statement as a limit of what can be shown.
- Checked against the saved records: the texts of the NVIDIA and Verizon passages, the rank, the refusal, and both Devon answers. The sentence about loosening the scope rule rests on the replay of development answers, not on a new test. The fourth limit follows from the design and was not measured.
- Status: local; nothing was published. No program change.

### AI-429: The first LinkedIn post centres on the balance between rules and AI judgement (2026-12-29)

- Requested by the Project Developer: remove the limits on changing judgements and on management's statement; make the balance between strict rules and AI judgement the main shortcoming, for example when the AI accepts a passage and Python refuses to authorize it.
- Changed in `var/linkedin-kit/POST-KIT.zh-TW.md` (not in Git), English and Chinese: Verizon revenue (BC-60, accepted by the first model, refused by the rules), the effect of a looser scope rule, NVIDIA revenue (BC-35, not among the 15 passages), and a closing question about missed and wrong explanations.
- The effect of a looser rule comes from `v1.2-evidence-standard/REASSESSMENT.zh-TW.md`: right passages accepted 6 to 13 of 13, wrong passages accepted at least once 4 to 7 of 37. 40 of these 50 labels are provisional readings, so the post gives the direction and no figures.
- Status: local; nothing was published. No program change.

### AI-430: The first LinkedIn post says why the four questions on new companies failed (2026-12-29)

- The Project Developer: "none of the 4 questions got a valid answer" does not tell a reader why. Expected: the result is easy to understand.
- Changed in `var/linkedin-kit/POST-KIT.zh-TW.md` (not in Git), English and Chinese. Causes taken from the approved scores and `final-e2e/RESULTS.zh-TW.md`: Sherwin-Williams revenue and receivables were not raised, because the income statement was not recognized (BC-59, also the cause of the 4 missing figures); Verizon revenue was refused by the scope rule (BC-60); Verizon net income was explained with net income including noncontrolling interests (BC-61).
- "None got a valid answer" became "all 4 failed", because two of the questions were never raised.
- The new text exceeded LinkedIn's limit of 3,000 characters (3,109). Repeated wording was shortened to 2,925; no fact or limitation was removed.
- Status: local; nothing was published. No program change.

### AI-431: Every statement of the first LinkedIn post checked against the latest local version (2026-12-29)

- The Project Developer: a problem that the latest development version already changes should not be listed; check the whole text. Expected: only problems that are still open in the latest version.
- New offline check `docs/S3-simplified-mvp/experiments/v1.2-first-post-check/` (`check.py`, `results.json`), saved filings and saved answers, no model call. With `S3_STATEMENT_FALLBACK=on` the five companies give 58 of 58 expected figures, 0 wrong (online version: 54 of 58). These filings were known when the fallback was written, so this is no independent test.
- Changed already, removed from the post: the 4 missing Sherwin-Williams figures and its two questions, which are now selected (not answered in a live run yet); Verizon net income, which is now refused as `accounting_basis_mismatch`.
- Still open, kept: Verizon revenue p0224 (`unconfirmed_financial_scope`); NVIDIA FY2025 p0387, rank 110 with the new search as well.
- Found by the check: for Sherwin-Williams revenue the rules accept the right passage p0259, but also p0260 and p0262, which describe single divisions, although the model marked them as part of the company in both saved answers (BC-75). Used in the post as the example of a rule that is too loose. The model's mark is an extra field of a paid test; the engine does not have it.
- The bullet that looser rules let more wrong explanations in was removed: with the comparison of names, the replay lets fewer wrong passages through than today.
- Kept on purpose: one sentence that the first test on two new companies failed on all 4 questions, because no new test exists, and that the video and the demo show the earlier online version.
- Own mistake: running several companies at once stopped with a broken process pool at about 2 GB of free memory; the check now runs one company per process.
- Status: local, not committed; nothing was published. No engine change.

### AI-432: Second LinkedIn post and image 4 updated to the latest local version (2026-12-29)

- Approved by the Project Developer. Same principle as AI-431: what the latest version already changes is not shown as an open problem.
- Second post: why repeating the failed test after a fix is not a new test; 58 of 58 figures in the latest development version; two open failures in opposite directions (Verizon, Sherwin-Williams).
- Image 4: 58 of 58 with the note that the fixes were made with the same reports, 0 of 4 in the first test on new companies, and three open problems (too strict, too loose, missed). Images 1 to 3 and the video contain none of the old figures and are unchanged.
- Files are in `var/linkedin-kit/` (not in Git); the previous post texts and image are kept in its `work/` folder. Nothing was published.

### AI-433: The 76 labels of the name comparison validation are confirmed (2026-12-29)

- The Project Developer confirmed the 66 suggested labels and the proposals for passages 67 to 76, and decided that interest expense includes the figure after capitalized interest (BC-46, BC-92): passages 58 and 61 change from C to A. Result: A 23, B 7, C 40, D 6; 30 to authorize, 46 to refuse.
- `v1.2-basis-validation/labels.json` keeps every earlier label with its date. The labels began as an AI-assisted reading, so this is a confirmation, not an independent manual labelling. The labelling documents and all frozen labels of earlier experiments are unchanged.
- The 116-call validation was not run. The Project Developer chose a test on three new companies instead.

### AI-434: Comparison of measure names in the engine, off by default (2026-12-29)

- Approved by the Project Developer: change the authorization rules and the requirement text of the second model locally, behind a switch, offline tests first.
- New `scripts/s3_components/measure_check.py`, used by `run_s3_mvp.py`, `s3_authorization_recheck.py` and `s3_presentation.py`. Switch `S3_MEASURE_CHECK=on`, only together with `S3_SECOND_REVIEW=on`. The measure of the question is fixed by the program. The measure that the second model names in the existing field `basis` must match it; a name that cannot be read is refused. A passage refused only as `unconfirmed_financial_scope` now goes to the second model and can be accepted (`confirmed_by_measure`). Three sentences are added to the requirement of the second model only. Unchanged: the input of the first model, system prompts, answer schemas, parser, retrieval.
- Expected: Verizon p0224 accepted, Sherwin-Williams p0260 and p0262 refused, no right passage lost. Actual, 46 saved answers: right passages accepted in both answers 6 to 13 of 13, wrong passages accepted at least once 4 to 2 of 37, none lost; the same as the experiment outside the engine. 76 confirmed labels with invented answers: 27 of 30 right passages accepted, 0 accepted in six kinds of conflict. If the model gave all 46 wrong passages the asked name, the rules would stop only 16, so the result depends mainly on the second model.
- 30 saved complete runs (82 questions, one cannot be decided): the changes are the expected ones, but Starbucks p0273 is still accepted for operating income in 5 of 7 old runs, because the second model itself had named it operating income. Those answers were given to the old requirement text; the clearer text gave 0 of 4 in the paid test.
- Different from the experiment: interest expense net of capitalized interest is accepted; the last heading must not contain a local scope word (0 of 43 right passages affected, 19 of 83 wrong ones); the approved case of mixed net income wording (B1) stays possible; the wording for interest expense no longer says "gross". This wording was not part of the paid test.
- Switch off: 889 of 889 tests pass (106 of them in the new file `tests/test_s3_measure_check.py`), the 10 demo reports have the same content and only new rule file hashes. Switches on: one complete offline run with saved Starbucks answers finished.
- Own mistakes: the first replay program had the same file name as an older one and stood still because of that and of a process pool that hung; the test program for old answers lacked a default value for the new filing data (4 failing tests, fixed); running a whole group of slow tests in one process exceeded the time limit, so the slow files now run separately.
- Frozen: runtime 78469ae0 (was 03490359), app 766a78c257a3. Status: local, not committed; no paid call, no download, no deployment.

### AI-435: Plan and program for a test on three new companies before going online (2026-12-29)

- Decided by the Project Developer: test three companies, then put this version online; budget USD 0.50 in total.
- `docs/S3-simplified-mvp/experiments/v1.2-three-company-test/` holds the plan and the program. The commit that first contains the plan fixes the order of the companies; answers are written before the run; one ledger and one cap cover all three runs. Conditions fixed before the run: all three finish, 0 wrong figures, 0 wrong explanations, 0 numbers or quotes without a source, cost within the cap. Missed right explanations are listed but do not stop the release.
- Checked offline: the scoring finds the two known wrong Starbucks passages (p0273, p0280) and an invented wrong figure in a saved run; the preparation step runs with a saved filing in place of the network; the cap counts all calls in the shared ledger. Not checked: the download of the company list and of new filings.
- About ten questions can only show that no obvious problem was found.
- Status: planned; nothing drawn, downloaded or paid.

### AI-436: Luna can replace Mini as the first model, off by default (2026-12-29)

- The Project Developer pointed out that Luna had been chosen already. Checked: on 2026-12-25 the developer agreed to use Luna for later experiments (AI-392), but no switch was built. The three paid Starbucks runs since then and the first draft of the three-company test used Mini, and Claude did not say so. Approved now: Luna for the three-company test and for the version that goes online after it; local change only.
- `S3_LUNA=on` changes the model of the first assessment and of the answer text in `run_s3_mvp.py`. Prompts, schemas, limits and Sol are unchanged. The saved record keeps the key `mini` for this step and adds `first_model` only when it was Luna.
- The spending gate refused Luna, because it had no price. Added: USD 0.10 input, 0.50 output, 0.01 cached input, 0.125 cache write per million tokens, checked on the official model page on 2026-12-29; input is charged at the cache-write price, so the gate counts slightly too much rather than too little.
- Found on the way: the technical report calculated the cost with the price of Mini whatever the model was, and reports and screens always printed "MINI". Both follow the model that was used.
- Saved Luna answers decided again without a call (`v1.2-measure-check/luna.json`, 3 filings seen before, 14 records with an answer of Sol): per run 2 right passages more (CF p0430, RTX p0305) and 1 wrong passage less (RTX p0311), the same as with Mini.
- The three-company test now uses all six switches and reports every question that did not use Luna.
- Checks: 907 of 907 tests pass (18 new in `tests/test_s3_luna_switch.py`), run in 81 parts, four at a time, 238 s. The demo reports have the same content and only new rule file hashes. One complete offline run with saved Starbucks answers and all six switches: 10 of 11 questions finished, every call of the first model went to Luna. The revenue question stopped, because the saved old answer cites p0280, which the new rules refuse; this comes from replaying old answers.
- Frozen: runtime 0a14500e (replaces 78469ae0, which was never committed), app 157b38333544. Status: local, not committed; no paid call, no filing downloaded, no deployment.
- Approved by the Project Developer afterwards: commit locally, download, and run the three-company test with at most USD 1.50 in total (before: USD 0.50). The spending gate allows at most USD 1.00 per ledger, so each company gets its own ledger with a cap of USD 0.50. One failed run does not stop the other two.
- Known limits: OpenAI offers no dated version of Luna; Luna found slightly fewer related passages than Mini before (12.3 against 14.0 of 20); Luna was never run together with the other five switches.

### AI-437: Three-company test run: one condition failed, the version stays offline (2026-12-29)

- Approved by the Project Developer: local commit, download of the list and filings, one paid run per company with Luna and Sol, at most USD 1.50 in total. Not approved: push, merge, deployment.
- Drawn by the fixed order: 3M, Martin Marietta, SLB. Five of the eight companies looked at were skipped before any model call: Hasbro and Biogen (fewer than two questions that ask for a reason), Synopsys (download of the SEC company data timed out), Vylor (two annual filings not found), Hilton (date format on the cover, BC-66).
- Before the run Claude read the discussion sections, typed 54 figures from the statement tables (all equal to the engine) and locked the answers for 13 questions (commit 2e0a50a). Two passages were named in advance as open.
- Expected: 0 wrong figures, 0 wrong explanations accepted, 0 numbers or quotes without a source. Actual: 3 of 3 runs finished, 0 of 54 figures wrong, 0 numbers or quotes without a source, USD 0.146, but **one accepted passage is wrong according to the locked answers** (3M p0202, a reason for the operating margin used for the amount of operating income, BC-93). A second accepted passage (Martin Marietta p0473) is one of the two open ones. Condition 3 failed; as planned, the work stops here and the standard is not changed. The developer decides on both passages.
- By question: 3 have a right explanation in the filing, 2 answered, 1 missed; 10 have none, 8 answered so, 2 with the passages above.
- Own mistake: the missed one (interest expense of Martin Marietta) was judged right by the second model and refused by the new name comparison, because the requirement text written by Claude says "income statement" and the comparison does not know these words (BC-94). The offline tests used old model answers and could not show it. Not fixed, because the engine is not changed after a test without approval.
- New Bad Cases: BC-93 to BC-96; BC-66 seen again.
- Different from the plan: the program that reads the company list was corrected after the plan commit (the order rule is the same); Synopsys was skipped because of a temporary network problem; the first two runs were scored read-only while the third was running.
- Claude wrote the program, the answers and the judgement; this is not an independent check. Three companies say nothing about reliability on new companies.
- Status: results in `docs/S3-simplified-mvp/experiments/v1.2-three-company-test/RESULTS.zh-TW.md`; local commit only.

### AI-438: Labels revised after the three-company test, and the BC-94 correction (2026-12-29)

- Decided by the Project Developer after seeing the results: 3M p0202 is B (partial support), Martin Marietta p0473 is C (related information; what an amount contained is not the reason for its change). No new rule against the 3M case and no keyword rule. The locked answers and the first result (4 of 5 conditions) stay unchanged; the decisions are in `labels-after-run.json` with both versions.
- Counted again: precision 2 of 4 with the locked labels, 3 of 4 with the revised ones; recall 2 of 4 and 3 of 5; questions correctly left open 8 of 10 and 8 of 9. Condition 3 fails with both versions, now because of Martin Marietta only. The revised labels were made after the run, so these are not independent test scores.
- Both precedents named by the developer were checked and are as described. Found in addition: the 3M wording is also the name of an item, and the table of special items shows its net cost within operating income of the whole company, 81 to 541 (USD million), which supports B. Claude first reported 45 to 483, which is only the part of Corporate and Other; found while checking a LinkedIn draft that had taken over the figure, and corrected.
- BC-97 registered: the criterion of 2026-12-13 (composition alone is no reason) was never given to the second model. Not corrected, because the prompt may only be changed with approval.
- BC-94 corrected in `scripts/s3_components/measure_check.py`: the comparison reads the words that the requirement text itself uses. Six of nine measures were exposed, not only interest expense. The text sent to the model is unchanged. New tests read the whole wording back through the comparison.
- Expected: Martin Marietta p0474 accepted, nothing else changes. Actual: 943 of 943 tests pass (36 new); of 105 saved labels of the second model only one changes; 46 saved answers, 76 labels with six conflict tests, the Luna records and 30 saved runs give the same decisions as before; in the three saved runs only p0474 changes. Offline and with saved answers: precision 4 of 5, recall 4 of 5. No answer text was generated.
- Own mistake: Claude thought the test run stood still, because the slowest parts come first; it had only started a minute before.
- Frozen: runtime 70a8b3a5 (record in `v1.2-bc94-wording/`; 0a14500e, the version of the test, keeps its record in `v1.2-measure-check/`), app 0edd947b (two overlong lines wrapped for the CI style check, one of them from b3d478b; app tests run again). Status: local, not committed; no paid call, no download, no push, no deployment.

### AI-439: Three reasons why a new company could not be analysed: BC-66, BC-95, BC-96 (2026-12-29)

- Decided by the Project Developer: the new version goes online before the LinkedIn post, with exactly one more round of corrections. If the next test fails, the post is published with the online version. Approved: local commit of AI-438 (844f2d0), these three corrections and a plan for BC-97. Not approved: paid calls, prompt changes, push, merge, deployment.
- BC-66: a cover date written as month/day/year is read. `s3_components/verified_rows.py` must stay verbatim, so `fiscal_metadata.py` replaces only its date reader while the statements are read, the same way as the statement fallback. The day still has to equal the period end of the SEC record, so a date that is read the wrong way stops the run.
- BC-95: new `statement_revenue` in `s3_concept_discovery.py`. If the imported revenue does not match the filing, the verified total revenue row of the income statement is used, but only if both years exist, the imported tag is not on that statement, no larger amount of the same year stands in the same table, and no person decided before. The replaced amount and the reason are recorded.
- BC-96: new `sec_download.py`. Time-outs, dropped connections and temporary HTTP errors are tried up to three times (2 and 5 seconds apart); lasting errors such as 404 are not repeated. If the company data cannot be read in the automatic mode, the run stops at once, and the web page says that the SEC did not answer and that a later try can help.
- Expected: Hasbro, Hilton and Northrop Grumman can be analysed, every other saved filing gives the same result. Actual: as expected. 29 saved filings of 26 companies: 26 the same, Hasbro 19 figures and 7 questions (before 17 and 2), Hilton 14 and 4, Northrop Grumman 18 and 0 (both stopped before). No existing figure changed or lost, with the statement fallback on and off. Two filings still stop for the same reasons as before (BC-67, BC-68).
- Values checked: the two new figures of Hasbro (4,701.3 and 4,135.5 USD million) are those of the income statement; its other 17 figures are unchanged. Northrop Grumman gets 0 questions because no rule is triggered.
- Checks: 981 of 981 tests pass (38 new), run in 82 parts, four at a time, 305 s. The demo reports have the same content and only new rule file hashes. 14 safeguards were removed or broken on purpose in a copy; all are noticed by the tests (one was not at first, the test was made stricter).
- Own mistakes: the first complete test run failed in six parts and was stopped. Claude had edited `verified_rows.py`, which must stay verbatim (restored), and had removed a name that five existing replays use to block the network (put back; those tests were not changed). Both runs, tests and replay, were repeated on the final version. The first replay ran every filing with both versions (104 runs, about 25 minutes). It was stopped and changed: the new version runs on every filing and records whether a correction had any effect; the old version runs only where it had one or where the run stopped, plus five companies in full as a check of this shortcut. The first check of the safeguards ran out of time without a result and was repeated.
- BC-97: plan and program of a small paid test are ready (`v1.2-composition-wording/`, 32 calls of the second model, cap USD 0.60). Two sentences are added to the requirement, no keyword rule. Criteria fixed before any call. The free check passes and tells apart a wording that works, one without effect and one that refuses everything; estimated USD 0.51. No call was made.
- Known limits: BC-96 was tested with simulated errors only; the prior-year label of Hilton was assumed in the replay, because its cover was not saved; the replay ends with the selection of the questions.
- Frozen: runtime 2d77e3b4 (78 files, replaces 70a8b3a5), app 6c5e13f0. Status: local, not committed; no paid call, no download, no push, no deployment.

### AI-440: BC-97 wording test: stops the error, but refuses right evidence, not adopted (2026-12-29)

- Approved by the Project Developer: local commit of AI-439 and the plan (bae8c55), and one paid run of the small test with the second model only, at most USD 0.60.
- Tested: two more sentences in the requirement (what an amount contains is no reason for its change; an item that the filing itself links to the change is one). Same inputs, system prompt, answer fields and rules. Criteria fixed and committed before the calls.
- Expected: Martin Marietta p0473 refused, all right passages kept, 3M p0202 accepted in at least 3 of 4 answers. Actual: p0473 went from 4 of 4 accepted to 0 of 5, the five other right passages were kept (10 of 10), **3M p0202 went from 2 of 2 to 1 of 4**. Criterion K3 failed.
- Decided by the fixed rule: too strict, not adopted, no second wording. The engine and the prompts are unchanged. Confirmed by the Project Developer: the result and the failed K3 stay as they are, BC-97 is "Open - Known Limitation", no further prompt work on BC-97 and no rerun with the same cases.
- Why: the 3M passage speaks of the margin and of operating income together. With the new sentences the model asked for a direct link to the change and read the passage as an explanation of the margin only. The wording made it stricter in general, not only for "what an amount contains".
- Cost: 32 calls, USD 0.552 (estimated 0.51; the answers were longer than assumed). No failed call.
- Known limits: filings seen before, few answers per passage; the Royal Caribbean passage was refused with today's wording too (0 of 2), so it shows no improvement. Not an independent check.
- Status: local commit approved; no push, no deployment.

### AI-441: Second three-company test before V1.2: all five conditions passed, two revenue explanations missed (2026-12-29)

- Approved by the Project Developer: download the next companies in the fixed order, lock the answers, one paid run per company with Luna and Sol, at most USD 0.50 each and USD 1.50 in total, no rerun, the same conditions as before although BC-97 is open. Not approved: push, merge, deployment.
- Order of work: plan committed before the first download (59bcfee); 9 companies looked at, 3 usable (PANW, UNH, STZ); 48 figures typed from the statements and 12 questions answered by reading the filings, committed (7b0cc96); frozen (engine 2d77e3b4, app 6c5e13f0, prompts, models, switches; 87cc2d0); then the runs.
- Expected: no wrong figure and no wrong passage. Actual: 3 of 3 runs finished, 48 of 48 figures right, 0 wrong passages, 0 numbers without a source, 0 changed quotes, USD 0.128. All five conditions passed.
- Measures: companies prepared 6 of 9, usable for the test 3 of 9; evidence precision 2 of 2, recall 2 of 4; question precision 2 of 2, recall 2 of 4; correctly left open 8 of 8; both answers read against the filing, neither says more than its source. Time 71 to 118 s per company.
- Missed: the revenue explanations of UNH (p0258) and STZ (p0334) were not among the 15 retrieved passages, so no model saw them (BC-98). The four passages listed as open before the run were not used, so there is nothing for the developer to decide.
- Skipped: ZBH and LYV (two more cover date formats, BC-99), CCL (two registrants, BC-67), SJM (unmapped revenue tag, BC-100), NI (balance sheet in two tables, BC-101), SYK (no rule triggered).
- The corrections of AI-439 were not used by the three companies. Checked apart with real downloads and no model: HLT 14 figures and 4 questions, NOC 18 and 0, HAS 19 and 7, SNPS 20 and 7. Every download worked at the first attempt, so the retry of BC-96 has still not met a real time-out.
- Also found: a cost line is shown under the same name as a revenue line (BC-102).
- Known limits: 12 questions, 4 with a right explanation; Claude wrote the program and the answers, so this is not an independent check; BC-97 did not occur, which does not show that it is solved.
- Recommendation: publish V1.2 as a controlled demonstration with these limits stated, and do not change the engine before that. Status: approved by the Project Developer on 2026-12-29: local commit, push of the V1.2 branch and a pull request. Not approved: merge, deployment.

### AI-442: V1.2 merged, deployed to Azure and checked with one paid Starbucks run (2026-12-29)

- Approved by the Project Developer, step by step: commit, push and pull request; merge and image build after the tests passed; deployment with the six switches on, and one Starbucks run of at most USD 0.80. The per-run limit of the site stayed at USD 0.50.
- Pull request 2 merged as `8ddb6ce` after 6 of 6 checks passed; the content of `main` equals the tested commit `5cb46e4`. `deploy/docker-v1.0` moved to the same commit; Docker acceptance, image publishing and both CI workflows passed. These image tests run with the switches off.
- Azure: image `1b897c9497ec` -> `8ddb6cef136c`, revision `s3-workbench--0000006`, six switches set to on. Unchanged: secrets, `/data` mount, probes, size, cost limits. No new resource. Rollback: previous image and removal of the six switches (not needed).
- Checked online: Healthy, runtime 2d77e3b4 verified, four pages without an error, the nine earlier Live runs still listed, no error in the log lines read.
- Run `live-SBUX-20261229T123005Z-3efa65` (FY2025, started from the page after the developer unlocked it): succeeded, 11 of 11 questions, 35 calls, USD 0.1124, 152 s.
- Expected: same correct answers as the last local run, and the operating income question no longer uses the reasons given for the margin. Actual: as expected. Four questions show an explanation of the company (operating margin p0273, revenue p0279, interest expense p0292, operating cash flow p0327); the four quotes match the saved filing text word for word. Two questions ask for amounts only. Net margin, operating income, net income and inventory state that no sufficient explanation was identified; long-term debt leaves USD 7.9 million unmatched.
- Read by Claude, not confirmed by the Project Developer. A development company and one run, so no evidence for new companies.
- Known limit seen again: the filing names coffee prices as the reason for the inventory effect on cash flow; the inventory balance question does not use it, because it is another accounting basis.
- An anonymous visitor can open the result; the operator name is not shown. The start page still shows the older Starbucks result of `382dd147` first.
- Documents: README, its Chinese version and the architecture notes now name V1.2, its models and the second three-company test. LinkedIn text and first image (not in Git) updated to this run.
- On the developer's request the READMEs also separate development data, the two tests on companies not seen before (one failed, one passed) and the online acceptance, name BC-97, the missed explanations and the companies that cannot be analysed as limits, say that finishing all questions is no measure of accuracy, and link straight to the V1.2 Starbucks result. No earlier record was changed or removed.
- Asked for and only planned: showing the V1.2 result first on the start page.
- Status: deployed. Commit, push, pull request and merge of these document changes approved on 2026-12-29, documents only. Not approved: further paid runs, another deployment, publishing the LinkedIn post.
