"""Confirmation run on RTX, DVN, CF: A, C, E, F (VALIDATION-PLAN-2.zh-TW.md, frozen in fresh2/FRESH2-FREEZE.json).

Coverage only; the frozen engine and parser are imported, not changed.

  python run_fresh2.py prepare   # embed documents and A queries (ledger capped at USD 0.006)
  python run_fresh2.py run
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
import run_fresh as F  # noqa: E402
import run_fresh6 as S  # noqa: E402

sys.argv = _argv
D = HERE / "fresh2"
FREEZE = R.read(D / "FRESH2-FREEZE.json")
FREEZE_SHA = "d8c850444f8b"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check_frozen():
    assert sha(D / "FRESH2-FREEZE.json").startswith(FREEZE_SHA)
    assert sha(HERE / FREEZE["plan"]) == FREEZE["plan_sha256"]
    assert sha(D / "labels.fresh2.frozen.json") == FREEZE["labels_sha256"]
    assert sha(D / "headings.fresh2.frozen.json") == FREEZE["headings_sha256"]


def corpora():
    out = {}
    for t in FREEZE["companies"]:
        d = F.BASE / f"live-{t}"
        s, fy = R.read(d / "settings.json"), R.read(d / "fiscal-metadata.json")
        assert fy["target"]["status"] == fy["prior"]["status"] == "verified"
        suffix = f" FY{fy['target']['fiscal_year']} FY{fy['prior']['fiscal_year']} periods ending {s['current']} and {s['prior']}"
        out[t] = {"html": (d / f"{t}.html").read_text(encoding="utf-8-sig"), "filing": R.read(d / "structured.json")["filing"],
                  "queries": {q: F.BANK[q]["question"] + suffix for q in FREEZE["questions"]},
                  "target": fy["target"]["fiscal_year"], "prior": fy["prior"]["fiscal_year"]}
    return out


def prepare():
    check_frozen()
    R.CAP_USD = FREEZE["embedding_cap_usd"]
    ledger = R.Ledger()
    ledger.path = HERE / "embedding-usage-fresh2.json"
    ledger.data = R.read(ledger.path) if ledger.path.exists() else {"calls": [], "usd": 0.0}
    for name, spec in corpora().items():
        docs = R.app["paragraphs"](spec["html"], spec["filing"])
        _, _, source = R.vectors_for(name, spec, docs, ledger)
        print(name, len(docs), source, "USD so far", round(ledger.data["usd"], 6), flush=True)


def run():
    check_frozen()
    labels = R.read(D / "labels.fresh2.frozen.json")["labels"]
    z = np.load(S.ECACHE, allow_pickle=False)
    qyear = dict(zip(z["texts"], z["vectors"]))
    cases = {}
    for name, spec in corpora().items():
        docs = R.app["paragraphs"](spec["html"], spec["filing"])
        short = {d["id"].rsplit("-", 1)[-1]: d["id"] for d in docs}
        assert len(short) == len(docs)
        docv, qv, _ = R.vectors_for(name, spec, docs, None)
        t, p = spec["target"], spec["prior"]
        for qid, query in spec["queries"].items():
            gold = [{"id": short[i], "label": k} for k in ("Direct", "Partial") for i in labels[name][qid][k]]
            full = {k: R.app["deduplicate_ranked"](R.app["rank_passages"](docs, docv, v, top_k=len(docs)), top_k=len(docs))
                    for k, v in (("full", qv[qid]), ("target", qyear[S.target_query(spec, qid)]))}
            keep = lambda f: [r["passage"] for r in f[:R.TOP]]  # noqa: E731
            drop = lambda f: [r["passage"] for r in f if not F.own_heading(r["passage"])][:R.TOP]  # noqa: E731
            arms = {"A": keep(full["full"]), "C": drop(full["full"]), "E": keep(full["target"]), "F": drop(full["target"])}
            rank = {k: {r["passage"]["id"]: n for n, r in enumerate(f, 1)} for k, f in full.items()}
            gid = {g["id"] for g in gold}
            m = {}
            for k, v in arms.items():
                mm = R.metrics(v, gold)
                ids = {d["id"] for d in v}
                mm.update(partial=[sum(g["id"] in ids for g in gold if g["label"] == "Partial"), sum(g["label"] == "Partial" for g in gold)],
                          headings=sum(F.own_heading(d) for d in v),
                          historical_only=sum(X.historical(d, t, p) for d in v),
                          names_older_year=sum(X.older_year(d, p) for d in v),
                          prior_comparison=sum(S.prior_comparison(d, t, p) for d in v),
                          any_positive=bool(ids & gid))
                m[k] = mm
            cases[f"{name}/{qid}"] = {
                "queries": {"A": query, "E": S.target_query(spec, qid)}, "metrics": m,
                "positives": {g["id"]: {"label": g["label"], "rank_full": rank["full"][g["id"]], "rank_target": rank["target"][g["id"]],
                                        "in": {k: any(d["id"] == g["id"] for d in v) for k, v in arms.items()}} for g in gold},
                "lists": {k: [d["id"] for d in v] for k, v in arms.items()},
            }
            print(f"{name}/{qid}", {k: (v["strict"][0], v["inclusive"][0], v["headings"], v["prior_comparison"]) for k, v in m.items()}, flush=True)
    (D / "results-fresh2.json").write_text(json.dumps(cases, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    {"prepare": prepare, "run": run}[sys.argv[1]]()
