import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path.home()/'Desktop/financial-analysis-agent/scripts'))
from s3_scope import authorization_role

@pytest.mark.parametrize('scope',['Regional Segment','Consumer Division','Northern Business Unit'])
def test_unmapped_local_scope_does_not_inherit_unrelated_consolidated_statement(scope):
    quote=f'{scope} revenue increased due to pricing. Consolidated revenue also increased.'
    role,reason=authorization_role({'section_path':[scope]},{'quote':quote,'support':'partial'},'consolidated',{})
    assert role is None and reason=='unconfirmed_financial_scope'

def test_explicit_contribution_of_unmapped_scope_is_partial():
    quote='Regional Segment revenue increased due to pricing and increased consolidated revenue.'
    role,reason=authorization_role({'section_path':['Regional Segment']},{'quote':quote,'support':'direct'},'consolidated',{})
    assert role=='partial' and reason=='explicit_subset_contribution'

@pytest.mark.parametrize('verb',['did not increase','could have increased'])
def test_negated_or_hypothetical_link_is_not_partial(verb):
    quote=f'Regional Segment revenue {verb} consolidated revenue.'
    role,_=authorization_role({'section_path':['Regional Segment']},{'quote':quote,'support':'direct'},'consolidated',{})
    assert role is None

def test_consolidated_claim_without_local_scope_still_supported():
    quote='Consolidated revenue increased due to stronger pricing.'
    role,_=authorization_role({'section_path':['Financial Performance']},{'quote':quote,'support':'direct'},'consolidated',{})
    assert role=='direct'

def test_apple_americas_partial_preserved():
    quote='Americas net sales increased during 2025 compared to 2024 primarily due to higher net sales of iPhone and Services.'
    role,_=authorization_role({'section_path':['Segment Operating Performance','Americas']},
                              {'quote':quote,'support':'direct'},'consolidated',{},regional_revenue=True)
    assert role=='partial'
