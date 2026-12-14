"""Offline retrieval comparison: A vector, B BM25, C RRF, D1 neighbour expansion, D2 budgeted neighbours.

  python run.py prepare   # build corpora, reuse or (capped) compute embeddings, freeze labels
  python run.py run       # rankings and metrics, after labels are frozen

Coverage only: nothing here nominates or authorizes evidence. The frozen engine is imported, not changed.
"""

import hashlib
import json
import math
import re
import runpy
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import tiktoken

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
E = HERE.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]
app = runpy.run_path(str(ROOT / "scripts/run_s3_mvp.py"))
from s3_context_expansion import expand as bc58_expand  # noqa: E402
from s3_scope import LOCAL_SCOPE_TERM  # noqa: E402
from financial_analysis_agent.agent.evidence import duplicate_key  # noqa: E402

read = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))  # noqa: E731
CAP_USD, PRICE = 0.05, 0.02 / 1_000_000
TOP = 15
ENC_EMB = tiktoken.get_encoding("cl100k_base")
ENC_LLM = tiktoken.get_encoding("o200k_base")
norm = lambda s: " ".join(s.split())  # noqa: E731
CACHE = HERE / "cache"


# ---------------------------------------------------------------- corpora
def live(folder, ticker):
    d = E / folder
    return (d / f"{ticker}.html").read_text(encoding="utf-8-sig"), read(d / "structured.json")["filing"], d


def corpora():
    out = {}
    # Live runs on (or near) the frozen engine: SBUX, MDLZ, MSFT FY2026.
    for name, folder, ticker, qids in (
        ("SBUX", "demo-sbux/live-SBUX", "SBUX", ["Q_REV_001", "Q_OPM_001", "Q_OPI_001", "Q_OCF_001", "Q_INT_001"]),
        ("MDLZ", "bc62-mdlz-e2e-attempt2/live-MDLZ", "MDLZ", ["Q_REV_001", "Q_OPM_001", "Q_OPI_001"]),
        ("MSFT26", "demo-msft-nvda/live-MSFT", "MSFT", ["Q_REV_001"]),
    ):
        html, filing, d = live(folder, ticker)
        qs = {q: read(d / f"{q}.json") for q in qids}
        out[name] = {"html": html, "filing": filing,
                     "queries": {q: r["retrieval_query"] for q, r in qs.items()},
                     "saved_top": {q: [c["id"] for c in r["candidates"]] for q, r in qs.items()},
                     "authorised": {q: [x for x in r.get("scope_authorization") or [] if x.get("role")] for q, r in qs.items()}}
    # 2026-12-05 hybrid test: NVDA (BC-35), WMT (BC-36), MSFT FY2025. Saved vectors end with the query vector.
    fy = read(E / "s3-fiscal-metadata/verification.json")
    bank = read(E.parent / "question-bank-s3-draft.json")["questions"]
    raw = {"NVDA": (E / "stage6c-mvp-live/nvda-live/NVDA.html").read_bytes()}
    for name, z in (("WMT", "s3-stage6b-cross-company/source-cache.zip"), ("MSFT", "s3-stage6c-integration/e2e/holdout/source-cache.zip")):
        with ZipFile(E / z) as archive:
            raw[name] = archive.read(name + ".html")
    filing = {"NVDA": read(E / "stage6c-mvp-live/nvda-live/structured.json")["filing"],
              "WMT": read(E / "s3-stage6c-integration/regression.json")["cases"]["WMT"]["Q_INV_001"]["verified_evidence"][0],
              "MSFT": read(E / "s3-stage6c-integration/e2e/holdout/result.json")["company_facts"]["filing"]}
    for name, qid in (("NVDA", "Q_REV_001"), ("WMT", "Q_INV_001"), ("MSFT", "Q_OCF_001")):
        m = fy[name]
        q = bank[qid]["question"] + (f" FY{m['target']['fiscal_year']} FY{m['prior']['fiscal_year']} periods ending "
                                     f"{m['target']['period_end']} and {m['prior']['period_end']}")
        key = "MSFT25" if name == "MSFT" else name
        out[key] = {"html": raw[name].decode("utf-8-sig"), "filing": filing[name], "queries": {qid: q},
                    "saved_vectors": E / f"s3-hybrid-retrieval-test/{name}.npz", "saved_query_last_row": qid}
    # 2026-12-08 ablation: PEP and CAT with frozen ground truth and saved document and query vectors.
    pep = E / "pep-one-click-candidate-acceptance/live-01"
    cat = read(E / "bc44-cat-scope-diagnosis/scope-live.json")
    with ZipFile(E / "mvp-cross-company-holdout-preflight/bc49-section-metadata/CAT-source.zip") as archive:
        rawcat = archive.read("CAT.html").decode("utf-8-sig")
    prev = read(E / "final-retrieval-ablation-bc/run-01/rankings-and-metrics.json")["cases"]
    for name, html, fil in (("PEP", (pep / "PEP.html").read_text(encoding="utf-8-sig"), read(pep / "structured.json")["filing"]),
                            ("CAT", rawcat, {k: cat["candidates"][0][k] for k in ("ticker", "accession", "filing_date", "source_url")})):
        cases = {c.split("/")[1]: v for c, v in prev.items() if c.startswith(name + "/")}
        out[name] = {"html": html, "filing": fil, "queries": {q: v["query"] for q, v in cases.items()},
                     "saved_top": {q: v["historical_baseline"] for q, v in cases.items()},
                     "saved_vectors": E / f"final-retrieval-ablation-bc/run-01/{name}-vectors.npz"}
    return out


# ---------------------------------------------------------------- embeddings (capped)
class Ledger:
    def __init__(self):
        self.path = HERE / "embedding-usage.json"
        self.data = read(self.path) if self.path.exists() else {"calls": [], "usd": 0.0}

    def embed(self, texts, label):
        from dotenv import load_dotenv
        from openai import OpenAI
        est = sum(len(ENC_EMB.encode(t)) for t in texts) * PRICE
        if self.data["usd"] + est > CAP_USD:
            raise SystemExit(f"cap: spent {self.data['usd']:.6f} + estimate {est:.6f} > {CAP_USD}")
        load_dotenv(ROOT / ".env")
        client = OpenAI(timeout=60, max_retries=0)
        vectors, tokens, start = [], 0, time.perf_counter()
        for i in range(0, len(texts), 128):
            r = client.embeddings.create(model=app["EMBED"], input=texts[i:i + 128])
            tokens += r.usage.total_tokens
            vectors.extend(x.embedding for x in sorted(r.data, key=lambda d: d.index))
        usd = tokens * PRICE
        self.data["calls"].append({"label": label, "inputs": len(texts), "tokens": tokens, "usd": usd,
                                   "seconds": round(time.perf_counter() - start, 2), "model": app["EMBED"]})
        self.data["usd"] += usd
        self.path.write_text(json.dumps(self.data, indent=1), encoding="utf-8")
        return np.asarray(vectors, dtype=np.float32)


def vectors_for(name, spec, docs, ledger):
    """Document matrix aligned with docs, and {qid: query vector}. Reuse saved vectors when they provably align."""
    CACHE.mkdir(exist_ok=True)
    cache = CACHE / f"{name}.npz"
    texts = [d["text"] for d in docs]
    digest = hashlib.sha256("\n\x00".join(texts).encode()).hexdigest()
    if cache.exists():
        z = np.load(cache, allow_pickle=False)
        if str(z["digest"]) == digest and list(z["qids"]) == list(spec["queries"]):
            return z["docs"], dict(zip(z["qids"], z["queries"])), str(z["source"])
    source, docv, qv = None, None, {}
    saved = spec.get("saved_vectors")
    if saved and saved.exists():
        z = np.load(saved, allow_pickle=False)
        if "ids" in z.files:  # ablation format: ids + query vectors
            ids = list(z["ids"])
            pos = {i: n for n, i in enumerate(ids)}
            if all(d["id"] in pos for d in docs):
                docv = z["documents"][[pos[d["id"]] for d in docs]]
                qv = {q.split("/")[-1]: v for q, v in zip(z["query_ids"], z["queries"])}
                source = f"reused {saved.relative_to(E)} (aligned by paragraph id)"
        elif len(z["vectors"]) == len(docs) + 1:  # hybrid-test format: docs then one query
            docv = z["vectors"][:-1]
            qv = {spec["saved_query_last_row"]: z["vectors"][-1]}
            source = f"reused {saved.relative_to(E)} (row count matches current paragraphs)"
    if name == "SBUX":
        z = np.load(E / "bc28-html-tables/sbux_2025_embeddings_original.npz", allow_pickle=False)
        assert str(z["model"]) == app["EMBED"], z["model"]
        old = json.loads(str(z["passages"]))
        pos = {}
        for n, p in enumerate(old):
            pos.setdefault(norm(p["text"] if isinstance(p, dict) else p), n)
        if all(norm(t) in pos for t in texts):
            docv = z["vectors"][[pos[norm(t)] for t in texts]]
            source = "reused bc28-html-tables/sbux_2025_embeddings_original.npz (aligned by exact text)"
    if docv is None:
        docv = ledger.embed(texts, f"{name} documents")
        source = "embedded now"
    missing = [q for q in spec["queries"] if q not in qv]
    if missing:
        new = ledger.embed([spec["queries"][q] for q in missing], f"{name} queries")
        qv.update(zip(missing, new))
    qids = list(spec["queries"])
    np.savez_compressed(cache, docs=docv, qids=np.array(qids), queries=np.stack([qv[q] for q in qids]),
                        digest=np.array(digest), source=np.array(source))
    return docv, {q: qv[q] for q in qids}, source


# ---------------------------------------------------------------- labels
def find(docs, needle):
    hits = [d["id"] for d in docs if needle.casefold() in norm(d["text"]).casefold()]
    assert len(hits) == 1, (needle, hits)
    return hits[0]


def labels(name, spec, docs):
    """{qid: [{id, label, source}]}; Direct and Partial. Written and frozen before any ranking is computed."""
    out = defaultdict(list)
    add = lambda q, i, lab, src: out[q].append({"id": i, "label": lab, "source": src})  # noqa: E731
    if name == "SBUX":
        src = "Claude, 2026-12-14, read against the 10-K; pending developer review"
        for n in ("Consolidated net revenues increased 3% to $37.2 billion",
                  "Total net revenues increased $1 billion, or 3%, over fiscal 2024, primarily due to"):
            add("Q_REV_001", find(docs, n), "Direct", src)
        for n in ("For both the North America segment and U.S. market, revenue increased 1%",
                  "For the International segment, revenue increased 7%",
                  "Revenue for our Channel Development segment increased 6%",
                  "Company-operated store revenue increased $979 million",
                  "Licensed stores revenue decreased $155 million",
                  "Other revenues increased $184 million"):
            add("Q_REV_001", find(docs, n), "Partial", src)
    if name == "MSFT26":
        src = "Claude, 2026-12-14, from BC-65 and the 10-K; pending developer review"
        add("Q_REV_001", find(docs, "Revenue increased $50.1 billion or 18% driven by growth in Microsoft Cloud"), "Direct", src)
        for n in ("Microsoft 365 Commercial products and cloud services revenue increased $14.2 billion",
                  "Microsoft 365 Consumer products and cloud services revenue increased $1.8 billion",
                  "LinkedIn revenue increased $2.0 billion", "Dynamics products and cloud services revenue increased $1.2 billion",
                  "Server products and cloud services revenue increased $31.0 billion",
                  "Enterprise and partner services revenue increased $500 million",
                  "Windows and Devices revenue decreased $230 million", "XBOX revenue decreased $1.7 billion",
                  "Search advertising revenue increased $1.3 billion"):
            add("Q_REV_001", find(docs, n), "Partial", src)
    if "authorised" in spec:  # previously successful: evidence the frozen engine authorised (regression positives)
        ids = {d["id"] for d in docs}
        for q, items in spec["authorised"].items():
            if name in ("SBUX", "MSFT26") and q == "Q_REV_001":
                continue  # hand labels above already include these
            for x in items:
                assert x["id"] in ids, x["id"]
                if x["id"] not in {y["id"] for y in out[q]}:
                    add(q, x["id"], "Direct" if x["role"] == "direct" else "Partial",
                        "authorised by the frozen engine in the saved run (regression positive)")
    if name in ("NVDA", "WMT", "MSFT25"):
        q, needle, lab = {"NVDA": ("Q_REV_001", "Revenue growth in fiscal year 2025 was driven by data center compute", "Direct"),
                          "WMT": ("Q_INV_001", "partially offset by increased inventories and receivables related to higher sales growth", "Partial"),
                          "MSFT25": ("Q_OCF_001", "Cash from operations increased $17.6 billion to $136.2 billion", "Direct")}[name]
        add(q, find(docs, needle), lab, "2026-12-05 hybrid test, reviewed representative evidence")
    if name in ("PEP", "CAT"):
        gold = read(E / "final-retrieval-ablation/ground-truth.frozen.json")["cases"]
        ids = {d["id"] for d in docs}
        for case, items in gold.items():
            if case.startswith(name + "/"):
                for x in items:
                    if x["label"] in ("Direct", "Partial") and x["id"] in ids:  # tables are not paragraphs here
                        add(case.split("/")[1], x["id"], x["label"], "2026-12-08 frozen ground truth (" + name + ")")
    return dict(out)


# ---------------------------------------------------------------- arms
WORD = re.compile(r"[a-z0-9]+")


def bm25_rank(docs, query, index):
    counts, lengths, avg, df = index
    k1, b = 1.2, .75
    scores = np.zeros(len(docs))
    for term in dict.fromkeys(WORD.findall(query.casefold())):
        n = df.get(term, 0)
        if not n:
            continue
        idf = math.log1p((len(docs) - n + .5) / (n + .5))
        for i, c in enumerate(counts):
            f = c.get(term)
            if f:
                scores[i] += idf * f * (k1 + 1) / (f + k1 * (1 - b + b * lengths[i] / avg))
    order = sorted(range(len(docs)), key=lambda i: (-scores[i], i))
    return app["deduplicate_ranked"]([(docs[i], scores[i]) for i in order], top_k=len(docs))


def bm25_index(docs):
    counts = [Counter(WORD.findall(d["text"].casefold())) for d in docs]
    lengths = [sum(c.values()) for c in counts]
    df = Counter(t for c in counts for t in c)
    return counts, lengths, sum(lengths) / len(lengths), df


def rrf(a, b):
    scores, refs = defaultdict(float), {}
    order = {r["passage"]["id"]: n for n, r in enumerate(a)}
    for ranked in (a[:TOP], b[:TOP]):
        for n, r in enumerate(ranked, 1):
            scores[r["passage"]["id"]] += 1 / (60 + n)
            refs[r["passage"]["id"]] = r["passage"]
    keys = sorted(scores, key=lambda k: (-scores[k], order.get(k, 10**9), k))
    return app["deduplicate_ranked"]([(refs[k], scores[k]) for k in keys], top_k=TOP)


def neighbours(seed, docs, pos):
    i = pos[seed["id"]]
    for j in (i - 1, i + 1):
        if 0 <= j < len(docs) and docs[j].get("section_path") == seed.get("section_path"):
            yield docs[j], ("previous" if j < i else "next")


def d1(top, docs, pos):
    present, keys, out = set(), set(), []
    for rank, seed in enumerate(top, 1):
        group = [(seed, "seed")] + list(neighbours(seed, docs, pos))
        group.sort(key=lambda x: pos[x[0]["id"]])  # keep document order inside each group
        for doc, how in group:
            if doc["id"] in present or duplicate_key(doc) in keys:
                continue
            present.add(doc["id"])
            keys.add(duplicate_key(doc))
            out.append({**doc, "retrieval_method": "vector" if how == "seed" else "neighbour_expansion",
                        "seed_id": seed["id"], "seed_rank": rank, "relation": how})
    return out


def d2(top, docs, pos, budget):
    """Seeds in vector order; each seed then its next, then previous neighbour; stop at the first item over budget."""
    present, keys, out, used = set(), set(), [], 0
    for rank, seed in enumerate(top, 1):
        nb = dict((how, doc) for doc, how in neighbours(seed, docs, pos))
        for doc, how in ((seed, "seed"), (nb.get("next"), "next"), (nb.get("previous"), "previous")):
            if doc is None or doc["id"] in present or duplicate_key(doc) in keys:
                continue
            cost = tok(doc["text"])
            if used + cost > budget:
                return out
            used += cost
            present.add(doc["id"])
            keys.add(duplicate_key(doc))
            out.append({**doc, "retrieval_method": "vector" if how == "seed" else "neighbour_expansion",
                        "seed_id": seed["id"], "seed_rank": rank, "relation": how})
    return out


def tok(text):
    return len(ENC_LLM.encode(text))


def is_heading(doc):
    t = norm(doc["text"]).strip(" .:").casefold()
    return any(t == norm(s).strip(" .:").casefold() for s in doc.get("section_path") or [])


def is_short_heading(doc):
    t = norm(doc["text"])
    return is_heading(doc) or (len(t) <= 80 and not re.search(r"[.:;!?]$", t) and len(t.split()) <= 12 and "$" not in t)


def segment_like(doc):
    return bool(LOCAL_SCOPE_TERM.search(norm(doc["text"])[:160]))


# ---------------------------------------------------------------- phases
def prepare():
    ledger, manifest, frozen = Ledger(), {}, {}
    for name, spec in corpora().items():
        docs = app["paragraphs"](spec["html"], spec["filing"])
        _, _, source = vectors_for(name, spec, docs, ledger)
        frozen[name] = labels(name, spec, docs)
        manifest[name] = {"paragraphs": len(docs), "vectors": source, "queries": spec["queries"],
                          "html_sha256": hashlib.sha256(spec["html"].encode()).hexdigest()}
        print(name, len(docs), source, {q: len(v) for q, v in frozen[name].items()}, flush=True)
    body = json.dumps(frozen, indent=1, ensure_ascii=False)
    (HERE / "labels.frozen.json").write_text(body, encoding="utf-8")
    manifest["_labels_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    manifest["_embedding_usd"] = ledger.data["usd"]
    (HERE / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
    print("labels frozen", manifest["_labels_sha256"][:12], "embedding USD", round(ledger.data["usd"], 6))


def metrics(lst, gold):
    ids = [d["id"] for d in lst]
    strict = [g["id"] for g in gold if g["label"] == "Direct"]
    incl = [g["id"] for g in gold]
    first = next((n for n, i in enumerate(ids, 1) if i in strict), None)
    return {"strict": [sum(i in ids for i in strict), len(strict)], "inclusive": [sum(i in ids for i in incl), len(incl)],
            "hit": bool(first), "rr": (1 / first) if first else 0.0, "count": len(ids),
            "tokens": sum(tok(d["text"]) for d in lst),
            "headings": sum(is_heading(d) for d in lst), "short_headings": sum(is_short_heading(d) for d in lst),
            "segment_like_unlabelled": sum(segment_like(d) and d["id"] not in incl for d in lst)}


def run():
    frozen = read(HERE / "labels.frozen.json")
    manifest = read(HERE / "manifest.json")
    assert hashlib.sha256((HERE / "labels.frozen.json").read_text(encoding="utf-8").encode()).hexdigest() == manifest["_labels_sha256"]
    results, adjacency = {}, []
    for name, spec in corpora().items():
        docs = app["paragraphs"](spec["html"], spec["filing"])
        docv, qv, _ = vectors_for(name, spec, docs, None)
        pos = {d["id"]: n for n, d in enumerate(docs)}
        t = time.perf_counter()
        index = bm25_index(docs)
        index_ms = (time.perf_counter() - t) * 1000
        for qid, query in spec["queries"].items():
            gold = frozen[name].get(qid, [])
            t = time.perf_counter()
            full_a = app["deduplicate_ranked"](app["rank_passages"](docs, docv, qv[qid], top_k=len(docs)), top_k=len(docs))
            a = [r["passage"] for r in full_a[:TOP]]
            ms_a = (time.perf_counter() - t) * 1000
            t = time.perf_counter()
            full_b = bm25_rank(docs, query, index)
            b = [r["passage"] for r in full_b[:TOP]]
            ms_b = (time.perf_counter() - t) * 1000 + index_ms
            t = time.perf_counter()
            c = [r["passage"] for r in rrf(full_a, full_b)]
            ms_c = (time.perf_counter() - t) * 1000 + ms_a + ms_b
            t = time.perf_counter()
            x1 = d1(a, docs, pos)
            ms_d1 = (time.perf_counter() - t) * 1000 + ms_a
            budget = sum(tok(d["text"]) for d in a)
            t = time.perf_counter()
            x2 = d2([r["passage"] for r in full_a[:TOP]], docs, pos, budget)
            ms_d2 = (time.perf_counter() - t) * 1000 + ms_a
            prod, _ = bc58_expand(list(a), docs)
            arms = {"A": a, "A+BC58": prod, "B": b, "C": c, "D1": x1, "D2": x2}
            ms = {"A": ms_a, "A+BC58": ms_a, "B": ms_b, "C": ms_c, "D1": ms_d1, "D2": ms_d2}
            rank_a = {r["passage"]["id"]: n for n, r in enumerate(full_a, 1)}
            rank_b = {r["passage"]["id"]: n for n, r in enumerate(full_b, 1)}
            saved = spec.get("saved_top", {}).get(qid)
            top_ids = {d["id"] for d in a}
            pos_rows = []
            for g in gold:
                i = g["id"]
                adj = [s for s in a if abs(pos[s["id"]] - pos[i]) == 1 and s.get("section_path") == docs[pos[i]].get("section_path")]
                row = {**g, "rank_A": rank_a.get(i), "rank_B": rank_b.get(i),
                       "in": {k: any(d["id"] == i for d in v) for k, v in arms.items()},
                       "A_status": "retrieved" if i in top_ids else ("adjacent" if adj else "missed"),
                       "adjacent_seed": [{"id": s["id"], "heading": is_heading(s), "short_heading": is_short_heading(s),
                                          "seed_rank": next(n for n, d in enumerate(a, 1) if d["id"] == s["id"])} for s in adj]}
                pos_rows.append(row)
                adjacency.append({"case": f"{name}/{qid}", **{k: row[k] for k in ("id", "label", "source", "A_status", "rank_A", "adjacent_seed")}})
            results[f"{name}/{qid}"] = {
                "query": query, "paragraphs": len(docs),
                "baseline_check": None if not saved else {"saved_top15_overlap": len(set(saved) & top_ids), "same_order": saved == [d["id"] for d in a]},
                "metrics": {k: {**metrics(v, gold), "ms": round(ms[k], 2)} for k, v in arms.items()},
                "positives": pos_rows,
                "lists": {k: [{"id": d["id"], **{f: d[f] for f in ("retrieval_method", "seed_id", "relation") if f in d}} for d in v] for k, v in arms.items()},
            }
            m = results[f"{name}/{qid}"]["metrics"]
            print(f"{name}/{qid}", {k: (v["strict"], v["inclusive"], v["count"], v["tokens"]) for k, v in m.items()}, flush=True)
    (HERE / "results.json").write_text(json.dumps({"cases": results, "adjacency": adjacency}, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__" and sys.argv[1] != "noop":
    {"prepare": prepare, "run": run}[sys.argv[1]]()
