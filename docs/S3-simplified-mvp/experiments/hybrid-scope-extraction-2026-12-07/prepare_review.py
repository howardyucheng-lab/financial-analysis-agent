import json
from pathlib import Path
base=Path('scope-hybrid-experiment');data=json.loads((base/'textblock-comparison.json').read_text(encoding='utf8'))
expected={
 ('CAT','consolidated'):('Caterpillar consolidated','consolidated',['Caterpillar Inc.','subsidiaries where there is a controlling financial interest'],[]),
 ('CAT','exclusion'):('Machinery, Power & Energy (MP&E)','non_consolidated',['Caterpillar Inc.','its subsidiaries'],['Financial Products']),
 ('CAT','segments'):('CAT reportable segments','unknown',[],[]),
 ('AAPL','consolidated'):('Apple consolidated','consolidated',['Apple Inc.','wholly owned subsidiaries'],[]),
 ('AAPL','segments'):('Apple reportable segments','unknown',['Americas','Europe','Greater China','Japan','Rest of Asia Pacific'],[]),
 ('WMT','consolidated'):('Walmart consolidated','consolidated',['Walmart','its subsidiaries'],[]),
 ('WMT','segments'):('Walmart reportable segments','unknown',['Walmart U.S.','Walmart International',"Sam's Club U.S."],[]),
}
records=[]
for company,v in data.items():
 for key,phrase in v['review_criteria']:
  rows=[r for r in v['B_rows'] if phrase.lower() in r['text'].lower()]
  if not rows:raise ValueError(f'missing {company} {key}')
  r=rows[0];name,kind,inc,exc=expected[company,key]
  records.append({'company':company,'target':key,'original_text':r['text'],'previous_text':r['previous_text'],'next_text':r['next_text'],'expected_scope_name':name,'expected_scope_type':kind,'included_entities_explicit':inc,'excluded_entities_explicit':exc,'source':r['sources'][0],'review_status':'provisional_ai_review_pending_human','reason':'unknown is conservative when the excerpt lists segments without defining one financial scope' if kind=='unknown' else 'confirm this reading against full source'})
(base/'scope-definitions-human-review.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf8')
lines=['# 七項財務範圍定義｜待人工核對','','以下預期值由 AI 初步整理，尚未經專案開發者核准；清單不是完整 Golden Set。空的涵蓋／排除欄代表片段未確認，不能視為不存在。']
for r in records:
 lines += ['',f"## {r['company']}｜{r['target']}",'',f"- 原文：{r['original_text']}",f"- 預期名稱：{r['expected_scope_name']}",f"- 預期類型：`{r['expected_scope_type']}`",f"- 明示涵蓋：{', '.join(r['included_entities_explicit']) or '未確認'}",f"- 明示排除：{', '.join(r['excluded_entities_explicit']) or '未確認'}",f"- 來源：`{r['source']['accession']}`、`{r['source']['location']}`、`{r['source']['concept']}`",'- 狀態：待人工核准']
(base/'SCOPE-HUMAN-REVIEW.zh-TW.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
