import pytest
from holdout_budget import load_or_create_session,bounded_ledger,ROUND_CAP
from s3_acceptance_budget import BudgetStop

def test_cap_persists_and_counts_reservations(tmp_path):
 p=tmp_path/'ledger.sqlite';s=tmp_path/'session.json'
 one=load_or_create_session(s,p);gate=bounded_ledger(p,one)
 gate.reserve('first','gpt-6.2-sol',ROUND_CAP-1)
 two=load_or_create_session(s,p);assert two==one
 with pytest.raises(BudgetStop):bounded_ledger(p,two).reserve('second','gpt-6.2-sol',2)

def test_other_ledger_rejected(tmp_path):
 state=load_or_create_session(tmp_path/'s.json',tmp_path/'one.sqlite')
 with pytest.raises(ValueError):bounded_ledger(tmp_path/'two.sqlite',state)
