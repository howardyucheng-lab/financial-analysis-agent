from scope_on_demand import collect,resolve,validate_response,authorize

def test_conflicts_unknown_and_names():
 names=collect([['Operations']],['Operations'],['Operations','Unknown']);assert len(names)==2
 d={'operations':{'status':'conflicting'}}
 out=resolve(names,d,[],'acc');assert out['decisions'][0]['status']=='conflicting'
 assert out['decisions'][1]['action']=='gap' and not out['batch']
 assert not authorize({'status':'provisional'})['authorized']

def test_quote_and_company_and_status():
 i=[{'accession':'acc','location':'p1','text':'Acme scope excludes Finance.'}]
 e={'scope_name':'Acme','scope_type':'non_consolidated','included_entities':[],'excluded_entities':['Finance'],'source_quote':'scope excludes Finance','source_location':'p1','reasoning':'stated'}
 assert validate_response(e,i,'acc')['status']=='provisional'
 assert validate_response(e,i,'other')['reason']=='quote_or_source_mismatch'
 e['source_quote']='made up';assert validate_response(e,i,'acc')['status']=='unknown'
