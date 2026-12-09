"""Check the saved live experiment without SEC or API access."""
import json
import runpy
from pathlib import Path

folder=Path(__file__).resolve().parent
live=folder/"nvda-live"
app=runpy.run_path(str(folder/"run_s3_mvp.py"))
read=lambda p:json.loads(p.read_text(encoding="utf8"))
company=read(live/"structured.json")
questions=sorted(live.glob("Q_*.json"))
assert len(questions)==4
source=(live/"NVDA.html").read_text(encoding="utf-8-sig")
docs=app["paragraphs"](source,company["filing"])
target="revenue growth in fiscal year 2025 was driven by data center compute"
hits=[d["id"] for d in docs if target in d["text"].casefold()]
claims=0
for path in questions:
    r=read(path)
    assert r["status"]=="completed"
    assert all(x["source_urls"] and x["period"] and x["unit"] for x in r["financial_metrics"])
    assert r["information_gaps"]==r["registry"]["unconfirmed"]
    assert not r["registry"]["validation_issues"]
    ids={s["id"] for s in r["evidence"]}
    for c in r["claims"]:
        assert c["evidence_ids"] and set(c["evidence_ids"])<=ids
    claims+=len(r["claims"])
    if path.stem=="Q_REV_001":
        assert hits and not (set(hits)&{d["id"] for d in r["candidates"]})
print("4 validated outputs,",claims,"existing citations; revenue target in corpus, outside top 15:",hits)
