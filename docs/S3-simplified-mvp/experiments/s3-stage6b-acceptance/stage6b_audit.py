import json,hashlib,inspect
from pathlib import Path
root=Path.cwd();e=root/'docs/S3-simplified-mvp/experiments';p=e/'s3-stage6a-protection'
old=json.loads((p/'result.json').read_text(encoding='utf8'))
bank=json.loads((root/'docs/S3-simplified-mvp/question-bank-s3-draft.json').read_text(encoding='utf8'))['questions']
qs=['Q_OCF_001','Q_REV_001','Q_OPM_001','Q_INV_001','Q_CA_001','Q_CL_001']
# Reproduce the literal guard selection behavior in the currently saved experiment.
def merger(protected,semantic):
 unique=list(dict.fromkeys(protected));overflow=unique[15:];selected=unique[:15]
 for item in semantic:
  if len(selected)>=15:break
  if item not in selected:selected.append(item)
 return selected,overflow
synthetic=[f'dummy-protected-{i:02d}' for i in range(1,17)]
selected,overflow=merger(synthetic,['dummy-semantic'])
matrix=[]
for company in ['SBUX','AAPL','WMT']:
 for q in qs:
  for req in bank[q]['required_evidence']:
   matrix.append({'company':company,'question_id':q,'requirement_id':req['requirement_id'],'description':req['description'],'status':'Unresolved','applicability':'not established','disclosure':'not independently assessed','value':None,'unit':None,'source':None,'reason':'No cross-company end-to-end verified evidence with source-table citation; SBUX existing guards are human-verified, not Python-verified.'})
regression={}
for q,x in old['questions'].items():
 s,o=merger(x['human_verified_baseline_evidence'],[v for v in x['selected'] if v not in x['human_verified_baseline_evidence']])
 expected=x['human_verified_baseline_evidence']
 regression[q]={'known_guard_count':len(expected),'lost':[v for v in expected if v not in s],'selected_count':len(s)}
report={'status':'Prototype Incomplete','matrix':matrix,'coverage':{'denominator':None,'reason':'applicable and disclosed numeric requirements have not been independently established across three companies','pass':0,'fail':0,'unresolved':len(matrix),'not_disclosed':0,'not_applicable':0},'overflow_test':{'input_count':len(synthetic),'selected_count':len(selected),'overflow':overflow,'overflow_count':len(overflow),'result':'overflow ID identified; no per-requirement mapping or error exception exists in Stage 6A merger'},'regression_replay':regression,'known_limits':['Stage 6A guards hard-code Starbucks-specific IDs','No independently validated Python-verified evidence','No Apple or Walmart 10-K or companyfacts cache in existing repository','Original parser does not independently verify source citation and duration start for all flows','No integrated API-to-parser fallback flow','Overflow requirement association unavailable'],'source_filings':{'SBUX':'https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm','AAPL':'https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/aapl-20250927.htm','WMT':'https://www.sec.gov/Archives/edgar/data/104169/000010416925000021/wmt-20250131.htm'}}
out=e/'s3-stage6b-acceptance';out.mkdir(exist_ok=True)
(out/'acceptance.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print('MATRIX',len(matrix),'REGRESSION',regression,'OVERFLOW',report['overflow_test'])
