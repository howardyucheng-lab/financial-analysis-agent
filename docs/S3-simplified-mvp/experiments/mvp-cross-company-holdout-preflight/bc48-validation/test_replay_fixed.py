import json,importlib.util
from pathlib import Path
from unittest.mock import patch
from bc48_replay import run,m,mock_nomination,AMBIGUOUS,LINKED

spec=importlib.util.spec_from_file_location('scope_guard_bc48_staged',Path('bc48-check/stage/s3_scope.py'))
stage=importlib.util.module_from_spec(spec);spec.loader.exec_module(stage)

def test_real_saved_mini_no_longer_reaches_final():
    data=json.loads(Path('bc48-check/live-mini.json').read_text(encoding='utf8'))
    actual=data['record']['mini']['parsed']
    def invoke(model,effort,budget,output,prompt,payload,record):
        if output is m.EvidenceAnswer:return {'claims':[],'open_questions':[]}
        return actual
    with patch.object(m,'authorization_role',stage.authorization_role):
        result=run(AMBIGUOUS,known_scope=False,invoke=invoke)
    assert result['scope_authorization'][0]['role'] is None
    assert 'final_input' not in result
    assert any(x['requirement_id']=='R2' for x in result['information_gaps'])

def test_explicit_contribution_remains_partial():
    with patch.object(m,'authorization_role',stage.authorization_role):
        result=run(LINKED,known_scope=True,invoke=mock_nomination(LINKED))
    assert result['scope_authorization'][0]['role']=='partial'
    assert result['registry']['requirements'][1]['llm_evaluation']['status']=='partial'
