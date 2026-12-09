"""Estimate only; never calls embedding or chat APIs."""
import json,os,sys
from pathlib import Path
import tiktoken
root=Path.home()/'Desktop/financial-analysis-agent';sys.path.insert(0,str(root/'scripts'))
from run_s3_mvp import paragraphs,EMBED
base=Path('mvp-holdout-prep');os.environ['TIKTOKEN_CACHE_DIR']=str(Path('scope-hybrid-experiment/tokenizer-cache').resolve())
enc=tiktoken.get_encoding('cl100k_base');rows={}
for company in ('PEP','JNJ'):
 x=json.loads((base/'results'/(company+'-offline.json')).read_text(encoding='utf8'))
 html=(base/'sources'/(company+'.html')).read_text(encoding='utf-8-sig')
 chunks=paragraphs(html,x['filing']); lengths=[len(enc.encode(p['text'])) for p in chunks]
 rows[company]={'chunks':len(chunks),'tokenizer':'cl100k_base','model':EMBED,'embedding_text_tokens':sum(lengths),
                'max_chunk_tokens':max(lengths,default=0),'input_cost_usd_at_0_02_per_million':sum(lengths)*.02/1e6,
                'limitation':'Only exact text content tokenized; excludes query embeddings and API encoding/overhead.'}
 print(company,rows[company],flush=True)
(base/'embedding-preflight.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
