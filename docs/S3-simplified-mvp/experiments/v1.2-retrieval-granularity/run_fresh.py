"""Fresh-company validation (MSI, WST, RCL; 7 questions each): A existing query, B period-free query, D = B minus standalone headings.

Labels, the heading audit and the criteria were frozen before any ranking (FRESH-FREEZE.json, labels.fresh.frozen.json,
headings.fresh.audit.json). Coverage only: nothing here nominates or authorizes evidence; the frozen engine is imported, not changed.

  python run_fresh.py prepare   # embed documents and A queries (ledger capped at USD 0.02)
  python run_fresh.py run
"""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
_argv, sys.argv = sys.argv, [sys.argv[0], "noop"]
import run as R  # noqa: E402
import run_2x2 as X  # noqa: E402

sys.argv = _argv
FREEZE = R.read(HERE / "FRESH-FREEZE.json")
BASE = R.E / "v1.1-baseline"
BANK = R.read(R.E.parent / "question-bank-s3-draft.json")["questions"]
FROZEN = {"FRESH-FREEZE.json": "48fef95f0147", "labels.fresh.frozen.json": "c25db5591bdb", "headings.fresh.audit.json": "b01dd17bd45b"}


def check_frozen():
    for f, prefix in FROZEN.items():
        got = hashlib.sha256((HERE / f).read_bytes()).hexdigest()
        assert got.startswith(prefix), (f, got)


def own_heading(doc):
    """Frozen rule: the paragraph text equals the last element of its own section_path."""
    path = doc.get("section_path") or []
    n = lambda s: R.norm(s).strip(" .:").casefold()  # noqa: E731
    return bool(path) and n(doc["text"]) == n(path[-1])


def corpora():
    out = {}
    for t in FREEZE["selection"]["selected"]:
        d = BASE / f"live-{t}"
        s, fy = R.read(d / "settings.json"), R.read(d / "fiscal-metadata.json")
        assert fy["target"]["status"] == fy["prior"]["status"] == "verified"
        suffix = f" FY{fy['target']['fiscal_year']} FY{fy['prior']['fiscal_year']} periods ending {s['current']} and {s['prior']}"
        out[t] = {"html": (d / f"{t}.html").read_text(encoding="utf-8-sig"), "filing": R.read(d / "structured.json")["filing"],
                  "queries": {q: BANK[q]["question"] + suffix for q in FREEZE["questions"]},
                  "target": fy["target"]["fiscal_year"], "prior": fy["prior"]["fiscal_year"]}
    return out


def prepare():
    check_frozen()
    R.CAP_USD = FREEZE["embedding_cap_usd"]
    ledger = R.Ledger()
    ledger.path = HERE / "embedding-usage-fresh.json"
    ledger.data = R.read(ledger.path) if ledger.path.exists() else {"calls": [], "usd": 0.0}
    for name, spec in corpora().items():
        docs = R.app["paragraphs"](spec["html"], spec["filing"])
        _, _, source = R.vectors_for(name, spec, docs, ledger)
        print(name, len(docs), source, "USD so far", round(ledger.data["usd"], 6), flush=True)


def gold_for(labels, name, qid):
    v = labels[name][qid]
    return [{"id": i, "label": k} for k in ("Direct", "Partial") for i in v[k]]


def run():
    check_frozen()
    labels = R.read(HERE / "labels.fresh.frozen.json")["labels"]
    z = np.load(X.QCACHE, allow_pickle=False)
    qfree = dict(zip(z["texts"], z["vectors"]))
    cases, misflagged = {}, []
    for name, spec in corpora().items():
        docs = R.app["paragraphs"](spec["html"], spec["filing"])
        short = {d["id"].rsplit("-", 1)[-1]: d["id"] for d in docs}
        assert len(short) == len(docs)
        ids = set(short.values())
        docv, qv, _ = R.vectors_for(name, spec, docs, None)
        target, prior = spec["target"], spec["prior"]
        for qid, query in spec["queries"].items():
            gold = [{**g, "id": short[g["id"]]} for g in gold_for(labels, name, qid)]
            assert all(g["id"] in ids for g in gold), (name, qid)
            misflagged += [f"{name}/{qid}/{g['id']}" for g in gold if own_heading(next(d for d in docs if d["id"] == g["id"]))]
            fulls = {}
            for qname, vec in (("A", qv[qid]), ("B", qfree[X.strip(query)])):
                fulls[qname] = R.app["deduplicate_ranked"](R.app["rank_passages"](docs, docv, vec, top_k=len(docs)), top_k=len(docs))
            arms = {"A": [r["passage"] for r in fulls["A"][:R.TOP]],
                    "B": [r["passage"] for r in fulls["B"][:R.TOP]],
                    "D": [r["passage"] for r in fulls["B"] if not own_heading(r["passage"])][:R.TOP]}
            rank = {k: {r["passage"]["id"]: n for n, r in enumerate(f, 1)} for k, f in fulls.items()}
            m = {}
            for k, v in arms.items():
                mm = R.metrics(v, gold)
                mm["headings"] = sum(own_heading(d) for d in v)
                mm["historical_only"] = sum(X.historical(d, target, prior) for d in v)
                mm["names_older_year"] = sum(X.older_year(d, prior) for d in v)
                mm["first_hit_rank_inclusive"] = next((n for n, d in enumerate(v, 1) if d["id"] in {g["id"] for g in gold}), None)
                m[k] = mm
            cases[f"{name}/{qid}"] = {
                "query_A": query, "query_B": X.strip(query), "metrics": m,
                "positives": {g["id"]: {"label": g["label"], "rank_A": rank["A"][g["id"]], "rank_B": rank["B"][g["id"]],
                                        "in": {k: any(d["id"] == g["id"] for d in v) for k, v in arms.items()}} for g in gold},
                "lists": {k: [d["id"] for d in v] for k, v in arms.items()},
                "headings_in_B": [d["id"] for d in arms["B"] if own_heading(d)],
                "headings_in_A": [d["id"] for d in arms["A"] if own_heading(d)],
            }
            print(f"{name}/{qid}", {k: (v["strict"], v["inclusive"], v["headings"], v["tokens"]) for k, v in m.items()}, flush=True)
    (HERE / "results-fresh.json").write_text(json.dumps({"cases": cases, "misflagged_positives": misflagged}, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    {"prepare": prepare, "run": run}[sys.argv[1]]()
