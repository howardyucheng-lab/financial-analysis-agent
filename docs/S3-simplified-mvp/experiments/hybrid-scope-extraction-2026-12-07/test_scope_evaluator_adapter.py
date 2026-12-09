from scope_evaluator_adapter import adapt

def test_asymmetric_and_explicit_partial():
 d={'unit':{'status':'provisional','definition':'Parent and subsidiaries excluding Finance','sources':[{'location':'p'}]}}
 p={'links':[{'evidence_index':1,'source_quote':'The unit rose.','role':'direct'}]}
 c=[{'id':'1','text':'The unit rose.','section_path':['Unit']}]
 assert adapt(p,c,d,[],'a')['authorization'][0]['role'] is None
 assert adapt(p,c,d,[],'a',target='unit')['authorization'][0]['reason']=='provisional_cannot_authorize'
 c[0]['text']='Unit revenue increased consolidated revenue.';p['links'][0]['source_quote']=c[0]['text']
 assert adapt(p,c,d,[],'a')['authorization'][0]['role']=='partial'

def test_unknown_conflict_and_missing_mini():
 p={'links':[{'evidence_index':1,'source_quote':'text','role':'direct'}]}
 c=[{'id':'1','text':'text','section_path':['Unit']}]
 assert adapt(p,c,{'unit':{'status':'conflicting'}},[],'a')['authorization'][0]['reason']=='scope_unresolved'
 assert adapt(p,c,{},[],'a')['authorization'][0]['role'] is None
 assert not adapt(p,c,{},[],'a')['mini_scope_field_available']
