"""Compare offline output with manually transcribed SEC statement values."""
import json
from pathlib import Path
base=Path('mvp-holdout-prep')
references={
 'PEP':{'source':'https://www.sec.gov/Archives/edgar/data/77476/000007747626000007/pep-20251227.htm',
        'statements':{'revenue':{'2024-12-28':91854,'2025-12-27':93925},'operating_income':{'2024-12-28':12887,'2025-12-27':11498},
                      'inventory':{'2024-12-28':5306,'2025-12-27':5845},'operating_cash_flow':{'2024-12-28':12507,'2025-12-27':12087}},
        'scope_notes':{'interest_expense':'Reported row is Net interest expense and other (919, 1121); includes effects of interest rates on cash; not proven equivalent to standalone interest expense.',
                       'net_income':'Selected NetIncomeLoss (9578, 8240) is attributable to PepsiCo; total net income is 9626, 8295.'}},
 'JNJ':{'source':'https://www.sec.gov/Archives/edgar/data/200406/000020040626000016/jnj-20251228.htm',
        'statements':{'revenue':{'2024-12-29':88821,'2025-12-28':94193},'inventory':{'2024-12-29':12444,'2025-12-28':14191},
                      'accounts_receivable':{'2024-12-29':14842,'2025-12-28':17178},'operating_cash_flow':{'2024-12-29':24266,'2025-12-28':24530}},
        'scope_notes':{'net_income':'Consolidated earnings 14066, 26804; original statement context must be preserved.'}}}
output={}
for co,ref in references.items():
 x=json.loads((base/'results'/(co+'-offline.json')).read_text(encoding='utf8'))
 facts={(f['name'],f['period_end']):f for f in x['selected_facts']};rows=[]
 for metric,years in ref['statements'].items():
  for end,value in years.items():
   fact=facts.get((metric,end));actual=fact['value'] if fact else None
   rows.append({'metric':metric,'period_end':end,'expected_usd':value*1_000_000,'actual_usd':actual,
                'result':'data_unavailable' if fact is None else 'matches_amount' if actual==value*1_000_000 else 'mismatch',
                'source_url':fact.get('source_url') if fact else None})
 output[co]={'amount_checks':rows,'scope_notes':ref['scope_notes'],'sec_source':ref['source'],
             'reference_status':'AI transcribed from primary source; independent human confirmation pending',
             'negative_result_rule':'Unavailable is not equal to zero or proof filing lacks a fact.'}
(base/'reference-numeric-comparison.json').write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf8')
for co,x in output.items():print(co,[(r['metric'],r['period_end'],r['result']) for r in x['amount_checks']])
