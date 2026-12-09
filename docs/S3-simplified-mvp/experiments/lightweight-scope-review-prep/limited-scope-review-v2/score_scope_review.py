"""Offline classification score and explicitly limited deterministic replay."""
import json,sys,sqlite3
from pathlib import Path
root=Path.home()/'Desktop/financial-analysis-agent';sys.path.insert(0,str(root/'scripts'))
from s3_scope import authorization_role
base=Path('scope-review-prep')
cases=json.loads((base/'scope-review-frozen-inputs-v2.json').read_text(encoding='utf8'))
labels={r['case_id']:r for r in json.loads((base/'scope-review-frozen-expected.json').read_text(encoding='utf8'))}
catdefs=json.loads(Path('scope-hybrid-experiment/scope-preload-cat.json').read_text(encoding='utf8'))
catdefs={k:v['definition'] for k,v in catdefs.items()}
case_output=[];eligible=[];correct=total=0
for case in cases:
 cid=case['case_id'];saved=json.loads((base/'live-v2'/(cid+'.json')).read_text(encoding='utf8'))
 gold={x['candidate_id']:x['scope_alignment'] for x in labels[cid]['expected']};items=[]
 for item in saved['checked']['items']:
  row=item['result'];candidate=next(c for c in case['candidates'] if c['candidate_id']==item['candidate_id'])
  actual=row['scope_alignment'];expected=gold[item['candidate_id']];total+=1;correct+=int(actual==expected)
  # Only cases where a real saved Mini output nominates this evidence as direct
  # are included in the paired authorization replay. Control cases remain visible.
  paired=(cid=='CAT-OCF' or cid=='AAPL-REV-PARTIAL' or (cid=='MSFT-REV' and item['candidate_id']=='c1'))
  # Mini for MSFT-REV c1 comes from stage6c-router-holdout/mini/MSFT-REV.json;
  # IBM has no saved Mini; MSFT c2 is context and segment-only is unsupported.
  rec={'candidate_id':item['candidate_id'],'evidence_id':item['evidence_id'],'expected_scope':expected,
       'sol_scope':actual,'scope_correct':actual==expected,'quote_valid':item['valid_quote_and_source'],'paired_eligible':paired,
       'control':labels[cid]['other_controls']}
  if paired:
   source={'section_path':candidate['section_path']};quote=candidate['text']
   role,reason=authorization_role(source,{'quote':quote,'support':'direct'},'consolidated',catdefs if cid=='CAT-OCF' else {},regional_revenue=cid=='AAPL-REV-PARTIAL')
   trigger=role is None or role=='partial'
   if not item['valid_quote_and_source'] or actual in ('mismatch','unknown'):brole=None
   elif actual=='partial':brole='partial' if role in ('direct','partial') else None
   else:brole=role
   arole=brole if trigger else role
   rec.update(baseline_role=role,baseline_reason=reason,simulated_a_trigger=trigger,simulated_a_role=arole,simulated_b_role=brole,
              expected_authorization='reject' if expected=='mismatch' else expected)
   eligible.append({'case_id':cid,**rec})
  items.append(rec)
 case_output.append({'case_id':cid,'items':items,'input_tokens':saved['raw']['usage']['prompt_tokens'],
                     'output_tokens':saved['raw']['usage']['completion_tokens'],'elapsed_seconds':saved['elapsed_seconds']})
def score(which):
 r=[]
 for x in eligible:
  expect=x['expected_authorization'];actual=x[which]
  outcome=('reject' if actual is None else 'aligned' if actual=='direct' else actual)
  r.append({'case_id':x['case_id'],'candidate_id':x['candidate_id'],'expected':expect,'actual':outcome})
 return {'false_accepts':sum(x['expected']=='reject' and x['actual']!='reject' for x in r),
         'false_rejections':sum(x['expected'] in ('aligned','partial') and x['actual']=='reject' for x in r),
         'expected_partials':sum(x['expected']=='partial' for x in r),
         'partials_retained':sum(x['expected']=='partial' and x['actual']=='partial' for x in r),'rows':r}
db=sqlite3.connect('s3-formal-run/budget.sqlite')
ledger=db.execute("select charged,usage from calls where stage='limited-scope-review'").fetchall()
out={'scope_scores':{'matched':correct,'total':total,'note':'KO partial counts as different from frozen scope aligned; IBM partial differs from frozen unknown'},
     'cases':case_output,'paired_eligible_count':len(eligible),'authorization_replay':{'baseline':score('baseline_role'),'A':score('simulated_a_role'),'B':score('simulated_b_role')},
     'usage':{'calls':len(ledger),'estimated_ledger_usd':sum(x or 0 for x,_ in ledger)/1e9,'shared_committed_usd':db.execute('select sum(coalesce(charged,reserved))/1e9 from calls').fetchone()[0]},
     'limits':['Replay of selected saved evidence, not final answer E2E','MSFT p1 saved Mini used for baseline; actual Sol input had no Mini assessment','A simulates question-level results on same B input; not separate calls','Scope reference is pre-agreed; semantic correctness remains human-reviewable']}
(base/'scope-review-comparison-v2.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
print('scope',correct,'/',total,'paired',len(eligible),'usage',out['usage'])
for k,v in out['authorization_replay'].items():print(k,v['false_accepts'],v['false_rejections'],v['partials_retained'],'/',v['expected_partials'])
