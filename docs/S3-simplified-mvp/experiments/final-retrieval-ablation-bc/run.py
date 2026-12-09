"""Restore the frozen Dense inputs and replay the four preregistered arms."""

import argparse
import json
import sqlite3
import sys
import time
from contextlib import closing
from pathlib import Path
from zipfile import ZipFile

import httpx2
import numpy as np
from bs4 import BeautifulSoup
from openai import OpenAI
from dotenv import load_dotenv

HERE = Path(__file__).resolve().parent
EX = HERE.parent
BASE = EX / "final-retrieval-ablation"
sys.path.insert(0, str(BASE))
from ablation import (CAT, CAT_ZIP, PEP, ROOT, aggregate, app, bm25, cells, evaluation, fuse,
                      hash_bytes, index_bm25, read, save)
from s3_acceptance_budget import BudgetStop, Ledger, gated_send

STAGE = "s3-final-ablation-bc"
LIMIT = 20_000_000
TOTAL = 2_000_000_000
LEDGER = PEP / "e2e-budget.sqlite"


def sha(path):
    return hash_bytes(path.read_bytes())


def corpus():
    fingerprint = read(PEP / "fingerprint.json")
    assert all(sha(ROOT / f) == expected for f, expected in fingerprint["runtime_sha256"].items())
    gold = read(BASE / "ground-truth.frozen.json")
    previous = read(BASE / "rankings-and-metrics.json")
    tables = read(BASE / "table-index.json")["companies"]
    p = PEP / "live-01"
    phr = p / "PEP.html"
    cat = read(CAT)
    with ZipFile(CAT_ZIP) as archive:
        rawcat = archive.read("CAT.html").decode("utf-8-sig")
    sources = {"PEP": (phr.read_text(encoding="utf-8-sig"), read(p / "structured.json")["filing"]),
               "CAT": (rawcat, {k: cat["candidates"][0][k] for k in ("ticker", "accession", "filing_date", "source_url")})}
    paragraphs, queries = {}, {"PEP": {}, "CAT": {}}
    for ticker, (html, filing) in sources.items():
        paragraphs[ticker] = app.paragraphs(html, filing)
        for case, item in previous["cases"].items():
            if case.startswith(ticker + "/"):
                queries[ticker][case] = item["query"]
                d = {x["id"]: x["text"] for x in paragraphs[ticker]}
                assert all(d[row["id"]] == row["text"] for row in item["arms"]["Baseline"]["ranking"])
    files = (BASE / "ground-truth.frozen.json", BASE / "table-index.json",
             BASE / "rankings-and-metrics.json", phr, CAT_ZIP, PEP / "fingerprint.json")
    return paragraphs, tables, queries, gold, previous, sources, {
        "runtime_sha256": fingerprint["runtime_tree_sha256"], "model": app.EMBED,
        "dimensions": "model default", "batch_size": 128, "storage_dtype": "float32",
        "source_sha256": {path.relative_to(ROOT).as_posix(): sha(path) for path in files},
        "documents": {t: [{"id": row["id"], "text_sha256": hash_bytes(row["text"].encode())}
                          for row in paragraphs[t] + tables[t]] for t in paragraphs},
        "queries": {t: [{"id": key, "text": text, "text_sha256": hash_bytes(text.encode())}
                        for key, text in queries[t].items()] for t in queries},
    }


def ledger_state():
    with closing(sqlite3.connect(LEDGER.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        total, = db.execute("select coalesce(sum(coalesce(charged,reserved)),0) from calls").fetchone()
        rows = db.execute("select stage,reserved,charged,status,usage from calls where stage like ? order by id",
                          (STAGE + "/%",)).fetchall()
    return total, [{"stage": a, "reserved": b, "charged": c, "status": d, "usage": json.loads(e) if e else None}
                   for a,b,c,d,e in rows]


def rebuild(destination, paragraphs, tables, queries, manifest):
    before, existing = ledger_state()
    if existing or (destination / "vector-manifest.json").exists():
        raise SystemExit("This frozen rebuild already started; no duplicate dispatch.")
    load_dotenv(ROOT / ".env")
    destination.mkdir(exist_ok=False)
    save(destination / "vector-manifest.json", manifest)
    pending = {}
    for t in paragraphs:
        pending[t] = [row["text"] for row in paragraphs[t] + tables[t]] + list(queries[t].values())
    bound = sum((len(json.dumps({"model": app.EMBED, "input": texts[i:i+128]},
                               ensure_ascii=False, separators=(",", ":")).encode()) + 4096
                 + 64 * len(texts[i:i+128]) + 64) * 20
                for texts in pending.values() for i in range(0, len(texts), 128))
    if bound > LIMIT or before + bound > TOTAL:
        raise SystemExit("Conservative request envelope exceeds the available budget; no dispatch.")
    save(destination / "budget-preflight.json", {"global_before_nanodollars": before,
         "global_cap_nanodollars": TOTAL, "round_cap_nanodollars": LIMIT,
         "max_conservative_total_nanodollars": bound})
    ledger = Ledger(LEDGER, limit=min(TOTAL, before + LIMIT))
    timings = []
    stop = None

    class Metered(httpx2.Client):
        def send(self, request, **kwargs):
            if request.url.path != "/v1/embeddings":
                raise BudgetStop("Embedding endpoint only.")
            start = time.perf_counter()
            try:
                response = gated_send(httpx2.Client.send, ledger, self.stage, self, request, **kwargs)
                return response
            finally:
                timings.append({"stage": self.stage, "seconds": time.perf_counter() - start})

    try:
        with Metered(timeout=100, follow_redirects=False) as transport:
            client = OpenAI(http_client=transport, base_url="https://api.openai.com/v1", max_retries=0)
            for t, texts in pending.items():
                arrays = []
                for i in range(0, len(texts), 128):
                    batch = texts[i:i+128]
                    transport.stage = f"{STAGE}/{t}/{i//128+1}"
                    response = client.embeddings.create(model=app.EMBED, input=batch)
                    rows = sorted(response.data, key=lambda row: row.index)
                    assert response.model == app.EMBED and [r.index for r in rows] == list(range(len(batch)))
                    vectors = np.asarray([row.embedding for row in rows], dtype=np.float32)
                    assert vectors.shape == (len(batch), 1536) and np.isfinite(vectors).all()
                    assert np.all(np.linalg.norm(vectors, axis=1) > 0)
                    arrays.append(vectors)
                matrix = np.concatenate(arrays)
                count = len(paragraphs[t]) + len(tables[t])
                np.savez_compressed(destination / (t + "-vectors.npz"), documents=matrix[:count],
                                    queries=matrix[count:], ids=[x["id"] for x in paragraphs[t] + tables[t]],
                                    query_ids=list(queries[t]))
    except (Exception, BudgetStop) as error:
        stop = type(error).__name__
        raise
    finally:
        after, rows = ledger_state()
        save(destination / "embedding-usage.json", {"stop": stop, "before": before, "after": after,
             "round_cap_nanodollars": LIMIT, "attempts": timings, "calls": rows})


def source_map(sources, tables):
    result = []
    for ticker, candidates in tables.items():
        soup = BeautifulSoup(sources[ticker][0], "html.parser")
        for table in candidates:
            number = int(table["id"].rsplit("-", 1)[-1])
            source = soup.find_all("table")[number - 1]
            grids = [cells(row) for row in source.find_all("tr")]
            declared = [(i, grid) for i, grid in enumerate(grids, 1)
                        if "reported % change" in " ".join(value.casefold() for _, value in grid.values())]
            if not declared:
                continue
            header_row, header = declared[0]
            positions = [k for k in header if k]
            original_row, original = next((i, grid) for i, grid in enumerate(grids, 1)
                                          if 0 in grid and grid[0][1].casefold() == "total")
            values = [original[p][1] for p in positions]
            assert values == next(x["values"] for x in table["rows"] if x["label"] == "Total")
            literal = " ".join(value for _, value in original.values())
            assert literal in table["source_text"]
            result.append({"id": table["id"], "source_url": table["source_url"], "table": number,
                           "row": original_row, "header_row": header_row,
                           "literal_original_row": literal, "serialized_text_is_verbatim": table["text"] in table["source_text"],
                           "columns": [{"html_grid_offset": p + 1, "header": header[p][1], "value": original[p][1]}
                                       for p in positions]})
    return result


def compare(destination, paragraphs, tables, queries, gold, previous, sources, manifest):
    assert manifest == read(destination / "vector-manifest.json")
    runs, coverage = {}, {}
    review = {}
    for t, base in paragraphs.items():
        full = base + tables[t]
        with np.load(destination / f"{t}-vectors.npz", allow_pickle=False) as archive:
            assert archive["ids"].tolist() == [p["id"] for p in full]
            assert archive["query_ids"].tolist() == list(queries[t])
            vectors, query_vectors = archive["documents"], archive["queries"]
        assert vectors.shape == (len(full), 1536) and query_vectors.shape == (len(queries[t]), 1536)
        start = time.perf_counter()
        bm_base, bm_full = index_bm25(base), index_bm25(full)
        build = time.perf_counter() - start
        for (case, query), qv in zip(queries[t].items(), query_vectors, strict=True):
            expected = gold["cases"][case]
            base_labels = {row["id"] for row in expected}
            goal_ids = {row["id"] for row in expected if row["label"] in {"Direct", "Partial"}}
            historical = [x["id"] for x in previous["cases"][case]["arms"]["Baseline"]["ranking"]]
            outputs = {}
            for dense_arm, hybrid_arm, docs, matrix, lex, extra in (
                ("Baseline", "A", base, vectors[:len(base)], bm_base, set()),
                ("B", "C", full, vectors, bm_full, {x["id"] for x in tables[t]}),
            ):
                start = time.perf_counter()
                full_dense = app.rank_passages(docs, matrix, qv, top_k=len(docs))
                top_dense = app.deduplicate_ranked(full_dense, top_k=15)
                dense_sec = time.perf_counter() - start
                start = time.perf_counter()
                top_hybrid = fuse([x["passage"] for x in top_dense],
                                  [x["passage"] for x in bm25(docs, lex, query)])
                hybrid_sec = time.perf_counter() - start
                full_positions = {row["id"]: rank for rank, (row, _) in enumerate(full_dense, 1)}
                for name, ranked, sec in ((dense_arm, top_dense, dense_sec),
                                           (hybrid_arm, top_hybrid, dense_sec + hybrid_sec)):
                    top = [x["passage"] for x in ranked]
                    ids = [row["id"] for row in top]
                    outputs[name] = {"elapsed_seconds": sec, "metrics": evaluation(expected, top, extra),
                                     "ranking": [{"rank": i, **x["passage"], "score": float(x["score"])}
                                                 for i, x in enumerate(ranked, 1)],
                                     "dense_channel_full_positive_ranks": {id_: full_positions.get(id_)
                                                                           for id_ in sorted(goal_ids)},
                                     "known_index_coverage": {"covered": len(goal_ids & full_positions.keys()),
                                                              "positive_count": len(goal_ids)}}
                    for rank, row in enumerate(top, 1):
                        if row["id"] not in base_labels:
                            review.setdefault(case, {}).setdefault(row["id"], {"evidence": row, "arms": {}})["arms"][name] = rank
            rebuilt = [x["id"] for x in outputs["Baseline"]["ranking"]]
            for arm, outcome in outputs.items():
                ranked_ids = {x["id"] for x in outcome["ranking"]}
                outcome["new_known_hits"] = sorted((ranked_ids - set(rebuilt)) & goal_ids)
                outcome["lost_known_hits"] = sorted((set(rebuilt) - ranked_ids) & goal_ids)
            runs[case] = {"query": query, "historical_baseline": historical, "baseline_exact": rebuilt == historical,
                          "baseline_overlap": len(set(rebuilt) & set(historical)), "arms": outputs}
        coverage[t] = {"paragraphs": len(base), "tables": len(tables[t]), "dimension": vectors.shape[1],
                       "vector_payload_bytes": vectors.nbytes, "npz_file_bytes": (destination / f"{t}-vectors.npz").stat().st_size,
                       "bm25_both_build_seconds": build}
    summary = {}
    for cohort in ("PEP", "CAT", "combined"):
        selected = [v for k,v in runs.items() if cohort == "combined" or k.startswith(cohort + "/")]
        summary[cohort] = {arm: {kind: aggregate([v["arms"][arm]["metrics"][kind] for v in selected])
                                for kind in ("strict", "inclusive")} for arm in ("Baseline", "A", "B", "C")}
    save(destination / "rankings-and-metrics.json", {"cases": runs, "summary": summary, "index": coverage})
    save(destination / "new-top15-review-input.json", review)
    save(destination / "table-source-map.json", source_map(sources, tables))
    print(json.dumps({k: {"baseline_exact": v["baseline_exact"], "overlap": v["baseline_overlap"],
                         "new_candidates": len(review.get(k, {}))} for k, v in runs.items()}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("rebuild", "compare"))
    parser.add_argument("--output", type=Path, default=HERE / "run-01")
    args = parser.parse_args()
    paragraphs, tables, queries, gold, previous, sources, manifest = corpus()
    if args.mode == "rebuild":
        rebuild(args.output, paragraphs, tables, queries, manifest)
    else:
        compare(args.output, paragraphs, tables, queries, gold, previous, sources, manifest)
