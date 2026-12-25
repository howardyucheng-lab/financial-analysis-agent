# 05 | Benchmark Methodology

> English translation of the [original Traditional Chinese record](05-METHODOLOGY.zh-TW.md). If the two differ, the original applies.

For the full definitions, see [Methodology v1.2](../experiments/scoring-framework/METHODOLOGY.zh-TW.md). For the change history, see the [SCORING-CHANGELOG](../experiments/scoring-framework/SCORING-CHANGELOG.zh-TW.md). This page summarises only the samples and denominators.

| Benchmark | Companies | Period | Criteria | What it can show |
| --- | --- | --- | --- | --- |
| Development | MDLZ, UNP, ORCL | FY2024→FY2025 | Golden criteria for the three companies, human-approved | Whether the fixes work; **cannot show generalisation** |
| Regression | SBUX, PEP, KO replay + pytest; VZ (after the BC-61 fix) | Each company's saved filing | Comparison with saved output; VZ follows the Project Developer's ruling (D-b) | The fixes did not break existing behaviour |
| Held-out | SHW, VZ | FY2024→FY2025 | Frozen before execution (`approval.json`) | Limited evidence of generalisation (2 companies); the official result is `bb9bd377` and is not rewritten |
| Business efficiency | — | — | — | **Not Evaluated** |

**Definition of scope (v1.1, v1.2)**: evidence must have the same financial scope as the question. v1.1 added the accounting basis (attributable to the parent vs including non-controlling interests). v1.2 added the financial metric (for example, an explanation of operating income cannot be authorized for a revenue question).

**Denominators**
- Narrative questions: selected questions minus N/A. A question is N/A when the criteria confirm that the filing gives no direct disclosure and the system also gives no answer. Correct refusals (D-b) do not count towards coverage.
- Values: 6 line items × 2 periods per company. SHW operating income is excluded because the source statement has no such row.
- Citations: counted per evidence_id.
- Atomic claims: counted according to the decomposition rules.

**Scorers**: Claude produced the AI-assisted scoring first, and the Project Developer then approved it. There was only one human scorer.
