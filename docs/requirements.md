# Product Requirements

## Future GUIDE MODE

**Status: planned, not implemented.** This is a future product mode; the exact scope and
release milestone remain to be decided with the user.

**Business goal:** support junior analysts in forming and testing their own hypotheses
while using the Agent to gather traceable evidence and highlight information gaps.

**Direction confirmed by the Project Developer:**

- The Agent first conducts an independent preliminary investigation and saves its evidence-backed
  working assessment. Do not show this assessment before the analyst's hypothesis is submitted and verified.
- The analyst sees a financial snapshot and submits a hypothesis, reasoning, or question.
- The Agent investigates the analyst's hypothesis, including supporting, contradictory and alternative
  evidence, without treating the hypothesis or its own earlier assessment as established truth.
- After verification, compare both lines of analysis and their evidence; the Agent may propose a
  synthesis with uncertainty and open questions. The analyst reviews and decides whether to adopt it.

**Proposed workflow:**

1. Agent independently investigates and records a preliminary assessment, assumptions, evidence,
   limitations, source versions and as-of date before receiving the analyst's hypothesis.
2. Show validated financial figures, calculation periods, sources, and candidate signals, without
   revealing the Agent's preliminary assessment to the analyst at this stage.
3. Analyst submits a hypothesis and, optionally, the evidence they believe is needed.
4. Agent verifies the hypothesis within approved tool and document scope, seeking supporting and
   contradicting evidence and plausible alternatives; clearly identify any new sources or cutoffs.
5. Present both paths side by side, including agreements, differences, sources and gaps; then propose
   a qualified synthesis. If evidence is insufficient or conflicting, state that rather than force a conclusion.
6. Analyst reviews, may revise the hypothesis, and decides whether to adopt or modify the synthesis.

**Controls:** user hypotheses are unverified, not facts or authority to change access;
avoid leading the analyst or searching only for confirmation; preserve the original preliminary assessment
and document revisions; disclose differences in data scope and timing; disclose when evidence is insufficient;
show source-backed facts separately from management claims and hypotheses; avoid scoring the analyst
as correct without an agreed rubric; require human review for consequential conclusions. User-entered
material must be handled under an explicit privacy and retention policy in any real deployment.

**Illustrative acceptance cases (draft):**

- A user hypothesis is stored as a hypothesis and is not repeated as established fact.
- The Agent returns supporting and relevant contradictory evidence where found, with locations.
- If evidence is unavailable, it states the gap and does not invent a cause or force a conclusion.
- The analyst can revise a hypothesis and request a new evidence search.
- The initial assessment is hidden before hypothesis submission and verification, including through UI or API responses.
- The Agent compares both paths and may propose a synthesis only after verification; the analyst retains final judgment.
- The independent assessment is generated before the hypothesis, preserved for comparison, and not treated as a gold answer.

This feature must be evaluated for evidentiary accuracy and educational usefulness; the design alone
does not prove learning gains or regulatory compliance.

## 1. Problem

Analysts spend time collecting figures, comparing periods, and locating evidence. A useful assistant
should reduce that mechanical work without hiding calculations or inventing explanations.

## 2. Target user

- Primary: a junior financial analyst or learner reviewing public-company financial statements.
- Secondary: a reviewer who needs to verify the source, calculation, and assumptions.
- Not in scope: automated trading, personalized advice, or regulated production use.

## 3. MVP user story

Given a supported file for one company and two reporting periods, the user can select comparable
line items, view absolute and percentage changes, and receive a short summary whose material claims
link to source evidence.

## 4. Functional requirements

| ID | MVP requirement | Acceptance signal |
|---|---|---|
| FR-01 | Accept one documented input format | Invalid columns produce a clear validation error |
| FR-02 | Preserve company, period, unit, currency, statement, and source location | Every normalized fact has provenance |
| FR-03 | Compare matching line items across two periods | Absolute and percentage changes are reproducible |
| FR-04 | Handle zero, missing, and non-comparable values explicitly | No silent coercion or fabricated value |
| FR-05 | Produce a concise, evidence-linked result | Every material claim has at least one evidence reference |
| FR-06 | Save a machine-readable run record | Inputs, version, outputs, warnings, and timestamps are recorded |

## 5. Non-functional requirements

- Correctness: deterministic calculations have unit tests, including edge cases.
- Traceability: results retain source and transformation metadata.
- Privacy: no real credentials or confidential statements are committed.
- Observability: important steps and failures use structured logs without sensitive payloads.
- Maintainability: financial logic is independent from UI, LLM provider, and storage.
- Reproducibility: dependency versions and CI checks are recorded.
- Accessibility: the first UI should remain usable without understanding agent internals.

## 6. Out of scope for MVP

- PDF/OCR ingestion, XBRL automation, multi-company screening, valuation, forecasting;
- earnings-quality scoring, RAG, LangGraph, Streamlit, Azure deployment;
- autonomous decisions, portfolio actions, or personalized investment recommendations.

These appear in later milestones only after deterministic data and calculation foundations are tested.

## 7. MVP acceptance criteria

The MVP is accepted when:

1. a documented sample file completes the workflow on a clean machine;
2. calculated changes match a manually checked expected result;
3. missing, zero-base, duplicate, and unit-mismatch cases are covered by tests;
4. every displayed claim exposes its evidence and calculation context;
5. an unsupported file fails safely with an actionable message;
6. CI runs linting and tests successfully;
7. a reviewer can reproduce a result by following the README.



## Financial number provenance and verification requirement

Every financial number used in an analysis or answer must retain a traceable source and its verification status. The following are requirements for the planned implementation.

- Structured financial facts retain company, concept, period and period-end, value, unit, filing date, accession and source location. Data selection and comparability must be checked before use.
- Financial figures disclosed in narrative passages or tables retain the exact excerpt or table context, document identity, locator, period, unit and accounting meaning. Record how the value was extracted and whether it is pending review or verified. Automated extraction alone does not establish verification.
- Derived financial facts retain the calculation method, input fact identifiers, period and unit, so the original source records can be traced through the calculation. A missing or incompatible input produces an explicit unavailable result.
- Answers link financial claims to the relevant fact or calculation identifiers and document sources. Missing sources or unverified values remain visible as unresolved or pending review rather than being represented as verified.
- Apply the same provenance requirement to normal mode and Guide Mode. Human reviewers can inspect sources and calculations before making a final judgment.

These requirements are not yet a claim that the end-to-end validation and answer format have been implemented.
