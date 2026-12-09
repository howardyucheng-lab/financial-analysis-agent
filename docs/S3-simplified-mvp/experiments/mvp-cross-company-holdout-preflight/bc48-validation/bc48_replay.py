"""Controlled replay of the existing S3 pipeline; synthetic passages are not SEC data."""
import json,sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import numpy as np
root=Path.home()/'Desktop/financial-analysis-agent';sys.path.insert(0,str(root/'scripts'))
import run_s3_mvp as m

AMBIGUOUS='Regional Segment revenue increased due to pricing. Consolidated revenue also increased.'
LINKED='Regional Segment revenue increased due to pricing and increased consolidated revenue.'

def run(quote,*,known_scope,invoke):
    base=Path('mvp-holdout-prep/live-PEP')
    if not (base/'structured.json').exists():
        base=Path(__file__).resolve().parent/'fixture'
    company=json.loads((base/'structured.json').read_text(encoding='utf8'))
    company['financial_scope_definitions']={'regional segment':'The defined reporting subset.'} if known_scope else {}
    fiscal=json.loads((base/'fiscal-metadata.json').read_text(encoding='utf8'))
    question=json.loads((root/'docs/S3-simplified-mvp/question-bank-s3-draft.json').read_text(encoding='utf8'))['questions']['Q_REV_001']
    doc={'id':'SYNTHETIC-BC48-1','text':quote,'section_path':['Regional Segment'],'source_url':'https://example.invalid/synthetic-bc48'}
    args=SimpleNamespace(current='2025-12-27',prior='2024-12-28',fiscal_metadata=fiscal)
    rec={}
    def no_embedding(client,texts,record):return np.array([[0.0]],dtype=float)
    with patch.object(m,'embed',no_embedding),patch.object(m,'rank_passages',lambda *a,**k:[{'passage':doc}]),\
         patch.object(m,'deduplicate_ranked',lambda rows,**kwargs:rows),patch.object(m,'invoke',invoke):
        m.run_question('Q_REV_001',question,company,[doc],np.zeros((1,1)),None,args,rec)
    return rec

def mock_nomination(quote):
    def invoke(model,effort,budget,output,prompt,payload,record):
        if output is m.EvidenceAnswer:return {'claims':[],'open_questions':[]}
        return {'passages':{'p1':{'relevance':'highly_relevant','reason':'Synthetic direct nomination.','limitation':''}},
                'requirement_evaluations':[{'requirement_id':'R2','status':'supported','evidence_indices':[1],'reason':'Synthetic nomination, not a model output.'}],
                'links':[{'requirement_id':'R2','evidence_index':1,'source_basis':'net_sales','role':'direct','source_quote':quote,'limitation':''}]}
    return invoke

def main():
    results={'ambiguous_mock':run(AMBIGUOUS,known_scope=False,invoke=mock_nomination(AMBIGUOUS)),
             'linked_mock':run(LINKED,known_scope=True,invoke=mock_nomination(LINKED))}
    Path('bc48-check').mkdir(exist_ok=True)
    Path('bc48-check/offline-replay.json').write_text(json.dumps(results,ensure_ascii=False,indent=2,default=str),encoding='utf8')
    for k,v in results.items():print(k,'scope',v.get('scope_authorization'),'final_input_exists','final_input' in v,'gaps',v.get('information_gaps'))
if __name__=='__main__':main()
