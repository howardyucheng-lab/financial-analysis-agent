# 07 | Known Limitations

> English translation of the [original Traditional Chinese record](07-KNOWN-LIMITATIONS.zh-TW.md). If the two differ, the original applies.

## Historical errors that are fixed but must be disclosed

| ID | Problem | Historical impact | Fix |
| --- | --- | --- | --- |
| BC-61 | Scope authorization did not compare the accounting basis (net income attributable to the parent vs consolidated net income including non-controlling interests) | **1 held-out (`bb9bd377`) false authorization**; the official result is kept | Vetoed by Python from `1c7a5f6b`; VZ became a correct refusal (Regression Case) |
| BC-62 | The passage after a causal lead-in explained a different financial metric | 1 Development false authorization in `1c7a5f6b` (MDLZ revenue question) | Vetoed by Python from `da2f8ed9`, based on document structure |
| Review counterexamples (BC-61, BC-62) | Net income attributable to the parent and net income of unclear basis mixed in one passage (F1); the quote names the question's metric but the lead-in is about another metric (F3); passages under a lead-in covering several metrics (F3b) | Did not occur in practice (0 exposures in saved output) | From `60da5a12`: F1 and F3 go to Sol for review, are authorized only if Sol confirms, and are rejected on failure; F3b is rejected by Python |
| Review counterexample (BC-57) | When non-controlling interests appeared only in the income statement, reconciliation still started from NetIncomeLoss | Did not occur in practice; values were already protected by the check that the items sum to operating cash flow | From `60da5a12`: the fallback is refused when the income statement has non-controlling interests, and the reason is disclosed as is |
| BC-63 | `except (ValueError, InvalidOperation)` in `s3_debt.py` did not import `InvalidOperation` (found by lint on 2026-12-10) | When the long-term debt cross-check met a non-numeric iXBRL value (such as a dash for zero), the whole company run would abort with a NameError; no incorrect figure would be produced; no saved E2E triggered it | From `382dd147`: the import was added and the value is skipped; 3 regression tests added |
| Home directory path | Production code imported experiment files from `Path.home()/"Desktop/financial-analysis-agent"`; 6 tests also hard-coded this path (found during the refactoring assessment on 2026-12-10) | Could not load on other machines, containers or CI, and 7 test files failed at collection; the imported files were outside the runtime fingerprint. This is probably why the second review could run only 41 tests | From `382dd147`: production code is provided by `scripts/s3_components/` and no longer references `docs/` or the home directory |

## Unresolved problems

| ID | Problem | Impact | Category |
| --- | --- | --- | --- |
| BC-59 | The SHW income statement was not recognised | 4 values could not be retrieved; no SHW narrative question was selected | Coverage |
| BC-60 | A consolidated-level cause sentence that mentions a segment and has no Item 7 path is rejected | 1 missed authorization | Coverage |
| BC-58 | Sol does not infer causality from position, so only expanded passages that name the metric are authorized | MDLZ Q_OPI_001 is △ | Coverage |
| BC-56 | The list of company-level headings does not include "Executive Summary" | UNP Q_OCF_001 is △ (misses p0212) | Coverage |
| BC-62 residual | Mini's `source_basis` has no operating income option; a revenue question labelled `net_sales` is not sent to Sol | The model may mislabel; the Python veto catches this | Correctness (safeguard in place) |
| Non-GAAP disclosure | The system does not yet guarantee that every non-GAAP metric is labelled as such. Example: the MDLZ revenue answer cites Organic Net Revenue. Its values and causes were not mixed with GAAP revenue, but the answer does not say non-GAAP (the source marks it in a footnote) | Readers must return to the source to learn the nature of the metric; source support, numerical accuracy and attribution are not affected (Project Developer's ruling: no score change and no separate development task) | Disclosure completeness |
| ORCL reconciliation | The presented values in the cash flow statement are ambiguous | ORCL Q_OCF_003 cannot be verified | Coverage |
| F2 (review) | BC-61 does not check for the USD unit when reading the income statement | Used only to compare whether two numbers in the same table are equal; US filers report in USD, and errors lean towards rejection | Correctness (low risk) |
| F4 (review) | "Adjusted operating margin" is labelled as adjusted operating income | The label is inaccurate, but the result is always rejection | Accuracy of review explanations |
| BC-40 | Unexplained difference in the KO long-term debt cross-check | Marked as deferred | Coverage |

## What was not tested

- **The BC-62 veto being triggered in E2E**: Mini did not propose p0349 again in the final round. The veto was verified only by offline tests and the replay of 126 records (as directed by the Project Developer, runs were not repeated just to reproduce a model error).
- **Generalisation of BC-62**: the 8 saved filings contain only 1 causal lead-in (MDLZ p0347).
- **Early records that cannot be replayed**: `final-answer-step5` did not save the filings for AAPL Q_REV_001 and CAT Q_OCF_001, so the BC-62 replay cannot cover them.
- **Segment-scope false authorization for SHW**: because of BC-59, this test was never executed. The Project Developer decided to list it as a limitation (option A of D1).
- **The `ProfitLoss` priority rule of BC-57**: the VZ cash flow signal did not trigger, so E2E did not exercise it. There are only offline tests.
- **Model non-determinism**: each company was run only once per version. The MDLZ revenue question selected different evidence in different runs, and the variance was not estimated.
- **Composite results**: the final runtime results combine MDLZ (`da2f8ed9`) with the other four companies (`1c7a5f6b`).
- **The frozen code and the scoring evidence are different versions**:
  - The code frozen for release (`s3-mvp-v1`) is `382dd147` (`60da5a12` + BC-63 + minimal refactoring), but the E2E evidence for the benchmark and scoring still comes from `da2f8ed9` and `1c7a5f6b`.
  - `60da5a12` was replayed on 137 saved records with no change in authorization, reconciliation or routing. Only one additional E2E was run, for the MDLZ revenue question (passed).
  - `382dd147` has no new E2E. Verbatim copying and AST checks, equivalence replay of 5 sets of saved output for SBUX/PEP/KO, and replay of 138 historical records show that it behaves the same as `60da5a12`.
- **Independent reproduction of the full tests and historical replay**: the environments of the second (`60da5a12`) and third (`382dd147`) difference reviews both lacked dependencies. The second round ran only 41 tests. In the third round a partial run passed 244 tests, and the full run with saved data timed out. The full regression, the historical replay and the LangGraph saved-output equivalence have been measured only by Claude.
- **CI has no saved data**: saved filings and model outputs are not under version control, so 47 tests are skipped on CI, including the BC-57 reconciliation tests, review counterexample R5 and the LangGraph saved-output equivalence test. Clean-environment CI was tested only by Claude, on Windows. The third review completed only a partial test on Linux with incomplete dependencies, which is **not Linux CI acceptance**. Official CI must confirm that both the Windows and Linux runners pass.
- **Real-model triggering of the new B1 routes**: the path that sends F1/F3 to Sol has no real E2E evidence, only integration tests without API calls and 48 Sol semantic experiments (8 cases × 3 rounds × 2 options). The MDLZ revenue E2E did not trigger it and was not rerun, as directed.

## Boundaries of reasonable refusal

- When the filing gives no direct attribution, the system does not answer and the question is scored N/A, for example the net income questions for MDLZ and UNP.
- The system does not extend the causes of operating income to net income or revenue, and does not make bridging inferences.
- When there are non-controlling interests and the basis of the evidence cannot be confirmed, the system does not answer (BC-61).
- When the evidence describes only offsetting factors, the answer can list only those factors and must state the gap, for example MDLZ Q_OPI_001.

## Found after the V1.0 freeze (Post-Freeze)

- **BC-64 | XBRL interest expense concept mapping** (Open, Deferred to V1.1): MSFT and NVDA use `InterestExpenseNonoperating`, but the core accepts only `InterestExpense`. Interest expense is therefore missing and both interest coverage signals are unavailable. They stay unavailable for now, and no unverified figure is substituted. A similar case is Coca-Cola (BC-39). See [bad cases](../bad-cases/bad-cases.md).
- **BC-65 | Consolidated revenue question retrieved product-level evidence** (Open, Deferred, to be handled after the first deployment): for MSFT FY2026, the question "how does management explain the change in revenue" retrieved the revenue passage for a single product, LinkedIn, instead of the revenue changes and causes of the three segments. A possible cause is that retrieval, reranking or evidence selection does not distinguish the consolidated, segment and product levels. This has not been investigated or confirmed. After deployment, check the retrieval trace first and then decide on a minimal fix. See [bad cases](../bad-cases/bad-cases.md).
