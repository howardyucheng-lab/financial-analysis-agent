"""Six configurations on the frozen MSI/WST/RCL set: query period design x standalone-heading exclusion.

  A full period text, headings kept      C full period text, headings excluded
  B no period text, headings kept        D no period text, headings excluded
  E target fiscal year only, kept        F target fiscal year only, excluded   (E and F share one query vector)

Diagnostic: the E query was designed after seeing the fresh results. Labels, heading rule and criteria are the frozen ones.
Coverage only; the frozen engine is imported, not changed.

  python run_fresh6.py prepare   # embed the target-year queries (ledger capped at USD 0.001)
  python run_fresh6.py run
"""

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
_argv, sys.argv = sys.argv, [sys.argv[0], "noop"]
import run as R  # noqa: E402
import run_2x2 as X  # noqa: E402
import run_fresh as F  # noqa: E402

sys.argv = _argv
ECACHE = HERE / "cache/target-year-queries.npz"
CAP = 0.001
SLOTS = R.TOP


def target_query(spec, qid):
    return F.BANK[qid]["question"] + f" FY{spec['target']}"


def prepare():
    F.check_frozen()
    R.CAP_USD = CAP
    ledger = R.Ledger()
    ledger.path = HERE / "embedding-usage-target-year.json"
    ledger.data = R.read(ledger.path) if ledger.path.exists() else {"calls": [], "usd": 0.0}
    texts = sorted({target_query(spec, q) for spec in F.corpora().values() for q in spec["queries"]})
    vec = ledger.embed(texts, "target-year queries")
    np.savez_compressed(ECACHE, texts=np.array(texts), vectors=vec)
    print(len(texts), "queries", "USD", round(ledger.data["usd"], 8))


def prior_comparison(doc, target, prior):
    """Exploratory, not preregistered: names the prior year and the year before it, but not the target year."""
    years = {int(y) for y in X.YEAR.findall(doc["text"])}
    return {prior, prior - 1} <= years and target not in years


def run():
    F.check_frozen()
    labels = R.read(HERE / "labels.fresh.frozen.json")["labels"]
    z = np.load(X.QCACHE, allow_pickle=False)
    qfree = dict(zip(z["texts"], z["vectors"]))
    z = np.load(ECACHE, allow_pickle=False)
    qyear = dict(zip(z["texts"], z["vectors"]))
    cases = {}
    for name, spec in F.corpora().items():
        docs = R.app["paragraphs"](spec["html"], spec["filing"])
        short = {d["id"].rsplit("-", 1)[-1]: d["id"] for d in docs}
        docv, qv, _ = R.vectors_for(name, spec, docs, None)
        t, p = spec["target"], spec["prior"]
        for qid, query in spec["queries"].items():
            gold = [{**g, "id": short[g["id"]]} for g in F.gold_for(labels, name, qid)]
            vecs = {"full": qv[qid], "none": qfree[X.strip(query)], "target": qyear[target_query(spec, qid)]}
            full = {k: R.app["deduplicate_ranked"](R.app["rank_passages"](docs, docv, v, top_k=len(docs)), top_k=len(docs))
                    for k, v in vecs.items()}
            keep = lambda f: [r["passage"] for r in f[:SLOTS]]  # noqa: E731
            drop = lambda f: [r["passage"] for r in f if not F.own_heading(r["passage"])][:SLOTS]  # noqa: E731
            arms = {"A": keep(full["full"]), "B": keep(full["none"]), "C": drop(full["full"]),
                    "D": drop(full["none"]), "E": keep(full["target"]), "F": drop(full["target"])}
            rank = {k: {r["passage"]["id"]: n for n, r in enumerate(f, 1)} for k, f in full.items()}
            m = {}
            for k, v in arms.items():
                mm = R.metrics(v, gold)
                mm.update(headings=sum(F.own_heading(d) for d in v),
                          historical_only=sum(X.historical(d, t, p) for d in v),
                          names_older_year=sum(X.older_year(d, p) for d in v),
                          prior_comparison_exploratory=sum(prior_comparison(d, t, p) for d in v))
                m[k] = mm
            cases[f"{name}/{qid}"] = {
                "queries": {"A": query, "B": X.strip(query), "E": target_query(spec, qid)}, "metrics": m,
                "positives": {g["id"]: {"label": g["label"], **{f"rank_{k}": rank[k][g["id"]] for k in rank},
                                        "in": {k: any(d["id"] == g["id"] for d in v) for k, v in arms.items()}} for g in gold},
                "lists": {k: [d["id"] for d in v] for k, v in arms.items()},
            }
            print(f"{name}/{qid}", {k: (v["strict"][0], v["inclusive"][0], v["headings"]) for k, v in m.items()}, flush=True)
    (HERE / "results-fresh6.json").write_text(json.dumps(cases, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    {"prepare": prepare, "run": run}[sys.argv[1]]()
