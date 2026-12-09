# S1 Development Records

### AI collaboration: S1 evidence trace to preliminary answer

- The Project Developer requested an end-to-end trial tracing p0487. AI created Notebook 34, replayed Notebook 33 raw-group assessment, reproduced the first-round search, searched the two saved follow-up queries, merged by ID and generated a preliminary answer. The production Graph was not changed.
- p0487 appeared at first-round rank 11, was cited by the saved gap assessment, found again in one follow-up, included in the 12 selected passages, and cited by the answer. The merged set contained 22 unique passages. The answer-ID validation only verifies known citations, not entailment.
- The answer used general risk passages to suggest a case-specific supply-timing explanation and made an overly broad statement about what the filing did not state. Some search hits were headings and irrelevant text. Treat as unresolved answer-quality defects. Usage: 40 first-round and 48 follow-up embedding tokens; answer 2,420 LLM tokens, excluding the previously run saved assessment.

### AI collaboration: S1 final evidence budget trial

- At the Project Developer's request, AI replayed the 22 saved candidates and tested a five-passage budget with Notebook 35. Four passages went to the answer, which cited p0487. No new embedding requests were needed. Selection used 4,197 tokens and the answer used 1,572.
- The run exposed overconfident coverage labels, unresolved issues classified as reported claims, and omission of the available operating cash-flow link. The outputs were retained for evaluation.

### AI collaboration: Check answer coverage by direction

- The Project Developer approved a replay using the same 22 candidates and a five-passage cap. AI built and ran Notebook 36 with passage-to-direction labels and a required answer row for each priority direction.
- Two passages were selected. The answer cited p0487 for the cash-flow link and left current-period write-down recognition open. Manual review found an overstated direct link from reserve policy to current-period valuation changes and an answered composition row with unresolved aspects. Usage: 4,212 selection tokens, 1,521 answer tokens, and no new embedding tokens.

### AI collaboration: S1 first-round limit of 30

- AI ran the requested top-30 unreranked trial with the original question, gap assessment, two follow-ups and a five-passage answer cap. The gap review used 7,770 tokens versus 4,214 for the prior raw top 15. The two embedding calls used 87 tokens.
- Original selection validation rejected the outputs. A diagnostic replay removed invalid excerpt links and retained three passages. The first diagnostic answer failed the direct-citation check. A clarified retry passed, with only p0487 and p0648 cited. Some failed calls did not record usage.

### AI collaboration: S1 top-15 subquestion trial

- At the Project Developer's request, AI replayed the raw top 15 and prior gap review, added model-driven splitting, searched two child targets and produced a diagnostic four-passage answer. Six candidate subquestions were saved in Notebook 38 for review.
- The cause query found no new passages. The valuation query added two candidates, neither cited. Validation required retries and numbered excerpts for diagnostic selection. Total observed use was 28,054 LLM tokens including retries and 14 embedding tokens.

### AI collaboration: Filing search prototype and Python tool

- The Project Developer implemented eligibility filtering and keyword search in Notebook 14, verified the flow with Starbucks filing excerpts in Notebook 15, and assembled the reusable Python tool in `tools/filing_search.py`.
- AI prepared the notebook and module scaffolds, checked the SEC filing date and excerpt locators, and performed offline verification of the Python interface.
- Verification: both Starbucks queries retained the section, printed page and URL. An earlier cutoff, a different ticker and an empty query returned no results. The verified search corpus consists of three selected excerpts.

### AI collaboration: Cached filing embedding retrieval

- The Project Developer implemented ranking and scope filtering in Notebooks 17 and 18, saved the filing vectors, and ran the embedding requests.
- AI prepared the notebook scaffolds, corrected inline HTML spacing in the extraction example, added long-block splitting, and verified the saved cache and row alignment offline.
- The labor passage ranked first in the Notebook 17 embedding run. Notebook 18 reused 1,094 saved passage vectors and embedded only the new question, using 13 tokens. The passage reporting FY2025 restructuring and impairment charges ranked fourth.

### AI collaboration: Evidence-grounded answer prototype

- The Project Developer assembled the evidence payload, wrote the synthesis prompt and ran Notebook 19 with five previously retrieved passages.
- AI prepared the notebook and citation validation, reran the offline checks, and reviewed the six saved claims against the cited filing passages.
- All citation IDs were valid. Review found a scope error in the USD 137 million claim and a cash-flow reconciliation figure framed too broadly as a restructuring charge. The FY2025 reported total and the plan estimates were kept separate.

### AI collaboration: Evidence prompt revision

- The Project Developer updated the evidence prompt and reran Notebook 19 with the same question and five filing passages.
- AI reran the offline checks and compared the saved answer with the cited passages. The new answer separates the USD 137 million from the Q4 plan and preserves the USD 713.2 million as a cash-flow reconciliation change.
- Remaining review issue: the plan estimate and earlier incurred charges share one claim labeled estimate. Classify these separately when presenting the result.

### AI collaboration: Retrieval-to-answer integration prototype

- The Project Developer implemented the Notebook 20 handoff and ran a live query over the saved Starbucks FY2025 passage vectors.
- AI prepared the integration notebook and verified the offline handoff, filing cutoff, and saved citations against the retrieved passages.
- The saved run used 20 tokens for the query embedding and retrieved the FY2025 restructuring total passage in second place. Both reported claims cite passages in that run's top five. Chat model token usage was not captured.

### AI collaboration: Reusable evidence workflow module

- The Project Developer moved the validated retrieval, payload and citation logic from Notebook 20 into the formal evidence module.
- AI prepared the module scaffold and changed the Notebook 20 integration check to import the formal implementation.
- Offline verification used the saved filing vectors, retrieved five passages, validated the cited ID and confirmed the cutoff prevents model calls.

### AI collaboration: Optional RAG execution in the investigation runner

- The Project Developer implemented the evidence answer node and selected the first planned question as the initial integration scope.
- AI wired the optional Graph branch and bound the saved filing vectors, question embedding, and structured answer generator to the CLI runner.
- Offline verification combined the actual saved Starbucks cache with simulated SEC and OpenAI responses. The evidence run ranked five passages, validated the cited ID and printed the answer. The default CLI path still stopped at planning. All 115 project tests passed.

### AI collaboration: Evidence-based liquidity language and multi-item design

- The Project Developer approved a staged improvement covering cautious liquidity wording, separate handling of each planned investigation, and records of all changes.
- AI updated the runner's Planner instructions to frame low current ratio as an observation and request supporting context. This prompt change is pending a live model comparison.
- Next: prototype per-item retrieval in a notebook, test isolated failures and bounded requests, then integrate after the Project Developer reviews the design. Evaluation will separately examine unnecessary escalation and missed material risks.

### AI collaboration: Per-item investigation prototype

- The Project Developer implemented the per-item investigation prototype and drafted a liquidity evidence question in Notebook 21.
- AI prepared the prototype scaffold and reviewed the data flow and the saved implementation.
- Offline verification passed for three items, an isolated synthetic ValueError and an empty plan. Production integration and treatment of real provider errors remain to be designed.

### AI collaboration: Multi-question investigation integration

- The Project Developer updated the evidence node to process each planned item and modified the runner to display each question, answer and source.
- AI reviewed the integration and verified ordered output with three simulated results, empty results and the planning-only path.
- Six existing Graph tests passed. Per-item production error isolation and a real multi-question API run remain to be completed.

### AI collaboration: Citation error isolation

- The Project Developer implemented CitationMismatchError, per-item handling, and runner output for failed investigations.
- AI reviewed the implementation and verified a success-error-success sequence, unknown citation rejection, and propagation of an unrelated ValueError with offline stand-ins.
- Six existing Graph tests passed. The verification used simulated responses; no API request was sent.

### AI collaboration: Investigation direction knowledge base draft

- The Project Developer requested a reusable investigation direction list for the 13 financial screening signals and a future review process for analyst suggestions in Guide Mode.
- AI drafted the direction list, evidence pointers, uncertainty safeguards, and a proposed human review workflow. The draft is a reference document; integration, validation, and automatic learning are not implemented.

### AI collaboration: Knowledge-guided follow-up experiment

- The Project Developer requested a trial using the investigation knowledge base in the second search. AI prepared Notebook 26 using the existing inventory example and ran one paid planner and embedding comparison.
- The reference passage ranked 33 and 29 for the previous queries and 20 and 27 for the knowledge-guided queries; none reached top five. The prompt also changed, so this is not a controlled knowledge-only comparison. Production integration and wider evaluation remain open.

### AI collaboration: Focused evidence-need retrieval trial

- The Project Developer requested a test of one query per evidence need. AI created and executed Notebook 27 using the existing Starbucks case and filing embedding cache.
- The manually drafted cash-flow query ranked reference p0487 second; the prior combined query ranked it 27th. The trial used 66 embedding tokens. One reference passage and manually written queries do not establish a general solution or automated planning.

### AI collaboration: Retrieval reranking experiment

- The Project Developer requested a larger candidate set and reranking test. AI created and ran Notebook 28 against the saved Starbucks filing using the previous broad inventory query and a specific cash-flow evidence need.
- The reference p0487 moved from retrieval rank 27 to rerank rank 1 among 30 candidates. The model also selected headings and noisy source text; general quality remains unverified. Usage: 14 embedding tokens and 3,799 LLM tokens (3,557 input, 242 output). No production integration.

### AI collaboration: First-round retrieval, reranking, and knowledge gap review

- The Project Developer requested first-round top 30 retrieval, reranking against the original question, and knowledge-base assessment using the top 15 passages. AI prepared and ran Notebook 30; no second-round retrieval or production Graph change was made.
- In one SBUX case, p0487 moved from rank 6 to rank 1. The model assessed inventory cause and cash-flow directions as adequate, proposed searches for valuation policy and valuation changes, and deferred inventory composition. Some selected passages are tangential; classifications require human review.
- Usage: 12 embedding tokens; reranker 3,146 LLM tokens; assessment 3,711 LLM tokens. One case is insufficient to establish general quality.

### AI collaboration: Same-query reranking comparison

- The Project Developer requested use of the original rank-27 search query. AI ran Notebook 31 with the exact Notebook 28 embedding query and its cash-flow reranking evidence need, then assessed the top 15 against the knowledge base.
- The reference ranked 27 before reranking and 1 after. The reranking evidence need was manually specified; selection of 15 instead of up to five changes the experiment. The model again treated inventory reserve balances as sufficient to answer the combined write-down/reserve-change need, requiring review. Usage: 14 embedding tokens and 6,733 LLM tokens.

### AI collaboration: Original-question first-round experiment

- The Project Developer requested the exact original first-round inventory question with top-30 retrieval, top-15 reranking, and knowledge-gap assessment. AI created and executed Notebook 32, using the existing scoped SBUX cache. No follow-up search was executed and the production Graph was not changed.
- The original top five matched the saved first-round run. The evaluation reference p0487 ranked 11 before reranking and 1 afterwards. The model marked cash-flow evidence adequate and valuation changes partial, while proposing two follow-up searches and deferring inventory composition. Its additional suggestion to review later filings is outside the fixed 2025-11-14 cutoff unless explicitly changed.
- Usage: 40 embedding tokens; reranking 4,656 LLM tokens; knowledge assessment 3,755 LLM tokens. Results require source review and wider evaluation.

### AI collaboration: Compare raw and reranked evidence sets

- The Project Developer approved comparing raw top 15 and reranked top 15 for the same original SBUX query and scoped candidate set. AI created and executed Notebook 33, reusing the previous saved reranking output and running separate knowledge-gap assessments.
- The groups shared eight passages; p0487 appeared in both (rank 11 raw, rank 1 reranked). The model rated the inventory-cause direction partial for raw and adequate for reranked, despite citing shared passages; this alone does not establish the cause of the difference. Source context and repeated evaluation remain necessary.
- Incremental usage: 40 embedding tokens; raw assessment 4,214 LLM tokens; reranked assessment 3,705 LLM tokens (including 2,944 cached input tokens). The prior rerank consumed 4,656 LLM tokens; no new rerank call was made.


### 2026-12-01 | S1 development report revision

- Expected: rewrite the cross-stage report around S1 problems, attempted solutions and observed limitations, and list S2 research issues separately.
- Actual: the report was revised using the existing S1 records; the original cross-stage report was preserved before replacement.
- Evidence: docs/RAG_Investigation_development_summary.md and docs/S1-early-development/RAG-development-summary-before-s1-rewrite.md.
- Remaining gap: this is a synthesis of recorded experiments, not a new experiment or proof that all original outputs were saved or results generalize.
