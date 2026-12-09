import json,sys
from pathlib import Path
from zipfile import ZipFile
root=Path.home()/'Desktop/financial-analysis-agent';sys.path.insert(0,str(root/'scripts'))
from run_s3_mvp import paragraphs
base=Path('scope-review-prep'); data=json.loads((base/'scope-review-cases.json').read_text(encoding='utf8'))
archive=root/'docs/S3-simplified-mvp/experiments'
for company,zfile in [('AAPL','s3-stage6b-cross-company/source-cache.zip'),('MSFT','s3-stage6c-integration/e2e/holdout/source-cache.zip'),('SBUX','s3-stage6b-cross-company/source-cache.zip')]:
 with ZipFile(archive/zfile) as z: html=z.read(company+'.html')
 paragraphs_saved=paragraphs(html,{'accession':'review-unconfirmed'})
 for case in data['cases']:
  if not case['case_id'].startswith(company):continue
  for source in case['sources']:
   text=source['text']; matches=[p for p in paragraphs_saved if text in p['text'] or (p['text'] in text and len(p['text'])>80)]
   if len(matches)==1:
    source['section_path']=matches[0]['section_path'];source['section_path_status']='parser_observed_human_review_required'
    source['matched_paragraph']=matches[0]['text'];source['location_note']='derived paragraph ID differs from saved evidence ID; match source text and accession'
   else:source['section_path_status']='unconfirmed_or_multiple_matches'

ibm='Infrastructure revenue increased 12.1 percent as reported (10.4 percent adjusted for currency), reflecting strength in our new IBM z17.'
data['cases'].append({'case_id':'IBM-INFRA-REVENUE','question':'What explains the change in consolidated revenue in FY2025?',
 'target_scope':'consolidated','sources':[{'evidence_id':'IBM-2025-management-summary-infrastructure','text':ibm,'section_path':['Management Discussion','Financial Performance Summary'],
 'section_path_status':'observed_external_source_human_review_required','source_url':'https://www.sec.gov/Archives/edgar/data/51143/000005114326000010/ibm-20251231_d2.htm'}],
 'proposed_expected':'unknown or partial only if independently substantiated contribution; no consolidated cause from isolated sentence',
 'reference_status':'provisional_human_review_required','independence':'IBM not found by scoped search of S3 development records; complete independence not verified','mini_link':None})
expected={
 'CAT-OCF':[('mismatch','MP&E 定義排除 Financial Products，不能直接支持合併 OCF。'),('aligned','明示合併 OCF；仍須通過其他證據檢查。')],
 'SBUX-INV':[('unknown','這裡主要是會計衡量基礎不符；不能僅由 OCF 存貨調整證明期末存貨原因，財務範圍本身未充分確認。')],
 'KO-CA':[('unknown','2024 的流動與非流動科目說明，需由期間與會計口徑檢查排除；不要把期間問題直接當成財務範圍錯配。')],
 'AAPL-REV-PARTIAL':[('partial','明示僅 Americas 營收；僅可保留局部說明，不可擴張為合併營收完整原因。')],
 'MSFT-REV':[('aligned','全公司營收增加及各部門成長並列，是否足夠支持指定主張仍須對照完整上下文。'),('partial','僅 Microsoft 365 Commercial 的產品與雲端服務，不能自行推定為完整合併原因。')],
 'MSFT-REV-segment-only':[('partial','僅 Microsoft 365 Commercial 的產品與雲端服務，保留局部支持及合併原因缺口。')],
 'IBM-INFRA-REVENUE':[('unknown','僅明示 Infrastructure 成長原因；此單句未直接交代其對合併營收變動的貢獻，不能直接擴大。若核對上下文有明示連結，再議 partial。')],
}
lines=['# 輕量 Scope Review｜人工核准表','','以下是待核准的預期，不是模型輸出或已核准 Golden。原文為保存的候選，章節路徑仍需人工查核；會計口徑與期間另行判斷。']
for case in data['cases']:
 case['proposed_scope_alignment']=[]
 lines+=['',f"## {case['case_id']}",'',f"**查核目標：** {case['question']}（目標財務範圍：{case['target_scope']}）"]
 for s,(alignment,reason) in zip(case['sources'],expected[case['case_id']]):
  case['proposed_scope_alignment'].append({'evidence_id':s['evidence_id'],'alignment':alignment,'reason':reason,'approval':'pending'})
  lines += ['',f"**{s['evidence_id']}**",'',f"> {s['text']}",'',f"- 預期：`{alignment}`；{reason}",f"- 章節：{' → '.join(s.get('section_path') or []) or '尚未確認'}（{s.get('section_path_status','沿用保存資料，待人工核對')}）",f"- 來源：{s.get('source_url','尚未確認')}"]
lines += ['', '## 核准事項','','請逐項確認原文、章節、預期分類與理由；IBM 是否為未參與 Scope 開發的樣本也須確認。SBUX 與 KO 即使 Scope 為 unknown，仍分別須保留既有會計口徑及期間限制。']
(base/'scope-review-approval.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
(base/'SCOPE-REVIEW-APPROVAL.zh-TW.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
print('cases',len(data['cases']),'pending labels',sum(len(c['proposed_scope_alignment']) for c in data['cases']))
for c in data['cases']:
 print(c['case_id'],[s.get('section_path_status','saved') for s in c['sources']])
