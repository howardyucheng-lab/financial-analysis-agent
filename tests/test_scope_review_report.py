"""Report-only regression using saved CAT, PEP and JNJ scope outcomes."""
import json,sys
from copy import deepcopy
from pathlib import Path
from zipfile import ZipFile
import pytest

ROOT=Path.home()/'Desktop/financial-analysis-agent'
sys.path.insert(0,str(ROOT/'scripts'))
from s3_delivery_report import generate,append_unapproved_scope_evidence

def load_saved(name):
    if name=='CAT':
        path=ROOT/'docs/S3-simplified-mvp/experiments/bc44-cat-scope-diagnosis/scope-live.json'
        if not path.exists():pytest.skip('CAT saved scope case unavailable')
        return json.loads(path.read_text(encoding='utf8'))
    path=ROOT/'docs/S3-simplified-mvp/experiments/mvp-cross-company-holdout-preflight/acceptance-run-v1/live-acceptance-artifacts.zip'
    if not path.exists():pytest.skip('PEP/JNJ saved acceptance archive unavailable')
    entry='live-PEP/Q_REV_001.json' if name=='PEP' else 'live-JNJ/Q_OCF_001.json'
    with ZipFile(path) as archive:return json.loads(archive.read(entry))

@pytest.mark.parametrize('name',['CAT','PEP','JNJ'])
def test_denied_sources_visible_without_authorizing_them(tmp_path,name):
    case=load_saved(name);before=deepcopy(case)
    denied=[s for s in case['scope_authorization'] if s.get('role') is None]
    assert denied
    review=[];append_unapproved_scope_evidence(review,case);text='\n'.join(review)
    assert 'Not authorized' in text and 'must not be treated as supported findings' in text
    for s in denied:
        assert s['id'] in text and s['quote'] in text and s['reason'] in text
        assert s['source_url'] in text and all(h in text for h in s['section_path'])
        matching=[c for c in case['candidates'] if c['id']==s['id']]
        assert len(matching)==1 and matching[0]['text'] in text
    for s in case['scope_authorization']:
        if s.get('role'):
            assert s['id'] not in text
    # Rendering must not add rejected sources to saved authorized evidence or payload.
    assert case==before
    authorized={e['id'] for e in case.get('evidence',[])}
    assert all(s['id'] not in authorized for s in denied)
    metadata=case['fiscal_metadata'];first=denied[0]
    docs={
      'settings.json':{'ticker':name},
      'structured.json':{'filing':{'accession':'saved','source_url':first['source_url'],'filing_date':'2026-01-01'}},
      'fiscal-metadata.json':metadata,'selection.json':{'questions':[]},'Q_CASE.json':case,
    }
    for file,data in docs.items():(tmp_path/file).write_text(json.dumps(data),encoding='utf8')
    generate(tmp_path)
    report=(tmp_path/'report.md').read_text(encoding='utf8')
    assert all(s['id'] in report for s in denied)
    assert json.loads((tmp_path/'Q_CASE.json').read_text(encoding='utf8'))==before

def test_missing_metadata_and_multiple_decisions():
    record={'scope_authorization':[{'id':'p1','role':None,'reason':'unconfirmed_financial_scope','quote':'part'},
              {'id':'p1','role':None,'reason':'different_financial_scope','quote':'part'}]}
    lines=[];append_unapproved_scope_evidence(lines,record);output='\n'.join(lines)
    assert 'source unavailable' in output and 'Full retrieved passage: unavailable' in output
    assert 'unconfirmed_financial_scope' in output and 'different_financial_scope' in output
    lines=[];append_unapproved_scope_evidence(lines,{});assert lines==[]
