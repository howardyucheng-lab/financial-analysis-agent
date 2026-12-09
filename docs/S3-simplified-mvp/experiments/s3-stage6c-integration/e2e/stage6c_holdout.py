import hashlib,json,sys
from pathlib import Path
root=Path(sys.argv[1])
prototype=root/'docs/S3-simplified-mvp/experiments/s3-stage6b-cross-company'
sys.path.insert(0,str(prototype))
from stage6b_prototype import run_company,evaluate
spec=(789019,"0000950170-25-100235","msft-20250630","2025-07-30","2025-06-30","2024-06-30")
out={"selection_reason":"New US GAAP issuer with comparative annual statements and inventory; excluded from Stage 6B development.",
     "prototype_sha256":hashlib.sha256((prototype/'stage6b_prototype.py').read_bytes()).hexdigest()}
for key,skip in [('company_facts',False),('parser_only',True)]:
 company=run_company(Path('stage6c-holdout'),'MSFT',spec,force_fallback=skip)
 company['requirements']=evaluate(company)
 out[key]=company
 print(key,[(q,x['R1']['status'],x['R1']['issues']) for q,x in company['requirements'].items()])
Path('stage6c-holdout/result.json').write_text(json.dumps(out,indent=2),encoding='utf8')
