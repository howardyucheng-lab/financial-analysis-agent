# FINAI

**AI-Powered Financial Due Diligence Workbench**

Financial analysts spend considerable time working through financial statements and long annual reports to spot potential concerns and understand what drove a change in a company's performance.

FINAI helps analysts make a preliminary assessment of a company's financial health. Fixed rules screen for potential issues in profitability and earnings quality, cash flow, working capital, liquidity and debt-servicing capacity. AI then retrieves and assesses management's disclosures in the annual 10-K, connecting each financial signal with supporting evidence.

By combining rule-based financial analysis, retrieval-augmented generation (RAG) and human review, FINAI produces traceable findings, states evidence gaps explicitly and limits unsupported AI inference. The professional judgement stays with the analyst.

[![Workbench CI](https://github.com/howardyucheng-lab/financial-analysis-agent/actions/workflows/app-ci.yml/badge.svg?branch=main)](https://github.com/howardyucheng-lab/financial-analysis-agent/actions/workflows/app-ci.yml)
[![CI](https://github.com/howardyucheng-lab/financial-analysis-agent/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/howardyucheng-lab/financial-analysis-agent/actions/workflows/ci.yml)
![Python 3.13](https://img.shields.io/badge/Python-3.13-3776AB)
![LangGraph](https://img.shields.io/badge/LangGraph-1.2-1C3C3C)
![Streamlit](https://img.shields.io/badge/Streamlit-1.45-FF4B4B)
![Azure Container Apps](https://img.shields.io/badge/Azure-Container%20Apps-0078D4)

**[Live Demo: Starbucks, V1.2](https://s3-workbench.icystone-9425405e.japaneast.azurecontainerapps.io/investigation?mode=live&live=live-SBUX-20261229T123005Z-3efa65&q=Q_OPM_001)** · [Start page](https://s3-workbench.icystone-9425405e.japaneast.azurecontainerapps.io/) · [Architecture](docs/architecture.md) · [Evaluation](docs/S3-simplified-mvp/mvp-v1-deliverables/01-FINAL-SCORECARD.md) · [Documentation](docs/README.md) · [繁體中文](docs/zh-TW/README.zh-TW.md)

> **Status:** a portfolio MVP, not a production banking or compliance system, and not investment advice. The live demo runs V1.2 since 2026-12-29. The three saved analyses in its selector are results of V1.2.

<p align="center">
  <img src="docs/S3-simplified-mvp/productization/screenshots/finai-v1.0.3/00-hero-investigation-MDLZ-Q_OPI_001-annotated.png" alt="FINAI Investigation view: verified figures, authorised evidence and recorded gaps for Mondelez operating income" width="760">
  <br><sub>① A screening rule flags a signal ② Python calculates the figures ③ The explanation that passed authorisation ④ The stated gap ⑤ Status awaiting analyst review · <a href="docs/S3-simplified-mvp/productization/screenshots/finai-v1.0.3/02-investigation-MDLZ-Q_OPI_001-annotated.png">Full page</a> · <a href="docs/S3-simplified-mvp/productization/screenshots/finai-v1.0.3/00-hero-investigation-MDLZ-Q_OPI_001.png">without annotations</a></sub>
</p>

## Project Highlights

| Capability | What it does |
| --- | --- |
| **Financial screening** | 13 rule-based signals across five financial areas |
| **Signal-driven investigation** | Flagged signals select from 15 predefined investigation questions |
| **Evidence-based AI** | Retrieval from the filing itself, accounting-scope checks and a conditional second model review |
| **Controlled AI output** | Explanations are written only from authorised evidence; gaps are stated |
| **Human-in-the-loop** | Analyst decisions, report approval gate and a tamper-evident audit trail |
| **Cloud deployment** | Azure Container Apps, automated testing and model spending limits |

### Validation snapshot

| Evaluation | Result |
| --- | --- |
| Financial values (historical, 5 companies) | 54/54 retrieved values correct; 54/58 expected values retrieved |
| Narrative answers, development companies | 5/5 questions answered (3 fully), 0 wrong authorisations |
| Narrative answers, **held-out** companies | **0/4 answered validly, 1 wrong authorisation** |
| Current deployed engine (V1.2) | Not re-scored on this benchmark. [Two small tests on new companies](#v12-what-was-tested-and-on-which-data): one failed, one passed with 2 of 4 explanations missed |
| Software tests (not a measure of AI accuracy) | 533 offline tests passed |
| Business impact | Not yet measured |

Small samples, one reviewer, no independent review. [Full results and findings](#7-evaluation--key-findings).

---

## 1. Business Problem & Value Proposition

| Business challenge | FINAI solution | Intended business value |
| --- | --- | --- |
| Collecting statement data and recomputing ratios is repetitive | SEC filing and XBRL ingestion; calculations in Python | Less manual preparation |
| Deciding what is unusual enough to investigate varies between analysts | The same screening rules and questions for every company | More consistent first-pass screening |
| Explanations are buried in long annual reports | Targeted retrieval of passages for each question | Faster route to the relevant disclosure |
| A narrative may refer to a segment, an adjusted figure or another period | Accounting-scope, basis and metric checks before evidence is used | Fewer misattributed explanations |
| Fluent AI summaries can state things the source does not support | Only authorised evidence can be written up; otherwise a gap is shown | Findings a reviewer can check |
| The analyst remains responsible for the conclusion | Per-question decisions, report approval and audit trail | Clear accountability |

**Intended users:** credit and equity analysts, due diligence and review teams, and junior analysts who benefit from a structured investigation path.

**Scope:** first-pass screening and investigation of US public companies' annual 10-K filings, comparing the two most recent fiscal years. It does not replace full due diligence, credit approval, investment decisions, accounting judgement or professional review.

The business values above are **intended outcomes** that follow from the design. Analyst time, productivity and ROI have not been measured.

## 2. Financial Investigation in Action

**Mondelez International (MDLZ), FY2024 → FY2025**

| Metric | FY2024 | FY2025 | Change |
| --- | --- | --- | --- |
| Revenue | USD 36,441M | USD 38,537M | +5.8% |
| Operating income | USD 6,345M | USD 3,548M | −44.1% |
| Operating margin | 17.4% | 9.2% | −8.2 pp |

**What requires attention?** Revenue rose while operating income fell by USD 2,797M. The *revenue–profit divergence* rule flags this and opens the question "How did management explain the change in operating income?"

**What did FINAI find?** The figures are verified against the filing. One management statement passed authorisation: currency-related items **increased** operating income by USD 94M. This is an **offsetting factor**. It does not explain the decline.

**What remains unresolved?** The main drivers of the decline. The result is **Partially answered**. Other passages about pricing, input costs, volume/mix and mark-to-market effects were retrieved and are shown as *candidate evidence, not authorised*. The second model review did not accept them as an explanation of operating income, for example because a passage did not say which measure was affected. A human review of an earlier run on the same filing had found that the drivers are written in this part of the MD&A, so this is a limitation of the system, not a gap in the disclosure: here the engine was more conservative than an analyst would be.

**What should the analyst investigate next?** *(The author's reading, not FINAI output.)* Read the candidate passages under the MD&A heading *Consolidated Results of Operations* together with the operating income bridge table, and decide which drivers apply to the consolidated figure.

<details>
<summary><b>How the engine reached this result</b></summary>

From cached development run `MDLZ-da2f8ed9`, question `Q_OPI_001`, shown as recorded.

1. **Figures (R1):** supported. Each value links to its iXBRL fact.
2. **Retrieval:** 17 passages. These are the top 15 by similarity plus 2 added because a retrieved passage ended "due to the following:", so the passages after it were included.
3. **Initial assessment (MINI):** rated the explanation requirement (R2) partial and nominated five passages.
4. **Routing:** Python sent the question to a second review because a proposed source's accounting basis was unknown.
5. **Second review (SOL):** accepted only the USD 94M currency statement, as partial support.
6. **Authorisation:** Python checked that passage's financial scope. Final R2: partial.

</details>

### A fully answered question from the same filing

| | |
| --- | --- |
| **Question** (`Q_OPM_001`) | How did management explain the change in operating margin (17.4% → 9.2%)? |
| **Authorised explanation** | Mainly an unfavourable change in mark-to-market impacts from commodity and currency derivatives, a lower adjusted operating margin, an unfavourable change in acquisition-related items and higher ERP programme costs, partly offset by lower restructuring and intangible impairment charges. |
| **Status** | Answered, with a link to the source passage |
| **Review** | Scored as correct by the project developer (AI-assisted scoring, not independently reviewed) |

The same margin passage was *not* accepted for the operating income question, because it explains a different measure. This is a result of an earlier version; it is no longer in the demo's selector, but both answers still [open by link](https://s3-workbench.icystone-9425405e.japaneast.azurecontainerapps.io/investigation?mode=demo&run=MDLZ-da2f8ed9&q=Q_OPI_001).

## 3. Product Walkthrough

**Live demo:** https://s3-workbench.icystone-9425405e.japaneast.azurecontainerapps.io/

**First visit? (about five minutes, no sign-in, no model calls)**
1. The demo opens on **SBUX** (Starbucks, FY2025), a saved result of V1.2.
2. **Overview:** see which of the 13 signals were flagged, and how many questions have an explanation, have figures only, or are left to an analyst.
3. **Investigation:** compare the operating margin question (*Explanation found*) with the operating income question (*No confirmed explanation*).
4. Open the **Evidence Decision Trace** tab to see why.

| Step | Page | What the user accomplishes |
| --- | --- | --- |
| 1 | **Overview** | Sees the filing, key figures and which signals were flagged and why |
| 2 | **Investigation** | Examines each question's figures, evidence, candidate passages and gaps |
| 3 | **Review Center** | Approves, rejects or requests further investigation, question by question |
| 4 | **Reports** | Compares the AI result with the human decision and downloads Markdown, JSON or a review package |

| Mode | Access | Use |
| --- | --- | --- |
| **Cached Demo** | Public | Saved analyses of real filings; no model calls |
| **Live Analysis** | Shared password | A new analysis for a ticker, within spending limits |

The app scales to zero when idle, so the first visit can take up to about a minute.

<details>
<summary>Which saved analyses are listed, and other demo details</summary>

- The selector lists three results of V1.2, run online on 2026-12-29 (engine `2d77e3b4`, first review `gpt-6-luna`): **SBUX** (FY2025, shown first), **CSCO** (FY2026) and **NVDA** (FY2024). They were chosen after seeing their results, and SBUX is a development company, so they show how the product works; they are not evidence of accuracy on unseen companies.
- The ten results of earlier versions (first review `gpt-5.4-mini`) are no longer listed. They are kept unchanged and open by link, including the original held-out results that failed: [SHW](https://s3-workbench.icystone-9425405e.japaneast.azurecontainerapps.io/?mode=demo&run=SHW-bb9bd377), [VZ](https://s3-workbench.icystone-9425405e.japaneast.azurecontainerapps.io/?mode=demo&run=VZ-bb9bd377).
- Colours: green means that the system's own checks passed, not that the answer is proven right; yellow, only a part is explained or verified; grey, no sufficient explanation was confirmed; red, the figures could not be verified.
- Past Live runs are viewable by everyone, without operator names.

</details>

### Evidence Decision Trace: how one answer was reached

<p align="center">
  <img src="docs/S3-simplified-mvp/productization/screenshots/finai-v1.0.3/03-trace-MDLZ-Q_OPI_001-annotated.png" alt="Evidence Decision Trace for MDLZ operating income" width="760">
</p>

Each retrieval, model and Python stage is read from saved execution records; no reason is generated afterwards.

<details>
<summary>What the numbered areas show</summary>

① Six stages from saved records. ② The initial assessment (MINI) rates the evidence as partial. ③ Python routing escalates because a proposed source's accounting basis is unknown. ④ The second review (SOL) finds that most passages do not explain the decline. ⑤ Python authorisation checks the remaining passage's scope. ⑥ Final decision: R2 partial. ⑦ Every passage, stage by stage.

</details>

<table>
  <tr>
    <th width="33%">Overview</th>
    <th width="33%">Review Center</th>
    <th width="33%">Reports</th>
  </tr>
  <tr valign="top">
    <td><a href="docs/S3-simplified-mvp/productization/screenshots/finai-v1.0.3/01-overview-MDLZ-da2f8ed9-annotated.png"><img src="docs/S3-simplified-mvp/productization/screenshots/finai-v1.0.3/01-overview-MDLZ-da2f8ed9-annotated.png" alt="Overview page" width="260"></a></td>
    <td><a href="docs/S3-simplified-mvp/productization/screenshots/finai-v1.0.3/10-review-center-approved-annotated.png"><img src="docs/S3-simplified-mvp/productization/screenshots/finai-v1.0.3/10-review-center-approved-annotated.png" alt="Review Center page" width="260"></a></td>
    <td><a href="docs/S3-simplified-mvp/productization/screenshots/finai-v1.0.3/11-reports-approved-annotated.png"><img src="docs/S3-simplified-mvp/productization/screenshots/finai-v1.0.3/11-reports-approved-annotated.png" alt="Reports page" width="260"></a></td>
  </tr>
</table>

<details>
<summary>Screenshot legends and capture notes</summary>

- **Overview** (MDLZ, 4 of 13 signals flagged): ① key figures, each linked to its iXBRL fact ② run status, model cost and answer status ③ all 13 signals with rule, value and result.
- **Review Center** (ORCL after approval): ① one decision per question ② AI result, read-only ③ decision form; Reject needs a note ④ report approval gate ⑤ tamper-evident audit trail.
- **Reports** (ORCL after approval): ① AI result ② human approval ③ downloads ④ every saved run, including original held-out results.
- Outline colours: **blue** deterministic, **orange** retrieval or model, **grey dashed** information gap, **green** human.
- Captured 2026-12-11 from V1.0.3 running locally on the Cached Demo, with no model calls. Outlines and labels were added in the screenshot browser and are not part of the app. "Analyst A" is a test reviewer. Unannotated versions are in the [same folder](docs/S3-simplified-mvp/productization/screenshots/finai-v1.0.3/).

</details>

## 4. Core Capabilities

| Capability | Description | Processing |
| --- | --- | --- |
| Data ingestion | SEC EDGAR 10-K filings and XBRL company facts | Deterministic |
| Financial screening | 13 signals; each is *flagged*, *not flagged* or *not computable* | Deterministic |
| Question selection | Flagged signals map to a fixed question bank | Deterministic |
| Evidence retrieval | Embedding-based ranking of filing passages | Retrieval |
| Evidence assessment | *Supported*, *partial* or *unsupported*, per requirement | Model |
| Evidence authorisation | Citation, financial-scope, accounting-basis and metric checks | Python checks on model output |
| Answer and report | Short claims from authorised evidence; fixed templates assemble the rest | Model within limits, then deterministic |
| Human review | Decisions, notes, approval gate, audit trail | Human |
| Live analysis controls | Password, spending limits, one run at a time | Operational |

<details>
<summary><b>The 13 screening signals and thresholds</b></summary>

- **Profitability and earnings quality:** operating margin deterioration (≤ −2.0 pp); net margin deterioration (≤ −2.0 pp); revenue–profit divergence (revenue up while operating or net income falls).
- **Cash flow:** weak cash conversion (operating cash flow / net income < 0.80x); cash conversion deterioration (≤ −0.25x); income–cash flow divergence (net income up while operating cash flow falls).
- **Working capital:** receivables outgrow revenue (growth gap ≥ 10 pp); inventory outgrows revenue (growth gap ≥ 10 pp).
- **Liquidity:** low current ratio (< 1.00x); current ratio deterioration (≤ −0.15x).
- **Debt servicing:** low interest coverage (< 3.00x); interest coverage deterioration (≤ −25% relative); cash flow to debt deterioration (≤ −20% relative).

</details>

The thresholds are fixed MVP screening rules, not industry benchmarks. Formulas, questions and mappings: [Signals and questions](docs/signals-and-questions.md).

## 5. Key Design Decisions

| Decision | Why | Requirement or risk addressed |
| --- | --- | --- |
| **Deterministic financial calculations** | Figures and ratios are computed in Python from reported XBRL values, never by a model | Reproducibility; numerical hallucination |
| **Signal-driven investigation** | Only flagged signals become questions; with none flagged, there are no model calls | Analyst attention; model cost |
| **LangGraph orchestration** | Company and question work run as separate graphs with explicit state, so conditional paths are recorded | Auditability of the process |
| **Retrieval-augmented generation** | The model judges passages from this filing, not general knowledge | Grounding in the primary source |
| **Requirement-level assessment** | "The number is right" (R1) is judged separately from "management gave the reason" (R2) | A verified figure must not imply a known cause |
| **Conditional second-model review** | A stronger model is used only when rules flag an uncertain or conflicting basis. V1.2 online also requires it before any explanation is used | Cost against reliability on risky cases |
| **Accounting-scope validation** | Rules can withdraw evidence that refers to another scope, basis or metric | Segment or adjusted figures presented as consolidated |
| **Evidence authorisation** | Python checks run before any passage can support a claim | Unsupported or mis-cited findings |
| **Constrained generation** | The model writes only from authorised evidence and its citation IDs are checked | Unsupported narrative |
| **Human-in-the-loop review** | A report is approved only after a decision on every question | Professional accountability |

"Evidence insufficient" and "Partially answered" are valid results, not errors. FINAI supports decisions; it does not act as an autonomous analyst.

## 6. System Architecture

```mermaid
flowchart TB
    SEC[(SEC EDGAR<br/>10-K + XBRL)] --> VAL[Financial validation]
    VAL --> SCR[Rule-based screening<br/>13 signals]
    SCR --> Q[Investigation questions]
    Q --> RET[Evidence retrieval]
    RET --> LLM[LLM assessment<br/>MINI]
    LLM -->|risk flagged| SOL[Second review<br/>SOL]
    LLM -->|no risk| AUTH[Evidence authorisation]
    SOL --> AUTH
    AUTH --> OUT[Findings and<br/>information gaps]
    OUT --> HR([Human review<br/>and approval])

    classDef det fill:#E8F1FB,stroke:#0B5CAD,color:#0B2545
    classDef ai fill:#FFF4E0,stroke:#B26B00,color:#4A2C00
    classDef human fill:#E7F6EC,stroke:#1E7B3A,color:#0F3D1D
    classDef store fill:#F3F4F6,stroke:#5F6B7A,color:#1F2937
    class VAL,SCR,Q,AUTH,OUT det
    class RET,LLM,SOL ai
    class HR human
    class SEC store
```

Blue is deterministic Python, orange calls a model, green is human. Questions that only need figures (current assets and liabilities composition, the cash-flow reconciliation) skip some of these steps.

| Term | Meaning |
| --- | --- |
| **MINI** | The first assessment of each passage against each requirement: `gpt-6-luna` online since V1.2, `gpt-5.4-mini` in earlier versions and as the default when the V1.2 switch is off |
| **SOL** | `gpt-6.2-sol`: the second review. In V1.2 online, no passage is used as an explanation before this model has reviewed it; in earlier versions it ran only when routing flagged a risk |
| **R1 / R2 / R3** | Requirements of a question: R1 verify the figures; R2 find management's explanation; R3 (debt) reconcile the change |
| **Evidence authorisation** | Python checks that decide which passages may support a written claim. They can restrict evidence, not add it |

<details>
<summary><b>Detailed diagram: Company Graph</b> (runs once per company)</summary>

```mermaid
flowchart TB
    ACQ[sec_acquisition<br/>10-K + XBRL] --> VAL[financial_validation<br/>verified figures]
    VAL --> SCR[signal_screening<br/>13 signals]
    SCR --> SEL(question_selection)
    SEL -->|questions selected| IDX[document_index_preparation<br/>passages + embeddings]
    SEL -->|no questions:<br/>no model calls| REP[report_composer]
    IDX --> QS[[Question Subgraph]]
    QS --> COL(result_collection)
    COL -->|next question| QS
    COL -->|all done| REP
    REP --> HR([Human review<br/>in the Workbench])

    classDef det fill:#E8F1FB,stroke:#0B5CAD,color:#0B2545
    classDef ai fill:#FFF4E0,stroke:#B26B00,color:#4A2C00
    classDef human fill:#E7F6EC,stroke:#1E7B3A,color:#0F3D1D
    class ACQ,VAL,SCR,SEL,COL,REP det
    class IDX,QS ai
    class HR human
```

</details>

<details>
<summary><b>Detailed diagram: Question Subgraph</b> (runs once per question, one at a time)</summary>

```mermaid
flowchart TB
    R1[r1<br/>verify figures] --> RET[retrieval<br/>top 15 passages<br/>+ causal follow-ons]
    RET --> SET(review_setup)
    SET -->|figure-only questions| REG
    SET --> MINI[mini<br/>LLM assessment]
    MINI -->|risk flagged| SOL[sol<br/>LLM second review]
    MINI -->|no risk| AUTH
    SOL --> AUTH[authorization<br/>Python checks]
    AUTH --> REG[registry<br/>status + gaps]
    REG --> GATE(explanation<br/>authorised?)
    GATE -->|yes| FIN[final_answer<br/>LLM writes claims from<br/>authorised evidence only]
    GATE -->|no| RES[question_result]
    FIN --> RES

    classDef det fill:#E8F1FB,stroke:#0B5CAD,color:#0B2545
    classDef ai fill:#FFF4E0,stroke:#B26B00,color:#4A2C00
    class R1,SET,AUTH,REG,GATE,RES det
    class RET,MINI,SOL,FIN ai
```

- `sol` runs when a proposed source's accounting basis conflicts with, or is unknown for, the question's metric, or a semantic risk is detected. In V1.2 online it also runs whenever the rules would otherwise accept a passage on the first model's judgement alone, and it names the measure that the passage explains; Python compares that with the measure in the question.
- Retrieval takes the top 15 passages. If one ends with a causal lead-in such as "due to the following:", up to three passages after it are added.
- `registry` stands for `r2_registry`, `r3` and `registry_finalize`. The cash-flow reconciliation path and the evaluation-error path are not drawn.

</details>

<details>
<summary><b>Detailed diagram: data flow</b></summary>

```mermaid
flowchart TB
    subgraph SRC["SEC EDGAR"]
        XBRL[(Company Facts<br/>XBRL values)]
        TENK[(10-K filing<br/>text)]
    end

    subgraph ENG["Analysis engine (version-frozen)"]
        FIG[Verified figures<br/>+ 13 signals]
        PAS[Passages<br/>with evidence IDs]
        EV[Authorised evidence<br/>+ information gaps]
        OUT[Question results<br/>+ report]
    end

    OAI{{OpenAI API<br/>embeddings · gpt-6-luna · gpt-6.2-sol}}

    subgraph DATA["Runtime data · /data on Azure Files"]
        RUNS[(runs/<br/>results · run cost ledger)]
        REV[(reviews.sqlite)]
        BUD[(budget.sqlite<br/>daily and monthly limits)]
        AUD[(audit JSONL<br/>hash chain)]
    end

    DEMO[(Cached Demo<br/>in the image, read-only)]
    UI[Workbench]
    AN([Analyst])

    XBRL --> FIG
    TENK --> PAS
    FIG -->|question + figures| OAI
    PAS -->|passage text| OAI
    OAI -->|rankings, judgements, claims| EV
    FIG --> EV
    EV --> OUT --> RUNS
    RUNS --> UI
    DEMO --> UI
    UI <--> AN
    UI --> REV
    UI --> AUD
    UI -->|Live run limits| BUD

    classDef det fill:#E8F1FB,stroke:#0B5CAD,color:#0B2545
    classDef ai fill:#FFF4E0,stroke:#B26B00,color:#4A2C00
    classDef human fill:#E7F6EC,stroke:#1E7B3A,color:#0F3D1D
    classDef store fill:#F3F4F6,stroke:#5F6B7A,color:#1F2937
    class FIG,PAS,EV,OUT,UI det
    class OAI ai
    class AN human
    class XBRL,TENK,RUNS,REV,BUD,AUD,DEMO store
```

- Sent to OpenAI: filing passages, the question and the verified figures as context. Reviewer names, review decisions and passwords are not sent.
- Figures are calculated in Python; the model receives them only as context.
- The Workbench displays results, records reviews and starts Live runs. It does not change calculations or authorisation decisions.

</details>

Component paths, versions and design history: [docs/architecture.md](docs/architecture.md).

## 7. Evaluation & Key Findings

### Key findings

- **Performed well:** reported financial values. Every retrieved value was correct, and development claims were supported by their citations.
- **Failed:** generalisation of narrative answers. On two held-out companies none of four questions received a valid answer, and one explanation was authorised wrongly (an accounting-basis mismatch).
- **What it revealed:** the risk lies in matching evidence to the right scope, basis and metric, and in how strictly the model judges evidence, rather than in the numbers.
- **Changed afterwards:** an accounting-basis veto and a financial-metric veto were added. A re-run on VZ recorded 0 wrong authorisations.
- **Not validated:** that re-run is a regression case, not a new held-out result, and does not show that the fixes generalise. The deployed engine has not been re-scored, and business impact has not been measured.

### V1.2: what was tested, and on which data

V1.2 is the version online since 2026-12-29 (engine `2d77e3b4`). The three kinds of checks below answer different questions and should not be added together.

| Check | Companies | Result | What it can show |
| --- | --- | --- | --- |
| **Development data** | Starbucks and other filings used to build and correct the rules | Used to find and correct errors | Nothing about new companies |
| **Companies not seen before, first test** (earlier V1.2 build) | 3M, Martin Marietta, SLB | **Failed: 4 of 5 release conditions met.** 54 figures checked, none wrong. A wrong explanation was used ([record](docs/S3-simplified-mvp/experiments/v1.2-three-company-test/RESULTS.zh-TW.md), [later review of the labels](docs/S3-simplified-mvp/experiments/v1.2-three-company-test/RESULTS-REVISED.zh-TW.md)) | The errors that were still there |
| **Companies not seen before, second test** (the engine now online) | Palo Alto Networks, UnitedHealth, Constellation Brands | 5 of 5 release conditions met. 48 figures checked, none wrong. 2 explanations used, both right; **2 of 4 available explanations missed**; 8 of 8 questions without an explanation in the filing correctly left open ([record](docs/S3-simplified-mvp/experiments/v1.2-three-company-test-2/RESULTS.zh-TW.md)) | A first sign on new companies; too small for a rate |
| **Online acceptance** | Starbucks FY2025, a development company | The run finished and processed all 11 questions: 4 with an explanation of the company, 2 that ask for amounts only, 5 with something not confirmed ([open the result](https://s3-workbench.icystone-9425405e.japaneast.azurecontainerapps.io/investigation?mode=live&live=live-SBUX-20261229T123005Z-3efa65&q=Q_OPM_001)) | The deployed system works. **Finishing all questions is not a measure of accuracy** |

Claude, the AI coding assistant, wrote the test programs and the answer keys; the developer decided two disputed passages of the first test. None of this is an independent check. Nine further companies are reserved for a final test and have not been used. The records are in Chinese.

**Known limits of V1.2** ([list of cases](docs/S3-simplified-mvp/bad-cases/bad-cases.md))

- **Wrong attribution (BC-97, open):** a sentence that only says what an amount contained can be used as the reason for its change. A stricter prompt stopped the known case but also refused right evidence, so it was not adopted.
- **Missed explanations (BC-98):** the models only see the 15 passages that retrieval selects. In the second test both missed explanations, each about revenue, were not among them.
- **Not every company can be analysed (BC-67, BC-99 to BC-101):** of the 9 companies looked at for the second test, 6 could be prepared and 3 could be used. Reasons include unusual cover dates, filings with two registrants and unmapped revenue tags.

### Engineering decision: choosing an LLM architecture from evidence

Some rejections in the current engine come from keyword rules that try to judge meaning. An offline V1.1 experiment asked whether an LLM should make that judgement instead. Four designs were compared with the existing rules on 50 held-out cases (16 should be authorised, 34 should not), with a frozen prompt and labels fixed before any judging call.

**System level** (model answer, citation check and Python hard constraints; "positive" means the evidence is authorised):

| Design | Accuracy | Precision | Recall | False authorisations | Semantic judgement cost per quote (USD, estimated) |
| --- | --- | --- | --- | --- | --- |
| Existing rules (replayed) | 60.0% | 35.7% | 31.2% | 9 of 34 | no model call |
| Mini only | 68.0% | 50.0% | 81.2% | 13 of 34 | 0.0023 |
| **Sol only** | 90.0% | 92.3% | 75.0% | 1 of 34 | 0.0061 |
| Mini → Sol | 90.0% | 92.3% | 75.0% | 1 of 34 | 0.0070 |
| Mini and Sol, both must agree | 90.0% | 92.3% | 75.0% | 1 of 34 | 0.0084 |

The cost column covers only this one judgement step. It is **not** the cost of a full analysis, which also includes embeddings, evidence nomination and answer generation.

**Model level** (raw answers, before any Python check):

| Model | Accuracy | Precision | Recall | False authorisations |
| --- | --- | --- | --- | --- |
| Mini | 68.0% | 50.0% | 100.0% | 16 of 34 |
| Sol | 92.0% | 83.3% | 93.8% | 3 of 34 |

The hard constraints removed two of Sol's wrong authorisations and also rejected three correct quotes, so they shape the system result in both directions.

**Smaller-model-first is not automatically cheaper**

| Per quoted passage (USD, estimated) | Sol only | Mini → Sol |
| --- | --- | --- |
| Mini call (every passage) | — | 0.0023 |
| Sol call | 0.0061 (every passage) | 0.0047 (0.0061 × 78% escalated) |
| **Expected cost** | **0.0061** | **0.0070 (about 16% more)** |
| Per 1,000 passages | 6.07 | 7.04 |
| At the budget gate's conservative Sol input price | 0.0095 | 0.0097 (about 2% more) |
| Mean latency | 5.3 s | 6.1 s |
| False / missed authorisations | 1 of 34 / 4 of 16 | 1 of 34 / 4 of 16 |

Break-even: Mini → Sol saves money only if the escalation rate is below 1 − (Mini cost ÷ Sol cost) = **62%**. It was **78%** (39/50), because Mini often accepted wrong evidence without signalling doubt, so its approvals also had to go to Sol. This holds for the tested routing policy and workload, not for every multi-model design.

**What the data changed**

- **Sol only is the primary development candidate.** It was as reliable as either two-model design, cost less than both and is the simplest of the three. Mini only was cheaper but not reliable enough.
- **Nothing was shipped.** No design passed all predefined acceptance criteria (the first one, zero false authorisations, already failed), so the production engine is unchanged.

The sample is small, 14 of the 50 cases were written for the experiment, there was one labeller, and some criteria were not evaluated. Method, failure analysis and limitations: [decision records](docs/S3-simplified-mvp/V1.1-ARCHITECTURE-DECISIONS.md) · [experiment report](docs/S3-simplified-mvp/experiments/v1.1-semantic-shadow/HELDOUT-RESULTS.md) · [confusion matrices](docs/S3-simplified-mvp/experiments/v1.1-semantic-shadow/CONFUSION-MATRICES.md) (detailed records are in Traditional Chinese).

### Historical evaluation

Five companies, one run each, scored by one reviewer (AI-assisted, human-approved 2026-12-09, not independently reviewed). Development companies: MDLZ, UNP, ORCL. Held-out: SHW, VZ.

| Financial data | Result |
| --- | --- |
| Retrieved value accuracy | **54/54 (100%)** |
| Retrieval coverage | **54/58 (93.1%)**; the 4 missing values are SHW revenue and net income for two periods |
| Wrong values | 0 |

| Narrative evidence | Development | Held-out |
| --- | --- | --- |
| Answer coverage (full + partial) | **5/5** (3 full) | **0/4** |
| Wrongly authorised explanations | 0 | **1** |
| Missed authorisations | 0 | 1 |
| Citation validity | 7/7 | — |
| Atomic claims supported by the source | 29/29 | — |

### Which engine version was measured

| Stage | Engine version | Status |
| --- | --- | --- |
| Original held-out evaluation | `bb9bd377` | Official result, kept as scored |
| Development evaluation | `da2f8ed9` for MDLZ; UNP and ORCL outputs reused from `1c7a5f6b` | The two versions differ only in the metric veto |
| Post-fix regression | `1c7a5f6b` (VZ) | Regression only |
| Engine deployed until 2026-12-29 | `382dd147` | Not re-scored. Changes were checked offline by replaying 138 saved records with 0 changed results (developer-run) |
| Deployed engine (V1.2) | `2d77e3b4` | Not re-scored on this benchmark. Developer-run test on three companies not used before ([record, in Chinese](docs/S3-simplified-mvp/experiments/v1.2-three-company-test-2/RESULTS.zh-TW.md)): 48 of 48 figures right; 2 explanations used, both right; 2 of 4 available explanations missed. A small sample, not an independent check |
| Business impact | — | Not evaluated |

### Software and deployment checks

These show that the software behaves as specified. They are **not** evidence of AI accuracy.

<details>
<summary><b>Release checks (V1.0.2), including 533 offline tests passed</b></summary>

| Check | Result |
| --- | --- |
| Offline test suite (engine + workbench) | **533 passed** (also on the V1.0.3 repository state) |
| GitHub Actions | `CI`, `Workbench CI` (Linux + Windows), `Docker acceptance`, `Publish image to GHCR` passed on the release commits |
| Docker acceptance | Health check, frozen runtime and demo pages; no secrets or development files in the image; data persists across container replacement |
| Azure acceptance | Health check, persisted data on Azure Files, password-gated Live, no operator names sent to the browser |
| Live model runs on Azure | ORCL: 0 model calls, USD 0 (no questions triggered). MSFT: 10 model calls, USD 0.0106, report produced |
| Log review | No API keys, password hashes or stack traces found in container logs for these runs |

</details>

Sources: [Scorecard](docs/S3-simplified-mvp/mvp-v1-deliverables/01-FINAL-SCORECARD.md) · [Methodology](docs/S3-simplified-mvp/mvp-v1-deliverables/05-METHODOLOGY.md) · [benchmark.json](docs/S3-simplified-mvp/mvp-v1-deliverables/04-benchmark.json) · [V1.0.2 acceptance](deploy/azure/V1.0.2-ACCEPTANCE.md)

## 8. Responsible AI & Governance

| Risk area | Control | Material limitation |
| --- | --- | --- |
| Financial data reliability | Values from XBRL, calculations in Python | Non-standard XBRL concepts can leave values unavailable |
| Evidence traceability | Figures link to iXBRL facts; explanations quote the filing | Links depend on SEC availability |
| Accounting-scope alignment | Rules can withdraw evidence with a different scope, basis or metric | Known patterns only; model classifications are not deterministic |
| Unsupported inference | Authorised evidence only; gaps stated | A model still judges whether a passage supports a claim |
| Citation validation | Every cited ID must exist among retrieved passages | An existence check, not a semantic one |
| Human accountability | A decision on every question before approval | Reviewer names are self-entered, not verified |
| Auditability | Hash-chained, tamper-evident audit trail | Not immutable storage |
| Cost and access | Spending limits; Live off by default and password-protected | A shared password does not identify users; no SSO or RBAC |

Prompt-injection resistance against hostile filing text has not been adversarially tested. FINAI makes no claim of regulatory compliance, security certification or production readiness.

<details>
<summary>Implementation details</summary>

- **Access:** a shared password stored as a salted PBKDF2 hash in Azure Container Apps secrets.
- **Spending limits:** USD 0.27 per run by default (USD 0.50 on the public demo), USD 1 per day, USD 5 per month; one run at a time; duplicate-request window; timeout; monthly Azure budget alert. Costs are internal ledger estimates, not the provider's bill.
- **Audit trail:** append-only JSONL with a SHA-256 hash chain and an anchor in SQLite. Edits, insertions and truncation are detected on verification; someone with write access to both files could rebuild a consistent chain. Operator names stay server-side.
- **Storage:** an Azure Files share mounted at `/data`, locally redundant in one region, with no separate backup.

</details>

More: [docs/governance.md](docs/governance.md).

## 9. Technology Stack & Cloud Deployment

| Layer | Technology |
| --- | --- |
| Language | Python 3.13 (application and container); the engine also runs on 3.11 |
| Orchestration | LangGraph 1.2, LangChain Core |
| Models (OpenAI API) | `gpt-6-luna` (V1.2 online), conditional review by `gpt-6.2-sol`, `text-embedding-3-small` for retrieval |
| Data | SEC EDGAR filings and XBRL company facts |
| Application | Streamlit 1.45, Altair |
| Storage | SQLite, JSON run artifacts, JSONL audit trail |
| Quality | pytest, Playwright, Ruff, GitHub Actions |
| Cloud | Docker, GitHub Container Registry, Azure Container Apps, Azure Files, Log Analytics |

Deployed on Azure Container Apps (Japan East), scaling between 0 and 1 replica.

- **Automated:** continuous integration, Docker acceptance and image publishing to GHCR.
- **Manual:** the Azure deployment, run from the scripts in [`deploy/azure/`](deploy/azure/) with secrets entered through hidden prompts. This is not fully automated CI/CD.

<details>
<summary>Deployment diagram</summary>

```mermaid
flowchart LR
    PUSH[Push to<br/>deploy branch] --> GHA[GitHub Actions<br/>tests · checks · Docker acceptance]
    GHA --> GHCR[(GitHub Container<br/>Registry image)]
    GHCR -.->|manually initiated<br/>deployment scripts| ACA

    subgraph AZ["Azure · Japan East"]
        ACA[Container Apps<br/>Streamlit · health probes<br/>scale 0–1]
        SECRETS[Container Apps<br/>secrets]
        FILES[(Azure Files<br/>SQLite · run artifacts · audit)]
        LOGS[Log Analytics]
        ACA --- SECRETS
        ACA --- FILES
        ACA --> LOGS
    end

    USER[Analyst browser] -->|HTTPS| ACA
```

The container runs as a non-root user and health probes use Streamlit's health endpoint.

</details>

Deployment documentation: [Docker](deploy/DOCKER.md) · [Azure plan](deploy/azure/AZURE-PLAN.md) · [Deployment records](docs/README.md#deployment-and-operations).

## 10. Getting Started

Requires Python 3.13. Windows PowerShell commands are shown; on macOS or Linux use `.venv-app/bin/python`.

```powershell
python -m venv .venv-app
.\.venv-app\Scripts\python.exe -m pip install -r app/requirements-app-dev.txt
.\.venv-app\Scripts\python.exe -m pip install -e . --no-deps
```

Run the workbench with the Cached Demo (no API keys needed):

```powershell
.\.venv-app\Scripts\python.exe -m streamlit run app/streamlit_app.py
```

Run the tests:

```powershell
.\.venv-app\Scripts\python.exe -m pytest -q
```

Or run it in Docker:

```powershell
docker build -t finai-workbench .
docker run -p 8501:8501 -v s3data:/data finai-workbench
```

**Local Live analysis (optional, incurs OpenAI costs):** copy `.env.example` to `.env` and set `OPENAI_API_KEY` and `SEC_USER_AGENT` (a contact string the SEC requires). Then start `Start S3 Workbench (Live).cmd`, which also needs a local access-code hash file; see [`app/tools/start_live.ps1`](app/tools/start_live.ps1). Never commit `.env`.

## 11. Limitations & Roadmap

**Current limitations**
- Small evaluation: 5 companies, one run each, one reviewer. Held-out narrative coverage was 0/4.
- US 10-K filers only. Some values are unavailable when companies use non-standard XBRL concepts.
- Management explanations may quote non-GAAP figures. FINAI quotes them but does not label them.
- Shared-password access, self-entered reviewer names, a tamper-evident but not immutable audit trail, and manual Azure deployment.

**Next priorities** (proposed)
1. A larger held-out evaluation with independent review.
2. Better retrieval and evidence assessment for consolidated questions.
3. More reliable accounting-scope validation.
4. Measuring business impact: investigation time and analyst workload.

**Planned (V1.1 backlog):** more XBRL concepts for interest expense; keeping product-level passages out of consolidated answers; PDF export of approved reports.

**Designed but not implemented** (scope and release undecided):
- **Guide Mode:** the analyst states a hypothesis first, and FINAI looks for supporting, contradicting and alternative evidence.
- **Human-supplied evidence:** a reviewer adds a passage the engine missed, to be validated by the same checks.
- **Reusable investigation directions:** approved directions are suggested in new cases and rechecked against the new filing.

Details: [Guide Mode requirements](docs/requirements.md) · [Roadmap](docs/roadmap.md) · [Known limitations](docs/S3-simplified-mvp/mvp-v1-deliverables/07-KNOWN-LIMITATIONS.md) · [Bad-case log](docs/S3-simplified-mvp/bad-cases/bad-cases.md)

## Documentation

| Topic | Link |
| --- | --- |
| Full documentation index | [docs/README.md](docs/README.md) |
| Architecture and component paths | [docs/architecture.md](docs/architecture.md) |
| Screening signals and investigation questions | [docs/signals-and-questions.md](docs/signals-and-questions.md) |
| Evaluation scorecard and methodology | [Scorecard](docs/S3-simplified-mvp/mvp-v1-deliverables/01-FINAL-SCORECARD.md) · [Methodology](docs/S3-simplified-mvp/mvp-v1-deliverables/05-METHODOLOGY.md) |
| Governance | [docs/governance.md](docs/governance.md) |
| Development log | [docs/ai-assisted-development-log.md](docs/ai-assisted-development-log.md) |

Most detailed records are written in Traditional Chinese.

## Disclaimer & Licence

**Disclaimer.** FINAI is a portfolio project for demonstration and research. It is not investment, credit, legal or accounting advice, and it is not a production compliance system. Outputs may be incomplete or wrong and must be checked against the original filings by a qualified analyst. SEC filings are public data, and company names are used only to identify the filings analysed.

**Licence.** No open-source licence has been granted for this repository. All rights reserved unless a licence file is added.
