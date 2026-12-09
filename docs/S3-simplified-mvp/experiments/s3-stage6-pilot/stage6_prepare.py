import json,hashlib
from pathlib import Path
import numpy as np
from financial_analysis_agent.agent.evidence import rank_passages,deduplicate_ranked
root=Path.cwd();exp=root/'docs/S3-simplified-mvp/experiments';out=exp/'s3-stage6-pilot';out.mkdir(exist_ok=True)
stage=json.loads((exp/'s3-retrieval-comparison-11q-2026-12-02/retrieval-comparison.json').read_text(encoding='utf8'))
s4=json.loads((exp/'s3-stage4-hybrid-pilot/result.json').read_text(encoding='utf8'))
bank=json.loads((root/'docs/S3-simplified-mvp/question-bank-s3-draft.json').read_text(encoding='utf8'))['questions']
cp=root/'notebooks/agent_development/sbux_2025_embeddings.npz';sha=hashlib.sha256(cp.read_bytes()).hexdigest();assert sha==stage['scope']['cache_sha256']==s4['cache_sha256']
with np.load(cp,allow_pickle=False) as z:rows=json.loads(z['passages'].item());vectors=z['vectors']
by={x['id']:x for x in rows}; idx=[i for i,x in enumerate(rows) if not x.get('table_id') and x.get('ticker')=='SBUX' and x.get('accession')=='0000829224-25-000114' and x.get('filing_date')=='2025-11-14']
qv=np.load(exp/'s3-retrieval-comparison-11q-2026-12-02/query-embeddings.npz');extra=np.load(exp/'s3-stage5b-controlled/query-vectors.npz')
ids=['Q_OCF_001','Q_REV_001','Q_OPM_001','Q_INV_001','Q_CA_001','Q_CL_001']
data={'cache_sha256':sha,'questions':{}}
for q in ids:
 v=extra[q+'_original'] if q=='Q_OCF_001' else qv[q]
 ranked=deduplicate_ranked(rank_passages([rows[i] for i in idx],vectors[idx],v,top_k=len(idx)),top_k=30)
 semantic=[{'id':x['passage']['id'],'text':x['passage']['text'],'cosine':x['score']} for x in ranked]
 structured=[x['evidence_id'] for x in s4['structured'].get(q,[])]
 # Additional financial facts are not assumed to be verified table evidence.
 data['questions'][q]={'question':bank[q]['question'],'requirements':bank[q]['required_evidence'],'semantic_candidates':semantic,'structured_candidates':structured,'structured_note':'Stage 4 prototype source matching; independently validate period, value and scope before accepting as verified.' if structured else 'No verified structured track is available for this question.','baseline':[x['evidence_id'] for x in stage['questions'][q]['strategies']['A']]}
(out/'prepared.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
print({q:(len(v['semantic_candidates']),len(v['structured_candidates'])) for q,v in data['questions'].items()})
