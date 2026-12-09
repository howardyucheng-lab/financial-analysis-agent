import json,sys
from pathlib import Path
ROOT=Path.home()/'Desktop/financial-analysis-agent'
sys.path.insert(0,str(ROOT/'scripts'))
import s3_scope
import run_s3_mvp

OFF=ROOT/'docs/S3-simplified-mvp/experiments/bc44-cat-scope-diagnosis/scope-offline.json'
APPLE=ROOT/'docs/S3-simplified-mvp/experiments/stage6c-evidence-scope/comparison.json'
def saved():return json.loads(OFF.read_text(encoding='utf8'))

def test_cat_scope_and_final_payload():
 x=saved()['cat']; definitions=s3_scope.filing_scope_definitions(Path('s3-formal-run/cat-fixed-recheck/CAT.html').read_bytes())
 for a in x['scope_authorization']:
  if not a['id'].endswith(('p0342','p0323')):continue
  source=next(c for c in x['candidates'] if c['id']==a['id'])
  role,_=s3_scope.authorization_role(source,{'quote':a['quote'],'support':'direct'},'consolidated',definitions)
  assert role==(None if a['id'].endswith('p0342') else 'direct')
 assert 'p0342' not in json.dumps(x['final_input'])
 assert 'p0323' in json.dumps(x['final_input'])

def test_unknown_scope_not_direct_and_explicit_contribution_partial():
 source={'section_path':['Unidentified business']};link={'quote':'Operating cash flow increased.','support':'direct'}
 assert s3_scope.authorization_role(source,link,'consolidated',{})[0] is None
 source={'section_path':['Unit']};link={'quote':'Unit revenue increased consolidated revenue.','support':'direct'}
 assert s3_scope.authorization_role(source,link,'consolidated',{'unit':'unit definition'})[0]=='partial'

def test_apple_region_partial_not_consolidated():
 x=json.loads(APPLE.read_text(encoding='utf8'))['authorization'];v=next(iter(x['authorized_spans'].values()))
 role,_=s3_scope.authorization_role({'section_path':[]},{'quote':v['span'],'support':'direct'},'consolidated',{},regional_revenue=True)
 assert role=='partial' and x['status']=='partial'

def test_ko_prior_period_is_excluded():
 x=saved()['ko'];l=x['mini']['parsed']['links'][0]
 assert run_s3_mvp.prior_only_disclosure(l['source_quote'],x['fiscal_metadata'])
 assert x['prior_period_excluded_evidence']

def test_starbucks_saved_guard_retains_gap():
 x=saved()['starbucks'];claim=x['sol']['parsed']['claims'][0]
 assert claim['basis']=='operating_cash_flow_inventory_adjustment' and not claim['period_matches']
 assert any(g['requirement_id']=='R2' for g in x['information_gaps'])
 assert not x['scope_authorization']
