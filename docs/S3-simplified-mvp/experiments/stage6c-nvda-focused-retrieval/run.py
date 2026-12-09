import json,runpy,sys
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import math,re
from collections import Counter
repo=Path.home()/"Desktop/financial-analysis-agent"
e=repo/"docs/S3-simplified-mvp/experiments"
h=Path(__file__).resolve().parent
live=e/"stage6c-mvp-live/nvda-live"
a=runpy.run_path(str(repo/"scripts/run_s3_mvp.py"))
read=lambda p:json.loads(p.read_text(encoding="utf8"))
co=read(live/"structured.json")
baseline=read(live/"Q_REV_001.json")
question=read(e.parent/"question-bank-s3-draft.json")["questions"]["Q_REV_001"]
docs=a["paragraphs"]((live/"NVDA.html").read_text(encoding="utf-8-sig"),co["filing"])
focus="FY2025 company-wide revenue growth drivers discussed by management in MD&A"
a["load_dotenv"](repo/".env")
client=a["OpenAI"](timeout=60,max_retries=0)
cache=h/"vectors.npz"
u={}
if cache.exists():
    with np.load(cache) as z:v=z["vectors"]
    u=read(h/"embedding-usage.json")
else:
    v=a["embed"](client,[s["text"] for s in docs]+[question["question"],focus],u)
    np.savez_compressed(cache,vectors=v)
    a["dump"](h/"embedding-usage.json",u)
def ranked(q):
    return a["deduplicate_ranked"](a["rank_passages"](docs,v[:-2],q,top_k=len(docs)),top_k=len(docs))
original,focused=ranked(v[-2]),ranked(v[-1])
target="0001045810-25-000023-live-p0387"
def rank(xs):return next((i for i,r in enumerate(xs,1) if r["passage"]["id"]==target),None)
def top(xs):return [r["passage"]["id"] for r in xs[:15]]
merged=[];seen=set()
for i in range(15):
    for group in (original,focused):
        r=group[i]; eid=r["passage"]["id"]
        if eid not in seen:
            seen.add(eid);merged.append(r)
merged=merged[:15]
def tokenize(text):
    return re.findall(r"[a-z0-9]+",re.sub(r"\bfy(\d{4})\b",r"fiscal year \1",text.casefold()))
terms=set(tokenize(focus))
freqs=[Counter(tokenize(d["text"])) for d in docs]
avg=sum(sum(t.values()) for t in freqs)/len(freqs)
idf={w:math.log(1+(len(freqs)-sum(w in f for f in freqs)+.5)/(sum(w in f for f in freqs)+.5)) for w in terms}
def bm25(f):
    return sum(idf[w]*f[w]*2.2/(f[w]+1.2*(.25+.75*sum(f.values())/avg)) for w in sorted(terms))
lexical=a["deduplicate_ranked"]([(docs[i],bm25(freqs[i]))
    for i in sorted(range(len(docs)),key=lambda i:(-bm25(freqs[i]),i))],top_k=len(docs))
fusion={}
for method in (focused,lexical):
    for i,r in enumerate(method,1):
        eid=r["passage"]["id"]
        if eid not in fusion:fusion[eid]=[0,r]
        fusion[eid][0]+=1/(60+i)
hybrid=[r for _,r in sorted(fusion.values(),key=lambda pair:-pair[0])]
report={"focus_query":focus,"embedding":u,"original_rank":rank(original),"focus_rank":rank(focused),
        "merged_rank":rank(merged),"original_matches_live":top(original)==[r["id"] for r in baseline["candidates"]],
        "original_top15":top(original),"focus_top15":top(focused),"merged_top15":top(merged),
        "bm25_rank":rank(lexical),"rrf_rank":rank(hybrid),"rrf_top15":top(hybrid)}
a["dump"](h/"retrieval.json",report)
print("retrieval",report,flush=True)
picked=merged if rank(merged) is not None else hybrid[:15]
if rank(picked) is not None and "--retrieval-only" not in sys.argv and not (h/"answer.json").exists():
    # Reuse production question flow with fixed, already computed candidates only.
    fn=a["run_question"]
    g=fn.__globals__
    g["embed"]=lambda client,texts,usage: np.array([v[-2]])
    g["rank_passages"]=lambda *args,**kw: [(r["passage"],r["score"]) for r in picked]
    output={}
    try:
        fn("Q_REV_001",question,co,docs,v[:-2],client,
           SimpleNamespace(prior="2024-01-28",current="2025-01-26",prior_fy=2024,fy=2025),output)
    finally:
        a["dump"](h/"answer.json",output)
    print(output.get("claims"),flush=True)
