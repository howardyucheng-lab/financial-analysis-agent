import json
from pathlib import Path

from financial_analysis_agent.ingestion import FinancialFact
from financial_analysis_agent.tools.screening import screen_financial_facts
from financial_analysis_agent.agent.experiments.s3_question_selection import build_s3_question_selection

ROOT=Path.home()/'Desktop'/'financial-analysis-agent'
HERE=Path(__file__).resolve().parent
out=HERE/'s3_real_missing_trial_result.json'
if out.exists():raise FileExistsError('Do not overwrite an existing trial result.')
baseline=json.loads((HERE/'s3_real_screening_trial_result.json').read_text(encoding='utf-8'))
facts=[FinancialFact(**row) for row in baseline['facts'] if not (row['fiscal_year']==2025 and row['name']=='inventory')]
assert len(facts)==21
bank=json.loads((ROOT/'docs/S3-simplified-mvp/question-bank-s3-draft.json').read_text(encoding='utf-8'))
screen=screen_financial_facts(facts,'SBUX',2024,2025)
selection=build_s3_question_selection(screen,bank)
gap=next(row for row in selection['unavailable_signals'] if row['signal_id']=='inventory_outgrows_revenue')
assert gap['missing']==['2025:inventory']
assert not any(row['question_id']=='Q_INV_001' for row in selection['questions'])
result={'purpose':'Synthetic missing-data variation of the saved real Starbucks facts, not an actual SEC omission.',
        'removed_fact':'2025:inventory','screening_report':screen,'s3_selection':selection}
out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Synthetic gap:',json.dumps(gap))
print('Counts:',screen['counts'])
print('Q_INV_001 selected:',any(row['question_id']=='Q_INV_001' for row in selection['questions']))
print('Result:',out)
