# S3 Bad Cases: English Index

A bad case records important unexpected behaviour: what happened, why it matters, the cause, the fix and how it was verified. This page lists every S3 case with the status in its heading. The full analysis of each case is in the [Traditional Chinese log](../../zh-TW/docs/S3-simplified-mvp/bad-cases/bad-cases.zh-TW.md), which is the source of record.

Statuses are those recorded in the log headings and may predate later fixes. For the consolidated view of fixed, open and untested items at release, see [Known limitations](../mvp-v1-deliverables/07-KNOWN-LIMITATIONS.md).

Two kinds of problems are recorded and accepted separately:

- **Retrieval allocation**: how the limited top 15 slots are shared, for example numeric tables pushing out management explanations.
- **Evidence integrity**: whether the retrieved item is faithful to the filing in line item, period, unit, accounting classification and table position.

## MVP development

| Case | Problem | Recorded status |
| --- | --- | --- |
| BC-24 | When deciding whether to check for inventory write-downs, the AI's reasoning may address the wrong point | To be verified |
| BC-26 | The same filing passage was used to explain different inventory changes | Passed on retest of this case |
| BC-27 | A passage with current-period figures may still be only background | Passed on retest of this case |
| BC-28 | The long-term debt question found related text but missed debt issuance and repayment data | Table extraction and cached rerun: retrieval passed |
| BC-29 | The summary described the net of two debt cash flows as total financing cash flow | Passed on retest of this case |
| BC-30 | The summary used the filing's rounded percentage and omitted the revenue figures provided by Python | Offline regression passed |
| BC-31 | In multi-question batches, the model may treat related background as direct evidence | Open |
| BC-32 | When assessing several passages, the LLM left out some passage IDs | Index-based fix passed |
| BC-33 | The operating cash flow question missed the management explanation | Candidate fix verified; wider validation pending |
| BC-34 | The citation exists, but the answer presents a segment cause as a company-wide cause | Open |
| BC-35 | The NVIDIA revenue question missed the disclosed cause of consolidated revenue | Open |
| BC-36 | A valid Walmart inventory lead dropped out of the candidates after historical reranking | Open, not urgent |
| BC-37 | Segment operating income was labelled as revenue evidence, and the router did not trigger a review | Open |
| BC-38 | The cash flow reconciliation question treated causes of the year-on-year change as reconciling items | Isolation safeguard retested |
| BC-39 | The filing reports interest expense under a different concept name, so two signals could not be calculated | Offline passed after an approved concept was added; cross-company check pending |
| BC-40 | Coca-Cola long-term debt could not be fully reconciled with financing cash flows | Open |
| BC-41 | The label fallback could not find a candidate in the source table | Offline safeguard passed; more filings needed |
| BC-42 | Parsing of the CAT balance sheet header dates aborted | Blocked acceptance |
| BC-43 | The KO current assets answer mixed causes from different years | Blocked acceptance |
| BC-44 | CAT consolidated and segment operating cash flow changes were mixed | Blocked acceptance |
| BC-45 | Sol confused financial scope with answer completeness | Open, not urgent |
| BC-46 | Net interest and other items were treated as interest expense | Offline fix passed for PEP and KO; cross-company check pending |
| BC-47 | Rejected evidence was not shown in the human review report | Offline fix passed for the scope stage; other filters to be checked |
| BC-48 | A local cause next to consolidated wording may be treated as direct support | Offline fix for the specific counterexample; generalisation pending |
| BC-49 | A filing section wrongly inherited the preceding segment at the same level | Offline passed for four companies; other formats pending |
| BC-50 | Sol confirmed the consolidated balance scope but then misplaced the causal evidence | Reproduced by fault injection; not integrated |
| BC-51 | Sol's excerpt omitted the consolidated subject, so valid operating margin evidence was rejected | Reproduced; human review pending |
| BC-52 | Mini judged a consolidated revenue fact and a regional cause together as Supported | P2; cross-company acceptance pending |
| BC-53 | The MDLZ statement has no separate current-items heading, so current asset and liability components were not extracted | Fixed and frozen; formal E2E pending |
| BC-54 | A compound column header in the UNP consolidated statement prevented the HTML fallback from checking source rows | Production path not affected; listed as an HTML fallback limitation |
| BC-55 | The ORCL revenue concept differs from the tag in the source table | Fixed and frozen; formal E2E pending |
| BC-56 | A single-business company's MD&A does not say "consolidated", so correct evidence was rejected on scope | Fixed and frozen; verified by three-company E2E |
| BC-57 | The UNP cash flow statement has no `ProfitLoss`, so the reconciliation starting point was not found | Fixed and frozen; verified by E2E |
| BC-58 | Cause passages after a causal lead-in did not enter the candidates | Fixed and frozen; limited effect on coverage |
| BC-59 | The SHW income statement was not recognised, so revenue and net income were unavailable | Found on held-out data; not fixed in that round; V1.2 fallback connected but off by default, not independently validated |
| BC-60 | A VZ consolidated revenue cause was rejected by scope authorization | Found on held-out data; not fixed; V1.2 scope review: in a paid check on 2026-12-28 this passage was accepted 2 of 2 times, but 2 of 6 criteria failed; a comparison of measure names was then implemented locally on 2026-12-29 behind `S3_MEASURE_CHECK` (off by default), offline tests only |
| BC-61 | The VZ net income question mixed net income attributable to the parent with consolidated net income including non-controlling interests | Found on held-out data; false authorization; fixed, frozen and verified by E2E |
| BC-62 | Passages expanded from a causal lead-in were used for a different metric | Found in development; false authorization; fixed (`47d2864`, runtime `da2f8ed9`) |

BC-63, a missing import in `s3_debt.py`, is described in [Known limitations](../mvp-v1-deliverables/07-KNOWN-LIMITATIONS.md).

## Found after the V1.0 freeze

| Case | Problem | Recorded status |
| --- | --- | --- |
| BC-64 | XBRL interest expense concept mapping: MSFT and NVDA use `InterestExpenseNonoperating` | Open, deferred to V1.1 |
| BC-65 | A consolidated revenue question retrieved product-level evidence (MSFT FY2026, LinkedIn) | Open, deferred |

## V1.1 diagnostic set (2026-12-12)

All cases below are recorded as open and not implemented.

| Case | Problem |
| --- | --- |
| BC-66 | The date format on a prior-year cover page is not supported, so the whole company run aborts (NOC). Seen again on 2026-12-29 on a current-year cover page (HLT, 12/31/2025). Corrected locally on 2026-12-29 (`v1.2-new-company-fixes`): month/day/year is read and still has to equal the date of the SEC record. NOC: 18 figures, HLT: 14 figures and 4 questions, both stopped before. Offline only |
| BC-67 | A combined filing has two registrants, and the identity check picked the subsidiary (ED) |
| BC-68 | The CIK in Company Facts is a string, so the identity check fails (TKO) |
| BC-69 | Amounts in millions printed with decimals are compared as strings, so verified revenue is discarded (WST, GIS, SHW); fixed on the local branch on 2026-12-28, not deployed |
| BC-70 | The income statement is not located when it is titled "comprehensive earnings" and has no operating income row (DVN); V1.2 fallback connected but off by default, not independently validated |
| BC-71 | The income statement is not located when net income attributable to the parent does not use `NetIncomeLoss` (CF); V1.2 fallback connected but off by default, not independently validated |
| BC-72 | A summary table in the notes is confused with the balance sheet (RTX); V1.2 fallback connected but off by default, not independently validated |
| BC-73 | Receivables are reported under `ReceivablesNetCurrent` (RCL, CF, GIS, RTX) |
| BC-74 | Long-term debt and lease liabilities are presented together (RCL, GIS, RTX) |
| BC-75 | A segment statement under a company-level section is authorized as a company-wide cause (SHW); since the BC-69 fix the question can be selected, so this can now occur; the reverse check refused it 4 of 4 times in the paid check of 2026-12-28; implemented locally on 2026-12-29 behind `S3_MEASURE_CHECK` (off by default), offline tests only |

## V1.2 experiments (2026-12-14 to 2026-12-26)

Cases below are open unless noted. BC-78 is noted as a limitation of the filing format itself.

| Case | Problem |
| --- | --- |
| BC-76 | The MSI MD&A starts with "Item 7:" (with a colon) and is not recognised as Item 7, so section paths are wrong |
| BC-77 | The company name repeated at the top of each CF page is treated as a section heading and overrides the real consolidated heading |
| BC-78 | The level of DVN MD&A subsections cannot be determined from formatting; cause subsections appear at the same level as "Results of Operations" |
| BC-79 | RTX liquidity and cash flow passages are placed under SEGMENT REVIEW |
| BC-80 | The current rule authorizes a lead-in sentence that states no cause as causal evidence (RTX p0317, same type as H32 in V1.1) |
| BC-81 | When SEC Company Facts has no value, "Verified" only means that the same table was read consistently, not that the right table was chosen (existing engine behaviour, found with damaged filings) |
| BC-82 | The four-category report reused saved authorizations without repeating rules added later (Verizon net income, BC-61). Presentation defect; fixed on the local branch, developer review pending |
| BC-83 | A sentence that only states the change is authorized as a reason when only the first model reviewed it (SBUX and MDLZ revenue). Layer 2 defect; a second review before use is implemented behind S3_SECOND_REVIEW (off by default), independent validation pending |
| BC-84 | A passage that explains a related measure is shown under this question (SBUX operating margin, RTX interest expense, net). Fixed in the four-category report; the second model's judgement varies between runs. A clearer requirement text stopped the Starbucks error in a small test (4 of 4 wrong before, 0 of 4 after; development filings only); implemented locally on 2026-12-29 behind `S3_MEASURE_CHECK` (off by default), offline tests only; open |
| BC-85 | "See block 4" pointed to an empty block. Presentation defect; fixed on the local branch |
| BC-86 | When a review failed, the four-category report said that the passages were checked and nothing was found. Presentation defect; fixed on the local branch |
| BC-87 | The earlier-year rule excludes a comparison sentence that names only its base year ("increased 3% over fiscal 2024, primarily due to…", Starbucks revenue). Fixed behind S3_SECOND_REVIEW (off by default): the second review is told the years and decides, Python excludes explicit conflicts. The passage is retrieved with S3_RETRIEVAL_F (off by default). A paid Starbucks run confirmed it; independent validation is pending |
| BC-88 | Net margin: the answer attributes the fall to management ("Management explained ... because total net revenues increased 3%"). Higher revenue does lower the margin arithmetically (about -0.28 of -5.40 points), but management did not say so and the main factor, lower net income (about -5.12 points), is missing. Partial support for a calculation input is not told apart from an explanation of net margin (Starbucks paid run; the same input gave the same error 3 of 3 times). Diagnostic, open. The four-category report now keeps the three kinds of information apart (local, off by default); a stricter requirement text passed a small paid check and is used when `S3_SECOND_REVIEW=on` (local, off by default). One complete paid Starbucks run with the new text no longer gives the wrong sentence and no other question got worse; no real positive example yet |
| BC-89 | The second model gives opposite answers on the same passage and input: does it match the period, and does it explain the change (DVN operating cash flow, p0281)? The approved criteria do not say how to treat a stated cause without a stated comparison. Decided by the developer: insufficient evidence. Not shown today, because a scope rule refuses the passage first. Open |
| BC-90 | The second model names the asked measure itself (`target_basis`), and the code only compares strings, so a wrong name on both sides passes: `consolidated` for net margin, net income before noncontrolling interests (DVN), interest expense, net (RTX). Proposed: fix the measure from the question and compare names, unknown names are refused. Decided by the developer: the DVN and RTX passages are related information, not an explanation. Implemented locally on 2026-12-29 behind `S3_MEASURE_CHECK` (off by default), offline tests only. Open |
| BC-91 | The income statement of DVN is not found (no operating income row, and the title is "comprehensive earnings"), so the accounting basis check of net income returns "unknown" and stays silent when the text says only "earnings". The explained figure (2,942 to 2,681) is not the asked one (2,891 to 2,642). Cause confirmed offline; the statement fallback reads it correctly. The parser is not changed in this stage. Open |
| BC-92 | Interest expense is defined differently in three places. The approved rule of the engine (BC-46) accepts the figure after capitalized interest; the new name comparison and the labelling document do not. WST: the statement row "Interest expense" and the "Interest expense, net" of the text are the same figure (9.0 to 3.0). RCL: the row check of the engine accepts "net of capitalized interest" but not "net of interest capitalized" (not reached online today, because the SEC tag of WST and RCL is not mapped, BC-64). PEP: the row nets interest income and other items, so the engine is right to refuse it. No answer of the online version is wrong because of it. Waiting for the decision on the definition. Open Decided on 2026-12-29: the figure after capitalized interest counts as interest expense; labels and name comparison corrected, the word order in the row check is still open |
| BC-93 | A passage that explains the operating margin is used to answer why operating income (the amount) changed (MMM p0202). The second model quoted from the middle of the sentence, where the text says "impacting operating income", and named the measure operating income, so the name comparison passed. Wrong according to the answers locked before the run; the text can also be read the other way. Decided by the developer after the run on 2026-12-29: B, partial support, not an error, because the passage states an effect on operating income itself; the table of special items confirms it (net costs of 81 to 541 for the whole company). No new rule. The first result of the test (4 of 5 conditions) stays as it is |
| BC-94 | The program's own wording blocks a right explanation of interest expense (MLM p0474). The requirement says "interest expense as reported in the income statement"; the second model therefore names it `income_statement_interest_expense`, and the name comparison does not know the words "income statement". The words balance, amount and ratio had the same problem. Corrected locally on 2026-12-29: the comparison reads the words of its own requirement text; 0 other differences in the saved answers. No paid run yet |
| BC-95 | Two revenue tags with different amounts in the same filing (HAS: 5,365.9 from the segment note, including 664.6 of sales between segments, and 4,701.3 in the income statement). The import takes the first, it does not match the statement, revenue is not used, and only two questions remain. No wrong figure. Corrected locally on 2026-12-29: the verified total revenue row of the income statement is used if the imported tag is not on that statement, both years exist, no larger amount of the same year stands in the table and no person decided before. HAS: 19 figures and 7 questions (before 17 and 2). Not applied to companies whose total costs exceed revenue. Offline only |
| BC-96 | The download of the SEC company data timed out (SNPS, about 41 s), and the whole company could not be analysed. The message does not say that it may be a temporary problem. Corrected locally on 2026-12-29: up to three attempts for temporary failures, then the run stops at once and the screen says that the SEC did not answer. Tested with simulated errors only, never with a real time-out |
| BC-97 | A passage that only states what an amount contained is used as the reason for the change between the years (MLM p0473: "The 2024 amount included a $1.3 billion pretax gain on the Divestiture"). Decided by the developer: C, related information. Cause: the approved criterion of 2026-12-13 (composition alone is no reason) was never given to the second model. It is a question of meaning, so no keyword rule; a change of the requirement text needs approval and a small paid test. Paid test on 2026-12-29 (`v1.2-composition-wording`, USD 0.552): with two more sentences the error went from 4 of 4 to 0 of 5 answers, but the right 3M passage (p0202) from 2 of 2 to 1 of 4. Too strict by the criteria fixed before the calls, so not adopted. Decided by the developer: keep the prompt, no further wording for BC-97 and no rerun with the same cases. Open - Known Limitation |
| BC-98 | The explanation of whole-company revenue is not among the 15 retrieved passages (UNH p0258 "The increases in revenues were primarily driven by ...", STZ p0334 "Net sales decreased 10% largely due to ..."). Neither model saw them; the screen says that no sufficient explanation was identified and that this does not mean that none exists. No wrong statement, but 2 of the 4 questions with a right explanation were missed in the second three-company test. Why they rank low is not confirmed; the exact rank was not computed. Open |
| BC-99 | Two more ways to print the cover date stop the whole company: the tag holds only "December 31" and the year stands outside (ZBH), or the same date is given twice in two formats and is read as two different values (LYV). The BC-66 correction covers month/day/year only. No wrong figure. Open |
| BC-100 | Revenue is reported under `RevenueFromContractWithCustomerIncludingAssessedTax`, which is not mapped (SJM, 9,050.9). Revenue is missing, 10 of 13 rules cannot be judged, two questions remain. The BC-95 correction does not apply, because it needs an imported revenue that differs from the statement. No wrong figure. Open |
| BC-101 | The balance sheet is printed as two tables on two pages (NI) and is not found, also not by the V1.2 fallback. No balance sheet figures, no questions. No wrong figure. Open |
| BC-102 | A cost line has the same name as a revenue line, and the screen does not say that it is a cost (PANW: "Subscription and support (-2.59 pp)" in the operating margin question is the cost of subscription and support). The figure is right, the name can mislead. Display only. Open |
