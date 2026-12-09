# Financial Analysis Agent

An evidence-first Financial Analysis Agent portfolio project for public-company financial due diligence. Development proceeds through business requirements, architecture decisions, notebook prototypes, reusable Python modules, and case-based verification.

> Status: SEC financial ingestion and 13 screening signals with calculation details are implemented. Agent orchestration is in prototyping; LLM investigation, evidence retrieval, Guide Mode and UI remain planned.

[繁體中文說明](README.zh-TW.md)

## Why this project

Financial analysis is not useful when an answer cannot be traced back to its source. This project
will eventually import financial statements, calculate quality and variance signals, retrieve
supporting evidence, and present an answer with citations and explicit limitations.

The repository includes the financial-analysis foundation and the developing Agent workflow:

- a small Python package with domain models and a clear tool contract;
- tests and automated quality checks;
- architecture, product scope, risk controls, acceptance criteria, and a roadmap;
- SEC financial ingestion, deterministic metrics and 13 screening signals with calculation context;
- planned evidence retrieval, LLM investigation, Guide Mode, Streamlit, Azure deployment and Agent evaluation.

## MVP boundary

The target MVP accepts a supported company ticker and two reporting periods, obtains structured financial data, screens financial signals, and investigates selected issues using traceable filing evidence. General mode presents a preliminary report; planned Guide Mode adds analyst hypothesis verification and comparison. Human reviewers retain final judgment. Full Agent behavior remains under development.

See [Requirements](docs/requirements.md) and [Roadmap](docs/roadmap.md) for the staged plan.

## Project structure

```text
financial-analysis-agent/
|-- .github/workflows/ci.yml
|-- docs/
|   |-- architecture.md
|   |-- governance.md
|   |-- requirements.md
|   `-- roadmap.md
|-- src/financial_analysis_agent/
|   |-- domain/models.py
|   |-- tools/base.py
|   `-- service.py
|-- tests/
|-- .env.example
|-- .gitignore
`-- pyproject.toml
```

## Local setup

Python 3.11 or newer is recommended.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

Run the checks:

```powershell
python -m pytest
python -m ruff check .
```

The package has no runtime dependency at this stage. Dependencies will be added only when a
milestone needs them and the trade-off has been discussed.

## Current behavior

Financial ingestion and screening modules provide structured results. `screen_with_details()` is a separate entry point covering 13 signals; the original service scaffold is not an end-to-end Agent. LangGraph prototypes are under `notebooks/agent_development/`. See [Development collaboration](docs/development-collaboration.md).

## Development principles

1. Define the business problem and current workflow before proposing an Agent.
2. Decide which tasks belong to deterministic tools, the Agent, and human reviewers.
3. Keep source evidence attached to every material claim.
4. Separate data ingestion, calculation, retrieval, orchestration, and presentation.
5. Make uncertainty, missing data, and human review visible.
6. Add AI only when a simpler implementation cannot meet the requirement.

This is a portfolio prototype, not financial advice or a production compliance system.



## S3 MVP analysis

For Codex and Claude collaboration, start with [AGENTS.md](AGENTS.md) and the [current S3 handoff](docs/S3-simplified-mvp/S3-HANDOFF.zh-TW.md).

Run  .\.venv\Scripts\python.exe .\scripts\run_s3_one_click.py KO  from the project root. See [execution guide and limitations](docs/S3-simplified-mvp/experiments/s3-mvp-delivery/README.zh-TW.md).

The one-click entry discovers filings and dispatches the compiled S3 Company Graph. It runs one Question Subgraph at a time and writes both the existing report and a deterministic Composer report. The direct scripts/run_s3_mvp.py CLI remains the sequential regression baseline. [S3 workflow, node reference and offline evaluation](docs/S3-simplified-mvp/experiments/langgraph-modular-integration/README.zh-TW.md).
