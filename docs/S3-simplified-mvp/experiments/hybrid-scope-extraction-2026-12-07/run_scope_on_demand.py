import json,os,sys
from pathlib import Path
from typing import Literal
from pydantic import BaseModel
from openai.lib._parsing._completions import type_to_response_format_param
import tiktoken
from scope_on_demand import source_index,preload,collect,resolve,authorize

class Scope(BaseModel):
 scope_name:str
 scope_type:Literal['consolidated','non_consolidated','not_financial_scope','unknown']
 included_entities:list[str]
 excluded_entities:list[str]
 source_quote:str
 source_location:str
 reasoning:str
class Result(BaseModel):definitions:list[Scope]

base=Path('scope-hybrid-experiment')
data=json.loads((base/'textblock-comparison.json').read_text(encoding='utf8'))['CAT']
acc='0000018230-26-000008'
html=Path('s3-formal-run/cat-fixed-recheck/CAT.html').read_bytes()
index=source_index(data['B_rows']+data['C_rows'],acc)
dictionary=preload(html,index,acc)
saved=json.loads(Path('s3-formal-run/bc44-scope-e2e/Q_OCF_001.json').read_text(encoding='utf8'))
cat=next(c for c in saved['candidates'] if c.get('id','').endswith('p0342'))
path=cat.get('section_path',[])
query=collect([path],[],[])
all_decisions=resolve(query,dictionary,index,acc)
mpe=next((x for x in all_decisions['decisions'] if 'machinery' in x['name'].lower()),None)
# Simulated inputs: Mini extraction is NOT invoked and no claim of real inference is made.
unknown=resolve(collect([],[],['Financial Products','Fictional Unknown Scope']),dictionary,index,acc)
batch=unknown['batch']
request={'model':'gpt-6.2-sol','reasoning_effort':'medium','max_completion_tokens':12000,
 'messages':[{'role':'system','content':'Use only supplied sources. For each requested scope, return the source definition and verbatim quote, or unknown. Never infer missing information.'},
 {'role':'user','content':json.dumps(batch,ensure_ascii=False)}],
 'response_format':type_to_response_format_param(Result)}
os.environ['TIKTOKEN_CACHE_DIR']=str((base/'tokenizer-cache').resolve())
enc=tiktoken.get_encoding('o200k_base')
wire=json.dumps(request,ensure_ascii=False,separators=(',',':'))
osize=len(enc.encode(wire));cost=osize*5/1_000_000
result={'accession':acc,'source_index_entries':len(index),'dictionary':dictionary,'saved_cat_path':path,'section_path_decisions':all_decisions,
        'mpe_decision':mpe,'mpe_authorization':authorize(dictionary.get('machinery power energy')),
        'unknown_simulation':unknown,'request_token_proxy':osize,'request_tokenizer':'o200k_base; model mapping and API framing unverified',
        'input_cost_reference_usd':cost,'calls':0}
(base/'scope-source-index-cat.json').write_text(json.dumps(index,ensure_ascii=False,indent=2),encoding='utf8')
(base/'scope-preload-cat.json').write_text(json.dumps(dictionary,ensure_ascii=False,indent=2),encoding='utf8')
(base/'scope-demand-request.json').write_text(json.dumps(request,ensure_ascii=False,indent=2),encoding='utf8')
(base/'scope-on-demand-results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print('index',len(index),'dictionary',list(dictionary),'path',path)
print('mpe',json.dumps(mpe,ensure_ascii=False)[:1000])
print('unknown decisions',[(x['name'],x['action']) for x in unknown['decisions']],'batch',len(batch),'proxy_tokens',osize,'usd',cost)
