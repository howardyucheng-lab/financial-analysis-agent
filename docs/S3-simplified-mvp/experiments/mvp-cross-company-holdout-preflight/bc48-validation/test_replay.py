from bc48_replay import run,mock_nomination,AMBIGUOUS,LINKED

def test_synthetic_direct_nomination_reaches_final_payload():
    result=run(AMBIGUOUS,known_scope=False,invoke=mock_nomination(AMBIGUOUS))
    assert result['scope_authorization'][0]['role']=='direct'
    assert result['scope_authorization'][0]['id'] in result['final_input']['evidence_authorization']['R2']['spans']

def test_explicit_subset_contribution_remains_partial():
    result=run(LINKED,known_scope=True,invoke=mock_nomination(LINKED))
    assert result['scope_authorization'][0]['role']=='partial'
    assert result['registry']['requirements'][1]['llm_evaluation']['status']=='partial'
    assert any(x['requirement_id']=='R2' for x in result['information_gaps'])
