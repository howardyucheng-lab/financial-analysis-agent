"""Offline, experimental discovery of scope-definition candidates.

Sources locate text only: no classification or approval is inferred.
"""
import difflib
import hashlib
import re
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path
from bs4 import BeautifulSoup

EXACT_CONCEPTS={
 'organizationconsolidationandpresentationoffinancialstatementsdisclosuretextblock',
 'basisofpresentationandsignificantaccountingpoliciestextblock',
 'consolidationpolicytextblock',
 'segmentreportingdisclosuretextblock',
}
TERMS=('basis of presentation','principles of consolidation','consolidation policy',
       'consolidated financial statements','segment information','reportable segments',
       'organization and basis of presentation','significant accounting policies')

def clean(s):return ' '.join(s.split())
def local(name):return (name or '').split(':')[-1].lower()
def concept_relevant(name):
    part=local(name)
    return part in EXACT_CONCEPTS or ('textblock' in part and any(t in part for t in ('consolidat','presentation','segment')))
def relevant_title(title):
    s=clean(title).casefold()
    return any(t in s or difflib.SequenceMatcher(None,s,t).ratio()>=.78 for t in TERMS)

def scan(html, accession, *, paragraphs=None, filing_summary=None, reports=None, summary_accession=None, definition_candidates=None, semantic_candidates=None):
    soup=BeautifulSoup(html,'html.parser')
    nodes=soup.find_all(lambda n:n.name and n.name.lower() in ('ix:nonnumeric','ix:continuation'))
    ids={n.get('id'):n for n in nodes if n.get('id')}
    candidates={}; diagnostics=[]; concepts=defaultdict(int)
    def add(text, location, method, context=None):
        text=clean(text)
        if not text:return
        # Deduplicate normalized identical text while retaining every source and route.
        key=hashlib.sha256(text.encode()).hexdigest()
        row=candidates.setdefault(key,{'text':text,'sources':[],'section_path':[],'verification_status':'unverified'})
        item={'accession':accession,'location':location,'method':method,**(context or {})}
        if item not in row['sources']:row['sources'].append(item)
        if context and context.get('section_path') and not row['section_path']:row['section_path']=context['section_path']
    def segments(node, origin, concept):
        # Leaf paragraphs preserve actual iXBRL text and avoid embedding tables in one gigantic blob.
        leaves=[n for n in node.find_all(['p','div']) if not n.find(['p','div','table']) and not n.find_parent('table')]
        if not leaves:
            text=clean(node.get_text(' ',strip=True))
            if text:add(text,origin,'ixbrl_textblock',{'concept':concept})
        else:
            for i,n in enumerate(leaves):
                add(n.get_text(' ',strip=True),f'{origin}/leaf:{i}','ixbrl_textblock',{'concept':concept})
    for i,node in enumerate(nodes):
        if local(node.name)!='nonnumeric' or not concept_relevant(node.get('name','')):continue
        name=node.get('name','');concepts[name]+=1
        # Nested blocks are scanned independently and identical leaves are merged.
        origin='id:'+node['id'] if node.get('id') else f'ix:nonnumeric:{i}'
        segments(node,origin,name)
        next_id=node.get('continuedat');seen=set()
        while next_id:
            if next_id in seen or next_id not in ids:
                diagnostics.append({'error':'continuation_missing_or_cycle','concept':name,'id':next_id});break
            seen.add(next_id); cont=ids[next_id]
            if local(cont.name)!='continuation':
                diagnostics.append({'error':'continuation_invalid_type','id':next_id});break
            segments(cont,'id:'+next_id,name);next_id=cont.get('continuedat')
    # FilingSummary and report HTML are accepted only when the same accession is established.
    reports=reports or {}
    summary_hits=[]
    if filing_summary is None:diagnostics.append({'error':'filing_summary_unavailable'})
    elif summary_accession!=accession:diagnostics.append({'error':'filing_summary_accession_unverified'})
    else:
        for report in (n for n in ET.fromstring(filing_summary).iter() if n.tag.split('}')[-1]=='Report'):
            vals={child.tag.split('}')[-1]:clean(child.text or '') for child in report}
            if not relevant_title(' '.join(vals.get(k,'') for k in ('ShortName','LongName','Role'))):continue
            hit={k:vals.get(k,'') for k in ('ShortName','LongName','Role','HtmlFileName','MenuCategory')};summary_hits.append(hit)
            fn=hit['HtmlFileName']
            if fn not in reports:diagnostics.append({'error':'report_html_unavailable','file':fn});continue
            r=BeautifulSoup(reports[fn],'html.parser')
            # Exact matching is required; no inferred source match from title alone.
            original=clean(soup.get_text(' ',strip=True))
            for i,p in enumerate(r.find_all(['p','div'])):
                if p.find(['p','div','table']) or p.find_parent('table'):continue
                txt=clean(p.get_text(' ',strip=True))
                if len(txt)>=35 and txt in original:add(txt,'original_text_exact:'+hashlib.sha256(txt.encode()).hexdigest()[:16],'filing_summary',{'report_file':fn,'report_leaf':i,'report_metadata':hit,'original_occurrences':original.count(txt),'source_anchor_status':'text_match_only_anchor_unverified'})
                elif len(txt)>=35:diagnostics.append({'error':'report_content_not_matched_to_10k','file':fn,'report_leaf':i})
    # Existing paragraph chunks, paths and retrieval metadata are inputs; no re-embedding.
    if paragraphs is None:diagnostics.append({'error':'paragraphs_unavailable'})
    else:
        for p in paragraphs:
            path=p.get('section_path') or []
            if any(relevant_title(x) for x in path):
                add(p['text'],'chunk:'+p['id'],'section_path',{'section_path':path})
    for p in definition_candidates or []:
        add(p['text'],p['location'],'existing_definition_format')
    # Only saved and explicitly provided semantic results; scanner does not call embedding APIs.
    if semantic_candidates is None:diagnostics.append({'error':'semantic_candidates_unavailable'})
    for p in semantic_candidates or []:
        add(p['text'],'chunk:'+p['id'],'existing_semantic_result',{'section_path':p.get('section_path',[])})
    priority={'ixbrl_textblock':1,'filing_summary':2,'section_path':3,'existing_definition_format':3,'existing_semantic_result':3}
    rows=list(candidates.values())
    for row in rows:row['priority']=min(priority[s['method']] for s in row['sources'])
    rows.sort(key=lambda row:row['priority'])
    return {'accession':accession,'source_sha256':hashlib.sha256(html).hexdigest(),
            'concepts':dict(concepts),'summary_hits':summary_hits,'candidates':rows,'diagnostics':diagnostics}
