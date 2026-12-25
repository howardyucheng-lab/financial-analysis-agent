"""Manual annotation of the 135 sampled sealed passages, from outline-*.txt only (formatting; before any parser output).
None = the format does not settle the hierarchy (same rule as DVN in the counterfactual), excluded from accuracy."""
import json
from pathlib import Path
T = {}
def put(t, ids, *path):
    for i in ids.split(): T.setdefault(t, {})[f"p{i}"] = ["Item 7. MD&A", *path]
def none(t, ids):
    for i in ids.split(): T.setdefault(t, {})[f"p{i}"] = None
# BALL: bold capitals > bold > italic
R, S, F = "RESULTS OF OPERATIONS", "RESULTS OF BUSINESS SEGMENTS", "FINANCIAL CONDITION, LIQUIDITY AND CAPITAL RESOURCES"
c = "Consolidated Sales and Earnings"
put("BALL", "0175", R, c, "Depreciation and Amortization"); put("BALL", "0177", R, c, "Business Consolidation and Other Activities")
put("BALL", "0179", R, c, "Interest Expense"); put("BALL", "0181 0182", R, c, "Tax Provision")
put("BALL", "0185 0186", S, "Segment Results", "Beverage Packaging, North and Central America"); put("BALL", "0187", S, "Segment Results", "Beverage Packaging, EMEA")
put("BALL", "0189 0190", S, "Segment Results", "Beverage Packaging, South America"); put("BALL", "0191", "CRITICAL ACCOUNTING POLICIES AND ESTIMATES")
put("BALL", "0199 0203", F, "Cash Flows and Capital Expenditures"); put("BALL", "0208 0213", F, "Debt Facilities and Refinancing")
# CVS: bold > bold italic > italic. "Results of Operations" is stacked on same-format headings, so its extent is unknown.
L = "Liquidity and Capital Resources"
put("CVS", "0609", "Overview of the Health Care Benefits Segment"); put("CVS", "0616", "Overview of the Corporate/Other Segment")
none("CVS", "0620 0626 0642 0644 0651 0686 0689")
put("CVS", "0708 0711", L, "Commentary - 2025 compared to 2024"); put("CVS", "0722", L, "Derivative Financial Instruments"); put("CVS", "0725", L, "Share Repurchase Programs")
put("CVS", "0769", "Critical Accounting Policies", "Recoverability of Long-Lived Assets", "Recoverability of Goodwill"); put("CVS", "0785", "Critical Accounting Policies", "New Accounting Pronouncements")
# FE: bold capitals > bold italic > italic. OUTLOOK is stacked on same-format headings: extent unknown.
G = "FIRSTENERGY'S CONSOLIDATED RESULTS OF OPERATIONS"
put("FE", "0319", "EXECUTIVE SUMMARY AND RECENT DEVELOPMENTS", "Recent Developments", "Finance"); put("FE", "0343 0364", G, "2025 Compared with 2024")
put("FE", "0410", G, "Integrated Segment — 2025 Compared with 2024", "Operating Expenses —"); put("FE", "0450", "REGULATORY ASSETS AND LIABILITIES")
put("FE", "0471", "CAPITAL RESOURCES AND LIQUIDITY"); put("FE", "0541", "CAPITAL RESOURCES AND LIQUIDITY", "Cash Flows From Financing Activities", "JCP&L Senior Notes and Registration Rights")
put("FE", "0546", "FIRSTENERGY - GUARANTEES AND OTHER ASSURANCES", "Collateral and Contingent-Related Features"); put("FE", "0547", "JCP&L - GUARANTEES AND OTHER ASSURANCES")
none("FE", "0591 0613 0629 0677 0678"); put("FE", "0682", "CRITICAL ACCOUNTING POLICIES AND ESTIMATES")
# FFIV: one bold level
put("FFIV", "0379", "Overview"); put("FFIV", "0390 0391", "Critical Accounting Estimates"); put("FFIV", "0395 0396 0401 0402 0409", "Results of Operations")
put("FFIV", "0413 0415 0416 0418 0419", L); put("FFIV", "0420 0421", "Obligations and Commitments")
# HRL: everything after the stacked "Results of Operations" up to LIQUIDITY has an unknown ancestor; below it 12pt > 11pt > 9pt
none("HRL", "0159 0162 0164 0199 0224 0234 0238 0241 0243 0246"); Q = "LIQUIDITY AND CAPITAL RESOURCES"
put("HRL", "0255", Q, "Cash Flow Highlights", "Cash Provided by (Used in) Operating Activities"); put("HRL", "0257 0260", Q, "Cash Flow Highlights", "Cash Provided by (Used in) Investing Activities")
put("HRL", "0267", Q, "Sources and Uses of Cash", "Debt"); put("HRL", "0296", "CRITICAL ACCOUNTING ESTIMATES", "Pension and Other Postretirement Benefits")
# LUV: capitals, bold and bold italic are not used consistently; only the first section is settled
put("LUV", "0416", "YEAR IN REVIEW"); none("LUV", "0430 0431 0441 0442 0455 0456 0460 0463 0466 0476 0497 0499 0514 0521")
# NFLX: bold > bold italic > italic
O = "Results of Operations"
put("NFLX", "0195"); put("NFLX", "0201", O); put("NFLX", "0203", O, "Revenues"); put("NFLX", "0207", O, "Non-GAAP Constant Currency Information"); put("NFLX", "0211", O, "Cost of Revenues")
put("NFLX", "0213", O, "Sales and Marketing"); put("NFLX", "0221", O, "Interest and Other Income (Expense)"); put("NFLX", "0224", O, "Provision for Income Taxes"); put("NFLX", "0226", L)
put("NFLX", "0227", L, "Uses of Cash"); put("NFLX", "0236", L, "Material Cash Requirements"); put("NFLX", "0241 0242", L, "Other Planned Uses of Cash and Debt Capital"); put("NFLX", "0245", L, "Cash Flows")
put("NFLX", "0251", "Critical Accounting Estimates", "Content")
# TJX: bold capitals > bold italic > italic 11pt > italic 10pt
put("TJX", "0191", R); put("TJX", "0203", R, "Recent Events and Trends", "Global Economic Conditions and Tariffs")
put("TJX", "0205", R, "Recent Events and Trends", "Litigation Settlement Related to Credit Card Interchange Fees and Related Expenses"); put("TJX", "0210 0211 0212", R, "Net Sales", "Definition of Comparable Sales")
put("TJX", "0219", R, "Impact of Foreign Currency Exchange Rates", "Translation Foreign Exchange"); put("TJX", "0223", R, "Cost of Sales, Including Buying and Occupancy Costs"); put("TJX", "0225", R, "Selling, General and Administrative Expenses")
put("TJX", "0230", R, "Provision for Income Taxes"); put("TJX", "0247", "FOREIGN SEGMENTS", "TJX Canada", "Segment Profit Margin"); put("TJX", "0251", "FOREIGN SEGMENTS", "TJX International", "Segment Profit Margin")
A = "ANALYSIS OF FINANCIAL CONDITION"
put("TJX", "0259", A, L, "Investing Activities"); put("TJX", "0261", A, L, "Financing Activities", "Equity"); put("TJX", "0273", "CRITICAL ACCOUNTING ESTIMATES", "Loss Contingencies")
# WMB: bold > bold italic > italic > underlined
put("WMB", "0481", "Recent Developments", "Investments in Louisiana LNG and Driftwood Pipeline Projects"); put("WMB", "0505", "Company Outlook"); put("WMB", "0521", "Company Outlook", "Expansion Projects", "Transmission, Power & Gulf", "Wild Trail")
put("WMB", "0540", O, "Williams’ Consolidated Overview", "2025 vs. 2024"); put("WMB", "0587 0591 0600", O, "Period-Over-Period Operating Results – Williams’ Segments", "2025 vs. 2024"); put("WMB", "0628 0633", O, "Northeast G&P", "2024 vs. 2023")
put("WMB", "0644", O, "West", "2025 vs. 2024"); put("WMB", "0647", O, "West", "2024 vs. 2023"); put("WMB", "0675", O, "Other", "2025 vs. 2024"); put("WMB", "0678", O, "Other", "2024 vs. 2023")
put("WMB", "0710", O, "NWP - Results of Operations", "2025 vs. 2024"); put("WMB", "0719", "Management’s Discussion and Analysis of Financial Condition and Liquidity", "Liquidity")
here = Path(__file__).resolve().parent
import re
for t in T:
    want = set(re.findall(r">>> (p\d{4})", (here / f"outline-{t}.txt").read_text(encoding="utf-8")))
    assert want == set(T[t]), (t, want ^ set(T[t]))
(here / "sealed-paths.json").write_text(json.dumps({"annotator": "Claude, from formatting only, before running the candidate", "paths": T}, indent=1, ensure_ascii=False), encoding="utf-8")
print({t: (len(v), sum(x is None for x in v.values())) for t, v in T.items()})
