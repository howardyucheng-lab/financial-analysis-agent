"""A/B: run the formal front half with frozen vs new concept discovery, served from saved SEC files."""
import importlib.util, io, json, os, sys, shutil
from pathlib import Path
from unittest.mock import patch
ROOT=Path(sys.argv[1]); S=Path(sys.argv[2]); EX=ROOT/"docs/S3-simplified-mvp/experiments"
sys.path.insert(0,str(ROOT/"scripts"))
import run_s3_mvp as app
spec=importlib.util.spec_from_file_location("frozen_discovery",S/"old/s3_concept_discovery_frozen.py")
frozen=importlib.util.module_from_spec(spec); spec.loader.exec_module(frozen)
new_process=app.process_concept_candidates
pre=json.loads((EX/"three-company-golden-preflight/filings.json").read_bytes())
src=json.loads((EX/"unp-orcl-offline-preflight/sources.json").read_bytes())["companies"]
cases={}
for t in ("UNP","ORCL"):
    f=pre[t]; s=src[t]
    served={f["url"]:EX/"three-company-golden-preflight/sources"/f"{t}.html"}
    for k in ("company_facts","submissions","prior_10k"): served[s[k]["url"]]=ROOT/s[k]["file"]
    cases[t]=(f,served)
for t,d in (("MDLZ","mdlz-holdout-e2e/live-01"),("SBUX","sbux-source-replay-e2e/live-01"),("PEP","pep-one-click-candidate-acceptance/live-01")):
    folder=EX/d; st=json.loads((folder/"settings.json").read_bytes()); meta=json.loads((folder/"fiscal-metadata.json").read_bytes())
    dl=json.loads((folder/"download.json").read_bytes())
    prior_url=meta["prior"]["source_url"]; _,compact,doc=prior_url.rsplit("/",3)[1:]
    acc=f"{compact[:10]}-{compact[10:12]}-{compact[12:]}"
    sub={"cik":st["cik"],"filings":{"recent":{"form":["10-K"],"reportDate":[st["prior"]],"filingDate":[st["filed"][:4]+"-01-01" if False else "1900-01-01"],
         "accessionNumber":[acc],"primaryDocument":[doc]}}}
    subfile=S/f"{t}-submissions.json"; subfile.write_text(json.dumps(sub))
    served={dl["html"]["url"]:folder/f"{t}.html",dl["json"]["url"]:folder/f"{t}.json",prior_url:folder/f"{t}-prior-10k.html",
            f"https://data.sec.gov/submissions/CIK{st['cik']:010d}.json":subfile}
    cases[t]=({k:st[k] for k in ("cik","accession","stem","filed","current","prior")},served)
out={}
for variant,proc in (("frozen",frozen.process),("new",new_process)):
    for t,(f,served) in cases.items():
        def local(req,**kw):
            url=getattr(req,"full_url",req)
            if url not in served: raise RuntimeError("blocked "+url)
            b=io.BytesIO(served[url].read_bytes()); b.status=200; return b
        o=S/"ab"/variant/t
        if o.exists(): shutil.rmtree(o)
        o.parent.mkdir(parents=True,exist_ok=True)
        args=app.parse_arguments(["--ticker",t,"--cik",str(f["cik"]),"--accession",f["accession"],"--stem",f["stem"],
              "--filed",f["filed"],"--current",f["current"],"--prior",f["prior"],"--output",str(o)])
        ctx=app.company_context(args)
        with patch.object(app,"urlopen",local), patch.object(app,"process_concept_candidates",proc), patch.dict(os.environ,{"OPENAI_API_KEY":""}):
            app.company_acquisition(ctx); app.company_validation(ctx); app.company_screening(ctx); app.company_selection(ctx)
        sc=json.loads((o/"screening.json").read_bytes())
        out.setdefault(t,{})[variant]={"facts":sorted((x["name"],x["period_end"],x["concept"],x["value"]) for x in sc["selected_facts"]),
            "signals":{x["name"]:x["status"] for x in sc["screening"]["signals"]},
            "questions":args.questions,"pending":len(json.loads((o/"pending_concept_mappings.json").read_bytes())),
            "diag":sorted(x["category"] for x in sc["original_mismatches"]),
            "fiscal":[args.fiscal_metadata[k]["status"] for k in ("prior","target")]}
(S/"ab-summary.json").write_text(json.dumps(out,indent=1,default=str))
for t,v in out.items():
    a,b=v["frozen"],v["new"]
    diff={k:(a[k],b[k]) for k in a if a[k]!=b[k]}
    print(t,"fiscal",b["fiscal"],"IDENTICAL" if not diff else "CHANGED: "+", ".join(diff))
