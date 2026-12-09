"""Rebuild only NVDA REV embedding ranks and preserve the MVP entry fingerprint."""
import hashlib,json,runpy,time
from pathlib import Path
root=Path.home()/"Desktop/financial-analysis-agent"
ex=root/"docs/S3-simplified-mvp/experiments"
here=Path(__file__).resolve().parent
live=ex/"stage6c-mvp-live/nvda-live"
entry=root/"scripts/run_s3_mvp.py"
app=runpy.run_path(str(entry))
read=lambda p:json.loads(p.read_text(encoding="utf8"))
raw=read(live/"Q_REV_001.json")
old=read(live/"run.json")
co=read(live/"structured.json")
w=read(ex/"r2-recall-audit/trace.json")["WMT"]["INV"]
question=raw["mini_input"]["question"]
data=(live/"NVDA.html").read_bytes()
assert hashlib.sha256(data).hexdigest()==co["source_hashes"]["NVDA.html"]
docs=app["paragraphs"](data.decode("utf-8-sig"),co["filing"])
assert len(docs)==old["passages"]
app["load_dotenv"](root/".env")
client=app["OpenAI"](timeout=60,max_retries=0)
usage={}
vec=app["embed"](client,[d["text"] for d in docs]+[question],usage)
ranked=app["deduplicate_ranked"](app["rank_passages"](docs,vec[:-1],vec[-1],top_k=len(docs)),top_k=len(docs))
entries=[r["passage"] for r in ranked]
matches=[(i,s) for i,s in enumerate(entries,1) if "revenue growth in fiscal year 2025 was driven by data center compute" in s["text"].casefold()]
rank,target=matches[0]
orig=[s["id"] for s in raw["candidates"]]
rebuild=[s["id"] for s in entries[:15]]
paths=[entry, root/"scripts/run_investigation.py", root/"scripts/run_s3_full_selected_batch.py",ex.parent/"question-bank-s3-draft.json",
       ex/"stage7-costco-holdout/prototype.py",ex/"s3-stage6c-integration/stage6c_adapter.py",
       ex/"stage6c-router-holdout/frozen.py",ex/"stage6c-model-ab/run.py",ex/"stage6c-semantic-review/run.py",
       ex/"stage6c-final-output-refinement/run.py",root/"src/financial_analysis_agent/agent/evidence.py",
       root/"src/financial_analysis_agent/agent/experiments/s3_requirements.py",
       root/"src/financial_analysis_agent/agent/experiments/s3_summary.py"]
manifest={"baseline":"S3 MVP v1","kind":"audit manifest; not a git tag","files":{str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}
app["dump"](here/"MVP-v1-manifest.json",manifest)
app["dump"](here/"audit.json",{"NVIDIA":{"question":question,"original_top15":orig,"reconstructed_top15":rebuild,
      "exact_top15_match":orig==rebuild,"target":target,"rank":rank,
      "target_cosine":ranked[rank-1].get("score"),"usage":usage},
      "Walmart_INV":w})
print(rank,target["id"],ranked[rank-1].get("score"),orig==rebuild,len(set(orig)&set(rebuild)),usage,list(w))
