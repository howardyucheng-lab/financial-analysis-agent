from scope_flow_v3 import discover,build_batch,validate,authorize

def test_names_and_unseen_exclusion():
 c=[{'section_path':['Item 7. MD&A','Sources of funds'],'text':'The group includes all subsidiaries excluding Finance Division.'}]
 n=discover(c,{'scope_names':[]});assert [x['name'] for x in n]==['Finance Division']

def test_ids_and_invalid_citations():
 names=[{'name':'Unit'}];index=[{'accession':'a','location':'p1','kind':'paragraph','text':'Unit means subsidiaries excluding Finance.'}]
 b=build_batch(names,{},index,'a'); assert b['candidate_map'][0]['candidate_id']=='c1'
 e={'scope_name':'Unit','scope_type':'non_consolidated','included_entities':[],'excluded_entities':['Finance'],'source_quote':'Unit means subsidiaries excluding Finance.','candidate_id':'c1','reasoning':'explicit'}
 assert validate(e,b['candidate_map'],'a')['status']=='provisional'
 e['candidate_id']='bad';assert validate(e,b['candidate_map'],'a')['reason']=='citation_mismatch'

def test_conflict_unknown_and_partial():
 d={'unit':{'status':'conflicting'}};c={'section_path':['Unit']};l={'role':'direct','source_quote':'Unit revenue increased consolidated revenue.'}
 assert authorize(c,l,'consolidated',d)[1]=='scope_unresolved'
 d['unit']={'status':'provisional','definition':'Parent excluding Finance','sources':[{'location':'p'}]}
 assert authorize(c,l,'consolidated',d)[0]=='partial'
 assert authorize(c,l,'unit',d)[0] is None
 assert build_batch([{'name':'Other'}],{},[],'a')['decisions'][0]['status']=='unknown'
