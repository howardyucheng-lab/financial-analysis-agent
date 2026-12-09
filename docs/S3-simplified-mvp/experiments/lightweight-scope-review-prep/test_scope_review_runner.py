from scope_review_runner import checked

def test_id_mapping_quote_and_missing():
 sources=[{'candidate_id':'c1','evidence_id':'actual','source_url':'sec','text':'abc def'}, {'candidate_id':'c2','evidence_id':'other','source_url':'sec','text':'ghi'}]
 result=checked([{'candidate_id':'c1','source_quote':'abc','scope_alignment':'aligned','reasoning':'x','support_limitation':''}],sources)
 assert result['items'][0]['evidence_id']=='actual' and result['items'][0]['valid_quote_and_source']
 assert result['items'][0]['status']=='unverified_semantics' and result['missing_candidate_ids']==['c2']
 assert not checked([{'candidate_id':'c1','source_quote':'fake'}],sources)['items'][0]['valid_quote_and_source']
