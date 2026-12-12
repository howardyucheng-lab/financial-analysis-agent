"""Fourteen held-out cases written after the freeze. Companies are fictional. No expected answer is recorded.

(question, heading, lead-in, previous paragraph, passage, declared segments, glossary definitions)
"""
AUTHORED = [
    ("Q_REV_001", "Item 7. MD&A > Overview", "", "We report two segments.",
     "Harbor Services revenue increased 12% because of new long-term towage contracts.",
     ["Harbor Services", "Dredging"], {}),
    ("Q_REV_001", "Item 7. MD&A > Harbor Services", "", "",
     "Company-wide revenue declined 4%, mainly because we exited the offshore charter business during the year.",
     ["Harbor Services", "Dredging"], {}),
    ("Q_OPI_001", "Item 7. MD&A > Results of Operations", "",
     "Operating income was $940 million compared with $812 million.",
     "The $128 million improvement mainly reflected lower fuel costs and, to a lesser extent, higher cargo yields.",
     [], {}),
    ("Q_OPI_001", "Item 7. MD&A > Results of Operations", "",
     "Operating income was $940 million compared with $812 million.",
     "Fuel prices fell during the year, we retired eleven aircraft, and cargo demand was strong.", [], {}),
    ("Q_NET_001", "Item 7. MD&A > Results of Operations", "", "",
     "Net earnings attributable to Larkspur increased $210 million, driven by higher operating income and a lower "
     "effective tax rate.", [], {}),
    ("Q_NET_001", "Item 7. MD&A > Results of Operations", "", "",
     "Net income including noncontrolling interests rose 18%, reflecting stronger results at our partially owned "
     "terminals.", [], {}),
    ("Q_NET_001", "Item 7. MD&A > Summary", "", "",
     "Interest expense fell $96 million because we repaid our term loan, which lifted net income for the year.",
     [], {}),
    ("Q_OCF_001", "Item 7. MD&A > Liquidity and Capital Resources", "", "",
     "Cash from operations was $2.3 billion in 2025 and $1.9 billion in 2024.", [], {}),
    ("Q_OCF_001", "Item 7. MD&A > Liquidity and Capital Resources > Cash Flows", "", "",
     "Operating cash flow decreased in the prior year primarily due to a one-time pension contribution made in 2023.",
     [], {}),
    ("Q_OCF_001", "Item 7. MD&A > Liquidity and Capital Resources", "", "",
     "Operating cash flow of the Utility Group increased, reflecting recovery of deferred fuel balances.",
     [], {"Utility Group": "Northgate Holdings and its subsidiaries, excluding Northgate Capital."}),
    ("Q_REV_001", "Item 7. MD&A > Results of Operations",
     "Consolidated revenue increased 7% compared with 2024 due to the following:", "",
     "Higher subscription pricing, which added $310 million, partially offset by customer losses in Europe.",
     ["Enterprise", "Consumer"], {}),
    ("Q_REV_001", "Item 7. MD&A > Results of Operations",
     "Gross margin improved 140 basis points due to the following:", "",
     "Higher subscription pricing and a richer product mix.", [], {}),
    ("Q_OPM_001", "Item 7. MD&A > Executive Summary", "", "",
     "Our operating margin expanded to 14.2% from 12.9%, as labor productivity gains more than covered wage "
     "inflation.", [], {}),
    ("Q_OPM_001", "Item 7. MD&A > Executive Summary", "", "",
     "Adjusted operating margin expanded 90 basis points, primarily from productivity gains.", [], {}),
]
