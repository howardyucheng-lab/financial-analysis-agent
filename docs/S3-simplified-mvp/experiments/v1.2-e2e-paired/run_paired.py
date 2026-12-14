"""Paired end-to-end run of the frozen S3 engine with retrieval A (baseline) or F (candidate).

The engine file is not modified. It is loaded with runpy and four functions are replaced in its own globals:
  fetch               serve the saved 10-K and Company Facts (identical bytes for both arms)
  embed               return cached vectors (same model); abort on any text not in the cache, so no embedding calls
  question_retrieval  F only: question + FY<target>, standalone headings excluded, refill to Top 15
  invoke              budget gate (preflight: refuse every call)

  python run_paired.py preflight            # free: no LLM, no embeddings; compares Top 15 with the offline A/F lists
  python run_paired.py run --arm A|F --mode forced|natural --tag run1 [--questions ...]
"""

import argparse
import hashlib
import json
import runpy
import shutil
import sys
import time
from pathlib import Path

import numpy as np
import tiktoken

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
EXP = HERE.parent
BASE = EXP / "v1.1-baseline"
CACHE = EXP / "v1.2-retrieval-granularity" / "cache"
COMPANIES = ["RTX", "DVN", "CF"]
QUESTIONS = ["Q_REV_001", "Q_OPI_001", "Q_OPM_001", "Q_NET_001", "Q_OCF_001", "Q_INV_001", "Q_INT_001"]
CAP_USD = 1.00
# Conservative USD per million tokens (input, output), from scripts/s3_acceptance_budget.py.
GATE_RATES = {"gpt-5.4-mini-2026-03-17": (0.75, 4.5), "gpt-6.2-sol": (5.0, 10.0)}
# Billing rates used for reporting actual spend (as in the earlier acceptance audit).
BILL_RATES = {"gpt-5.4-mini-2026-03-17": (0.75, 4.5), "gpt-6.2-sol": (2.0, 10.0)}
LEDGER = HERE / "llm-ledger.json"
ENC = tiktoken.get_encoding("o200k_base")

sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]
APP = runpy.run_path(str(ROOT / "scripts/run_s3_mvp.py"))
G = APP["main"].__globals__  # the engine's live globals; replacing names here changes what the engine calls
ORIGINAL = {k: G[k] for k in ("fetch", "embed", "question_retrieval", "invoke")}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def engine_fingerprint():
    files = sorted((ROOT / "scripts").glob("*.py")) + sorted((ROOT / "scripts").glob("s3_*/**/*.py"))
    h = hashlib.sha256()
    for f in files:
        h.update(f.relative_to(ROOT).as_posix().encode() + b"\0" + f.read_bytes())
    return h.hexdigest()


# ---------------------------------------------------------------- inputs
def make_fetch(ticker):
    src = BASE / f"live-{ticker}"

    def fetch(args, out):
        stats = {}
        for ext in ("html", "json"):
            path = src / f"{ticker}.{ext}"
            shutil.copyfile(path, out / f"{ticker}.{ext}")
            stats[ext] = {"source": f"saved:{path.relative_to(EXP).as_posix()}", "sha256": sha(path), "bytes": path.stat().st_size}
        G["dump"](out / "download.json", stats)
    return fetch


def vector_table(ticker):
    """Cached document matrix (by text digest) and query vectors (by exact query text)."""
    z = np.load(CACHE / f"{ticker}.npz", allow_pickle=False)
    s = json.loads((BASE / f"live-{ticker}" / "settings.json").read_text(encoding="utf-8"))
    fy = json.loads((BASE / f"live-{ticker}" / "fiscal-metadata.json").read_text(encoding="utf-8"))
    bank = json.loads((EXP.parent / "question-bank-s3-draft.json").read_text(encoding="utf-8"))["questions"]
    suffix = f" FY{fy['target']['fiscal_year']} FY{fy['prior']['fiscal_year']} periods ending {s['current']} and {s['prior']}"
    queries = {bank[q]["question"] + suffix: v for q, v in zip(z["qids"], z["queries"])}
    e = np.load(CACHE / "target-year-queries.npz", allow_pickle=False)
    queries.update(zip(map(str, e["texts"]), e["vectors"]))
    return {"digest": str(z["digest"]), "docs": z["docs"], "queries": queries}


def make_embed(table, log):
    def embed(client, texts, record):
        digest = hashlib.sha256("\n\x00".join(texts).encode()).hexdigest()
        if len(texts) > 1:
            if digest != table["digest"]:
                raise SystemExit("document texts differ from the cached corpus; refusing to embed")
            out = table["docs"]
        else:
            if texts[0] not in table["queries"]:
                raise SystemExit(f"query not cached; refusing to embed: {texts[0]!r}")
            out = np.asarray([table["queries"][texts[0]]], dtype=np.float32)
        record.update(calls=0, tokens=0, seconds=0.0, source="cached vectors (text-embedding-3-small)", digest=digest)
        log.append({"texts": len(texts), "digest": digest[:12]})
        return out
    return embed


# ---------------------------------------------------------------- candidate retrieval F
def own_heading(doc):
    path = doc.get("section_path") or []
    n = lambda s: " ".join(s.split()).strip(" .:").casefold()  # noqa: E731
    return bool(path) and n(doc["text"]) == n(path[-1])


def question_retrieval_f(ctx):
    """Copy of the frozen question_retrieval with only the F query text and the heading filter changed."""
    args, question, docs, vectors, client, rows, rec = ctx.args, ctx.question, ctx.docs, ctx.vectors, ctx.client, ctx.rows, ctx.rec
    fy_info = args.fiscal_metadata["target"]
    query_text = question["question"]
    if fy_info["status"] == "verified":
        query_text += f" FY{fy_info['fiscal_year']}"
    rec["retrieval_query"] = query_text
    rec["retrieval_configuration"] = "F"
    rec["fiscal_metadata"] = args.fiscal_metadata
    query = G["embed"](client, [query_text], rec.setdefault("query_embedding", {}))[0]
    start = time.perf_counter()
    ranked = G["deduplicate_ranked"](G["rank_passages"](docs, vectors, query, top_k=len(docs)), top_k=len(docs))
    excluded = [r["passage"]["id"] for r in ranked if own_heading(r["passage"])]
    candidates = [r["passage"] for r in ranked if not own_heading(r["passage"])][:15]
    rec["excluded_headings_ranked_above_cutoff"] = [i for i in excluded if any(
        r["passage"]["id"] == i for r in ranked[:15 + len(excluded)])]
    candidates, expansion = G["expand_context"](candidates, docs)
    if expansion:
        rec["context_expansion"] = expansion
    rec.update(retrieval_seconds=time.perf_counter() - start, candidates=candidates, structured_rows=rows)
    ctx.candidates = candidates


# ---------------------------------------------------------------- LLM gate
class Ledger:
    def __init__(self):
        self.data = json.loads(LEDGER.read_text(encoding="utf-8")) if LEDGER.exists() else {"cap_usd": CAP_USD, "calls": []}

    @property
    def committed(self):
        return sum(c["charged_gate_usd"] for c in self.data["calls"])

    def save(self):
        LEDGER.write_text(json.dumps(self.data, indent=1), encoding="utf-8")


def make_invoke(ledger, label, refuse):
    def invoke(model, effort, budget, output, prompt, payload, record):
        if refuse:
            raise RuntimeError("preflight: LLM calls are disabled")
        rin, rout = GATE_RATES[model]
        est_in = len(ENC.encode(prompt)) + len(ENC.encode(json.dumps(payload, ensure_ascii=False))) + 200
        reserve = (est_in * rin + budget * rout) / 1e6
        if ledger.committed + reserve > CAP_USD:
            raise SystemExit(f"budget gate: committed {ledger.committed:.4f} + reserve {reserve:.4f} > {CAP_USD}")
        try:
            return ORIGINAL["invoke"](model, effort, budget, output, prompt, payload, record)
        finally:
            u = record.get("usage") or {}
            i, o = u.get("input_tokens", 0), u.get("output_tokens", 0)
            charged = (i * rin + o * rout) / 1e6 if u else reserve  # unknown usage: keep the reservation
            bill = (i * BILL_RATES[model][0] + o * BILL_RATES[model][1]) / 1e6 if u else None
            ledger.data["calls"].append({"label": label, "model": model, "input_tokens": i, "output_tokens": o,
                                         "seconds": round(record.get("seconds", 0), 2), "charged_gate_usd": charged,
                                         "billing_usd": bill, "usage_known": bool(u)})
            ledger.save()
    return invoke


# ---------------------------------------------------------------- runs
def run_one(ticker, arm, mode, out, refuse, questions):
    s = json.loads((BASE / f"live-{ticker}" / "settings.json").read_text(encoding="utf-8"))
    argv = [f"--{k}={s[k]}" for k in ("ticker", "accession", "stem", "filed", "current", "prior", "cik")]
    if mode == "forced":
        argv += ["--questions", *questions]
    argv += ["--output", str(out)]
    log, ledger = [], Ledger()
    G["fetch"] = make_fetch(ticker)
    G["embed"] = make_embed(vector_table(ticker), log)
    G["question_retrieval"] = question_retrieval_f if arm == "F" else ORIGINAL["question_retrieval"]
    G["invoke"] = make_invoke(ledger, f"{out.name}", refuse)
    start = time.perf_counter()
    try:
        G["main"](argv)
        exit_code = 0
    except SystemExit as e:
        exit_code = e.code
    finally:
        G.update(ORIGINAL)
    meta = {"ticker": ticker, "arm": arm, "mode": mode, "seconds": round(time.perf_counter() - start, 1), "exit": exit_code,
            "engine_fingerprint": engine_fingerprint(), "embedding_lookups": log,
            "inputs": {f: sha(out / f) for f in (f"{ticker}.html", f"{ticker}.json") if (out / f).exists()},
            "fiscal_metadata_sha256": sha(out / "fiscal-metadata.json") if (out / "fiscal-metadata.json").exists() else None}
    (out / "paired-meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    return meta


def preflight():
    offline = json.loads((EXP / "v1.2-retrieval-granularity/fresh2/results-fresh2.json").read_text(encoding="utf-8"))
    report, ok = {"engine_fingerprint": engine_fingerprint(), "cases": {}, "runs": {}}, True
    root = HERE / "preflight"
    if root.exists():
        shutil.rmtree(root)
    for t in COMPANIES:
        for arm in ("A", "F"):
            out = root / f"{arm}-{t}"
            meta = run_one(t, arm, "forced", out, refuse=True, questions=QUESTIONS)
            report["runs"][f"{arm}-{t}"] = {k: meta[k] for k in ("exit", "inputs", "fiscal_metadata_sha256", "seconds")}
            for q in QUESTIONS:
                r = json.loads((out / f"{q}.json").read_text(encoding="utf-8"))
                top = [c["id"] for c in r.get("candidates", []) if c.get("retrieval_method") != "context_expansion"]
                want = offline[f"{t}/{q}"]["lists"][arm]
                same = top == want
                ok &= same
                report["cases"][f"{arm}-{t}/{q}"] = {"same_top15": same, "n": len(top), "query": r.get("retrieval_query"),
                                                     "expanded": sum(c.get("retrieval_method") == "context_expansion" for c in r.get("candidates", [])),
                                                     "llm_refused": "evaluation_error" in r}
        a, f = report["runs"][f"A-{t}"], report["runs"][f"F-{t}"]
        same_inputs = a["inputs"] == f["inputs"] and a["fiscal_metadata_sha256"] == f["fiscal_metadata_sha256"]
        report["runs"][f"{t}-identical_inputs"] = same_inputs
        ok &= same_inputs
    report["embedding_calls"] = 0
    report["llm_calls"] = len(Ledger().data["calls"])
    report["passed"] = bool(ok) and report["llm_calls"] == 0
    (HERE / "preflight-report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print("preflight passed" if report["passed"] else "preflight FAILED",
          sum(v["same_top15"] for v in report["cases"].values()), "/", len(report["cases"]), "lists identical")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("phase", choices=["preflight", "run"])
    p.add_argument("--arm", choices=["A", "F"])
    p.add_argument("--mode", choices=["forced", "natural"], default="forced")
    p.add_argument("--tag", default="run1")
    p.add_argument("--companies", nargs="+", default=COMPANIES)
    p.add_argument("--questions", nargs="+", default=QUESTIONS)
    a = p.parse_args()
    if a.phase == "preflight":
        return preflight()
    assert json.loads((HERE / "preflight-report.json").read_text(encoding="utf-8"))["passed"], "run the preflight first"
    for t in a.companies:
        out = HERE / "runs" / a.tag / f"{a.arm}-{a.mode}-{t}"
        meta = run_one(t, a.arm, a.mode, out, refuse=False, questions=a.questions)
        print(out.name, meta["exit"], meta["seconds"], "s; committed (gate) USD", round(Ledger().committed, 4), flush=True)


if __name__ == "__main__":
    main()
