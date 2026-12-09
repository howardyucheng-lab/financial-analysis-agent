import pytest
from round_budget import round_ledger,ROUND_CAP
from s3_acceptance_budget import BudgetStop

def test_inflight_and_unknown_reserve_never_release(tmp_path):
 gate,info=round_ledger(tmp_path/'ledger.sqlite')
 gate.reserve('test','gpt-6.2-sol',ROUND_CAP-1)
 with pytest.raises(BudgetStop):gate.reserve('test','gpt-6.2-sol',2)

def test_shared_limit_takes_priority(tmp_path):
 from s3_acceptance_budget import Ledger,LIMIT
 p=tmp_path/'ledger.sqlite';old=Ledger(p);old.reserve('old','gpt-6.2-sol',LIMIT-5)
 gate,_=round_ledger(p)
 with pytest.raises(BudgetStop):gate.reserve('new','gpt-6.2-sol',6)
