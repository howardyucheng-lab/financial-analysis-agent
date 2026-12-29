"""2x2: query with / without the appended fiscal-period text  x  standalone headings retained / excluded.

Plus heading-to-body replacement under each query. Same corpora, document vectors, labels and Top 15 as run.py.
Only the retrieval query changes; filing-period metadata and downstream temporal checks are not touched.

  python run_2x2.py prepare   # embed the period-free queries (ledger capped at USD 0.01)
  python run_2x2.py run
"""

import json
import re
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
_argv, sys.argv = sys.argv, [sys.argv[0], "noop"]
import run as R  # noqa: E402

sys.argv = _argv
SUFFIX = re.compile(r"\s+FY\d{4}\s+FY\d{4}\s+periods ending \d{4}-\d{2}-\d{2} and \d{4}-\d{2}-\d{2}\s*$")
FYS = re.compile(r"FY(\d{4})\s+FY(\d{4})")
QCACHE = HERE / "cache/period-free-queries.npz"
YEAR = re.compile(r"\b(?:fiscal(?: year)?\s+|FY\s?)?((?:19|20)\d{2})\b", re.I)


def strip(query):
    out = SUFFIX.sub("", query)
    assert out != query and "FY" not in out, query
    return out


def prepare():
    R.CAP_USD = 0.01
    ledger = R.Ledger()
    ledger.path = HERE / "embedding-usage-2x2.json"
    ledger.data = R.read(ledger.path) if ledger.path.exists() else {"calls": [], "usd": 0.0}
    texts = sorted({strip(q) for spec in R.corpora().values() for q in spec["queries"].values()})
    vec = ledger.embed(texts, "period-free queries")
    np.savez_compressed(QCACHE, texts=np.array(texts), vectors=vec)
    print(len(texts), "queries", "USD", round(ledger.data["usd"], 6))


def historical(doc, target, prior):
    """Proxy: the passage names a year before the prior year and names neither compared year."""
    years = {int(y) for y in YEAR.findall(doc["text"])}
    return bool(years) and min(years) < prior and not years & {target, prior}


def older_year(doc, prior):
    return any(int(y) < prior for y in YEAR.findall(doc["text"]))


def replace_headings(full, docs, pos):
    out, present = [], set()
    for r in full:
        if len(out) == R.TOP:
            break
        p = r["passage"]
        if R.is_heading(p):
            i = pos[p["id"]] + 1
            if i < len(docs) and docs[i].get("section_path") == p.get("section_path"):
                p = {**docs[i], "retrieval_method": "heading_to_body", "heading_id": p["id"]}
            else:
                continue
        if p["id"] not in present:
            present.add(p["id"])
            out.append(p)
    return out


def run():
    z = np.load(QCACHE, allow_pickle=False)
    qfree = dict(zip(z["texts"], z["vectors"]))
    frozen = R.read(HERE / "labels.frozen.json")
    cases = {}
    for name, spec in R.corpora().items():
        docs = R.app["paragraphs"](spec["html"], spec["filing"])
        docv, qv, _ = R.vectors_for(name, spec, docs, None)
        pos = {d["id"]: n for n, d in enumerate(docs)}
        for qid, query in spec["queries"].items():
            target, prior = map(int, FYS.search(query).groups())
            gold = frozen[name].get(qid, [])
            fulls, arms, ms = {}, {}, {}
            for qname, vector in (("existing", qv[qid]), ("period_free", qfree[strip(query)])):
                t = time.perf_counter()
                full = R.app["deduplicate_ranked"](R.app["rank_passages"](docs, docv, vector, top_k=len(docs)), top_k=len(docs))
                base = (time.perf_counter() - t) * 1000
                fulls[qname] = full
                key = {"existing": ("A", "C", "R1"), "period_free": ("B", "D", "R2")}[qname]
                arms[key[0]] = [r["passage"] for r in full[:R.TOP]]
                arms[key[1]] = [r["passage"] for r in full if not R.is_heading(r["passage"])][:R.TOP]
                arms[key[2]] = replace_headings(full, docs, pos)
                for k in key:
                    ms[k] = base
            ranks = {}
            for g in gold:
                ranks[g["id"]] = {
                    "label": g["label"], "source": g["source"],
                    "rank_existing": next(n for n, r in enumerate(fulls["existing"], 1) if r["passage"]["id"] == g["id"]),
                    "rank_period_free": next(n for n, r in enumerate(fulls["period_free"], 1) if r["passage"]["id"] == g["id"]),
                    "in": {k: any(d["id"] == g["id"] for d in v) for k, v in arms.items()},
                }
            cases[f"{name}/{qid}"] = {
                "query_existing": query, "query_period_free": strip(query), "target_fy": target, "prior_fy": prior,
                "metrics": {k: {**R.metrics(v, gold), "ms": round(ms[k], 2),
                                "historical_only": sum(historical(d, target, prior) for d in v),
                                "names_older_year": sum(older_year(d, prior) for d in v)} for k, v in arms.items()},
                "positives": ranks,
                "lists": {k: [d["id"] for d in v] for k, v in arms.items()},
            }
            print(f"{name}/{qid}", {k: (v["strict"][0], v["inclusive"][0], v["headings"], v["historical_only"]) for k, v in cases[f"{name}/{qid}"]["metrics"].items()}, flush=True)
    (HERE / "results-2x2.json").write_text(json.dumps(cases, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    {"prepare": prepare, "run": run}[sys.argv[1]]()
