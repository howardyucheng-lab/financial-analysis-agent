import ast,json,os,sys
from pathlib import Path
from typing import Literal
from pydantic import BaseModel
from openai.lib._parsing._completions import type_to_response_format_param
import tiktoken
from context_builder import build,assemble

class Scope(BaseModel):
 scope_name:str
 scope_type:Literal['consolidated','non_consolidated','not_financial_scope','unknown']
 included_entities:list[str]
 excluded_entities:list[str]
 source_quote:str
 source_location:str
 reasoning:str
class Result(BaseModel):definitions:list[Scope]

base=Path('scope-hybrid-experiment');data=json.loads((base/'textblock-comparison.json').read_text(encoding='utf8'))
prior=json.loads((base/'ingestion-scanner-results.json').read_text(encoding='utf8'))
tree=ast.parse((base/'run_sol.py').read_text(encoding='utf8'))
prompt=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='prompt' for t in n.targets))
os.environ['TIKTOKEN_CACHE_DIR']=str((base/'tokenizer-cache').resolve())
enc=tiktoken.get_encoding('o200k_base')
summary={}
for company,entry in data.items():
 blocks,warnings=build(entry['B_rows'])
 format_rows=[r for r in prior[company]['candidates'] if any(s['method']=='existing_definition_format' for s in r['sources'])]
 payload=assemble(blocks,format_rows)
 user=json.dumps(payload,ensure_ascii=False)
 request={'model':'gpt-6.2-sol','reasoning_effort':'medium','max_completion_tokens':12000,'messages':[{'role':'system','content':prompt},{'role':'user','content':user}],'response_format':type_to_response_format_param(Result)}
 wire=json.dumps(request,ensure_ascii=False,separators=(',',':'))
 counts={'serialized_request_o200k_tokens':len(enc.encode(wire)),'system_prompt_o200k_tokens':len(enc.encode(prompt)),'user_content_o200k_tokens':len(enc.encode(user)),'schema_o200k_tokens':len(enc.encode(json.dumps(request['response_format'],ensure_ascii=False,separators=(',',':')))),'block_count':len(blocks),'events':sum(len(g['events']) for g in blocks),'format_extras':len(payload['additional_definition_candidates']),'numeric_omissions':sum(w.get('omitted_cells',[])!=[] for w in warnings)}
 # Reference ledger rates only; request wire tokens do not include unknown API framing.
 counts['input_cost_reference_usd']=counts['serialized_request_o200k_tokens']*5/1_000_000
 (base/(company+'-scope-request.json')).write_text(json.dumps(request,ensure_ascii=False,indent=2),encoding='utf8')
 (base/(company+'-context-warnings.json')).write_text(json.dumps(warnings,ensure_ascii=False,indent=2),encoding='utf8')
 summary[company]=counts;print(company,counts,flush=True)
(base/'context-token-summary.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
