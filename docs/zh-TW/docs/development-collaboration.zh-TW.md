# Development collaboration / 開發合作方式

Confirmed on 2026-11-17. This document defines how the Project Developer and AI collaborate; planned architecture is not completed implementation.

## Working cycle / 固定合作流程

1. Discuss the business problem, expected behavior, failure cases and human responsibilities.
2. Explain unfamiliar concepts and existing APIs before assigning implementation tasks. Every new concept is first prototyped and verified in an English notebook, using a small project-related example with observable outputs.
3. Review the Project Developer's saved code and outputs. Reflect questions include English reference answers by default.
4. Jointly decide the production State, node boundaries, inputs, outputs, routing and review points.
5. The Project Developer participates in writing the actual core flow in `.py`; AI explains edit locations, reviews code and helps debug. Notebook prototyping does not replace participation in the production architecture.
6. Verify the integrated behavior using relevant cases and tests, then update documentation and actual AI contributions.

先討論業務功能，再解釋新概念；每個新概念都先以英文 Notebook 原型實作與觀察輸出，理解後一起決定正式架構，再由專案開發者參與撰寫 `.py` 的核心流程。AI 協助說明既有介面、程式審查、除錯、測試與文件整理，不預先替專案開發者完成核心架構。

## Prototype and implementation scope / 原型與實作安排

- Batch 2–4 related tasks when appropriate. Explain important new syntax, assistant-authored interfaces, expected output, and why a financial calculation is needed before asking the Project Developer to use them.
- Use notebooks for first encounters with State, nodes, edges, routing, LLM calls, tool calls and human interrupts. Familiar concepts can be applied directly in `.py`; return to a notebook when needed.
- Keep notebook content in English and conversational explanations in Traditional Chinese. Include reference answers directly below Reflect questions. Core implementation tasks remain for the Project Developer unless assistance or an answer is requested.
- Use simulated data only when clearly labelled; identify what has actually been checked versus merely assigned as an example status.
- `notebooks/financial_foundations/` holds earlier notebooks 01–34. `notebooks/agent_development/` holds Agent and LangGraph prototypes.

## Shared architecture decisions / 架構參與

The Project Developer participates in choosing State fields, node responsibilities, data contracts, routing, tool integration, scope and sufficiency checks, investigation limits, and human-review behavior. AI presents reasons and tradeoffs before implementation. Business value, evidence quality, evaluation and applicable governance are discussed alongside code.

專案開發者參與架構決策及核心程式，不只執行範例。新的 LangGraph 概念先建立原型並驗證，熟悉後接回真實專案；不要求每個小變更都重複寫兩遍。

## Provisional code structure / 正式程式的候選結構

Start with a single investigation workflow containing a few LLM-assisted steps. Discuss the files before creating them:

```text
src/financial_analysis_agent/
├── tools/           # Existing deterministic tools
└── agent/           # Proposed, not yet implemented
    ├── state.py     # Shared investigation data
    ├── nodes.py     # Workflow steps
    ├── graph.py     # Connections, routing and entry point
    └── prompts.py   # Add when introducing LLM calls
```

Split files further only as actual responsibilities grow. Keep financial calculations outside the orchestration layer. The system enforces tool permissions and iteration limits; the Agent proposes investigation choices within those bounds. Record evidence sufficiency per investigation, separately from initial scope and data readiness.

General mode and Guide Mode share the independent preliminary investigation. Guide Mode subsequently adds analyst hypothesis verification and comparison while preserving the original investigation and controlling disclosure. These are design intentions, not claims of completed features.

## AI assistance and verification / AI 協作與驗證

The Project Developer may explicitly delegate suitable repetitive or batch work. Record who wrote, reviewed and verified each delivered component in `ai-assisted-development-log.md`; distinguish collaborative implementation, AI examples and AI-written code. Do not claim that a notebook check proves end-to-end Agent reliability or that a design proves regulatory compliance. Presentation prompts are updated only after the full slide content is confirmed.
