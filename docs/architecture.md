# Architecture

## Current architecture: FINAI V1.2

This section describes the system in this repository (V1.2). The Azure deployment runs V1.2 with its six switches on (deployed 2026-12-29); in the code they are off by default. The sections after this one are earlier design notes, kept as history.

| Layer | Location | Responsibility |
| --- | --- | --- |
| Engine entry points | `scripts/run_s3_one_click.py`, `scripts/run_s3_mvp.py` | Select the latest two 10-K filings and run the analysis. |
| Workflow | `scripts/s3_workflow/` (`company.py`, `question.py`, `routing.py`, `state.py`) | LangGraph Company Graph runs the Question Subgraph once for each selected question, one at a time. |
| Deterministic components | `scripts/s3_components/`, `scripts/s3_*.py` | Verified financial rows, numeric assembly, accounting-basis and metric-alignment gates, reconciliation, report composer. |
| Core package | `src/financial_analysis_agent/` (`ingestion/`, `tools/`, `agent/`, `domain/`) | SEC Company Facts client, metrics and the 13 screening signals, passage ranking and citation-ID checks, requirement registry and question selection. |
| Workbench | `app/streamlit_app.py`, `app/s3_ui/` | Overview, Investigation, Review Center, Reports; Live runner; access control; audit trail. |
| Deployment | `Dockerfile`, `deploy/`, `.github/workflows/` | Container image, Azure scripts, CI. |

Question pipeline: SEC 10-K and Company Facts → verified financial rows and Python calculations → embedding retrieval (`text-embedding-3-small`, top 15) → requirement judgement by `gpt-6-luna` (`gpt-5.4-mini` when `S3_LUNA` is off), with a second review by `gpt-6.2-sol` (V1.2 online: before any passage is used as an explanation; earlier versions: only on flagged risks) → citation validation and authorization gates → final claims written by the same first model from authorized evidence only, citation-ID checked → deterministic report composer. Verified figures, authorized explanations and information gaps are stored separately.

Frozen boundaries:
- The engine is frozen at tree fingerprint `2d77e3b4`, and the Workbench at app freeze `6c5e13f01c50` (V1.2). CI checks both. The deployed image (`8ddb6cef136c`) is built from that state; the previous V1.0.3 was engine `382dd147`, app freeze `1b6e45d81e1d`, image `1b897c9497ec`.
- The Workbench reads engine outputs and starts Live runs through `app/s3_ui/live_entry.py`. It does not change calculations or authorization decisions.

Runtime data lives under `S3_VAR_DIR` (`/data` on Azure Files): run artifacts, `reviews.sqlite`, `budget.sqlite`, and the hash-chained audit log. Diagrams: [README §6 and §9](../README.md#6-system-architecture).

## Historical design notes

### Implementation collaboration (early stage)

The Project Developer participates in actual architecture and core implementation. New concepts are prototyped and verified in English notebooks before jointly implementing the production `.py` flow. See [Development collaboration](development-collaboration.md) for the agreed process, responsibilities and provisional module structure.

The proposed `agent/state.py`, `nodes.py`, `graph.py` and later `prompts.py` are candidates to discuss before creation, not completed modules. The older architecture outline below is historical context and must be reconciled with the agreed Agent workflow during implementation.

## Design goal

Keep deterministic financial work separate from probabilistic language generation. The system can
later replace storage, model, orchestration, or UI components without rewriting the financial rules.

## Logical components

```text
[Input file]
     |
     v
[Validate + normalize] --> [Canonical facts + provenance]
     |                              |
     v                              v
[Deterministic analysis tools] --> [Evidence store / retrieval]
     |                              |
     +--------------+---------------+
                    v
          [Workflow orchestration]
                    |
                    v
          [Answer + evidence + warnings]
                    |
                    v
             [Streamlit UI]
```

Later infrastructure adapters may persist facts and evidence in SQL, use a vector index for RAG,
run the workflow with LangGraph, call a configured model, and deploy to Azure. They are adapters,
not places for financial rules.

## Module boundaries

- `domain`: stable data types and business meaning; no framework imports.
- `tools`: small analysis contracts and, later, deterministic implementations.
- `service`: application flow; currently delegates one request to one tool.
- future `ingestion`: validates source formats and produces canonical facts.
- future `retrieval`: returns evidence; it does not decide financial conclusions.
- future `workflows`: coordinates steps and human-review checkpoints.
- future `interfaces`: Streamlit or API presentation.
- future `infrastructure`: SQL, model providers, Azure, and telemetry adapters.

## Data flow and trust boundaries

1. Treat user files and retrieved text as untrusted input.
2. Validate schema, type, period, unit, currency, and duplicate identifiers before analysis.
3. Store the original source locator with every normalized fact.
4. Tools return structured results and warnings, never display-ready prose alone.
5. Retrieval supplies bounded evidence with identifiers; retrieved text cannot redefine system rules.
6. Generated text may summarize structured results but cannot alter calculated values.
7. A human reviews material outputs before they are relied upon or shared.

## Initial interface decision

`AnalysisTool` is a Python protocol with one `run(request)` method. This small seam lets us begin
with plain Python, create a fake in tests, and later wrap a SQL-backed calculator or LangGraph node
without coupling the domain to either technology.

## Planned data model

A future canonical fact should include at least:

- company identifier and statement type;
- reporting period and filing date;
- line-item identifier and label;
- value, unit, currency, and scale;
- source document, page/table/cell locator, and extraction method;
- validation state and transformation version.

The exact SQL schema is intentionally deferred until the first supported input is chosen and explored.

## Architecture decision log

| Decision | Reason | Revisit when |
|---|---|---|
| V1.1 (2026-12-13): model routing must be justified by measured reliability, escalation rate, cost and latency against a single-model baseline ([ADR-V11-001](S3-simplified-mvp/V1.1-ARCHITECTURE-DECISIONS.md)) | The tested Mini→Sol cascade escalated 39/50 and cost about 16% more than Sol alone at list rates, with identical authorisation results | Escalation rate, prices, models or workload change materially |
| Python 3.11+ package with `src` layout | Clear imports and familiar portfolio structure | Deployment runtime requires another version |
| No runtime dependency yet | Avoid choosing frameworks before a requirement needs them | First ingestion milestone begins |
| Protocol for analysis tools | Easy testing and low coupling | Multiple tool capabilities need discovery/registration |
| No LangGraph in foundation | A single call does not need graph orchestration | Workflow gains branches, retries, or review checkpoints |



## S3 MVP execution entry point

Stage 6C added `scripts/run_s3_mvp.py`. The flow runs in this order: SEC 10-K and Company Facts, verified financial rows and Python calculations, vector top 15, Mini assessment with conditional B2 review by Sol, citation validation and the Requirement Registry, and a final answer limited to the authorized evidence. Verified values, causes and information gaps are stored separately. Earlier S3 scripts remain available for rollback. For the detailed interface, inputs and limitations, see the [S3 MVP handoff](S3-simplified-mvp/experiments/stage6c-mvp-live/HANDOFF.md)。


## S3 signal-driven report

The one-click entry selects the latest two annual filings, screens 13 existing signals from same-filing Company Facts, deduplicates question IDs, retrieves evidence and assembles a Markdown report in Python. Unmapped question inputs remain explicitly unresolved. See [execution guide](S3-simplified-mvp/experiments/s3-mvp-delivery/README.zh-TW.md).
