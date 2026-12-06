# S3 逐需求驗收矩陣

歷史語意結果供選案，正式驗收待執行。verified_saved_case 限已保存案例。

| 題目／需求 | 保存案例或固定題 | 驗收內容 | 介面 | 數值 | 語意 |
|---|---|---|---|---|---|
| Q_REV_001/R1 | NVDA FY2025 p0387/p0698; AAPL FY2025 p0287 | two annual revenues; revenue YoY | registered | verified_saved_case | not_applicable |
| Q_REV_001/R2 | NVDA FY2025 p0387/p0698; AAPL FY2025 p0287 | company-wide causes vs regional explanation | registered | not_applicable | historical_llm |
| Q_INV_001/R1 | NVDA FY2025; SBUX p0487; WMT p0443 | two ending balances; inventory YoY | registered | verified_saved_case | not_applicable |
| Q_INV_001/R2 | NVDA FY2025; SBUX p0487; WMT p0443 | cash-flow adjustment cannot explain ending balance; grouped evidence partial only | registered | not_applicable | historical_llm |
| Q_AR_001/R1 | KO FY2024/25 mapped row; fixed question | two ending receivables balances; change | registered | verified_saved_case | not_applicable |
| Q_AR_001/R2 | KO FY2024/25 mapped row; fixed question | receivables movement or scoped gap | registered | not_applicable | pending |
| Q_OCF_001/R1 | SBUX p0487; NVDA FY2025; MSFT OCF | two annual OCF values; OCF YoY | registered | verified_saved_case | not_applicable |
| Q_OCF_001/R2 | SBUX p0487; NVDA FY2025; MSFT OCF | stated current-period drivers and offsets | registered | not_applicable | historical_llm |
| Q_OCF_003/R1 | KO FY2025 auto-selection and original eleven rows | annual net income and OCF; cash flow statement reconciliation rows | registered | verified_saved_case | not_applicable |
| Q_OCF_003/R2 | KO FY2025 auto-selection and original eleven rows | ProfitLoss bridge to USD 7,408M; not year-over-year OCF causes | registered | python_verified | python_verified |
| Q_OPM_001/R1 | SBUX p0399; MSFT income-only | two annual values; operating margin and percentage-point change | registered | verified_saved_case | not_applicable |
| Q_OPM_001/R2 | SBUX p0399; MSFT income-only | consolidated margin and basis points; income amount alone insufficient | registered | not_applicable | historical_llm |
| Q_OPI_001/R1 | KO FY2024/25 mapped row; fixed question | two annual operating income values and change | registered | verified_saved_case | not_applicable |
| Q_OPI_001/R2 | KO FY2024/25 mapped row; fixed question | consolidated operating income drivers, segment limits | registered | not_applicable | pending |
| Q_NPM_001/R1 | KO FY2024/25 mapped rows; fixed question | two annual values; net margin and percentage-point change | registered | verified_saved_case | not_applicable |
| Q_NPM_001/R2 | KO FY2024/25 mapped rows; fixed question | net margin or compatible inputs; no operating margin substitution | registered | not_applicable | pending |
| Q_NET_001/R1 | KO FY2024/25 mapped row; fixed question | two annual net income values and change | registered | verified_saved_case | not_applicable |
| Q_NET_001/R2 | KO FY2024/25 mapped row; fixed question | parent-attributable net income definition and compatible cause | registered | not_applicable | pending |
| Q_CA_001/R1 | NVDA one-click; CA archived table | current asset components, total and reporting date | registered | verified_saved_case | not_applicable |
| Q_CA_001/R2 | NVDA one-click; CA archived table | balance sheet identity, reporting date and components | registered | python_verified | python_verified |
| Q_CA_002/R1 | KO FY2024/25 mapped totals; fixed question | two total current asset balances and change | registered | verified_saved_case | not_applicable |
| Q_CA_002/R2 | KO FY2024/25 mapped totals; fixed question | two-period current assets change, with evidence or gap | registered | not_applicable | pending |
| Q_CL_001/R1 | NVDA one-click; CL archived table | current liability components, total and reporting date | registered | verified_saved_case | not_applicable |
| Q_CL_001/R2 | NVDA one-click; CL archived table | balance sheet identity, reporting date and components | registered | python_verified | python_verified |
| Q_CL_002/R1 | KO FY2024/25 mapped totals; fixed question | two total current liability balances and change | registered | verified_saved_case | not_applicable |
| Q_CL_002/R2 | KO FY2024/25 mapped totals; fixed question | two-period current liabilities change, with evidence or gap | registered | not_applicable | pending |
| Q_INT_001/R1 | KO approved statement facts; fixed question | two annual interest expense values and change | registered | verified_saved_case | not_applicable |
| Q_INT_001/R2 | KO approved statement facts; fixed question | same interest-expense line item and disclosed drivers | registered | not_applicable | pending |
| Q_DEBT_001/R1 | KO pending and simulated approvals; AAPL normal fixed case | two total long-term debt carrying balances; issuance, repayment and reconciliation | registered | conditional_simulation_only | not_applicable |
| Q_DEBT_001/R2 | KO pending and simulated approvals; AAPL normal fixed case | long-term term-debt flows, distinct from commercial paper | registered | not_applicable | pending |
| Q_DEBT_001/R3 | KO pending and simulated approvals; AAPL normal fixed case | Same-scope disbursements and carrying amounts. KO simulated residual +USD 1,080M; AAPL aims to verify actual bridge and residual. | registered | not_applicable | not_applicable |
