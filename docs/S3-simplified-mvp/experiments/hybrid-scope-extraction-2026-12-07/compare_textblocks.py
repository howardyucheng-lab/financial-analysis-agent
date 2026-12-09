import json,sys
from pathlib import Path
from zipfile import ZipFile
from textblock_chunks import scan_blocks
from candidate_reduction import strategies

base=Path('scope-hybrid-experiment');root=Path.home()/'Desktop/financial-analysis-agent'
previous=json.loads((base/'ingestion-scanner-results.json').read_text(encoding='utf8'))
archive=root/'docs/S3-simplified-mvp/experiments/s3-stage6b-cross-company/source-cache.zip'
raw={'CAT':Path('s3-formal-run/cat-fixed-recheck/CAT.html').read_bytes()}
with ZipFile(archive) as z:
 for n in ('AAPL','WMT'):raw[n]=z.read(n+'.html')
checks={
 'CAT':[('consolidated','The consolidated financial statements include the accounts of Caterpillar Inc. and its subsidiaries where we have a controlling financial interest.'),('exclusion','excluding Financial Products'),('segments','We have five operating segments, of which four are reportable segments.')],
 'AAPL':[('consolidated','The consolidated financial statements include the accounts of Apple Inc. and its wholly owned subsidiaries.'),('segments','reportable segments consist of the Americas, Europe, Greater China, Japan and Rest of Asia Pacific')],
 'WMT':[('consolidated','The Consolidated Financial Statements include the accounts of Walmart and its subsidiaries'),('segments',"The Company's operations comprise three reportable segments: Walmart U.S., Walmart International and Sam's Club U.S.")],
}
out={}
for company,html in raw.items():
 acc=previous[company]['accession']; parsed=scan_blocks(html,acc)
 # Preserve non-iXBRL inputs for C's existing fallback and special-format safety net.
 fallback=[]
 for row in previous[company]['candidates']:
  sources=[s for s in row['sources'] if s['method']!='ixbrl_textblock']
  if sources:fallback.append({**row,'sources':sources})
 allrows=parsed['candidates']+fallback
 result=strategies(allrows)
 # Original B/C selection retained. A full table is a first-class source;
 # C puts every table into a separate review queue, never silently discards it.
 tableq=[x for x in parsed['candidates'] if x['kind']=='table']
 selected=[x for x in result['C'] if x.get('kind')!='table']
 def measure(rows):
  # Count exactly what this experimental input would pass: body and both adjacent events.
  chars=sum(len(r['text'])+len(r.get('previous_text',''))+len(r.get('next_text','')) for r in rows)
  return {'count':len(rows),'text_context_est_tokens':(chars+3)//4,
   'gold':{name:sum(phrase.lower() in r['text'].lower() for r in rows) for name,phrase in checks[company]}}
 b=result['B'];c=selected+tableq
 out[company]={'B':measure(b),'C':measure(c),'C_primary':measure(selected),'C_table_review':measure(tableq),
  'source_sha256':parsed['source_sha256'],'diagnostics':parsed['diagnostics'],
  'B_rows':b,'C_rows':selected,'C_table_rows':tableq,
  'review_criteria':checks[company]}
 print(company,'B',out[company]['B'],'C',out[company]['C'],'tables',len(tableq),flush=True)
(base/'textblock-comparison.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
