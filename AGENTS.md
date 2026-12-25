# Financial Analysis Agent | Development Guide

## 1. Project positioning

This project is an assistant for corporate financial analysis and credit due diligence. It combines structured financial data, Python calculations, an Agent and RAG to provide financial observations, documentary evidence, analysis directions and information gaps. Its output is reference material for reviewers. Humans are responsible for the final risk assessment and credit decision.

Do not describe experimental results, unverified analysis or planned architecture as completed production features.

## 2. How we work together

- Codex and Claude share this document and the [current S3 handoff](docs/S3-simplified-mvp/S3-HANDOFF.zh-TW.md). Before taking over, check the working tree and the division of tasks, and keep changes made by others. When working in parallel, divide the files first or use separate worktrees.

- Address the user as 「專案開發者」 (Project Developer). Use Traditional Chinese as the main language for conversation and development explanations.
- For important new concepts, first explain the purpose, inputs, outputs and expected results. Prefer English notebooks for building observable experiments, and include reference explanations with Reflect questions.
- Keep the Project Developer involved in core Agent architecture and code development. When AI implementation is explicitly authorised, stay within the scope of the task.
- For the detailed working process, see [Development collaboration](docs/development-collaboration.md).

## 3. Financial data and analysis

- For financial metrics, prefer sourced structured data and reproducible Python calculations. Figures disclosed directly in a 10-K may be used, but confirm the period, line item, unit and source.
- Keep the company, fiscal period, accounting basis and any necessary data limitations. Do not directly compare different accounting concepts, such as the ending inventory balance and the inventory adjustment in the cash flow statement.
- When data is insufficient, the period is unclear or a value cannot be calculated, say so explicitly. Do not make up values.
- Distinguish financial facts, management explanations, model inferences and items still to be confirmed. Do not conclude a cause or a credit decision from a single signal.

## 4. Agent, RAG and evidence

- The Agent operates within explicit boundaries for tools, data sources and execution.
- A relevant RAG passage is not necessarily direct evidence. Assess it against the information the investigation question requires. Industry background alone cannot prove a company's financial facts for the period.
- Answers must keep traceable citations and unconfirmed items. A valid citation ID does not mean the cited content supports the claim.
- Distinguish insufficient evidence, disclosure not found and execution failure. Do not claim that the system complies with financial supervision or regulatory requirements.

## 5. Strategy experiments and checks before starting work

S1, S2 and S3 identify different RAG strategies or experiment tracks. They do not represent release versions, a maturity ranking or a succession in which one replaces another. S3 is the current focus. S1 and S2 still have research and comparison value, and other strategies may be added later.

- Before starting, identify the strategy, question or Bad Case involved. Go from the index to the relevant section, and read only the affected functions, tests and necessary outputs. When continuing S3 in a new conversation, start from the [S3 development entry point](docs/S3-simplified-mvp/experiments/README.zh-TW.md#s3-%E9%96%8B%E7%99%BC%E5%85%A5%E5%8F%A3).
- Limit code searches to specific directories and file extensions first. Exclude Graphify output, vector caches and raw experiment output. Read only the relevant cells of a notebook. For large JSON files, extract the needed fields first and expand the details only on failure.
- Prefer existing interfaces and change only what is necessary. For documentation changes, check sections and links. For local code changes, run the corresponding tests first (`pytest -q --tb=short`). Widen testing according to impact for shared interfaces, the production flow or release acceptance. CI keeps its existing full checks.
- Prefer offline replay using saved inputs, outputs and human criteria. Call an affected stage only when new model or retrieval behaviour must be verified. Record Codex development usage (when available) separately from the Agent API's call counts and tokens.
- Record the architecture, prompts, parameters, results and limitations of each strategy separately. Do not treat a test of one strategy as verification of another.
- Compatible financial tools, data processing and other modules may be shared. Do not mix a strategy-specific flow into another strategy without the Project Developer's confirmation.
- Do not label an earlier strategy as obsolete, failed or completed because a newer one appears. Distinguish implemented, verified prototype, in experiment and not yet implemented. For specific architecture and progress, rely on the relevant documents, the actual code and the latest confirmed items.

## 6. Question bank and Bad Cases

- Always write Bad Cases in plain, concrete Traditional Chinese: what happened, why it is a problem, how to improve it and whether the fix is verified. Add a short explanation to necessary technical terms. Distinguish observed facts, possible causes and items still to be confirmed, and avoid presenting guesses as proven.
- Each question should have a clear investigation purpose, and signal and question IDs are kept. When changing a question, its required scope or its status, check whether the original purpose has been lost, and record the version and impact. Questions not yet reviewed stay in draft status.
- Bad Cases record important unexpected behaviour, its cause, the fix and the verification status. Ordinary operating mistakes that have been corrected and have no lasting effect can go in the development log and need no separate case.
- Label the strategy each case belongs to and keep the original context. Do not reassign a case because another strategy improved. Cross-strategy problems may reference each other, to avoid duplicate records and inconsistent statuses.

## 7. Testing and reporting results

- The S3 one-click production entry point dispatches to the compiled Company Graph. Company and question state are in scripts/s3_workflow/state.py, conditional routing is centralised in routing.py, and node wiring is in company.py and question.py. For changes to financial or evidence behaviour, look first at the shared stages in run_s3_mvp.py. The direct CLI serves as the sequential regression baseline. For the node reference and diagrams, see [LangGraph workflow](docs/S3-simplified-mvp/experiments/langgraph-modular-integration/README.zh-TW.md).

- The body of every S3 E2E, regression acceptance and retrieval comparison report must include an Evaluation Scorecard. List financial value accuracy, signal coverage and decision accuracy, the number of automatically selected questions, Strict/Inclusive Recall@K, Precision@K, Hit Rate@K, MRR@K, evidence classification accuracy, the distribution of Requirement states, narrative answer coverage, the number of times the Final Answer was triggered, claim and citation accuracy, the number of false authorizations, and the API calls, tokens, cost and latency of each stage. Retrieval reports also list per-question hits, misses, ranks and sources, and distinguish not indexed, missed in ranking, classification and authorization rejection.
- For each metric, state the numerator, denominator, scope, measurement basis and evaluation basis. Where applicable, list macro and micro averages, and separate objective source-table questions from narrative questions. Mark results as provisional while the Ground Truth is awaiting review. When there are no applicable positives, model outputs or reliable denominators, keep the field and mark it N/A with the reason. Present the main figures in the body. Item-level source text and details may link to saved artifacts.

- Define the expected behaviour and acceptance criteria before testing. Distinguish offline simulation, real API tests and multi-case evaluation.
- Report actual results, verified items and unresolved limitations. A successful Graph run does not mean the financial analysis or citations are correct, and a single success does not show reliability across companies or in general.
- For paid model calls, record the test purpose and the token usage when available. When comparing strategies, use the same questions, document scope and evaluation criteria where possible, and record differences in experimental conditions.

## 8. Documentation and development records

- Every update to a feature, notebook, prompt or retrieval flow also updates the [AI-assisted development log](docs/ai-assisted-development-log.md) in the same change. Focus on acceptance results: record the date, the location of the change, the test scenario, the expected behaviour, the actual observation and the supporting evidence, and mark each item as met, partially met, not met or not verified.
- State clearly whether a conclusion comes from offline replay, simulation or a live test. For unverified items, explain the verification scope or the evidence gap. In these records, a "problem" means a gap between the result and the expectation. Connection issues, environment setup, retries and debugging steps stay in the execution records.
- Distinguish the actual contributions of the Project Developer and AI. When important strategy architecture, question banks or designs change, update the related documents and keep the necessary records.
- Store the development records, experiment results and Bad Cases of each strategy separately. Shared components and cross-strategy rules belong in general documents or shared modules and need not be duplicated. When adding a strategy, create its own location for experiment records and do not overwrite existing data.

## 9. Environment and file safety

- When handling Chinese files in Windows PowerShell, use explicit UTF-8 encoding or Unicode escapes.
- Before running anything, confirm the repository root and the Python environment. Do not write API keys, confidential data or sensitive settings into code or logs.
- Do not delete, clear or overwrite important data or experiment results without confirmation.

## 10. Document index

General documents:

- [Development collaboration](docs/development-collaboration.md)
- [AI-assisted development and verification log](docs/ai-assisted-development-log.md)
- [Investigation question knowledge base](docs/investigation-directions.json)
- [Question bank notes (Traditional Chinese)](docs/investigation-directions.zh-TW.md)
- [Overall development direction](docs/roadmap.md)

RAG strategy experiments:

- [S1 strategy and experiment records](docs/S1-early-development/)
- [S2 multi-stage evidence assessment and attribution review strategy](docs/S2-multi-stage-rag/)
- [S3 simplified RAG strategy](docs/S3-simplified-mvp/)

Update this index when adding a strategy. The directories that actually exist in the repository take precedence over the paths above.

**Core principle: compare RAG strategies through reproducible experiments, and work step by step towards a reliable and efficient design while preserving financial correctness, evidence traceability and human review.**
