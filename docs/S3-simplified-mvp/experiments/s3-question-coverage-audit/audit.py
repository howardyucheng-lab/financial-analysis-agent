import json
from pathlib import Path
root=Path.home()/"Desktop/financial-analysis-agent"
bank=json.loads((root/"docs/S3-simplified-mvp/question-bank-s3-draft.json").read_text(encoding="utf8"))
scope={
"Q_REV_001":("revenue","two annual revenues; revenue YoY","consolidated revenue drivers and offsets",True),
"Q_INV_001":("inventory","two ending balances; inventory YoY","ending inventory balance movement",True),
"Q_AR_001":("accounts_receivable","two ending receivables balances; change","receivables balance movement",False),
"Q_OCF_001":("operating_cash_flow","two annual OCF values; OCF YoY","OCF movement drivers and offsets",True),
"Q_OCF_003":("net_income, operating_cash_flow, reconciliation items","annual net income and OCF; cash flow statement reconciliation rows","reconciliation between net income and OCF",False),
"Q_OPM_001":("operating_income, revenue","two annual values; operating margin and percentage-point change","consolidated operating margin drivers",True),
"Q_OPI_001":("operating_income","two annual operating income values and change","consolidated operating income drivers",False),
"Q_NPM_001":("net_income, revenue","two annual values; net margin and percentage-point change","net margin or compatible inputs",False),
"Q_NET_001":("net_income","two annual net income values and change","consolidated net income drivers",False),
"Q_CA_001":("current_assets components","current asset components, total and reporting date","consolidated balance sheet and date",True),
"Q_CA_002":("current_assets","two total current asset balances and change","current asset movement",False),
"Q_CL_001":("current_liabilities components","current liability components, total and reporting date","consolidated balance sheet and date",True),
"Q_CL_002":("current_liabilities","two total current liability balances and change","current liability movement",False),
"Q_INT_001":("interest_expense","two annual interest expense values and change","interest expense drivers",False),
"Q_DEBT_001":("current_long_term_debt, noncurrent_long_term_debt","two total long-term debt carrying balances; issuance, repayment and reconciliation","long-term debt movements and reconciliation",False),
}
for q in ("Q_INV_002","Q_OCF_002"):
 assert not any(q in s.get("direct_questions",[]) for s in bank["signals"].values())
rows=[]
for q,(facts,calc,r2,mapped) in scope.items():
 signals=[s for s,v in bank["signals"].items() if q in v.get("direct_questions",[])]
 if q in ("Q_OPI_001","Q_NET_001"):
  signals.append("revenue_profit_divergence (conditional)")
 assert signals
 b=bank["questions"][q]
 rows.append({"question_id":q,"signals":signals,"question":b["question"],"r1_accounts":facts,"calculation":calc,
              "r2_target":r2,"bank_requirements":b.get("required_evidence"),
              "mapping":"existing Stage 6C structured adapter" if mapped else "not implemented for this question",
              "execution":"partially_implemented","execution_reason":"mapped R1 and R2 path, semantic and missing-data limitations remain" if mapped else "generic retrieval can run; R1 mapping incomplete and evidence awaiting review",
              "fixed_mode":mapped,"formal_complete":False})
out={"classification_rule":"fully implemented requires mapped financial inputs, all fixed requirements, usable output and validation; partial denotes a functioning path with missing requirements, verification or scope; not implemented means no usable path",
     "counts":{"triggerable_questions":len(rows),"partially_implemented":len(rows),"fully_implemented":0,"not_implemented":0,
               "financial_mapping_available":sum(x[-1] for x in scope.values())},
     "questions":rows,"not_triggered_by_confirmed_signal_map":["Q_INV_002","Q_OCF_002"],
     "special_signal":"low_interest_coverage yields financial observation and no question",
     "coca_cola":{"accession":"0001628280-26-010047","question":"Q_OCF_003",
      "cash_flow_statement":{"consolidated_income":{"concept":"us-gaap:ProfitLoss","value_usd":13137000000,"anchor":"f-284"},
                             "screening_net_income":{"concept":"us-gaap:NetIncomeLoss","value_usd":13107000000,"anchor":"f-164","scope":"attributable to Coca-Cola shareowners"},
                             "ocf":{"concept":"us-gaap:NetCashProvidedByUsedInOperatingActivities","value_usd":7408000000}},
      "debt":{"configured":["us-gaap:LongTermDebtCurrent","us-gaap:LongTermDebtNoncurrent"],
              "observed":[{"concept":"us-gaap:LongTermDebtAndCapitalLeaseObligationsCurrent","label":"Current maturities of long-term debt","2025":1822000000,"2024":648000000,"anchor":"f-244"},
                          {"concept":"us-gaap:LongTermDebtAndCapitalLeaseObligations","label":"Long-term debt","2025":42119000000,"2024":42375000000,"anchor":"f-252"}],
              "mapping_status":"missing configured concepts; alternative concepts observed but not validated as generally interchangeable"}}}
Path(__file__).with_name("coverage.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf8")
print(json.dumps(out["counts"]))
