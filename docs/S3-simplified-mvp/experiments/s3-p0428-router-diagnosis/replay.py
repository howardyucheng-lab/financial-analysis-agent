import json,sys
from pathlib import Path
root=Path.home()/"Desktop/financial-analysis-agent"
exp=root/"docs/S3-simplified-mvp/experiments"
sys.path.insert(0,str(exp/"stage6c-router-holdout"))
from frozen import flags,conflicts
d=json.loads((exp/"stage6c-mvp-live/nvda-live/Q_REV_001.json").read_text(encoding="utf8"))
mini=d["mini"]["parsed"]
r2,=mini["requirement_evaluations"]
links=[x for x in mini["links"] if x["requirement_id"]=="R2"]
p,= [x for x in links if x["evidence_index"]==12]
assert d["candidates"][11]["id"].endswith("-p0428")
req=d["registry"]["requirements"][1]["description"]
result=flags(req,r2,links)
assert result==d["routing"]=={"T1":False,"T2":False,"T3":False}
assert p["source_basis"]=="net_sales" and p["role"]=="partial"
assert mini["passages"]["p12"]["relevance"]=="highly_relevant"
eid=d["candidates"][11]["id"]
assert eid in d["registry"]["requirements"][1]["llm_evaluation"]["evidence_ids"]
assert eid in d["final_input"]["evidence_authorization"]["R2"]["spans"]
assert eid in [x["id"] for x in d["final_input"]["evidence"]]
assert not any(eid in c["evidence_ids"] for c in d["claims"])
report={"requirement":req,"requirement_assessment":r2,"passage_id":eid,
        "passage":d["candidates"][11],"review":mini["passages"]["p12"],"link":p,
        "target":"sales","cited_bases":sorted({x["source_basis"] for x in links if x["evidence_index"] in r2["evidence_indices"] and x["role"] in {"partial","direct"}}),
        "sales_conflicts":sorted(conflicts["sales"]),"flags":result,
        "authorized":True,"present_in_final_input":True,"cited_by_final":False}
Path(__file__).with_name("diagnosis.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf8")
print(json.dumps({k:v for k,v in report.items() if k not in ("passage","review","link")},indent=2))
