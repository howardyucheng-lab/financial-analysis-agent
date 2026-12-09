"""Original-statement regression: broad net interest is not standalone expense."""
import importlib.util,json,sys
from pathlib import Path
from zipfile import ZipFile
import pytest

ROOT=Path.home()/'Desktop/financial-analysis-agent'
sys.path.insert(0,str(ROOT/'scripts'))
from s3_reconciliation import standalone_interest_label,validate_facts
from s3_concept_discovery import process
from s3_r1_mapping import build
from s3_delivery_report import generate
from financial_analysis_agent.ingestion import FinancialFact
from financial_analysis_agent.tools.signal_details import screen_with_details

@pytest.mark.parametrize(('label','expected'),[
 ('Interest expense',True),
 ('Interest expense, net of portion capitalized',True),
 ('Net interest expense and other',False),
 ('Interest expense, net of interest income',False),
 ('Interest expense excluding Financial Products',False),
 ('',False),
])
def test_label_scope_conservatively(label,expected):
    assert standalone_interest_label(label) is expected

@pytest.fixture(scope='module')
def pep():
    folder=ROOT/'docs/S3-simplified-mvp/experiments/mvp-cross-company-holdout-preflight'
    snapshot=folder/'holdout-source-cache.zip'
    if not snapshot.exists():pytest.skip('PEP source snapshot not available')
    with ZipFile(snapshot) as z:
        html=z.read('PEP.html'); companyfacts=json.loads(z.read('PEP.json'))
    data=json.loads((folder/'results/PEP-offline.json').read_text(encoding='utf8'))
    facts=[FinancialFact(**r) for r in data['selected_facts']]
    path=ROOT/'docs/S3-simplified-mvp/experiments/stage7-costco-holdout/prototype.py'
    spec=importlib.util.spec_from_file_location('interest_scope_structured',path)
    structured=importlib.util.module_from_spec(spec);spec.loader.exec_module(structured)
    return html,companyfacts,facts,structured,data['filing']['source_url']

def test_pep_rejected_without_disrupting_other_facts(pep):
    html,_,facts,structured,url=pep
    verified,rejected=validate_facts(html,77476,facts,structured,url)
    assert not [f for f in verified if f.name=='interest_expense']
    interest=[x for x in rejected if x['name']=='interest_expense']
    assert len(interest)==2
    assert all(x['category']=='accounting_scope_mismatch' for x in interest)
    assert {r['label'] for x in interest for r in x['source_rows']}=={'Net interest expense and other'}
    assert all(r['source_url'].startswith(url+'#') for x in interest for r in x['source_rows'])
    assert len([f for f in verified if f.name=='revenue'])==2
    report=screen_with_details(verified,'PEP',2024,2025)
    statuses={r['name']:r['status'] for r in report['signals']}
    assert statuses['low_interest_coverage']=='unavailable'
    assert statuses['interest_coverage_deterioration']=='unavailable'
    assert statuses['revenue_profit_divergence']=='triggered'
    assert build('Q_INT_001',[f.__dict__ for f in verified],['2024-12-28','2025-12-27'])['status']!='verified'

def test_scope_reason_survives_concept_discovery(pep):
    html,companyfacts,facts,structured,url=pep
    interest=[f for f in facts if f.name=='interest_expense']
    verified,diagnostics,_=process(html,77476,interest,structured,url,companyfacts,[])
    assert not verified
    issues=[x for x in diagnostics if x['category']=='accounting_scope_mismatch']
    assert len(issues)==2
    assert all(x['source_rows'][0]['label']=='Net interest expense and other' for x in issues)

def test_scope_diagnostic_is_visible_in_report(tmp_path):
    files={
        'settings.json':{'ticker':'EXAMPLE'},
        'structured.json':{'filing':{'accession':'acc','source_url':'https://example.test/filing','filing_date':'2026-01-01'}},
        'fiscal-metadata.json':{'prior':{'period_end':'2024-12-31','fiscal_year':2024,'status':'verified'},
                                'target':{'period_end':'2025-12-31','fiscal_year':2025,'status':'verified'}},
        'selection.json':{'questions':[]},
        'screening.json':{'screening':{'signals':[]},'original_mismatches':[{'name':'interest_expense',
            'period_end':'2025-12-31','category':'accounting_scope_mismatch','reason':'review required',
            'source_rows':[{'label':'Net interest expense and other','source_url':'https://example.test/filing#x'}]}]},
    }
    for name,value in files.items():(tmp_path/name).write_text(json.dumps(value),encoding='utf8')
    generate(tmp_path)
    report=(tmp_path/'report.md').read_text(encoding='utf8')
    assert 'accounting_scope_mismatch' in report
    assert 'Net interest expense and other' in report
    assert 'https://example.test/filing#x' in report
