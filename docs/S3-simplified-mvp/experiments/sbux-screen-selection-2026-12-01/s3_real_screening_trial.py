import json
from collections import Counter
from dataclasses import asdict, fields
from pathlib import Path

from financial_analysis_agent.ingestion import FinancialFact
from financial_analysis_agent.tools.screening import screen_financial_facts
from financial_analysis_agent.agent.experiments.s3_question_selection import build_s3_question_selection

ROOT = Path.home() / 'Desktop' / 'financial-analysis-agent'
OUTPUT = Path(__file__).resolve().parent / 's3_real_screening_trial_result.json'
if OUTPUT.exists(): raise FileExistsError('Do not overwrite an existing trial result.')
log_path = ROOT/'docs/S2-multi-stage-rag/starbucks-graph-bounded-run-2026-11-30.log'
log = log_path.read_text(encoding='utf-8')
marker = 'Traceable financial inputs:'
if marker not in log: raise ValueError('Saved financial context was not found.')
context, _ = json.JSONDecoder().raw_decode(log.split(marker,1)[1].lstrip())
field_names = {f.name for f in fields(FinancialFact)}
facts = [FinancialFact(**{key: row[key] for key in field_names}) for row in context['facts']]
if len(facts)!=22 or len({(f.fiscal_year,f.name) for f in facts})!=22:
    raise ValueError('Expected 22 unique, saved annual fact records.')
if any(f.ticker!='SBUX' or f.fiscal_year not in (2024,2025) or f.filed>'2025-11-14' for f in facts):
    raise ValueError('Saved data do not match the requested ticker, years or cutoff.')
bank_path=ROOT/'docs/S3-simplified-mvp/question-bank-s3-draft.json'
bank=json.loads(bank_path.read_text(encoding='utf-8'))
screen=screen_financial_facts(facts,'SBUX',2024,2025)
selection=build_s3_question_selection(screen,bank)
result={'purpose':'Offline replay of previously saved Starbucks financial facts; no SEC or model request.',
        'source_log':'docs/S2-multi-stage-rag/starbucks-graph-bounded-run-2026-11-30.log',
        'source_marker':marker,'question_bank_version':bank['version'],
        'facts':[asdict(f) for f in facts],'screening_report':screen,'s3_selection':selection,
        'limitations':['Saved fact provenance is preserved but not independently checked against SEC in this run.',
                       'Year selection follows the original importer policy, including calendar-year period ends and per-fact filing selection.',
                       'This is a single-case selection test; no retrieval, model answer or human sufficiency assessment was run.']}
OUTPUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Facts:',len(facts),'Accessions:',dict(Counter(f.accession for f in facts)))
print('Counts:',screen['counts'])
print('Triggered:',[x['name'] for x in screen['signals'] if x['status']=='triggered'])
print('Unavailable:',selection['unavailable_signals'])
print('Questions:',json.dumps([{'id':x['question_id'],'signals':x['signal_ids']} for x in selection['questions']]))
print('Financial observations:',json.dumps(selection['financial_observations'],ensure_ascii=False))
print('Result:',OUTPUT)
