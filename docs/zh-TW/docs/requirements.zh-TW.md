# Product Requirements / 產品需求

## Future GUIDE MODE / 未來模式：查核引導模式

**Status / 狀態：planned, not implemented.** This is a future product mode; the exact scope and
release milestone remain to be decided with the user.

**Business goal / 業務目的：** support junior analysts in forming and testing their own hypotheses
while using the Agent to gather traceable evidence and highlight information gaps.

**Confirmed Project Developer direction / 專案開發者已確認方向：**

- The Agent first conducts an independent preliminary investigation and saves its evidence-backed
  working assessment. Do not show this assessment before the analyst's hypothesis is submitted and verified.
- The analyst sees a financial snapshot and submits a hypothesis, reasoning, or question.
- The Agent investigates the analyst's hypothesis, including supporting, contradictory and alternative
  evidence, without treating the hypothesis or its own earlier assessment as established truth.
- After verification, compare both lines of analysis and their evidence; the Agent may propose a
  synthesis with uncertainty and open questions. The analyst reviews and decides whether to adopt it.

**Proposed workflow / 建議流程：**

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

**Controls / 設計控制：** user hypotheses are unverified, not facts or authority to change access;
avoid leading the analyst or searching only for confirmation; preserve the original preliminary assessment
and document revisions; disclose differences in data scope and timing; disclose when evidence is insufficient;
show source-backed facts separately from management claims and hypotheses; avoid scoring the analyst
as correct without an agreed rubric; require human review for consequential conclusions. User-entered
material must be handled under an explicit privacy and retention policy in any real deployment.

**Illustrative acceptance cases / 驗收案例草案：**

- A user hypothesis is stored as a hypothesis and is not repeated as established fact.
- The Agent returns supporting and relevant contradictory evidence where found, with locations.
- If evidence is unavailable, it states the gap and does not invent a cause or force a conclusion.
- The analyst can revise a hypothesis and request a new evidence search.
- The initial assessment is hidden before hypothesis submission and verification, including through UI or API responses.
- The Agent compares both paths and may propose a synthesis only after verification; the analyst retains final judgment.
- The independent assessment is generated before the hypothesis, preserved for comparison, and not treated as a gold answer.

This feature must be evaluated for evidentiary accuracy and educational usefulness; the design alone
does not prove learning gains or regulatory compliance.

## 1. Problem / 問題

Analysts spend time collecting figures, comparing periods, and locating evidence. A useful assistant
should reduce that mechanical work without hiding calculations or inventing explanations.

分析者常花時間整理數字、比較期間與尋找佐證。系統應減少機械性工作，但不能隱藏計算方式或捏造解釋。

## 2. Target user / 目標使用者

- Primary: a junior financial analyst or learner reviewing public-company financial statements.
- Secondary: a reviewer who needs to verify the source, calculation, and assumptions.
- Not in scope: automated trading, personalized advice, or regulated production use.

## 3. MVP user story / MVP 使用者故事

Given a supported file for one company and two reporting periods, the user can select comparable
line items, view absolute and percentage changes, and receive a short summary whose material claims
link to source evidence.

使用者提供一家公司的兩期財報後，可以選擇可比較的科目，查看金額與百分比變動，並取得每項重要敘述
都能連回來源的短摘要。

## 4. Functional requirements / 功能需求

| ID | MVP requirement | Acceptance signal |
|---|---|---|
| FR-01 | Accept one documented input format | Invalid columns produce a clear validation error |
| FR-02 | Preserve company, period, unit, currency, statement, and source location | Every normalized fact has provenance |
| FR-03 | Compare matching line items across two periods | Absolute and percentage changes are reproducible |
| FR-04 | Handle zero, missing, and non-comparable values explicitly | No silent coercion or fabricated value |
| FR-05 | Produce a concise, evidence-linked result | Every material claim has at least one evidence reference |
| FR-06 | Save a machine-readable run record | Inputs, version, outputs, warnings, and timestamps are recorded |

## 5. Non-functional requirements / 非功能需求

- Correctness: deterministic calculations have unit tests, including edge cases.
- Traceability: results retain source and transformation metadata.
- Privacy: no real credentials or confidential statements are committed.
- Observability: important steps and failures use structured logs without sensitive payloads.
- Maintainability: financial logic is independent from UI, LLM provider, and storage.
- Reproducibility: dependency versions and CI checks are recorded.
- Accessibility: the first UI should remain usable without understanding agent internals.

## 6. Out of scope for MVP / MVP 不做

- PDF/OCR ingestion, XBRL automation, multi-company screening, valuation, forecasting;
- earnings-quality scoring, RAG, LangGraph, Streamlit, Azure deployment;
- autonomous decisions, portfolio actions, or personalized investment recommendations.

These appear in later milestones only after deterministic data and calculation foundations are tested.

## 7. MVP acceptance criteria / MVP 驗收標準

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
