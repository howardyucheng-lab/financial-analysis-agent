import json,sys
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from fiscal_metadata import resolve
import run_s3_mvp as app
e=Path.home()/"Desktop/financial-analysis-agent/docs/S3-simplified-mvp/experiments/stage6c-mvp-live/nvda-live"
company=json.loads((e/"structured.json").read_text(encoding="utf8"))
bank=json.loads((app.EX.parent/"question-bank-s3-draft.json").read_text(encoding="utf8"))["questions"]
meta=json.loads(Path("fiscal-metadata/verification.json").read_text(encoding="utf8"))["NVDA"]
captured={}
app.embed=lambda client,texts,record:(captured.setdefault("query",texts[0]) or None, np.array([[1.0]]))[1]
app.rank_passages=lambda *args,**kwargs:[({"id":"x","text":"A","source_url":"https://example.org","ticker":"NVDA","accession":"a"},1)]
app.deduplicate_ranked=lambda rows,top_k:[{"passage":r[0],"score":r[1]} for r in rows]
def fake_invoke(model,effort,budget,output,prompt,payload,record):
    if model==app.MINI and "question_sufficiency" in payload:
        captured["final"]=payload
        return {"claims":[],"open_questions":[]}
    return {"passages":{"p1":{"relevance":"highly_relevant","reason":"r","limitation":""}},
            "requirement_evaluations":[{"requirement_id":"R2","status":"partial","evidence_indices":[1],"reason":"r"}],
            "links":[{"requirement_id":"R2","evidence_index":1,"source_basis":"net_sales","role":"partial","source_quote":"A","limitation":"regional"}]}
app.invoke=fake_invoke
args=SimpleNamespace(fiscal_metadata=meta,current="2025-01-26",prior="2024-01-28")
record={}
app.run_question("Q_REV_001",bank["Q_REV_001"],company,[],np.array([]),None,args,record)
assert "FY2025" in captured["query"] and "FY2024" in captured["query"]
assert captured["final"]["comparison_period"]==meta
assert captured["query"]==record["retrieval_query"]
print("Verified query and final payload use identical source-backed labels")
unverified=resolve(meta["target"],None,"2025-01-26","2024-01-28",2025,2024)
assert unverified["prior"]["status"]=="unverified"
