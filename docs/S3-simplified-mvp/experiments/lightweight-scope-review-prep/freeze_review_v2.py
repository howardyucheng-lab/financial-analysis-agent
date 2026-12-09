"""Freeze scope-review inputs and labels separately; never call a model."""
import json,hashlib
from pathlib import Path
base=Path('scope-review-prep');data=json.loads((base/'scope-review-approval.json').read_text(encoding='utf8'))
contexts={
 'CAT-OCF':[{'text':'Machinery, Power & Energy: Caterpillar Inc. and its subsidiaries, excluding Financial Products.','source':'CAT 2025 10-K saved definition html:div:1415'}],
 'SBUX-INV':[{'text':'Starbucks consolidated statements of cash flows: net cash provided by operating activities was 4,747.5 million in FY2025 and 6,095.6 million in FY2024.','source':'https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm'}],
 'KO-CA':[{'text':'Note 21: Net Change in Operating Assets and Liabilities; the described 2024 item is a component in the company consolidated cash flow reporting.','source':'https://www.sec.gov/Archives/edgar/data/21344/000162828026010047/ko-20251231.htm'}],
 'AAPL-REV-PARTIAL':[{'text':'2025 reportable-segment net sales table: Americas 178,353; total net sales 416,161 (USD million).','source':'https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/aapl-20250927.htm'}],
 'MSFT-REV':[{'text':'Microsoft reports Productivity and Business Processes, Intelligent Cloud, and More Personal Computing as reportable segments.','source':'https://www.sec.gov/Archives/edgar/data/789019/000095017025100235/msft-20250630.htm'}],
 'MSFT-REV-segment-only':[{'text':'Microsoft 365 Commercial products and cloud services are within the Productivity and Business Processes reportable segment.','source':'https://www.sec.gov/Archives/edgar/data/789019/000095017025100235/msft-20250630.htm'}],
 'IBM-INFRA-REVENUE':[]}
expect={'CAT-OCF':['mismatch','aligned'],'SBUX-INV':['aligned'],'KO-CA':['aligned'],'AAPL-REV-PARTIAL':['partial'],'MSFT-REV':['aligned','partial'],'MSFT-REV-segment-only':['partial'],'IBM-INFRA-REVENUE':['unknown']}
periods={'CAT-OCF':('2025-12-31','2024-12-31'),'SBUX-INV':('2025-09-28','2024-09-29'),
         'KO-CA':('2025-12-31','2024-12-31'),'AAPL-REV-PARTIAL':('2025-09-27','2024-09-28'),
         'MSFT-REV':('2025-06-30','2024-06-30'),'MSFT-REV-segment-only':('2025-06-30','2024-06-30'),
         'IBM-INFRA-REVENUE':('2025-12-31','2024-12-31')}
rows=[];labels=[]
for c in data['cases']:
 cid=c['case_id'];inputs=[]
 for i,s in enumerate(c['sources']):
  path=s.get('section_path') or []
  if cid=='AAPL-REV-PARTIAL':path=['Item 7. MD&A','Segment Operating Performance','Americas']
  if cid.startswith('MSFT') and s['evidence_id']=='MSFT-11ff0d41f950':path=['Item 7. MD&A','Reportable Segments','Fiscal Year 2025 Compared with Fiscal Year 2024','Productivity and Business Processes']
  inputs.append({'candidate_id':f'c{i+1}','evidence_id':s['evidence_id'],'text':s['text'],'section_path':path,'source_url':s.get('source_url'),'mini_assessment':s.get('mini_link')})
 labels.append({'case_id':cid,'expected':[{ 'candidate_id':f'c{i+1}','scope_alignment':value} for i,value in enumerate(expect[cid])],
                'other_controls':'accounting_basis_mismatch' if cid=='SBUX-INV' else 'prior_period_only' if cid=='KO-CA' else 'none',
                'human_confirmation':'pending_final_frozen_input_review'})
 rows.append({'case_id':cid,'question':c['question'],'target_scope':'consolidated','comparison_period':{'current_end':periods[cid][0],'prior_end':periods[cid][1]},'context':contexts[cid],'candidates':inputs,'mini_assessment_missing':all(s.get('mini_link') is None for s in c['sources'])})
def save(name,obj):
 p=base/name;p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf8');return hashlib.sha256(p.read_bytes()).hexdigest()
inputs_hash=save('scope-review-frozen-inputs.json',rows);labels_hash=save('scope-review-frozen-expected.json',labels)
save('scope-review-freeze-manifest.json',{'inputs_sha256':inputs_hash,'expected_sha256':labels_hash,'status':'awaiting_developer_approval','ibm_status':'holdout_candidate_repository_search_only','ibm_document':'SEC-filed annual report incorporated by reference into 10-K; source to be confirmed','sol_calls':0})
print('cases',len(rows),'candidate spans',sum(len(x['candidates']) for x in rows),'hashes',inputs_hash,labels_hash)
