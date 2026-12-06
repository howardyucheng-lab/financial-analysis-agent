# Graph Report - tools  (2026-11-19)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 164 nodes · 337 edges · 9 communities (8 shown, 1 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 23 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- signals.py
- signal_details.py
- source_record
- metrics.py
- base.py
- screen_debt_coverage
- screen_financial_facts
- screen_liquidity

## God Nodes (most connected - your core abstractions)
1. `source_record()` - 18 edges
2. `screen_cash_flow()` - 15 edges
3. `screen_profitability()` - 15 edges
4. `screen_debt_coverage()` - 15 edges
5. `other_signal_details()` - 13 edges
6. `screen_financial_facts()` - 13 edges
7. `screen_liquidity()` - 12 edges
8. `cash_flow_signal_details()` - 10 edges
9. `calculate_cash_conversion()` - 10 edges
10. `screen_working_capital()` - 10 edges

## Surprising Connections (you probably didn't know these)
- `screen_cash_flow()` --indirect_call--> `income_cash_flow_divergence()`  [INFERRED]
  cash_flow_screening.py → signals.py
- `screen_working_capital()` --indirect_call--> `inventory_outgrows_revenue()`  [INFERRED]
  working_capital_screening.py → signals.py
- `screen_liquidity()` --indirect_call--> `low_current_ratio()`  [INFERRED]
  liquidity_screening.py → signals.py
- `screen_debt_coverage()` --indirect_call--> `low_interest_coverage()`  [INFERRED]
  debt_screening.py → signals.py
- `screen_profitability()` --indirect_call--> `net_margin_deterioration()`  [INFERRED]
  profitability_screening.py → signals.py

## Import Cycles
- None detected.

## Communities (9 total, 1 thin omitted)

### Community 0 - "signals.py"
Cohesion: 0.12
Nodes (11): cash_conversion_deterioration(), income_cash_flow_divergence(), inventory_outgrows_revenue(), low_current_ratio(), low_interest_coverage(), net_margin_deterioration(), operating_margin_deterioration(), receivables_outgrow_revenue() (+3 more)

### Community 1 - "signal_details.py"
Cohesion: 0.11
Nodes (7): attach_details(), calculate_cash_flow_to_debt(), other_signal_details(), debt_ratio(), ratio(), value(), screen_with_details()

### Community 2 - "source_record"
Cohesion: 0.10
Nodes (10): cash_flow_signal_details(), ratio(), screen_cash_flow(), build(), ratio_change(), calculate_cash_conversion(), find_fact(), source_record() (+2 more)

### Community 3 - "metrics.py"
Cohesion: 0.11
Nodes (9): calculate_earnings_cash_gap(), calculate_inventory_to_revenue(), calculate_net_margin(), calculate_operating_margin(), calculate_receivables_to_revenue(), screen_profitability(), build(), get() (+1 more)

### Community 4 - "base.py"
Cohesion: 0.15
Nodes (3): AnalysisTool, PendingAnalysisTool, calculate_revenue_growth()

### Community 6 - "screen_debt_coverage"
Cohesion: 0.19
Nodes (7): screen_debt_coverage(), build(), debt_change(), interest_change(), calculate_interest_coverage(), cash_flow_debt_deterioration(), interest_coverage_deterioration()

### Community 7 - "screen_financial_facts"
Cohesion: 0.21
Nodes (3): screen_financial_facts(), run_screening_tool(), screening_status()

### Community 8 - "screen_liquidity"
Cohesion: 0.24
Nodes (5): screen_liquidity(), build(), deterioration(), calculate_current_ratio(), current_ratio_deterioration()

## Knowledge Gaps
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `screen_financial_facts()` connect `screen_financial_facts` to `signal_details.py`, `source_record`, `metrics.py`, `screening.py`, `screen_debt_coverage`, `screen_liquidity`?**
  _High betweenness centrality (0.125) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `screen_cash_flow()` (e.g. with `ratio_change()` and `income_cash_flow_divergence()`) actually correct?**
  _`screen_cash_flow()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `signals.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1168091168091168 - nodes in this community are weakly interconnected._
- **Why does `source_record()` connect `source_record` to `signals.py`, `metrics.py`, `screening.py`, `screen_debt_coverage`, `screen_liquidity`?**
  _High betweenness centrality (0.097) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `screen_profitability()` (e.g. with `calculate_net_margin()` and `calculate_operating_margin()`) actually correct?**
  _`screen_profitability()` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Should `signal_details.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11231884057971014 - nodes in this community are weakly interconnected._
- **Why does `other_signal_details()` connect `signal_details.py` to `screen_liquidity`, `screen_debt_coverage`?**
  _High betweenness centrality (0.083) - this node is a cross-community bridge._