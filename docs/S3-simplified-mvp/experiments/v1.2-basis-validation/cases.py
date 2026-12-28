"""The 29 questions and 76 passages of the validation: 66 of the first list and the 10 of ADDED (candidates for a figure without a reason, a definition, a general statement, or an effect without a clear comparison). All passages come from the PRIOR-year annual reports that earlier runs saved next to the
current one; no model was ever given their text, nor the same wording with other figures
(checked by `run_validation.py check`; eight passages failed this check on 2026-12-28 and were replaced or left out). No download. Figures: SEC company facts saved with the runs, million USD."""
B = "v1.1-baseline/live-"; F = "bc61-final-e2e/live-"
FILINGS = {  # ticker: (folder with the saved file, registrant, fiscal year, (fiscal year end, prior year end))
    "KO": ("ko-e2e-retrieval-evaluation/live-01", "Coca-Cola", 2024, ("2024-12-31", "2023-12-31")), "CF": (B + "CF", "CF Industries", 2024, ("2024-12-31", "2023-12-31")), "MDLZ": ("b1-mdlz-revenue-e2e/live-MDLZ", "Mondelez", 2024, ("2024-12-31", "2023-12-31")),
    "NOC": (B + "NOC", "Northrop Grumman", 2024, ("2024-12-31", "2023-12-31")), "ORCL": (F + "ORCL", "Oracle", 2024, ("2024-05-31", "2023-05-31")), "PEP": ("pep-one-click-candidate-acceptance/live-01", "PepsiCo", 2024, ("2024-12-28", "2023-12-30")),
    "SBUX": ("demo-sbux/live-SBUX", "Starbucks", 2024, ("2024-09-29", "2023-10-01")), "SHW": (F + "SHW", "Sherwin-Williams", 2024, ("2024-12-31", "2023-12-31")), "UNP": (F + "UNP", "Union Pacific", 2024, ("2024-12-31", "2023-12-31")),
    "WST": (B + "WST", "West Pharmaceutical", 2024, ("2024-12-31", "2023-12-31")), "RCL": (B + "RCL", "Royal Caribbean", 2024, ("2024-12-31", "2023-12-31")), "DVN": (B + "DVN", "Devon Energy", 2024, ("2024-12-31", "2023-12-31"))}
# fiscal-metadata.json of this run names no prior filing; the address follows from the accession number in the saved SEC facts and the file name inside the report
SOURCE = {"NOC": "https://www.sec.gov/Archives/edgar/data/1133421/000113342125000006/noc-20241231.htm"}
DESIGN = {"CF", "DVN", "MDLZ", "PEP", "SBUX", "SHW", "UNP"}  # other passages of these companies (another year) were used while the rule was designed
CASES = {  # name: (question, passages to judge, figures of the asked measure as shown to the person who judges)
    "KO-operating-income": ("Q_OPI_001", (451, 453, 463, 464, 465, 466), "11,311 → 9,992（−1,319，−11.7%）"), "KO-operating-margin": ("Q_OPM_001", (461, 463, 464, 465), "24.7% → 21.2%（Python 計算：營業利益 ÷ 營收）"), "KO-cash-flow": ("Q_OCF_001", (498,), "11,599 → 6,805（−4,794，−41.3%）"),
    "CF-net-income": ("Q_NET_001", (343, 344, 345, 397, 399), "歸屬母公司 1,525 → 1,218（−307，−20.1%）；含非控制權益 1,838 → 1,477"), "CF-revenue": ("Q_REV_001", (372, 373, 374, 408), "6,631 → 5,936（−695，−10.5%）"), "CF-interest": ("Q_INT_001", (390, 392), "150 → 121（−29，−19.3%）"),
    "MDLZ-operating-income": ("Q_OPI_001", (341, 342, 343, 389), "5,502 → 6,345（+843，+15.3%）"), "MDLZ-cash-flow": ("Q_OCF_001", (411,), "4,714 → 4,910（+196，+4.2%）"),
    "NOC-operating-income": ("Q_OPI_001", (322, 343, 347), "2,537 → 4,370（+1,833，+72.3%）"), "NOC-net-income": ("Q_NET_001", (331, 336), "2,056 → 4,174（+2,118，+103.0%）"), "NOC-cash-flow": ("Q_OCF_001", (381, 382, 385), "3,875 → 4,388（+513，+13.2%）"),
    "ORCL-cash-flow": ("Q_OCF_001", (422, 424, 425), "17,165 → 18,673（+1,508，+8.8%）"), "PEP-operating-income": ("Q_OPI_001", (285, 305, 316, 406), "11,986 → 12,887（+901，+7.5%）"), "PEP-revenue": ("Q_REV_001", (274,), "91,471 → 91,854（+383，+0.4%）"), "PEP-interest": ("Q_INT_001", (287,), "819 → 919（+100，+12.2%）"),
    "SBUX-revenue": ("Q_REV_001", (343, 356, 357, 358, 371), "35,975.6 → 36,176.2（+200.6，+0.6%）"), "SBUX-operating-income": ("Q_OPI_001", (350, 351, 370), "5,870.8 → 5,408.8（−462.0，−7.9%）"), "SBUX-operating-margin": ("Q_OPM_001", (350, 370), "16.3% → 15.0%"),
    "SHW-revenue": ("Q_REV_001", (249, 255, 260, 262, 263), "23,051.9 → 23,098.5（+46.6，+0.2%）"), "SHW-interest": ("Q_INT_001", (273,), "417.5 → 415.7（−1.8，−0.4%）"), "UNP-cash-flow": ("Q_OCF_001", (173, 225), "8,379 → 9,346（+967，+11.5%）"),
    "UNP-operating-income": ("Q_OPI_001", (172,), "9,082 → 9,713（+631，+6.9%）"),
    "WST-operating-income": ("Q_OPI_001", (230, 231), "676.0 → 569.9（−106.1，−15.7%）"), "WST-interest": ("Q_INT_001", (235,), "9.0 → 3.0（−6.0；損益表這一列的名稱是「Interest expense」，管理階層討論稱為「Interest expense, net」，已扣除資本化利息）"),
    "RCL-revenue": ("Q_REV_001", (407, 409, 412), "13,900 → 16,484（+2,584，+18.6%）"), "RCL-interest": ("Q_INT_001", (429, 468), "1,402 → 1,590（+188，+13.4%；財報這一列的名稱是「Interest expense, net of interest capitalized」）"),
    "WST-cash-flow": ("Q_OCF_001", (244, 245), "776.5 → 653.4（−123.1，−15.9%）"), "RCL-cash-flow": ("Q_OCF_001", (473,), "4,477 → 5,265（+788，+17.6%）"),
    "DVN-net-income": ("Q_NET_001", (266, 268), "歸屬母公司 3,747 → 2,891（−856，−22.8%）；含非控制權益 3,782 → 2,942")}
ADDED = {"SHW-revenue": (249, 255), "KO-operating-margin": (461,), "NOC-cash-flow": (382,), "PEP-operating-income": (406,), "RCL-revenue": (409,), "ORCL-cash-flow": (424,), "PEP-revenue": (274,), "RCL-interest": (429,), "UNP-operating-income": (172,)}
