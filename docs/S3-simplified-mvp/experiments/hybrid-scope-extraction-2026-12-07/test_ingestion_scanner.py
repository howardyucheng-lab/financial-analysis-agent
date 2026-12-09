from ingestion_scanner import scan

def test_nested_and_continued_dedupe():
    html=b'''<ix:nonNumeric name="us-gaap:ConsolidationPolicyTextBlock" id="f" continuedAt="c"><div>First paragraph of the scope definition.</div><ix:nonNumeric name="us-gaap:SegmentReportingDisclosureTextBlock"><div>Repeated paragraph of the segment definition.</div></ix:nonNumeric></ix:nonNumeric><ix:continuation id="c"><div>Continuation of the scope definition.</div></ix:continuation>'''
    result=scan(html,'acc')
    assert len(result['concepts'])==2
    texts=[x['text'] for x in result['candidates']]
    assert any('Continuation' in t for t in texts)
    assert sum('Repeated paragraph' in t for t in texts)==1
    assert all('scope_type' not in r for r in result['candidates'])

def test_summary_requires_accession_and_exact_source():
    html=b'<div>Company and subsidiaries are presented together for the entire financial year.</div>'
    xml=b'<FilingSummary><Reports><Report><MenuCategory>Policies</MenuCategory><ShortName>Basis of Presentation</ShortName><HtmlFileName>R1.htm</HtmlFileName></Report></Reports></FilingSummary>'
    report=b'<div>Company and subsidiaries are presented together for the entire financial year.</div>'
    assert not scan(html,'a',filing_summary=xml,reports={'R1.htm':report},summary_accession='b')['summary_hits']
    good=scan(html,'a',filing_summary=xml,reports={'R1.htm':report},summary_accession='a')
    assert len(good['summary_hits'])==1
    assert any(s['method']=='filing_summary' for r in good['candidates'] for s in r['sources'])

def test_section_path_not_just_last_heading():
    paragraphs=[{'id':'p1','text':'A company-specific description','section_path':['Basis of Presentation','Other Matters']}]
    result=scan(b'<html></html>','a',paragraphs=paragraphs)
    assert any(s['method']=='section_path' for r in result['candidates'] for s in r['sources'])
