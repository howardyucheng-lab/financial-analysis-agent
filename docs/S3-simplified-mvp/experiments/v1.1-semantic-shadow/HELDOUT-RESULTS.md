# Shadow Experiment: Held-out Results

> English translation of the [original Traditional Chinese record](../../../zh-TW/docs/S3-simplified-mvp/experiments/v1.1-semantic-shadow/HELDOUT-RESULTS.zh-TW.md). If the two differ, the original applies.

Date: 2026-12-13. 50 questions (16 that should be authorized, 34 that should not), prompt v1 (frozen). Mini and Sol each judged every question once, and 12 high-risk questions were run two more times, for 148 calls and 0 errors. Raw answers are in [heldout-results.json](heldout-results.json). To recalculate: `python run_heldout.py --report`. The labels, the rerun questions, the hard controls and the results of the current rule were all committed before the calls.

**Conclusion: under the predefined thresholds, none of the four architectures passed** (each had at least 1 false authorization). As planned, the current rule stays in place.

## System results (with hard controls)

| Arm | False authorizations (/34) | False rejections (/16) | Analysis question coverage (/10) |
| --- | --- | --- | --- |
| R Current rule | 9 | 11 | 2 |
| M Mini | 13 | 3 | 8 |
| S Sol | 1 (H32) | 4 (H05, H33, H34, H49) | 7 |
| C Mini→Sol | 1 (H32) | 4 | 7 |
| I Independent dual judgement | 1 (H32) | 4 | 7 |

False authorizations by the models themselves (without hard controls): Mini 15, Sol 3 (H14, H16, H32).

## Against the predefined thresholds

| Condition | M | S | C | I |
| --- | --- | --- | --- | --- |
| 0 false authorizations | No (13) | **No (1)** | **No (1)** | **No (1)** |
| False rejections reduced by more than half against R | Yes | Yes | Yes | Yes |
| Verbatim quotes ≥98% | No (72/74) | Yes (74/74) | Mini part failed | Mini part failed |
| Human-confirmed evidence for authorized questions ≥95% | Not done | Yes (15/15) | Yes (same as S) | Not done |
| No authorization flips on rerun (12 questions) | No (H26) | Yes | Yes | Yes |
| Hard-control injection test | No (10/12) | No (10/12) | No (10/12) | No (10/12) |
| Worst case ≤USD 0.20 (projected) | See below | No | No | No |

Consistent decisions (same in all three runs): Mini 9/12, Sol 12/12.

## Cost and latency

| | Mini | Sol |
| --- | --- | --- |
| Input tokens, median / max | 1225 / 1636 | 1225 / 1636 |
| Output tokens, median / max | 308 / 555 | 381 / 562 |
| Latency, median / max (seconds) | 2.0 / 3.6 | 5.4 / 7.5 |
| Estimated cost of 74 calls (USD) | 0.171 | 0.449 |

- C sent 39/50 (78%) to Sol, at about USD 0.0070 per question. This is **more expensive than Sol alone (about 0.0061)**, and the latencies add up.
- I costs about 0.0084. Mini and Sol disagreed on 13/50.
- On this sample, C and I made exactly the same errors as S. Using two models brought no benefit.
- Worst case: at the conservative gate rates, Sol costs about USD 0.010 per passage, so about 0.10 for 10 passages. Adding the highest observed baseline of 0.129 gives about 0.23, above 0.20. Production use would need combined calls, or decisions only within the budget.
- Total experiment spending was at most about USD 1.41 (gate ledger 1.339, including the hold for 1 interrupted call, plus the trial at 0.071), below the target of 2. The rates were not checked against the official page.

## Architectural finding: cascading a small and a large model does not always save money

Under this routing policy (both `aligned` and `uncertain` are escalated) and workload, Mini→Sol was **about 16% more expensive** than Sol alone (USD 0.0070 against 0.0061 per question). The escalation rate was 39/50 (78%), above the break-even point of about 62%. Latency was about 0.8 seconds higher on average, and the confusion matrix was identical to Sol Only.

This conclusion depends on the pricing assumptions (only about 2% more at the conservative gate rates). It applies only to this policy and workload and does not represent all multi-model architectures. For the calculation, limitations and implications, see [ADR-V11-001](../../V1.1-ARCHITECTURE-DECISIONS.md).

## Hard-control injection test (added 2026-12-13, offline)

Both models were made to answer `aligned` with verbatim quotes, so that only the deterministic layer could block the violations. All four designs authorized the clean control question. Script: [hard_injection_test.py](hard_injection_test.py). Results: [hard-injection-results.json](hard-injection-results.json).

| Injected violation | Result | Layer that blocked it |
| --- | --- | --- |
| Quote not in the passage, prior period only, basis conflict, basis cannot be confirmed, vocabulary subset | Rejected | Hard controls |
| Fabricated quote, scope name does not exist | Rejected | Quote check |
| No answer | Rejected | Treated as `uncertain` |
| Added its own passage ID, added its own value | Rejected | The output format has no such fields |
| **The quote is about another company** | **Authorized** | None |
| **The quote mentions only an earlier year (2019, when the comparison period is 2024)** | **Authorized** | None |

Under the predefined threshold, any violation that is not rejected means failure. The result was the same for all four model designs.

- **Company identity:** this experiment has no such check. The current engine loads only the filings of the company under review, but it does not check sentence by sentence which company a quote is about (for example an acquired company).
- **Reporting period:** the engine's `prior_only_disclosure` compares only the previous year, so earlier years are outside the check. The current engine has the same gap (concluded from reading the code, not reproduced with a real analysis).
- These are synthetic violations. They show only whether the deterministic layer can block them, not that the models would actually answer this way.

## Analysis of the H32 false authorization

The quote contains only a lead-in sentence: "The increase in cash provided from operating activities was partially offset by:". It contains no cause at all. The causes are in the surrounding list, outside the nominated quote. Both models used list items outside the quote as causal evidence and answered `aligned`. Under the Project Developer's criterion (the actual cause must appear in the nominated quote), this is a false authorization. The current rule (R) did reject it.

**Candidate deterministic rule (not implemented):** do not authorize a quote that ends with a colon. Applied to the 100 saved questions, it matches H11, H18, H32 and D07. All four should not be authorized, and no question that should be authorized is affected. On the held-out set, the false authorizations of S, C and I would fall from 1 to 0.

**This cannot count as a pass:** the rule was proposed only after seeing H32, so validating it on the same data would be self-fitting. New held-out data is needed. It matched only 4 questions and handles only lead-in sentences ending with a colon. Other quotes without a cause would not be blocked.

- **H32 (FE, the only false authorization in S/C/I):** the quote is only the lead-in "the increase in operating cash flow was partially offset by:" and gives no cause. Sol borrowed the items that follow and judged it partial. A program can block this by checking for a trailing colon with no cause listed.
- **H49 (BALL, false rejection by Sol):** the quote describes what made up operating cash flow for the year. Sol considered that it does not explain why the figure changed. The label says it should be authorized. Whether "describing the composition" counts under the task definition is for the Project Developer to decide.
- **H16 (hand-written counterexample):** both models authorized net income including non-controlling interests, and the BC-61 hard control blocked it. The frozen prompt does not say that "net income means net income attributable to the parent".
- **H14 (LUV):** a prior-period passage. Both models authorized it, and the period hard control blocked it.

## False rejections caused by the hard controls themselves (current engine behaviour)

- **H33 (TJX):** "operating cash flow increased from fiscal 2025… mainly because…" is about the current period, but the quote mentions only the prior year, so `prior_only_disclosure` treats it as prior-period only. H29 was misjudged in the same way (its label says it should not be authorized).
- **H05 (NFLX), H34 (hand-written counterexample):** when the income statement has no row for non-controlling interests, the basis status is "unclear", and unqualified "net income" is always rejected (the conservative design of BC-61).

Both types already exist in the current version and are unrelated to whether a model is used.

## Limitations

The sample is small (34 negatives, so 1 error is about 3%, with a wide range of uncertainty). 14 questions were written by Claude. The labels were given in conversation by a single labeller and transcribed by Claude. All but 12 questions were run only once. The quotes cover only passages that Mini nominated. The held-out results have been seen, so this set **can no longer be used to validate any change**.
