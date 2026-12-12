# FINAI

**AI-Powered Financial Due Diligence Workbench**

The core challenge in financial analysis is extracting decision-relevant insight, efficiently, from large volumes of financial data and narrative disclosure.

FINAI is designed to support analysts in preliminary financial analysis and due diligence. Using standardized screening rules, it identifies financial signals that warrant attention, in areas such as earnings quality, profitability, cash flow, liquidity and debt-servicing capacity. It then retrieves and assesses management's explanations from the company's annual 10-K filing, linking the financial figures to the narrative disclosure. Where the filing does not adequately support an explanation, FINAI states the gap explicitly instead of inferring one.

FINAI combines deterministic financial calculations, retrieval-augmented generation (RAG), controlled LLM workflows and human review to turn complex financial information into evidence-based, traceable findings. It aims to improve analytical efficiency and consistency, so that analysts can focus on the key financial issues and on professional judgement.

[![Workbench CI](https://github.com/howardyucheng-lab/financial-analysis-agent/actions/workflows/app-ci.yml/badge.svg?branch=main)](https://github.com/howardyucheng-lab/financial-analysis-agent/actions/workflows/app-ci.yml)
[![CI](https://github.com/howardyucheng-lab/financial-analysis-agent/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/howardyucheng-lab/financial-analysis-agent/actions/workflows/ci.yml)
![Python 3.13](https://img.shields.io/badge/Python-3.13-3776AB)
![LangGraph](https://img.shields.io/badge/LangGraph-1.2-1C3C3C)
![Streamlit](https://img.shields.io/badge/Streamlit-1.45-FF4B4B)
![Azure Container Apps](https://img.shields.io/badge/Azure-Container%20Apps-0078D4)

**[Live Demo](https://s3-workbench.icystone-9425405e.japaneast.azurecontainerapps.io/)** · [Architecture](docs/architecture.md) · [Evaluation](docs/S3-simplified-mvp/mvp-v1-deliverables/01-FINAL-SCORECARD.zh-TW.md) · [Documentation](docs/README.md) · [繁體中文](README.zh-TW.md)

> **Deployment status:** Running on Azure Container Apps (Japan East) as internal release S3 Workbench V1.0.2. FINAI is a portfolio MVP. It is not a production banking or compliance system and does not provide investment advice.

<p align="center">
  <img src="docs/S3-simplified-mvp/productization/screenshots/finai-v1.0.3/00-hero-investigation-MDLZ-Q_OPI_001-annotated.png" alt="FINAI Investigation view: verified figures, authorized evidence and recorded gaps for Mondelez operating income" width="760">
  <br><sub>Investigation view for Mondelez (MDLZ), operating income FY2024 → FY2025. <a href="docs/S3-simplified-mvp/productization/screenshots/finai-v1.0.3/02-investigation-MDLZ-Q_OPI_001-annotated.png">Full page</a> · <a href="docs/S3-simplified-mvp/productization/screenshots/finai-v1.0.3/00-hero-investigation-MDLZ-Q_OPI_001.png">without annotations</a></sub>
</p>

① A fixed screening rule flags the revenue–profit divergence, with links to its source facts.
② The operating income figures and change are calculated in Python.
③ The one management explanation that passed authorization, with its source link.
④ The gap the system states instead of filling it in.
⑤ The result is "Partially answered" and waits for analyst review.

<sub>Outline colours: <b>blue</b> deterministic · <b>orange</b> retrieval / LLM · <b>grey dashed</b> information gap · <b>green</b> human.</sub>

### Project Highlights

| Highlight | Basis |
| --- | --- |
| **13** rule-based financial screening signals | Current release |
| **54 of 58** expected financial values retrieved, all 54 correct | Historical evaluation, 5 companies, earlier runtimes |
| **533** offline software tests passed | Current release validation (V1.0.2) |
| Human-in-the-loop investigation review and report approval | Current release |
| Live deployment on Azure Container Apps | Current release |

The historical evaluation and the current release validation measure different things. Neither is an overall accuracy figure for the system ([details](#7-evaluation--validation)).

---

## 1. Business Problem & Value Proposition

A first-pass financial review of an annual report is repetitive, time-consuming and hard to audit:

- **Repetitive data work.** Analysts collect statement data and recompute margins, growth rates and ratios for every company and period.
- **Manual anomaly detection.** Deciding which movements are unusual enough to investigate relies on individual judgement and is applied inconsistently.
- **Long documents.** Management's explanation of a change can sit anywhere in a 100-page 10-K: MD&A, segment discussion or footnotes.
- **Scope mismatches.** A narrative explanation often refers to a segment, an adjusted (non-GAAP) figure or a different period, not the consolidated metric under review.
- **Untraceable AI summaries.** A fluent generic summary without sources cannot be relied on in due diligence.
- **Accountability.** The analyst, not the tool, must remain responsible for the conclusion.

### How FINAI changes the workflow

| Traditional Financial Investigation | FINAI-Assisted Investigation |
| --- | --- |
| Manually collect financial statement data | Automated SEC filing and XBRL ingestion |
| Recalculate financial ratios and period-over-period changes | Deterministic financial screening |
| Identify financial anomalies manually | Rule-based financial signal detection |
| Determine which financial changes require investigation | Signal-driven investigation questions |
| Search lengthy annual reports and disclosures | Targeted evidence retrieval |
| Cross-check management explanations against financial figures | Structured evidence assessment and authorization checks |
| Prepare and review investigation findings | Traceable findings with human review and approval |

### Intended business benefits

- **Operational efficiency:** less repetitive data collection, calculation and document search, so analysts can focus on investigation and judgement.
- **Analytical consistency:** the same screening rules, investigation questions and evidence-assessment steps are applied to every company.
- **Evidence traceability:** every figure and every authorized explanation links back to its SEC filing source, so reviewers can inspect the basis of each finding.
- **AI risk management:** deterministic calculations, evidence authorization, explicit "evidence insufficient" statuses and template-based reports limit unsupported explanations.
- **Human accountability:** analysts review the evidence, resolve open questions and approve the findings.

These benefits follow from the system design. They have **not** been measured. Business efficiency (analyst time, productivity, ROI) has not yet been quantitatively evaluated.

## 2. Target Users & Application Scope

**Intended users**
- Credit analysts performing preliminary financial due diligence
- Equity analysts conducting initial financial investigations
- Financial due diligence and review teams
- Junior analysts who benefit from a structured investigation path

**Scope.** FINAI supports first-pass financial screening and evidence-based investigation of US public companies' annual 10-K filings, comparing the two most recent fiscal years.

It does **not** replace full financial due diligence, credit approval, investment decisions, accounting judgement or professional review.

## 3. Product Demo & Financial Investigation Example

**Live demo:** https://s3-workbench.icystone-9425405e.japaneast.azurecontainerapps.io/

| Mode | Access | What you can do |
| --- | --- | --- |
| **Cached Demo** | Public | Browse saved analyses. The selector lists MSFT, NVDA, MDLZ and the original held-out results for SHW and VZ; development and re-run results (UNP, ORCL, SHW, VZ) appear when **Archived** is ticked. No model calls are made. |
| **Live Analysis** | Shared password | Start a new analysis for a ticker, with spending limits. Past Live runs are viewable by everyone, without operator names. |

The app scales to zero when idle, so the first request after a quiet period can take up to about a minute while a container starts.

### User journey

| Step | Page | Purpose |
| --- | --- | --- |
| 1 | **Overview** | Filing, key figures and the 13 screening signals, showing which were flagged and why. |
| 2 | **Investigation** | For each question: triggering signal, verified figures, authorized evidence, candidate passages and recorded gaps. The **Evidence Decision Trace** tab shows each retrieval, LLM and Python stage from saved execution records. |
| 3 | **Review Center** | Analyst decision per question (Approve, Reject, Further Investigation Required), notes, report approval gate and audit trail. |
| 4 | **Reports** | AI result and human approval side by side, with Markdown, JSON and review-package downloads. |

#### Evidence Decision Trace: how one answer was reached

<p align="center">
  <img src="docs/S3-simplified-mvp/productization/screenshots/finai-v1.0.3/03-trace-MDLZ-Q_OPI_001-annotated.png" alt="Evidence Decision Trace for MDLZ operating income" width="760">
</p>

① Six stages, read from saved execution records; no reason is inferred or generated. ② The initial LLM assessment (MINI) rates the evidence as partial. ③ Python routing escalates to a second review because a proposed source's accounting basis is unknown. ④ The second LLM review (SOL) finds that most passages state the decline but do not explain it. ⑤ Python authorization checks the remaining passage's scope. ⑥ Final decision: R2 partial. ⑦ Every passage, stage by stage.

#### Other pages (click to enlarge)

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
  <tr valign="top">
    <td><sub>MDLZ: 4 of 13 signals flagged.<br>① Key figures, each linked to its iXBRL fact<br>② Run status, model cost and AI answer status<br>③ All 13 signals with rule, observed value and result</sub></td>
    <td><sub>ORCL demo after approval.<br>① One decision per question<br>② AI result shown read-only<br>③ Decision form; Reject needs a note<br>④ Report approval gate<br>⑤ Tamper-evident audit trail</sub></td>
    <td><sub>ORCL demo after approval.<br>① AI analysis result<br>② Human approval<br>③ Markdown, JSON and review-package downloads<br>④ Every saved run, incl. original held-out results</sub></td>
  </tr>
</table>

<sub>Outline colours: <b>blue</b> deterministic · <b>orange</b> retrieval / LLM · <b>grey dashed</b> information gap · <b>green</b> human. Captured 2026-12-11 from the FINAI-branded UI (app V1.0.3) running locally on the Cached Demo; no model calls. Outlines and labels were added in the screenshot browser and are not part of the app. "Analyst A" is a self-entered test reviewer. Unannotated versions are in the <a href="docs/S3-simplified-mvp/productization/screenshots/finai-v1.0.3/">same folder</a>.</sub>

### Example: Mondelez International (MDLZ), FY2024 → FY2025

The example comes from cached development run `MDLZ-da2f8ed9`, question `Q_OPI_001`. The recorded result is shown unchanged.

| Stage | Result |
| --- | --- |
| **1. Signal detected** | *Revenue–profit divergence*: revenue rose 5.8% (USD 36,441M → 38,537M) while operating income and net income fell. |
| **2. Verified figures** | Operating income fell from USD 6,345M to USD 3,548M, a change of **USD −2,797M (−44.1%)**. Operating margin fell from 17.4% to 9.2%. Each value links to its iXBRL fact in the 10-K. |
| **3. Investigation question** | "How did management explain the change in operating income during the period?" Requirements: R1 verify both figures; R2 identify management's explanation of the *consolidated* change, separating segment-only drivers. |
| **4. Disclosure retrieved** | 17 passages retrieved, including the MD&A section *Consolidated Results of Operations*. |
| **5. Authorization result** | R1 **supported**. R2 **partial**: one passage authorized, stating that currency-related items *increased* operating income by USD 94M. The initial LLM assessment rated two other MD&A passages as supporting. Python routing escalated the question to a second LLM review (SOL), which found that they state the decline but do not explain it. |
| **6. Remaining gap** | The USD 94M is an **offsetting factor**, a positive contribution against the decline. It is not an explanation of the decline. The authorized evidence does not establish the primary drivers of the USD 2,797M decrease. |
| **7. Analyst review** | Three further MD&A passages about the decline (for example input-cost and mark-to-market effects) are shown as *candidate evidence, not authorized*, with each stage's judgement in the Evidence Decision Trace. The analyst decides whether they support a conclusion. |

**Why "Partially answered" and not a complete answer.** The candidate passages discuss the decline, but the second review did not accept them as management's explanation of the consolidated change, so they were not passed to authorization. FINAI therefore does not use them to write a complete-sounding explanation. It reports the verified figures, the one authorized fact, and the explicit gap. The analyst sees exactly what is supported and what remains open.

## 4. Core Capabilities

| Capability | Description | Processing |
| --- | --- | --- |
| Financial data ingestion | SEC EDGAR 10-K filings and XBRL company facts, with fiscal-period metadata | Deterministic |
| Financial screening | 13 signals on profitability, revenue–profit divergence, cash conversion, working capital, liquidity and interest coverage. Each is *flagged*, *not flagged* or *not computable* | Deterministic |
| Question selection | Flagged signals map to questions from a fixed question bank | Deterministic |
| Evidence retrieval | Embedding-based ranking of filing passages | Retrieval |
| Evidence assessment | Per-requirement judgement: *supported*, *partial* or *unsupported* | LLM |
| Evidence authorization | Citation-ID, financial-scope, accounting-basis and metric checks before a passage enters the report | Deterministic checks on LLM output |
| Final answer and report | When an explanation is authorized, the LLM writes short claims from the authorized evidence only; citation IDs are checked. The direct answer and report are then assembled with fixed templates from the verified figures and these claims | LLM within limits, then deterministic |
| Human review | Per-question decisions, notes, report approval gate and audit trail | Human |
| Controlled Live analysis | Password-gated runs with spending limits and one run at a time | Operational control |

**The 13 screening signals.** Each is calculated by Python from verified figures for the target and prior fiscal years:

- **Profitability:** operating margin deterioration (≤ −2.0 pp); net margin deterioration (≤ −2.0 pp); revenue–profit divergence (revenue up while operating income or net income falls).
- **Cash flow:** weak cash conversion (OCF / net income < 0.80x); cash conversion deterioration (≤ −0.25x); income–cash flow divergence (net income up while OCF falls).
- **Working capital:** receivables outgrow revenue (growth gap ≥ 10 pp); inventory outgrows revenue (growth gap ≥ 10 pp).
- **Liquidity:** low current ratio (< 1.00x); current ratio deterioration (≤ −0.15x).
- **Debt service:** low interest coverage (< 3.00x); interest coverage deterioration (≤ −25% relative); cash flow to debt deterioration (≤ −20% relative).

The thresholds are fixed MVP screening rules, not industry benchmarks. Formulas, the 15 investigation questions and the signal-to-question mapping are in [Signals and questions](docs/signals-and-questions.md).

## 5. System Architecture

The analysis engine is a LangGraph application with two graphs: a **Company Graph** that runs once per company, and a **Question Subgraph** that runs once for each selected question, one question at a time. Blue nodes are deterministic Python, orange nodes call a model, green is human.

### 5.1 Company Graph

```mermaid
flowchart TB
    ACQ[sec_acquisition<br/>10-K + XBRL] --> VAL[financial_validation<br/>verified figures]
    VAL --> SCR[signal_screening<br/>13 signals]
    SCR --> SEL(question_selection)
    SEL -->|questions selected| IDX[document_index_preparation<br/>passages + embeddings]
    SEL -->|no signal flagged:<br/>no model calls| REP[report_composer]
    IDX --> QS[[Question Subgraph]]
    QS --> COL(result_collection)
    COL -->|next question| QS
    COL -->|all done| REP
    REP --> HR([Human review<br/>in the Workbench])

    classDef det fill:#E8F1FB,stroke:#0B5CAD,color:#0B2545
    classDef ai fill:#FFF4E0,stroke:#B26B00,color:#4A2C00
    classDef human fill:#E7F6EC,stroke:#1E7B3A,color:#0F3D1D
    classDef store fill:#F3F4F6,stroke:#5F6B7A,color:#1F2937
    class ACQ,VAL,SCR,SEL,COL,REP det
    class IDX,QS ai
    class HR human
```

### 5.2 Question Subgraph

```mermaid
flowchart TB
    R1[r1<br/>verify figures] --> RET[retrieval<br/>top 15 passages]
    RET --> SET(review_setup)
    SET -->|figure-only questions| REG
    SET --> MINI[mini<br/>LLM assessment]
    MINI -->|risk flagged| SOL[sol<br/>LLM second review]
    MINI -->|no risk| AUTH
    SOL --> AUTH[authorization<br/>Python checks]
    AUTH --> REG[registry<br/>status + gaps]
    REG --> GATE(explanation<br/>authorized?)
    GATE -->|yes| FIN[final_answer<br/>LLM writes claims from<br/>authorized evidence only]
    GATE -->|no| RES[question_result]
    FIN --> RES

    classDef det fill:#E8F1FB,stroke:#0B5CAD,color:#0B2545
    classDef ai fill:#FFF4E0,stroke:#B26B00,color:#4A2C00
    classDef human fill:#E7F6EC,stroke:#1E7B3A,color:#0F3D1D
    classDef store fill:#F3F4F6,stroke:#5F6B7A,color:#1F2937
    class R1,SET,AUTH,REG,GATE,RES det
    class RET,MINI,SOL,FIN ai
```

- **When the second review runs.** `sol` runs only when Python routing flags a risk: a proposed source whose accounting basis conflicts with, or is unknown for, the question's metric, or a detected semantic risk. Otherwise the question goes straight from `mini` to `authorization`.
- **What is simplified.** `registry` stands for three nodes (`r2_registry`, `r3`, `registry_finalize`). One cash-flow question takes a reconciliation path without retrieval, and an evaluation error skips to `registry`. These are not drawn.
- Every node the question passes through is recorded, and the Investigation page shows it as the **Evidence Decision Trace**.

### 5.3 Data flow

```mermaid
flowchart TB
    subgraph SRC["SEC EDGAR"]
        XBRL[(Company Facts<br/>XBRL values)]
        TENK[(10-K filing<br/>text)]
    end

    subgraph ENG["Analysis engine (version-frozen)"]
        FIG[Verified figures<br/>+ 13 signals]
        PAS[Passages<br/>with evidence IDs]
        EV[Authorized evidence<br/>+ information gaps]
        OUT[Question results<br/>+ report]
    end

    OAI{{OpenAI API<br/>embeddings · gpt-5.4-mini · gpt-6.2-sol}}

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

- **What is sent to OpenAI:** filing passages, the question and the verified figures as context. Reviewer names, review decisions and passwords are not sent.
- **Figures never come from the model.** They are calculated in Python from XBRL values; the model receives them only as context.
- **Two sources for the Workbench:** Cached Demo results ship inside the image and are read-only. Live runs write to `/data/runs`, and the Workbench reads both the same way.
- **Separation of engine and application.** The engine is version-frozen and fingerprint-checked in CI. The Workbench displays results, records reviews and starts Live runs, but it does not change calculations or authorization decisions.

Component paths, runtime versions and design history: [docs/architecture.md](docs/architecture.md).

## 6. Key Design Decisions

| Decision | Why | Business requirement or risk addressed |
| --- | --- | --- |
| **Deterministic financial calculations** | All derived financial metrics are calculated deterministically in Python from reported XBRL values, never by the LLM. | Reproducibility; numerical hallucination |
| **Signal-driven question selection** | Only flagged signals become questions, which keeps the investigation focused. A company with no flagged signals needs no model calls; the ORCL cloud run made 0. | Investigation scope; model cost |
| **LangGraph orchestration** | Company-level and question-level work run as separate graphs with explicit state, so each stage can be traced ([Evidence Decision Trace](docs/S3-simplified-mvp/productization/screenshots/finai-v1.0.3/03-trace-MDLZ-Q_OPI_001-annotated.png)). | Auditability of the process |
| **Retrieval-augmented generation** | The model judges only passages retrieved from the filing itself, not general knowledge. | Grounding in primary sources |
| **Requirement-level evidence judgement** | Verifying the figures (R1) is kept separate from finding management's explanation (R2). | Distinguishing "the number is right" from "the reason is known" |
| **Evidence authorization** | Python checks run on the model's output before a passage can enter the report. | Unsupported or mis-cited findings |
| **Accounting-scope alignment** | Rule-based checks can withdraw an authorization when a passage refers to a different scope, accounting basis or metric (for example, net income including vs. excluding noncontrolling interests). | Misattribution across consolidated, segment and other scopes |
| **Constrained answers, template-based reports** | The model writes explanation sentences only from authorized evidence, and their citation IDs are checked. Answers and reports are assembled with fixed templates; claims without a traceable source are withheld from the report. | Unsupported narrative |
| **Explicit evidence insufficiency** | "Evidence insufficient" and "Partially answered" are valid results, not errors. | Forced or overconfident conclusions |
| **Human-in-the-loop review** | Reports are approved only after an analyst records a decision on every question. | Professional accountability |

FINAI is a decision-support tool. It does not act as an autonomous financial analyst.

## 7. Evaluation & Validation

### 7.1 Financial data quality (historical evaluation)

Five companies, each run once, scored by one human reviewer (human-approved 2026-12-09, not independently reviewed). Runtimes `da2f8ed9` (development) and `bb9bd377` (held-out official).

| Measure | Result | Meaning |
| --- | --- | --- |
| Retrieved value accuracy | **54/54 (100%)** | Of the values the system retrieved, how many were correct |
| Retrieval coverage | **54/58 (93.1%)** | Of the values the evaluation expected, how many were retrieved. The 4 missing values are SHW revenue and net income for two periods |
| Wrong values | 0 | |

### 7.2 Narrative evidence quality (historical evaluation)

| Measure | Development (MDLZ, UNP, ORCL) | Held-out (SHW, VZ) |
| --- | --- | --- |
| Narrative answer coverage (full + partial) | **5/5** (3 full) | **0/4** |
| Wrongly authorized explanations | 0 | **1** (accounting-basis mismatch) |
| Citation validity | 7/7 | — |
| Atomic claims supported by the source | 29/29 | — |

- The held-out results are kept as originally scored.
- The accounting-basis error was fixed afterwards. A re-run on VZ after the fix recorded 0 wrong authorizations, but that re-run is a regression case, not a new held-out result.
- The currently deployed engine (`382dd147`) has not been re-scored end to end on this benchmark. Its changes from the evaluated runtimes were checked offline by replaying 138 saved historical records, with 0 changed results (developer-run check).

### 7.3 Software and deployment quality (current release, V1.0.2)

| Check | Result |
| --- | --- |
| Offline test suite (engine + workbench) | **533 passed** |
| GitHub Actions | `CI`, `Workbench CI` (Linux + Windows), `Docker acceptance`, `Publish image to GHCR`: passing on the release commits |
| Docker acceptance | Image built and checked in CI: health check, frozen runtime and demo pages, no secrets or development files in the image, data persists across container replacement |
| Azure deployment acceptance | Health check, persisted data on Azure Files, password-gated Live, no operator names sent to the browser |
| Live model runs on Azure | ORCL: 0 model calls, USD 0 (no questions triggered). MSFT: 10 model calls, **USD 0.0106**, report produced |
| Log review | No API keys, password hashes or stack traces found in container logs for these runs |

Passing software tests shows that the code behaves as specified. It does not establish financial analysis accuracy.

### 7.4 Business impact evaluation

**Not yet evaluated:** analyst time savings, investigation productivity, manual workload reduction, business ROI. These are future evaluation opportunities, not achieved outcomes.

Sources: [Scorecard](docs/S3-simplified-mvp/mvp-v1-deliverables/01-FINAL-SCORECARD.zh-TW.md) · [Methodology](docs/S3-simplified-mvp/mvp-v1-deliverables/05-METHODOLOGY.zh-TW.md) · [benchmark.json](docs/S3-simplified-mvp/mvp-v1-deliverables/04-benchmark.json) · [V1.0.2 acceptance](deploy/azure/V1.0.2-ACCEPTANCE.zh-TW.md)

## 8. Responsible AI & Governance

| Area | Implementation | Limitation |
| --- | --- | --- |
| **Evidence traceability** | Figures link to iXBRL facts; authorized explanations quote saved 10-K passages with a source link. | Links depend on SEC document availability. |
| **Citation checks** | Python verifies that every cited evidence ID exists among the retrieved passages. | This is an existence check. Whether a passage semantically supports a claim is judged by the LLM, and in evaluation by a human scorer. |
| **Accounting-scope alignment** | Deterministic veto rules for specific cases: financial-scope definitions, net-income basis and causal lead-ins naming a different metric. They can only withdraw an authorization, never add one. | They cover known patterns, not every scope mismatch. The LLM's classifications are not themselves deterministic. |
| **Uncertainty and gaps** | Answer statuses, "Missing or not confirmed" sections, and unauthorized candidates labelled as such. | — |
| **Human review** | Per-question decisions, mandatory notes for rejections, and a report approval gate tied to the exact saved report. | Reviewer names are self-entered, not verified identities. |
| **Access control** | Live analysis is off by default; starting a run requires a shared password, stored as a salted PBKDF2 hash in Azure Container Apps secrets. | A shared password does not identify individual users. There is no SSO or RBAC. |
| **Model spending limits** | USD 0.20 per run, USD 1 per day and USD 5 per month; one run at a time; duplicate-request window; timeout. Monthly Azure budget alert. | Costs come from the internal ledger and are estimates, not the provider's bill. |
| **Audit trail** | Append-only JSONL with a SHA-256 hash chain plus an anchor in SQLite. It is tamper-evident: edits, insertions and truncation are detected on verification. Operator names stay server-side. | Not immutable storage. Someone with write access to both files could rebuild a consistent chain. |
| **Data persistence** | Runs, reviews, ledger and audit trail are stored on an Azure Files share mounted at `/data`. | Locally redundant storage in one region; no separate backup is configured. |
| **Untrusted filing text** | Filing text is passed to the model as evidence data, and model output is checked before use. | Prompt-injection resistance has not been adversarially tested. |

FINAI makes no claim of regulatory compliance, security certification or production readiness. More: [docs/governance.md](docs/governance.md).

## 9. Technology Stack & Cloud Deployment

| Layer | Technology |
| --- | --- |
| Language | Python 3.13 (application and container); the engine also runs on 3.11 |
| Orchestration | LangGraph 1.2, LangChain Core |
| Models (OpenAI API) | `gpt-5.4-mini` for evidence assessment, with conditional review by `gpt-6.2-sol`; `text-embedding-3-small` for retrieval |
| Data | SEC EDGAR filings and XBRL company facts |
| Application | Streamlit 1.45, Altair |
| Storage | SQLite (reviews, spending ledger), JSON run artifacts, JSONL audit trail |
| Quality | pytest, Playwright, Ruff, GitHub Actions |
| Cloud | Docker, GitHub Container Registry, Azure Container Apps, Azure Files, Log Analytics |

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

- **Automated:** continuous integration, Docker acceptance and image publishing to GHCR.
- **Manual:** the Azure deployment. An operator runs the scripts in [`deploy/azure/`](deploy/azure/) and enters secrets through hidden prompts, so secrets never appear in code, images or logs. This is not fully automated CI/CD.
- Health probes use Streamlit's health endpoint. The container runs as a non-root user.

Deployment documentation: [Docker](deploy/DOCKER.zh-TW.md) · [Azure plan](deploy/azure/AZURE-PLAN.zh-TW.md) · [Deployment records](docs/README.md#deployment-and-operations).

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
- Only US 10-K filers. Some values are unavailable when companies use non-standard XBRL concepts.
- Management explanations may quote non-GAAP figures. FINAI quotes them but does not label them.
- Shared-password access, self-entered reviewer names, and an audit trail that is tamper-evident but not immutable.
- Azure deployment needs manual steps.

**Planned work (V1.1 backlog)**
- Expand financial data retrieval coverage, including alternative XBRL concepts for interest expense.
- Improve management-disclosure retrieval, keeping product-level passages out of consolidated answers.
- Support export of approved reports (PDF).

**Proposed future opportunities**
- Strengthen accounting-scope validation beyond the current rule set.
- Expand held-out financial evaluation and regression testing.
- Benchmark analyst efficiency and investigation time savings.
- Extend access control (individual accounts) and audit storage.
- **Guide Mode.** The analyst first states their own hypothesis about a flagged change. FINAI then looks for supporting, contradicting and alternative evidence, and compares the result with its own earlier assessment, which stays hidden until the analyst's hypothesis has been checked. The analyst decides what to adopt.
- **Human-supplied evidence.** A reviewer adds a filing passage the engine did not retrieve and asks for it to be validated by the same checks. The Investigation page already shows this as a disabled, planned tab.
- **Reusable investigation directions.** Directions that proved useful in past investigations become candidates. A reviewer approves them before they are suggested in new cases, and each one is rechecked against the new filing.

These three items are designed but not implemented; their scope and release are not yet decided. Details: [Guide Mode requirements](docs/requirements.md) · [Roadmap](docs/roadmap.md).

Detailed records: [Known limitations](docs/S3-simplified-mvp/mvp-v1-deliverables/07-KNOWN-LIMITATIONS.zh-TW.md) · [Bad-case log](docs/S3-simplified-mvp/bad-cases/bad-cases.zh-TW.md) · [Technical roadmap](docs/roadmap.md).

## 12. Documentation

| Topic | Link |
| --- | --- |
| Full documentation index | [docs/README.md](docs/README.md) |
| Architecture and component paths | [docs/architecture.md](docs/architecture.md) |
| Screening signals and investigation questions | [docs/signals-and-questions.md](docs/signals-and-questions.md) |
| Evaluation scorecard and methodology | [Scorecard](docs/S3-simplified-mvp/mvp-v1-deliverables/01-FINAL-SCORECARD.zh-TW.md) · [Methodology](docs/S3-simplified-mvp/mvp-v1-deliverables/05-METHODOLOGY.zh-TW.md) |
| Governance | [docs/governance.md](docs/governance.md) |
| Development log | [docs/ai-assisted-development-log.md](docs/ai-assisted-development-log.md) |

Most detailed records are written in Traditional Chinese.

## 13. Disclaimer & License

**Disclaimer.** FINAI is a portfolio project for demonstration and research. It is not investment, credit, legal or accounting advice, and it is not a production compliance system. Outputs may be incomplete or wrong and must be checked against the original filings by a qualified analyst. SEC filings are public data, and company names are used only to identify the filings analysed.

**License.** No open-source license has been granted for this repository. All rights reserved unless a license file is added.
