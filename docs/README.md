# Documentation Index

Supporting documentation for [FINAI](../README.md). The main documents are in English. Most detailed records are in Traditional Chinese (`*.zh-TW.md`), which are kept as the original records. Chinese versions of the translated documents are in [zh-TW](zh-TW/), except four generated records that stay next to their English versions.

## Start here

| Document | Purpose |
| --- | --- |
| [Architecture](architecture.md) | Current components, data flow and trust boundaries |
| [Governance](governance.md) | Risk controls and review questions |
| [Requirements](requirements.md) · [Roadmap](roadmap.md) | Product scope and staged plan |
| [Current handoff](S3-simplified-mvp/S3-HANDOFF.zh-TW.md) | Verified versions, open decisions and working rules for contributors |

## Evaluation (S3 MVP v1)

| Document | Purpose |
| --- | --- |
| [Final scorecard](S3-simplified-mvp/mvp-v1-deliverables/01-FINAL-SCORECARD.md) | Development and held-out results, with numerators, denominators and runtime |
| [Citation quality](S3-simplified-mvp/mvp-v1-deliverables/02-CITATION-QUALITY.zh-TW.md) | Citation validity, entailment and completeness |
| [Before / after](S3-simplified-mvp/mvp-v1-deliverables/03-BEFORE-AFTER.zh-TW.md) | Effect of each fix across runtimes |
| [benchmark.json](S3-simplified-mvp/mvp-v1-deliverables/04-benchmark.json) | Machine-readable results |
| [Methodology](S3-simplified-mvp/mvp-v1-deliverables/05-METHODOLOGY.md) | Scoring rules and sample design |
| [Human review record](S3-simplified-mvp/mvp-v1-deliverables/06-HUMAN-REVIEW-RECORD.zh-TW.md) | Human approval of the scores |
| [Known limitations](S3-simplified-mvp/mvp-v1-deliverables/07-KNOWN-LIMITATIONS.md) | Unresolved issues, untested areas and post-freeze findings |

## Engine and workflow

| Document | Purpose |
| --- | --- |
| [S3 workflow and node reference](S3-simplified-mvp/experiments/langgraph-modular-integration/README.zh-TW.md) | LangGraph Company Graph and Question Subgraph |
| [One-click execution guide](S3-simplified-mvp/experiments/s3-mvp-delivery/README.zh-TW.md) | Running the engine from the command line |
| [SEC ingestion](SEC_INGESTION.md) | Financial data import |
| [Signals and questions](signals-and-questions.md) | The 13 screening signals, their thresholds, and the investigation questions each one selects |

## Workbench (UI) and release

| Document | Purpose |
| --- | --- |
| [Streamlit V1 plan](S3-simplified-mvp/productization/STREAMLIT-V1-PLAN.zh-TW.md) · [UI/UX design](S3-simplified-mvp/productization/UI-UX-DESIGN.zh-TW.md) | Product design |
| [Release preparation](S3-simplified-mvp/release-app-v1/RELEASE-PREP.zh-TW.md) | App freeze, regression and acceptance screenshots |

## Deployment and operations

| Document | Purpose |
| --- | --- |
| [Docker](../deploy/DOCKER.md) | Container build and local acceptance |
| [Azure plan](../deploy/azure/AZURE-PLAN.md) | Architecture, cost estimate and controls |
| [Cloud acceptance](../deploy/azure/CLOUD-ACCEPTANCE.zh-TW.md) | First cloud deployment acceptance |
| [V1.0.2 acceptance](../deploy/azure/V1.0.2-ACCEPTANCE.md) | Operator privacy, real Live runs, Japan East migration and troubleshooting |
| [Access model](../deploy/azure/ACCESS-MODEL-PLAN.zh-TW.md) | Shared-password model (the Profile + PIN plan was cancelled) |

## Development history

| Document | Purpose |
| --- | --- |
| [AI-assisted development log](ai-assisted-development-log.md) | Dated record of every change and its verification status |
| [S3 development log](S3-simplified-mvp/development-log.md) | S3 stage history |
| [S3 bad cases](S3-simplified-mvp/bad-cases/bad-cases.md) · [Earlier bad-case log](bad-case-log.zh-TW.md) | Failure analysis and fixes |
| [S1 early development](S1-early-development/development-log.md) · [S2 multi-stage RAG](S2-multi-stage-rag/S2-development-report.zh-TW.md) | Earlier stages |
| [Development collaboration](development-collaboration.md) | Working process between the developer and AI assistants |
