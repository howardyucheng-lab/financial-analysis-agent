# Development Roadmap

## Collaboration agreement (current)

Follow [Development collaboration](development-collaboration.md): every new concept is first prototyped and verified in an English notebook; after review, the Project Developer and AI jointly design and implement the real `.py` workflow. The Project Developer participates in architecture decisions and core code. Batch 2-4 related tasks where useful and include reference answers directly under Reflect questions. Familiar concepts can be applied directly to production code.

Notebook folders: `notebooks/financial_foundations/` (01-34) and `notebooks/agent_development/` (current Agent prototypes). Notebook counts are flexible; progress toward working project features.

## Current status (2026-12-12)

The chapter plan and M1–M12 below are the original planning records. They show how the work was planned, not what is finished today.

- **Implemented:** SEC data import, financial metrics and the 13 screening signals, question selection, evidence retrieval and assessment, the LangGraph workflow, the Streamlit Workbench with human review and an audit trail, and deployment on Azure Container Apps.
- **Not implemented:** Guide Mode, human-supplied evidence, reusable investigation directions, and uploading documents into the Workbench (it analyses public SEC 10-K filings only).
- **Evaluation:** completed for the S3 MVP with a small sample; see the [final scorecard](S3-simplified-mvp/mvp-v1-deliverables/01-FINAL-SCORECARD.md) and [known limitations](S3-simplified-mvp/mvp-v1-deliverables/07-KNOWN-LIMITATIONS.md).

For what the product does now, read the [README](../README.md) and [architecture](architecture.md). The sections below are the original planning records and do not represent current progress.

## V1.1 cross-company robustness (proposed, not started)

Basis: [V1.1 robustness review](S3-simplified-mvp/V1.1-CROSS-COMPANY-ROBUSTNESS-REVIEW.zh-TW.md). Code changes to the frozen engine need the Project Developer's approval and a new freeze. Current stage order and acceptance criteria: [V1.1 remediation plan](S3-simplified-mvp/V1.1-REMEDIATION-PLAN.zh-TW.md) (not approved for implementation).

1. **Deterministic reliability**
   - [ ] Measure baseline financial extraction on unseen companies (no model calls).
   - [ ] Stop segment sentences being authorised as company-level causes (review finding F3).
   - [ ] BC-59: use the filing's own statement classification, compare amounts as decimals.
   - [ ] BC-60: recognise "consolidated operating revenues" and shared title variants.
   - [ ] BC-64: reviewed, versioned concept registry, re-validated per filing.
   - [ ] Consolidate duplicated statement identification.
2. **Experiment: LLM-assisted statement identification (conditional)**
   - [ ] Only if at least 10% of primary statements remain unresolved after step 1.
   - [ ] Offline, outside the engine, one Mini call per filing, table IDs only; keep or reject on the criteria in section 12 of the review.
3. **Confirmation**
   - [ ] Evaluate the chosen version on filings not used during development.

Deferred: LLM-assisted financial concept mapping.

## Chapter plan

Each chapter includes multiple English notebooks where needed, collaborative implementation, code review,
tests and a progress update. The number of notebooks is adjusted to the level of understanding and risk.

### A. Pre-Agent foundation (current when written)

- Finish merging calculation details into the 13-signal screening result; test values, thresholds,
  source provenance, missing data, ambiguous facts, and the agreed Starbucks historical case.
- Review SEC reporting periods, as-of policy and filing provenance; explicitly document MVP limits.
- Define Tool input/output, failure modes, selected-data permissions, and evaluation cases.
- The Project Developer implements and verifies representative cases; AI assists with implementation as explicitly recorded.

### B. Agent architecture and LangGraph

- Discuss the corporate-credit workflow, user handoffs, business value, accountable ownership,
  suitability of dynamic planning, data access, and risk controls before building.
- Prototype and validate concepts in separate notebooks for state, nodes, edges, tool calls, branching, errors,
  bounded iteration, audit trail, and human review; adapt the order to actual needs.
- Build a small fixed-workflow baseline and compare it with a bounded Agent on the same cases.
- Prototype and validate new concepts in notebooks first, then jointly design and write the production `.py` workflow.
  The Project Developer participates in the real State, nodes, routing, and tool integration; see the collaboration agreement.
- Design future GUIDE MODE: the Agent first records an independent, initially hidden assessment;
  after the analyst submits a hypothesis, investigate supporting and contradicting evidence, compare
  both paths and propose a qualified synthesis for analyst review.

#### Guide Mode: analyst hypothesis and tool selection

- After the independently generated preliminary investigation is preserved and hidden,
  accept the reviewer's hypothesis as unverified input.
- The Agent proposes evidence needs and chooses among permitted tools, such as
  financial-fact lookup and filing search. Code enforces the company, period, filing
  cutoff, tool allowlist and query limits; the hypothesis does not change permissions.
- Seek supporting and contradicting evidence and plausible alternatives where available.
  Record the hypothesis, tool choices and reasons, sources, missing information,
  scope or cutoff differences, and comparison with the original investigation.
- After verification, present a qualified synthesis for human review. Preserve uncertainty
  when evidence is insufficient or conflicting.
- Evaluate whether tool choices fit the hypothesis, relevant contrary evidence is sought,
  the hypothesis remains distinct from established fact, and the original assessment is
  not exposed before verification. Actual learning outcomes require user testing.

Status: planned; no tool selection, second investigation or evaluation has been implemented
by this roadmap entry.

#### Future Guide Mode improvement: reusable investigation directions

Status: planned after the core Guide Mode workflow. No direction library or evaluation is implemented by this plan.

The reviewer submits a hypothesis. The Agent investigates it and records supporting evidence, contradictory evidence, or an unresolved gap. A potentially reusable direction becomes a candidate. A reviewer approves, revises, merges, rejects, or disables it before it becomes available to later investigations. In a new case, the Agent retrieves applicable approved directions as possible questions and verifies each against the new evidence. An earlier hypothesis is not an established cause.

Suggested record fields: direction, related signal, applicability and industry, source and link to the originating investigation, verification status, supporting and contrary evidence or gaps, review status, reviewer decision, version, access permissions, and retention policy. Statuses include pending review, approved, and disabled.

Key design challenges:

- Distinguish an unverified hypothesis from a finding; preserve its original context and verification result.
- Avoid transferring company- or industry-specific causes to unrelated cases; record applicability and explain why a direction was selected.
- Reduce confirmation bias by seeking alternative explanations and contradictory evidence.
- Prevent low-quality or duplicate suggestions from accumulating through human review, merging, and versioning.
- Protect case-specific and confidential information using scoped access, minimization, and retention controls. Use public or synthetic data for the portfolio demo.
- Verify that the library helps by comparing the same cases with and without it: evidence coverage, unsupported claims, unnecessary searches, token cost, and human review outcomes.

Initial scope: review and approve a small set of reusable directions. Display their origin and applicability when suggested, and recheck them against the current case. First complete the general-mode investigation and core Guide Mode before implementation.

#### Optional Graphify pilot

After the first formal LangGraph workflow runs, try [Graphify](https://github.com/Graphify-Labs/graphify)
as a local code navigation tool. Scan only `src/` with the LLM backend disabled. Compare it with
`rg` on practical cross-file questions, such as which workflow node calls `screen_with_details()`.
Check navigation accuracy and time before deciding whether to keep it. Use LangGraph execution and
tests to verify routing behavior. Treat Graphify as an optional development tool outside Agent
runtime dependencies. Any token savings being evaluated concern code exploration.

### C. Filing evidence and RAG

- Discuss business evidence needs, permitted documents, attribution, limitations and cost.
- Split implementation into document preparation, chunking/metadata, retrieval, citations, insufficient
  or conflicting evidence, prompt injection, and retrieval evaluation as needed.
- Preserve original source location and distinguish management claims from verified facts.

### D. Evaluation and governance

- Compare deterministic calculation, retrieval quality, grounded claims, decision routing, failure
  cases, privacy, latency and cost; include negative cases and material mitigating evidence.
- Review human oversight, access control, logging and reproducibility in the actual use scenario.
- Recheck the current applicable requirements and official guidance for each target jurisdiction;
  use Taiwan FSC financial-sector AI guidance as a reference with verified exact page numbers.
- Clearly label guidance, binding obligations, engineering recommendations and assumptions; a
  consultation paper or portfolio prototype is not itself proof of regulatory compliance.
- Assess analyst-led mode for confirmation bias, source quality, information gaps, analyst control,
  privacy, and whether it supports learning; do not assume educational benefit without evaluation.

#### Evaluation pilot: Starbucks profitability

Use `tests/fixtures/starbucks_2025_profitability.json` as reviewer-only reference data. The
three existing evidence IDs identify reference groups. Before scoring, freeze the filing
and chunking version, assign stable chunk IDs, and have a reviewer map relevant chunks
to each reference group. Review new relevant passages and version the labels.

- **Precision@5:** relevant chunks in the top five divided by five. Record when the
  retriever returns fewer than five and count unfilled positions as misses.
- **Reference coverage@5:** unique reference groups matched in the top five divided
  by the three labelled groups. Report this as coverage of the labelled reference.
  Once chunk-level labels exist, also report Recall@5 using relevant chunk IDs.
- **Leakage:** record violations separately for evaluation-answer isolation, filing
  cutoff enforcement, and Guide Mode visibility before secondary verification.
  Verify the model inputs and index, the eligible filing dates, and the user-visible
  outputs for each mode respectively.
- **Overkill:** report unnecessary escalation among cases labelled as not requiring
  escalation, alongside missed escalation among cases labelled as requiring it.
- **Human Review Quality:** use seeded material defects and record detection,
  remaining defects after correction, source traceability, and review time.
  Compare general mode and Guide Mode on matched cases and report reviewer count.

Begin with retrieval and the first two leakage checks. Evaluate escalation and Guide
Mode when their workflows exist. Report sample counts with each result.

### E. UI and deployment

- Explore analyst workflow, usability, business value and traceability before building Streamlit.
- Split implementation into input/validation, financial results, evidence and review workflows as needed.
- Consider a financial snapshot, analyst hypothesis entry, independent/analyst evidence comparison,
  and a post-verification synthesis for GUIDE MODE; conceal the initial assessment before verification.
- Consider Azure deployment only when required, with documented permissions, privacy and costs.

The number and order of notebooks are not fixed. The Project Developer sets the development pace, writes the core implementation,
and explicitly delegates suitable tasks to AI; record actual contributions and verification.

Each milestone should be a small GitHub issue and pull request. The Project Developer writes the core implementation;
support focuses on examples, questions, review, and debugging.

## M0 - Project foundation (completed)

- Create the repository structure, bilingual README, documentation, test setup, and CI.
- Treat the current Python package as a provisional technical skeleton, not a confirmed solution.
- Done when a fresh environment passes all checks and the project boundaries are documented.

## M1 - Define the business problem (original outline)

- Choose the primary business scenario and user.
- Describe the business objective, trigger, expected decision, inputs, outputs, and stakeholders.
- Map the current `As-Is` credit due-diligence workflow without assuming an Agent is needed.
- Identify observed or hypothesized pain points and mark which still need validation.
- Define a measurable problem statement and the cost or risk of the current process.
- Deliverable: confirmed problem statement and the first presentation slide.
- No financial-analysis feature is implemented in this milestone.

## M2 - Agent suitability and target workflow

- Break the workflow into individual tasks.
- Classify each task as deterministic automation, Agent assistance, human decision, or out of scope.
- Define human accountability, review points, stop conditions, and evidence requirements.
- Draw the proposed `To-Be` workflow and select the smallest valuable Agent use case.
- Deliverable: Agent suitability matrix, target workflow, and the second presentation slide.

## M3 - MVP requirements and acceptance criteria

- Convert the selected use case into user stories and explicit scope boundaries.
- Define the input data, expected output, failure behavior, audit trail, and success metrics.
- Review whether the provisional architecture still fits the confirmed workflow.
- Deliverable: approved MVP specification before feature implementation begins.

## M4 - First deterministic financial tool

- Agree on a tiny two-period CSV schema based on the confirmed MVP.
- Project Developer implements absolute change first, then percentage change.
- Add edge cases: zero base, missing value, unit mismatch, duplicates.
- Deliverable: tested variance-analysis Tool with no LLM.

## M5 - SQL and normalized facts

- Design tables from observed data, not speculation.
- Project Developer writes table creation, inserts, filters, joins, and aggregations.
- Add provenance and run records; reconcile SQL output with test fixtures.

## M6 - Financial-statement ingestion

- Add one public, documented source format.
- Validate statements and preserve original locators.
- Add fixtures that contain realistic formatting errors.

## M7 - Earnings-quality analysis

- Define formulas and accounting assumptions before coding.
- Implement one signal at a time with hand-checked examples.
- Keep scores explainable; avoid a black-box composite score at first.

## M8 - Evidence retrieval and RAG

- Chunk and index only after provenance is stable.
- Evaluate retrieval separately from answer generation.
- Require citations and test prompt-injection cases.

## M9 - LangGraph workflow

- Introduce only when branching, retry, and human-review state are real needs.
- Keep calculation tools independent from the graph framework.

## M10 - Streamlit portfolio UI

- Upload, validation preview, analysis result, evidence panel, and warnings.
- Make limitations and review status visible.

## M11 - Azure deployment

- Threat model, managed secrets, least privilege, telemetry, cost limits.
- Use synthetic or public data in the public demo.

## M12 - Evaluation and release

- Golden calculations, retrieval metrics, citation coverage, groundedness,
  robustness, latency, and cost.
- Publish a model card/system card style summary and a reproducible demo.

## Suggested next milestone

Define the primary corporate-credit due-diligence scenario. Start with the user, business trigger,
decision being supported, required inputs, expected output, and current workflow. Do not propose an
Agent feature until the current process and problem have been described clearly.

## Future improvement: calculate signals once and retain their evidence

- Status: proposed; defer implementation and retain the current screening and detail-attachment flow.
- Review whether a signal can calculate its metric once and return its status, values, rule, sources, and missing-data information together. This could reduce duplicated logic and the risk of inconsistent results.
- Start with one cash-flow signal and compare its results with the existing implementation before considering the other signals. Preserve behavior for missing data and validate existing tests and the tool contract.
- The current source comparison is order-sensitive and does not establish complete snapshot or filing-version consistency. Evaluate provenance and data-version checks separately.



## MVP financial and filing comparison scope

For the first version, treat the 10-K amounts as previously checked, as requested by the Project Developer. Preserve the Python result, underlying financial fact sources, retrieved filing text and source links. For each relevant metric, present whether the filing passage supports the Python observation, appears to contradict it, or does not mention it. Where the available information is unclear, expose the uncertainty.

Detailed automated checks of accounting meaning, period naming, units, filing revisions and comparability are deferred to later development. The first-version assumption concerns source figures and does not establish that the comparison or model-generated interpretation is correct. Evaluate the comparison using saved examples before treating it as reliable.


## S3 backlog: Q_DEBT_001 R3 conditional follow-up search (deferred)

Python first calculates the preliminary difference between the carrying amount and financing cash flows on the same basis. Only when the difference reaches a materiality threshold, to be confirmed later, does it trigger a follow-up RAG search for foreign exchange, hedging, discount and premium amortisation, non-cash and other changes. Only items that state an amount, period, basis and source can go back to Python for recalculation. When evidence is insufficient, keep the partial or unsupported status, the unreconciled amount and the reason. Future regression will use the unreconciled USD 1,080M in Coca-Cola FY2025. This item is deferred and is not part of the required acceptance for this MVP version.
