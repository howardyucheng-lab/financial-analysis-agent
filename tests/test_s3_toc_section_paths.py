"""TOC-assisted section metadata must never alter chunk IDs or bodies."""
import hashlib,json,sys
from pathlib import Path
from zipfile import ZipFile
import pytest
from bs4 import BeautifulSoup

ROOT=Path.home()/'Desktop/financial-analysis-agent'
sys.path.insert(0,str(ROOT/'scripts'))
from run_s3_mvp import paragraphs,toc_heading_paths,indexed_heading_path

def test_toc_indentation_and_short_sibling_headings():
    html='''<table>
    <tr><td style="padding:2px 1pt">MAJOR</td><td></td></tr>
    <tr><td style="padding:2px 1pt 2px 19pt">Analysis</td><td><a href="#a">1</a></td></tr>
    <tr><td style="padding:2px 1pt 2px 37pt">ALPHA</td><td><a href="#b">2</a></td></tr>
    <tr><td style="padding:2px 1pt 2px 37pt">Beta Group</td><td><a href="#c">3</a></td></tr>
    <tr><td style="padding:2px 1pt 2px 37pt">GAMMA</td><td><a href="#d">4</a></td></tr>
    <tr><td style="padding:2px 1pt 2px 19pt">Liquidity</td><td><a href="#e">5</a></td></tr></table>
    <div><b>Item 7. Management's Discussion and Analysis</b></div>
    <div id="a"></div><div><b>Analysis</b></div>
    <div id="b"></div><div><b>ALPHA</b></div><p>First segment has enough ordinary words to become a passage.</p>
    <div id="c"></div><div><b>Beta Group</b></div><p>Second segment has enough ordinary words to become a passage.</p>
    <div id="d"></div><div><b>GAMMA</b></div><p>Third segment has enough ordinary words to become a passage.</p>
    <div id="e"></div><div><b>Liquidity</b></div><div><span style="font-weight:700;font-style:italic">Operating Activities</span></div>
    <p>Operating activities have enough ordinary words to become a passage.</p>'''
    rows=paragraphs(html,{'accession':'case'});bytext={r['text']:r['section_path'] for r in rows}
    assert bytext['Second segment has enough ordinary words to become a passage.']==['Item 7. MD&A','MAJOR','Analysis','Beta Group']
    assert bytext['Third segment has enough ordinary words to become a passage.']==['Item 7. MD&A','MAJOR','Analysis','GAMMA']
    assert bytext['Operating activities have enough ordinary words to become a passage.']==['Item 7. MD&A','MAJOR','Liquidity','Operating Activities']

def test_repeated_unanchored_title_does_not_take_toc_path():
    html='''<table><tr><td style="padding:2px 1pt">ROOT</td><td></td></tr>
    '''+''.join(f'<tr><td style="padding:2px 1pt 2px {19 if i<3 else 37}pt">Heading {i}</td><td><a href="#h{i}">{i}</a></td></tr>' for i in range(1,6))+'''</table>
    '''+''.join(f'<div id="h{i}"></div><div><b>Heading {i}</b></div>'+('<div><b>Heading 1</b></div>' if i==1 else '') for i in range(1,6))+''.join('<span>filler</span>' for _ in range(30))+'''<div><b>Heading 1</b></div>'''
    tree=BeautifulSoup(html,'html.parser');paths=toc_heading_paths(tree)
    headings=[x for x in tree.find_all('div') if x.get_text(strip=True)=='Heading 1']
    assert indexed_heading_path(headings[0],'Heading 1',paths)
    assert indexed_heading_path(headings[1],'Heading 1',paths) is None
    assert indexed_heading_path(headings[-1],'Heading 1',paths) is None

@pytest.mark.parametrize(('company','archive','entry','count','digest'),[
 ('PEP','mvp-cross-company-holdout-preflight/holdout-source-cache.zip','PEP.html',785,'cb1e166395a6c3c7a9ed01f8a3e01d85f7c2cb430f860e50601159687ce077fb'),
 ('CAT','mvp-cross-company-holdout-preflight/bc49-section-metadata/CAT-source.zip','CAT.html',806,'4fdb781854d851c3b8e98c1c14fe5bb5ec9f9f62e0c41f18634afa1dc1ec7cde'),
 ('AAPL','s3-stage6b-cross-company/source-cache.zip','AAPL.html',446,'7a05508cc3da0e022f856017ffd10a714d3c237646ce1036ff2ee75eae1bb644'),
 ('JNJ','mvp-cross-company-holdout-preflight/holdout-source-cache.zip','JNJ.html',817,'ca9ec89702e42fabd261bdea7cd03f83971d419fc5091c92a8fcbb1a11899f12'),
])
def test_real_filing_paths_and_chunk_identity(company,archive,entry,count,digest):
    path=ROOT/'docs/S3-simplified-mvp/experiments'/archive
    if not path.exists():pytest.skip('Saved filing fixture is unavailable')
    with ZipFile(path) as z:html=z.read(entry).decode('utf-8-sig')
    rows=paragraphs(html,{'accession':'sample'})
    actual=hashlib.sha256(json.dumps([(x['id'],x['text']) for x in rows],ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
    assert len(rows)==count and actual==digest
    byid={x['id'].split('-')[-1]:x for x in rows}
    if company=='PEP':
        assert byid['p0294']['section_path']==['Item 7. MD&A','OUR FINANCIAL RESULTS','Results of Operations – Segment Review','IB Franchise']
        assert byid['p0346']['section_path']==['Item 7. MD&A','OUR FINANCIAL RESULTS','Our Liquidity and Capital Resources','Operating Activities']
    elif company=='CAT':
        assert byid['p0342']['section_path']==['Item 7. MD&A','LIQUIDITY AND CAPITAL RESOURCES','Machinery, Power & Energy']
    elif company=='AAPL':
        assert byid['p0208']['section_path']==['Item 7. MD&A','Segment Operating Performance']
    elif company=='JNJ':
        assert byid['p0224']['section_path']==['Item 7. MD&A','Analysis of consolidated sales']
