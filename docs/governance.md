# Risk and Governance

This document records engineering controls for a trustworthy portfolio project. It is not legal or
regulatory advice and does not claim that the current skeleton is ready for financial-institution use.

## Practical controls

| Risk | Foundation control | Later evidence |
|---|---|---|
| Incorrect calculation | Deterministic tool boundary and unit tests | Golden datasets and reconciliation reports |
| Hallucinated explanation | Claims must reference structured facts or retrieved evidence | Claim-level evaluation results |
| Missing or incompatible data | Explicit warnings; no silent filling | Validation and exception metrics |
| Weak provenance | Evidence identifiers are part of the result model | Source-to-answer trace report |
| Prompt injection in filings | Treat documents as data, isolate instructions, allow-list tool actions | Adversarial evaluation suite |
| Sensitive data exposure | `.env` ignored; logs avoid raw secrets and unnecessary payloads | Secret scanning and retention policy |
| Model/vendor drift | Version models, prompts, data, and evaluations | Release comparison report |
| Excessive autonomy | Human review before consequential use; no trading action | Approval/audit records |
| Over-reliance by users | Show limitations, uncertainty, and evidence | Usability review and feedback log |

## Regulatory context vs. engineering choice

Taiwan's financial-sector AI guidance is used here only as a risk-awareness reference. Themes such as
governance and accountability, fairness, privacy, robustness, transparency, and human oversight inform
the controls above. The specific repository structure, Python interfaces, test strategy, evidence data
model, and staged roadmap are this project's engineering choices, not requirements quoted from the
guidance.

Before any real financial-institution deployment, the current official text, applicable jurisdiction,
data classification, vendor terms, and internal review process must be checked by qualified owners.

## Review questions for every milestone

1. What can fail, and is the failure visible?
2. Can a reviewer reproduce each number and material claim?
3. What data leaves the local environment, and is it necessary?
4. Which decision still requires a person?
5. Did the new capability expand the evaluation set and documentation?

