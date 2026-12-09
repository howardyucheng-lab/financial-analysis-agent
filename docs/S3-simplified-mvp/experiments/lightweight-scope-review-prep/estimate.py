import json,os
from pathlib import Path
import tiktoken
data=json.loads(Path('scope-review-prep/scope-review-cases.json').read_text(encoding='utf8'))
os.environ['TIKTOKEN_CACHE_DIR']=str(Path('scope-hybrid-experiment/tokenizer-cache').resolve())
enc=tiktoken.get_encoding('o200k_base')
out=[]
for c in data['cases']:
 payload={'question':c['question'],'target_scope':c['target_scope'],'candidates':c['sources']}
 tokens=len(enc.encode(json.dumps(payload,ensure_ascii=False,separators=(',',':'))))
 out.append({'case_id':c['case_id'],'payload_proxy_tokens':tokens,'sources':len(c['sources'])})
print(json.dumps(out,indent=2))
print('payload total:',sum(r['payload_proxy_tokens'] for r in out))
Path('scope-review-prep/token-estimates.json').write_text(json.dumps(out,indent=2),encoding='utf8')
