import json
import anchor as A, common as C
D=json.load(open(A.HERE/"dossiers.json",encoding="utf-8")); cache={}
for d in D:
    run=(C.EXP/d["records"][0]).parent; f=run/(d["ticker"]+".html"); f=f if f.exists() else C.EXP/C.FILES[d["ticker"]]
    if f not in cache:
        x=A.facts(f.read_text(encoding="utf-8-sig")); cur,pr=A.periods(x); cache[f]=(A.table(x,cur,pr),A.table(x,cur,pr,True),cur)
    tab,dims,cur=cache[f]; con=A.METRIC.get(d["qid"])
    p=A.probe(max(d["quotes"],key=len),tab,dims,con); d["anchor"]={"quote":p[0],"local_clash":p[1],"text":A.probe(d["text"],tab,dims,con)[0],"before":A.probe(" ".join(d["before"]),tab,dims,con)[0],"period":cur}
    print(d["ticker"],d["qid"],d["id"],cur,p,"| para",d["anchor"]["text"],"| before",d["anchor"]["before"])
json.dump(D,open(A.HERE/"dossiers.json","w",encoding="utf-8"),indent=1,ensure_ascii=False)
