"""Acceptance-only OpenAI HTTP spending gate with a shared SQLite ledger."""
import argparse
import httpx
import json
import runpy
import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

# Integer nanodollars per token: input, output, cached input, cache write. Conservative Sol and Luna input includes possible cache writes.
RATES={"gpt-5.4-mini-2026-03-17":(750,4500,75,750),
       "gpt-6.2-sol":(5000,10000,100,5000),
       "gpt-6-luna":(125,500,10,125),
       "text-embedding-3-small":(20,0,20,20)}
LIMIT=1_000_000_000

class BudgetStop(BaseException):
    """Stop the acceptance runner before dispatching an unaffordable request."""

class Ledger:
    def __init__(self,path,limit=LIMIT):
        self.path=path
        self.limit=limit
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS calls(
                id INTEGER PRIMARY KEY, stage TEXT, model TEXT, reserved INTEGER,
                charged INTEGER, status TEXT, usage TEXT)""")

    def reserve(self,stage,model,amount):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            used=db.execute("SELECT COALESCE(SUM(COALESCE(charged,reserved)),0) FROM calls").fetchone()[0]
            if used+amount>self.limit:
                raise BudgetStop(f"USD 1.00 gate: committed {used/1e9:.6f}; next {amount/1e9:.6f}")
            return db.execute("INSERT INTO calls(stage,model,reserved,status) VALUES(?,?,?,?)",
                              (stage,model,amount,"in_flight")).lastrowid

    def settle(self,id,model,usage):
        charged=None
        status="unknown_usage"
        try:
            inputs=usage["prompt_tokens"]; outputs=usage["completion_tokens"] if RATES[model][1] else 0
            cached=(usage.get("prompt_tokens_details") or {}).get("cached_tokens",0) or 0
            writes=(usage.get("prompt_tokens_details") or {}).get("cache_write_tokens",0) or 0
            a,b,c,d=RATES[model]
            if any(type(n) is not int or n<0 for n in (inputs,outputs,cached,writes)) or cached+writes>inputs:
                raise ValueError("invalid usage")
            charged=(inputs-cached-writes)*a+outputs*b+cached*c+writes*d
            status="settled"
        except (KeyError,TypeError,ValueError):
            pass
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("UPDATE calls SET charged=?,status=?,usage=? WHERE id=?",(charged,status,json.dumps(usage),id))

def gated_send(original, ledger, stage, client, request, **kwargs):
    if request.method!="POST" or request.url.host!="api.openai.com":
        raise BudgetStop("Unrecognized acceptance API destination")
    body=request.read()
    data=json.loads(body)
    model=data.get("model")
    path=request.url.path
    if (model not in RATES or data.get("stream") or data.get("n",1)!=1
            or data.get("service_tier") not in (None,"default","auto")
            or path not in ("/v1/chat/completions","/v1/embeddings")
            or (path.endswith("/embeddings") != (model=="text-embedding-3-small"))):
        raise BudgetStop("Request is outside the acceptance pricing envelope")
    inp,out,_,_=RATES[model]
    cap=data.get("max_completion_tokens",data.get("max_tokens")) if out else 0
    if type(cap) is not int or cap<0 or (out and cap==0):
        raise BudgetStop("Missing explicit output-token bound")
    count=len(data["input"]) if not out and isinstance(data.get("input"),list) else 1
    # UTF-8 wire bytes bound ordinary text tokens; reserve protocol/schema overhead separately.
    reserve=(len(body)+4096+64*count)*inp+cap*out
    id=ledger.reserve(stage,model,reserve)
    usage=None
    try:
        response=original(client,request,**kwargs)
        response.read()
        if response.is_success:
            usage=response.json().get("usage")
        return response
    finally:
        ledger.settle(id,model,usage)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--ledger",type=Path,required=True)
    parser.add_argument("--stage",required=True)
    parser.add_argument("target",choices=("mvp","graph","one-click"))
    parser.add_argument("args",nargs=argparse.REMAINDER)
    args=parser.parse_args()
    root=Path(__file__).resolve().parents[1]
    ledger=Ledger(args.ledger)
    class MeteredClient(httpx.Client):
        def send(self,request,**kwargs):
            return gated_send(httpx.Client.send,ledger,args.stage,self,request,**kwargs)
    def child(command,**kwargs):
        expected=root/"scripts/run_s3_graph.py"
        if Path(command[1]).resolve()!=expected:
            raise BudgetStop("Unexpected child command")
        return original_run([sys.executable,str(Path(__file__).resolve()),"--ledger",str(args.ledger.resolve()),
                             "--stage",args.stage,"graph",*command[2:]],**kwargs)
    original_run=subprocess.run
    entry=root/"scripts"/{"mvp":"run_s3_mvp.py","graph":"run_s3_graph.py","one-click":"run_s3_one_click.py"}[args.target]
    sys.argv=[str(entry),*args.args]
    sys.path.insert(0,str(entry.parent))
    try:
        if args.target=="one-click":
            with patch.object(subprocess,"run",child):
                runpy.run_path(str(entry),run_name="__main__")
        elif args.target=="graph":
            import run_s3_graph
            import run_s3_mvp as engine
            sdk,chat=engine.OpenAI,engine.ChatOpenAI
            with MeteredClient(timeout=90,follow_redirects=False) as transport, patch.object(
                engine,"OpenAI",lambda **kw:sdk(http_client=transport,**kw)
            ), patch.object(engine,"ChatOpenAI",lambda **kw:chat(http_client=transport,**kw)):
                run_s3_graph.main()
        else:
            main=runpy.run_path(str(entry))["main"]
            scope=main.__globals__
            sdk,chat=scope["OpenAI"],scope["ChatOpenAI"]
            with MeteredClient(timeout=90,follow_redirects=False) as transport:
                scope["OpenAI"]=lambda **kw:sdk(http_client=transport,**kw)
                scope["ChatOpenAI"]=lambda **kw:chat(http_client=transport,**kw)
                main()
    except BudgetStop as exc:
        raise SystemExit(str(exc)) from None

if __name__=="__main__":
    main()
