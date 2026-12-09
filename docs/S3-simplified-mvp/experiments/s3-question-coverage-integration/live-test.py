"""Verify live KO reconciliation, states and archived signal facts."""
import json,sys
from decimal import Decimal
from pathlib import Path
p=Path(sys.argv[1]); read=lambda name:json.loads((p/name).read_text(encoding="utf8"))
s=read("screening.json");q=read("Q_OCF_003.json");m=read("fiscal-metadata.json")
assert s["screening"]["counts"]=={"triggered":1,"not_triggered":9,"unavailable":3}
assert [q["question_id"] for q in s["selection"]["questions"]]==["Q_OCF_003"]
assert [r["llm_evaluation"]["status"] for r in q["registry"]["requirements"]]==["supported","supported"]
assert q["information_gaps"]==q["registry"]["unconfirmed"]==[]
assert q["reconciliation"]["rows"][0]["concept"]=="us-gaap:ProfitLoss"
assert q["reconciliation"]["rows"][0]["value"]=="13137000000"
assert sum(Decimal(r["value"]) for r in q["reconciliation"]["rows"][:-1])==Decimal("7408000000")
assert q["reconciliation"]["rows"][-1]["value"]=="7408000000"
assert len(q["financial_metrics"])==11 and all(x["source_urls"] for x in q["financial_metrics"])
assert all(m[k]["status"]=="verified" for k in ("target","prior"))
assert len(s["original_mismatches"])==2
assert all(x["name"]=="interest_expense" for x in s["original_mismatches"])
assert q["claims"]==[]
assert "Net income" not in q["reconciliation"]["rows"][0]["label"] or q["reconciliation"]["rows"][0]["concept"]=="us-gaap:ProfitLoss"
print("Live KO reconciliation, 16 matched facts, 2 conservative exclusions, FY and full registry: passed")
