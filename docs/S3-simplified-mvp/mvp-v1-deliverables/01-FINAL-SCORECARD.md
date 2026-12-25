# 01 | S3 MVP v1 Final Benchmark Scorecard

> English translation of the [original Traditional Chinese record](01-FINAL-SCORECARD.zh-TW.md). If the two differ, the original applies.

The final runtime `da2f8ed9…` (freeze commit `1ef25b0`) is `bb9bd377` plus BC-61 (accounting-basis veto) and BC-62 (financial-metric veto). 2026-12-09. Scoring of the final runtime `da2f8ed9` (including the historical E3 scoring) was assisted by Claude and confirmed item by item by the Project Developer using the [human review sheet](../experiments/scoring-framework/FINAL-REVIEW-SHEET.zh-TW.md): **Human-approved 2026-12-09**. Independent review has not been completed. The official held-out result remains `bb9bd377` (Human-approved) and is not rewritten because of later fixes. Every figure has its numerator, denominator, runtime and output location in [04-benchmark.json](04-benchmark.json). The sample is small and each company was run only once, so the results **do not represent the overall accuracy of the system**.

**Composition of the results**: MDLZ was rerun on `da2f8ed9`. UNP, ORCL, SHW and VZ reuse the outputs of `1c7a5f6b`. The two versions differ only in the BC-62 veto. The filings of these four companies contain no causal lead-in, and offline replay shows that their authorizations do not change.

## A. Quality

| Metric | Development (MDLZ, UNP, ORCL), `da2f8ed9` | Held-out (SHW, VZ), `bb9bd377` official result | Unit |
| --- | --- | --- | --- |
| Complete answers (✓) | 3/5 | 0/4 | Narrative questions, N/A excluded |
| Partial answers (△) | 2/5 | 0/4 | Narrative questions |
| Valid answer coverage (✓ + △) | **5/5** | **0/4** | Narrative questions |
| False authorizations | **0** | **1** (BC-61, accounting basis) | Count |
| Missed authorizations | 0 | 1 (BC-60) | Count |
| Objective questions | 6/6 | 4/4 | Questions |

**VZ Regression Case (after the BC-61 fix, `1c7a5f6b` output; not a held-out result)**: 1 correct refusal (Q_NET_001, basis mismatch), 0 false authorizations, 1 missed authorization (Q_REV_001, BC-60). Correct refusals do not count towards coverage.

**Citations and claims (final runtime, 6 Development claims)**

| Metric | Result | Unit |
| --- | --- | --- |
| Atomic claims supported by the source text | 29/29 | Atomic claims |
| Atomic claims supported on the basis the question requires | 29/29 | Atomic claims |
| Citation Validity | 7/7 | Citations |
| Citation Entailment (facts in the sentence) | 7/7 | Citations |
| Citation Entailment (required basis and metric) | 7/7 | Citations |
| Citation Completeness | 6/6 | Claims |
| Claim Faithfulness (to the source text) | 6/6 | Claims |
| Accounting Basis / Metric Alignment | 6/6 | Claims |

## B. Financial values

| Metric | Result |
| --- | --- |
| Accuracy of retrieved values (five companies) | **54/54** |
| Retrieval rate of benchmark values | 54/58 |
| Values not retrieved | 4/58 (SHW revenue and net income, two periods each, BC-59) |
| Incorrect values | **0** |
| Development signal decisions consistent with `bb9bd377` | 39/39 |
| Structured OCF reconciliation (6 saved filings, offline) | 2/6 (1/6 before BC-57) |

## C. Retrieval and coverage

| Metric | Result |
| --- | --- |
| Benchmark Direct/Partial passages in the top 15 (selected Development questions) | 1/2 |
| MDLZ Q_OPI_001 cause passages in the candidates | 3/3 (1/3 before BC-58) |

## D. System

| Metric | Result |
| --- | --- |
| Estimated API cost, three Development companies | USD 0.1166 (ledger estimate, not a bill) |
| Cost of the BC-62 MDLZ rerun (including the aborted first run) | USD 0.1715 |
| Full regression | 299/299 |
| Business efficiency benchmark | **Not Evaluated** |
