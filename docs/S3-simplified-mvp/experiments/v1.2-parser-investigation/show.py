import json,sys
f,skip=sys.argv[1],set(sys.argv[2:]); r=json.load(open(f,encoding="utf-8"))
for t,x in r.items():
    for i,d in x["changed"].items():
        a="".join("+" if d[s][0] else "-" for s in("S0","S1","S2","S3","S0A"))
        if a[0]!=a[3] and t not in skip: print(t,i[-4:],a,d["S3"][1][:22],">".join(h[:26] for h in d["S3"][2][1:]),"|",d["text"][:200])
