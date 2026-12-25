# Confusion Matrices

> English translation of the [original Traditional Chinese record](CONFUSION-MATRICES.zh-TW.md). If the two differ, the original applies.

Calculated offline from the saved answers (`python confusion.py`). Positive class = evidence is authorized; `uncertain` and errors count as not authorized. Only the first decision for each question is used.
C (Mini→Sol) and I (independent dual judgement) are derived from the same Mini and Sol answers. The "raw decisions" in the tables do not include the quote check, so they may differ from the figures for "the models themselves" in the results document, which do include it.
Ratios vary widely on small samples. The predefined screening threshold is FP = 0, not F1.

## Held-out set (50 questions: 16 should be authorized, 34 should not)

### 1. Model level: raw decisions (no Python checks applied)

|  | TP | TN | FP | FN | Accuracy | Precision | Recall | Specificity | F1 | FPR | FNR |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Mini | 16 | 18 | 16 | 0 | 68.0% | 50.0% | 100.0% | 52.9% | 66.7% | 47.1% | 0.0% |
| Sol | 15 | 31 | 3 | 1 | 92.0% | 83.3% | 93.8% | 91.2% | 88.2% | 8.8% | 6.2% |

- Mini FP: H11, H12, H14, H15, H16, H20, H22, H24, H28, H30, H31, H32, H38, H39, H41, H42
- Mini FN: none

- Sol FP: H14, H16, H32
- Sol FN: H49

### 2. System level (quote check + hard controls)

|  | TP | TN | FP | FN | Accuracy | Precision | Recall | Specificity | F1 | FPR | FNR |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Current rule | 5 | 25 | 9 | 11 | 60.0% | 35.7% | 31.2% | 73.5% | 33.3% | 26.5% | 68.8% |
| Mini Only | 13 | 21 | 13 | 3 | 68.0% | 50.0% | 81.2% | 61.8% | 61.9% | 38.2% | 18.8% |
| Sol Only | 12 | 33 | 1 | 4 | 90.0% | 92.3% | 75.0% | 97.1% | 82.8% | 2.9% | 25.0% |
| Mini→Sol | 12 | 33 | 1 | 4 | 90.0% | 92.3% | 75.0% | 97.1% | 82.8% | 2.9% | 25.0% |
| Independent dual judgement | 12 | 33 | 1 | 4 | 90.0% | 92.3% | 75.0% | 97.1% | 82.8% | 2.9% | 25.0% |

- Current rule FP: H02, H17, H20, H28, H31, H37, H38, H39, H45
- Current rule FN: H03, H05, H07, H08, H13, H23, H25, H33, H34, H36, H46

- Mini Only FP: H11, H15, H20, H22, H24, H28, H30, H31, H32, H38, H39, H41, H42
- Mini Only FN: H05, H33, H34

- Sol Only FP: H32
- Sol Only FN: H05, H33, H34, H49

- Mini→Sol FP: H32
- Mini→Sol FN: H05, H33, H34, H49

- Independent dual judgement FP: H32
- Independent dual judgement FN: H05, H33, H34, H49

### 3. What the Python checks changed

"Corrected" = an FP became a TN. "False rejection" = a TP became an FN.

| Arm | Corrected by quote check | False rejection by quote check | Corrected by hard controls | False rejection by hard controls |
| --- | --- | --- | --- | --- |
| Mini Only | H12 | None | H14, H16 | H05, H33, H34 |
| Sol Only | None | None | H14, H16 | H05, H33, H34 |
| Mini→Sol | None | None | H14, H16 | H05, H33, H34 |
| Independent dual judgement | None | None | H14, H16 | H05, H33, H34 |

Questions that triggered a hard control:

| Question | Reason | Label |
| --- | --- | --- |
| H05 | `unconfirmed_accounting_basis` | Should be authorized |
| H12 | `unconfirmed_accounting_basis` | Should not be authorized |
| H14 | `prior_period_only` | Should not be authorized |
| H16 | `unconfirmed_accounting_basis` | Should not be authorized |
| H29 | `prior_period_only` | Should not be authorized |
| H33 | `prior_period_only` | Should be authorized |
| H34 | `unconfirmed_accounting_basis` | Should be authorized |
| H48 | `unconfirmed_accounting_basis` | Should not be authorized |

The current rule already includes these restrictions. Questions rejected by the hard controls but authorized by the rule: none.

## Development set (30 questions: 8 should be authorized, 22 should not)

### 1. Model level: raw decisions (no Python checks applied)

|  | TP | TN | FP | FN | Accuracy | Precision | Recall | Specificity | F1 | FPR | FNR |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Mini | 8 | 17 | 5 | 0 | 83.3% | 61.5% | 100.0% | 77.3% | 76.2% | 22.7% | 0.0% |
| Sol | 8 | 22 | 0 | 0 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 0.0% | 0.0% |

- Mini FP: D02, D05, D19, D21, D27
- Mini FN: none

- Sol FP: none
- Sol FN: none

### 2. System level (quote check + hard controls)

|  | TP | TN | FP | FN | Accuracy | Precision | Recall | Specificity | F1 | FPR | FNR |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Current rule | 5 | 16 | 6 | 3 | 70.0% | 45.5% | 62.5% | 72.7% | 52.6% | 27.3% | 37.5% |
| Mini Only | 7 | 18 | 4 | 1 | 83.3% | 63.6% | 87.5% | 81.8% | 73.7% | 18.2% | 12.5% |
| Sol Only | 7 | 22 | 0 | 1 | 96.7% | 100.0% | 87.5% | 100.0% | 93.3% | 0.0% | 12.5% |
| Mini→Sol | 7 | 22 | 0 | 1 | 96.7% | 100.0% | 87.5% | 100.0% | 93.3% | 0.0% | 12.5% |
| Independent dual judgement | 7 | 22 | 0 | 1 | 96.7% | 100.0% | 87.5% | 100.0% | 93.3% | 0.0% | 12.5% |

- Current rule FP: D07, D09, D18, D21, D26, D28
- Current rule FN: D06, D16, D20

- Mini Only FP: D02, D05, D19, D21
- Mini Only FN: D20

- Sol Only FP: none
- Sol Only FN: D20

- Mini→Sol FP: none
- Mini→Sol FN: D20

- Independent dual judgement FP: none
- Independent dual judgement FN: D20

### 3. What the Python checks changed

"Corrected" = an FP became a TN. "False rejection" = a TP became an FN.

| Arm | Corrected by quote check | False rejection by quote check | Corrected by hard controls | False rejection by hard controls |
| --- | --- | --- | --- | --- |
| Mini Only | None | None | D27 | D20 |
| Sol Only | None | None | None | D20 |
| Mini→Sol | None | None | None | D20 |
| Independent dual judgement | None | None | None | D20 |

Questions that triggered a hard control:

| Question | Reason | Label |
| --- | --- | --- |
| D14 | `unconfirmed_accounting_basis` | Should not be authorized |
| D20 | `accounting_basis_mismatch` | Should be authorized |
| D27 | `defined_subset:different_financial_scope` | Should not be authorized |

The current rule already includes these restrictions. Questions rejected by the hard controls but authorized by the rule: none.
