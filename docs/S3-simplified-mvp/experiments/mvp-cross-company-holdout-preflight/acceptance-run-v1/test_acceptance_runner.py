from types import SimpleNamespace
from acceptance_runner import screen_with_suspension

def test_only_pep_interest_removed_from_screen():
 def original(facts,ticker,prior,current):return [f.name for f in facts]
 facts=[SimpleNamespace(name='interest_expense'),SimpleNamespace(name='net_income')]
 assert screen_with_suspension(original,facts,'PEP',2024,2025)==['net_income']
 assert screen_with_suspension(original,facts,'JNJ',2024,2025)==['interest_expense','net_income']
