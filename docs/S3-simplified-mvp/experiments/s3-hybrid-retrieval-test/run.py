import hashlib,json,math,os,re,runpy,time,sys
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
import numpy as np
h=Path(__file__).resolve().parent
root=Path.home()/"Desktop/financial-analysis-agent"
e=root/"docs/S3-simplified-mvp/experiments"
sys.path.insert(0,str(root/"scripts"))
app=runpy.run_path(str(root/"scripts/run_s3_mvp.py"))
read=lambda p:json.loads(p.read_text(encoding="utf8"))
FY=read(e/"s3-fiscal-metadata/verification.json")
bank=read(e.parent/"question-bank-s3-draft.json")["questions"]
# Fixed cross-company financial vocabulary, chosen before candidate evaluation.
SYNONYMS={"revenue":["sales","net sales","total revenues"],"inventory":["inventories","merchandise","stock"],
          "balance":["balances","ending","balance sheet"],"management":["management","discussion","analysis"]}
def tokenize(s):
    return re.findall(r"[a-z0-9]+",re.sub(r"\bfy(\d{4})\b",r"fiscal year \1",s.casefold()))
def expanded(q):
    tokens=set(tokenize(q))
    additions=[x for key,values in SYNONYMS.items() if key in tokens for x in values]
    return q+" "+" ".join(additions)
def bm25(docs,q):
    terms=set(tokenize(q)); counts=[Counter(tokenize(x["text"])) for x in docs]
    avg=sum(sum(c.values()) for c in counts)/len(counts)
    idf={w:math.log(1+(len(counts)-sum(w in c for c in counts)+.5)/(sum(w in c for c in counts)+.5)) for w in terms}
    def score(c):
        length=sum(c.values())
        return sum(idf[w]*c[w]*2.2/(c[w]+1.2*(.25+.75*length/avg)) for w in sorted(terms))
    return app["deduplicate_ranked"]([(docs[i],score(counts[i])) for i in sorted(range(len(docs)),key=lambda i:(-score(counts[i]),i))],top_k=len(docs))
def rrf(a,b):
    scores={}; refs={}
    for ranked in (a,b):
        for i,r in enumerate(ranked,1):
            key=r["passage"]["id"];scores[key]=scores.get(key,0)+1/(60+i);refs[key]=r
    return [refs[k] for k in sorted(scores,key=lambda k:(-scores[k],k))]
def main():
    c={"NVDA":("Q_REV_001","Revenue growth in fiscal year 2025 was driven by data center compute","direct"),
       "WMT":("Q_INV_001","partially offset by increased inventories and receivables related to higher sales growth","partial"),
       "MSFT":("Q_OCF_001","Cash from operations increased $17.6 billion to $136.2 billion","direct")}
    filing={"NVDA":read(e/"stage6c-mvp-live/nvda-live/structured.json")["filing"]}
    filing["WMT"]=read(e/"s3-stage6c-integration/regression.json")["cases"]["WMT"]["Q_INV_001"]["verified_evidence"][0]
    filing["MSFT"]=read(e/"s3-stage6c-integration/e2e/holdout/result.json")["company_facts"]["filing"]
    raw={"NVDA":(e/"stage6c-mvp-live/nvda-live/NVDA.html").read_bytes()}
    for name,z in (("WMT","s3-stage6b-cross-company/source-cache.zip"),("MSFT","s3-stage6c-integration/e2e/holdout/source-cache.zip")):
        with ZipFile(e/z) as archive:raw[name]=archive.read(name+".html")
    app["load_dotenv"](root/".env")
    client=app["OpenAI"](timeout=60,max_retries=0)
    prepared={}
    for name,(qid,needle,kind) in c.items():
        m=FY[name]; assert m["target"]["status"]==m["prior"]["status"]=="verified"
        q=bank[qid]["question"]+f" FY{m['target']['fiscal_year']} FY{m['prior']['fiscal_year']} periods ending {m['target']['period_end']} and {m['prior']['period_end']}"
        docs=app["paragraphs"](raw[name].decode("utf-8-sig"),filing[name])
        cache=h/(name+".npz")
        if cache.exists():
            with np.load(cache,allow_pickle=False) as z:vec=z["vectors"]
            usage=read(h/(name+"-usage.json"))
        else:
            usage={};vec=app["embed"](client,[x["text"] for x in docs]+[q],usage)
            np.savez_compressed(cache,vectors=vec)
            (h/(name+"-usage.json")).write_text(json.dumps(usage),encoding="utf8")
        assert len(vec)==len(docs)+1
        target=[d["id"] for d in docs if needle.casefold() in d["text"].casefold()]
        assert target,(name,needle)
        prepared[name]={"docs":docs,"vec":vec,"query":q,"target":target,"kind":kind,"usage":usage,"sha256":hashlib.sha256(raw[name]).hexdigest(),"qid":qid,"metadata":m}
        print("prepared",name,len(docs),target,flush=True)
    # Freeze A/B/C settings and mappings before examining the held-out score.
    frozen={"synonyms":SYNONYMS,"rrf_k":60,"bm25":{"k1":1.2,"b":.75},"top_k":15,
            "test":"MSFT OCF held out from strategy construction","same_query":True}
    (h/"frozen.json").write_text(json.dumps(frozen,indent=2),encoding="utf8")
    out={}
    for name in ("NVDA","WMT","MSFT"):
        data=prepared[name];docs=data["docs"];vec=data["vec"];q=data["query"]
        start=time.perf_counter()
        a=app["deduplicate_ranked"](app["rank_passages"](docs,vec[:-1],vec[-1],top_k=len(docs)),top_k=len(docs))
        ta=time.perf_counter()-start
        start=time.perf_counter();b1=bm25(docs,q);tb1=time.perf_counter()-start
        start=time.perf_counter();b2=bm25(docs,expanded(q));tb2=time.perf_counter()-start
        start=time.perf_counter();c1=rrf(a,b1);tc1=time.perf_counter()-start
        start=time.perf_counter();c2=rrf(a,b2);tc2=time.perf_counter()-start
        results={}
        for key,rows,latency in (("A",a,ta),("B1",b1,tb1),("B2",b2,tb2),("C1",c1,ta+tb1+tc1),("C2",c2,ta+tb2+tc2)):
            top=[x["passage"]["id"] for x in rows[:15]]
            rank=next((i for i,x in enumerate(rows,1) if x["passage"]["id"] in data["target"]),None)
            results[key]={"rank":rank,"top15":top,"latency_seconds":latency,
                          "top15_new_vs_A":[i for i in top if i not in [x["passage"]["id"] for x in a[:15]]]}
        out[name]={"qid":data["qid"],"query":q,"expanded_query":expanded(q),"source_sha256":data["sha256"],
                   "document_count":len(docs),"target":data["target"],"target_type":data["kind"],"metadata":data["metadata"],
                   "embedding_usage":data["usage"],"results":results,"review_scope":"one source-reviewed representative; other candidates unlabelled"}
        print(name,[(k,v["rank"]) for k,v in results.items()],flush=True)
    (h/"comparison.json").write_text(json.dumps(out,indent=2),encoding="utf8")
if __name__=="__main__":main()
