import copy
import json
from pathlib import Path

import pytest

from financial_analysis_agent.ingestion import FinancialFact
from financial_analysis_agent.tools.debt_screening import screen_debt_coverage
from financial_analysis_agent.tools.profitability_screening import screen_profitability
from financial_analysis_agent.tools.working_capital_screening import screen_working_capital
from financial_analysis_agent.agent.experiments.s3_question_selection import build_s3_question_selection

ROOT = Path.home() / 'Desktop' / 'financial-analysis-agent'


@pytest.fixture
def bank():
    return json.loads((ROOT/'docs/S3-simplified-mvp/question-bank-s3-draft.json').read_text(encoding='utf-8'))


def fact(year, name, value):
    return FinancialFact(company='Example',ticker='TEST',cik='0000000001',fiscal_year=year,
        period_start=None if name in {'inventory','accounts_receivable'} else f'{year}-01-01',
        period_end=f'{year}-12-31',name=name,concept=name,value=value,unit='USD',
        accession=f'synthetic-{year}',filed=f'{year+1}-02-01',source_url='https://example.com/synthetic')


def signals(op=40,net=30):
    facts=[fact(y,n,v) for y,n,v in [(2024,'revenue',100),(2025,'revenue',110),
        (2024,'operating_income',50),(2025,'operating_income',op),
        (2024,'net_income',30),(2025,'net_income',net),(2025,'interest_expense',20),
        (2024,'inventory',100),(2025,'inventory',130),
        (2024,'accounts_receivable',100),(2025,'accounts_receivable',140)]]
    p=screen_profitability(facts,'TEST',2024,2025)
    d=screen_debt_coverage(facts,'TEST',2024,2025)
    w=screen_working_capital(facts,'TEST',2024,2025)
    return {x['name']:x for x in p+d+w}


def report(rows):
    return {'ticker':'TEST','previous_year':2024,'current_year':2025,'signals':rows}


def test_integration_and_input_isolation(bank):
    s=signals();r=report([s['receivables_outgrow_revenue'],s['inventory_outgrows_revenue'],
        s['revenue_profit_divergence'],s['low_interest_coverage']]); original=copy.deepcopy((r,bank))
    out=build_s3_question_selection(r,bank)
    questions={x['question_id']:x for x in out['questions']}
    assert set(questions)=={'Q_AR_001','Q_INV_001','Q_REV_001','Q_OPI_001'}
    assert set(questions['Q_REV_001']['signal_ids'])=={'receivables_outgrow_revenue','inventory_outgrows_revenue','revenue_profit_divergence'}
    assert out['financial_observations'][0]['interest_coverage_ratio']==2.0
    assert len(out['financial_observations'][0]['sources'])==2
    assert (r,bank)==original
    assert not out['unavailable_signals']


@pytest.mark.parametrize(('op','net','expected'),[(40,30,{'Q_OPI_001'}),(50,20,{'Q_NET_001'}),(40,20,{'Q_OPI_001','Q_NET_001'})])
def test_profit_selection(bank,op,net,expected):
    s=signals(op,net);out=build_s3_question_selection(report([s['revenue_profit_divergence']]),bank)
    assert {x['question_id'] for x in out['questions']} == expected | {'Q_REV_001'}


def test_unavailable_is_recorded_without_selecting_questions(bank):
    s=signals(); row=copy.deepcopy(s['receivables_outgrow_revenue']); row['status']='unavailable';row['missing']=['2025:accounts_receivable']
    out=build_s3_question_selection(report([row]),bank)
    assert out['questions']==[]
    assert out['unavailable_signals']==[{'signal_id':'receivables_outgrow_revenue','missing':['2025:accounts_receivable']}]


def test_rejects_unreviewed_duplicate_and_scope_mismatch(bank):
    s=signals();row=s['inventory_outgrows_revenue']
    with pytest.raises(ValueError,match='Duplicate'):build_s3_question_selection(report([row,row]),bank)
    draft=copy.deepcopy(bank);draft['signals'][row['name']]['review_status']='draft_pending_review'
    with pytest.raises(ValueError,match='not confirmed'):build_s3_question_selection(report([row]),draft)
    wrong=copy.deepcopy(row);wrong['sources'][0]['ticker']='OTHER'
    with pytest.raises(ValueError,match='scope'):build_s3_question_selection(report([wrong]),bank)


def test_rejects_missing_or_duplicate_special_fact(bank):
    s=signals();row=copy.deepcopy(s['revenue_profit_divergence'])
    row['sources']=[x for x in row['sources'] if not (x['name']=='net_income' and x['fiscal_year']==2025)]
    with pytest.raises(ValueError,match='Expected one source'):build_s3_question_selection(report([row]),bank)
