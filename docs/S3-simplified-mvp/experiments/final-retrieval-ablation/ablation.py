"""Replay saved Dense lists and compare fixed-depth RRF without network calls."""

import hashlib
import json
import math
import re
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile

from bs4 import BeautifulSoup

HERE = Path(__file__).resolve().parent
EX = HERE.parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(EX / "ko-e2e-retrieval-evaluation"))
from evaluate import aggregate, app, read, retrieval, save

PEP = EX / "pep-one-click-candidate-acceptance"
GOLD = EX / "ko-e2e-retrieval-evaluation/ground-truth.provisional.json"
CAT = EX / "bc44-cat-scope-diagnosis/scope-live.json"
CAT_ZIP = EX / "mvp-cross-company-holdout-preflight/bc49-section-metadata/CAT-source.zip"
WORD = re.compile(r"[^\W_]+", re.UNICODE)
METRIC = re.compile(r"revenue|sales|operating profit|cash flows?", re.I)
COMPARISON = re.compile(r"(?:%|percent(?:age)?)\s*(?:change|growth)|year.over.year", re.I)


def hash_bytes(data):
    return hashlib.sha256(data).hexdigest()


def words(text):
    return WORD.findall(text.casefold())


def index_bm25(docs):
    counts = [Counter(words(d["text"])) for d in docs]
    postings = defaultdict(list)
    lengths = [sum(row.values()) for row in counts]
    for i, row in enumerate(counts):
        for term, freq in row.items():
            postings[term].append((i, freq))
    return postings, lengths, sum(lengths) / len(lengths)


def bm25(docs, index, query):
    postings, lengths, avg = index
    scores = defaultdict(float)
    k1, b = 1.2, .75
    for term in dict.fromkeys(words(query)):
        hits = postings.get(term, [])
        if not hits:
            continue
        idf = math.log1p((len(docs) - len(hits) + .5) / (len(hits) + .5))
        for i, freq in hits:
            scores[i] += idf * freq * (k1 + 1) / (freq + k1 * (1 - b + b * lengths[i] / avg))
    pairs = [(docs[i], scores[i]) for i in sorted(scores, key=lambda i: (-scores[i], i))]
    return app.deduplicate_ranked(pairs, top_k=15)


def fuse(dense, lexical):
    scores = defaultdict(float)
    original_order = {doc["id"]: n for n, doc in enumerate(dense)}
    docs = {doc["id"]: doc for doc in dense + lexical}
    for channel in (dense, lexical):
        for rank, doc in enumerate(channel, 1):
            scores[doc["id"]] += 1 / (60 + rank)
    ranked = sorted(scores, key=lambda key: (-scores[key], original_order.get(key, 16), key))
    return app.deduplicate_ranked([(docs[key], scores[key]) for key in ranked], top_k=15)


def cells(row):
    result = {}
    pos = 0
    for cell in row.find_all(["td", "th"], recursive=False):
        width = int(cell.get("colspan", 1))
        if int(cell.get("rowspan", 1)) != 1:
            raise ValueError("rowspan not supported by prototype")
        text = " ".join(cell.stripped_strings)
        if text:
            result[pos] = (width, text)
        pos += width
    return result


def index_tables(html, filing, docs):
    """Flatten unambiguous MD&A comparison columns while retaining physical coordinates."""
    soup = BeautifulSoup(html, "html.parser")
    by_text = {doc["text"]: doc for doc in docs if len(doc["text"]) > 40}
    found, omitted = [], []
    for ordinal, table in enumerate(soup.find_all("table"), 1):
        if table.find_parent("table"):
            continue
        raw_text = " ".join(table.stripped_strings)
        if not COMPARISON.search(raw_text):
            continue
        if "$" in raw_text or re.search(r"(?:thousands|millions|billions) of dollars", raw_text, re.I):
            omitted.append({"table": ordinal, "reason": "currency or mixed units need an explicit cell mapping"})
            continue
        path = []
        for prev in table.find_all_previous(["p", "div"], limit=45):
            if prev.find_parent("table") or prev.find(["p", "div", "table"]):
                continue
            previous = by_text.get(" ".join(prev.get_text().split()))
            if previous:
                path = previous["section_path"]
                break
        if not path or "md&a" not in path[0].casefold() or not any(METRIC.search(s) for s in path):
            omitted.append({"table": ordinal, "reason": "MD&A financial caption not established"})
            continue
        rows = [row for row in table.find_all("tr") if row.find_parent("table") is table]
        try:
            grid = [cells(row) for row in rows]
        except ValueError as error:
            omitted.append({"table": ordinal, "reason": str(error)})
            continue
        header_options = [(i, row) for i, row in enumerate(grid[:8])
                          if sum(COMPARISON.search(text) is not None for _, text in row.values()) >= 1
                          and len(row) >= 3]
        if not header_options:
            omitted.append({"table": ordinal, "reason": "no single mappable comparison header"})
            continue
        head_i, header = header_options[-1]
        columns = [(at, text) for at, (_, text) in header.items() if at > 0]
        groups = [(at, at + width, text) for row in grid[:head_i] for at, (width, text) in row.items()]
        years = sorted({text for _, _, text in groups if re.fullmatch(r"20\d{2}", text)})
        lines = [{"label": row[0][1], "values": [row[at][1] for at, _ in columns],
                  "original_cells": [value for _, value in row.values()],
                  "scope": "reported table total" if row[0][1].casefold() == "total" else "row label only"}
                 for row in grid[head_i + 1:] if 0 in row and all(at in row for at, _ in columns)]
        nonempty = [row for row in grid[head_i+1:] if row]
        if not lines or len(lines) != len(nonempty):
            omitted.append({"table": ordinal, "reason": "incomplete column-to-cell mapping"})
            continue
        if "%" not in raw_text and not any("percent" in label.lower() for _, label in columns):
            omitted.append({"table": ordinal, "reason": "percentage units not visible"})
            continue
        labels = [" / ".join([g for a, z, g in groups if a <= at < z] + [label]) for at, label in columns]
        text = "\n".join([" | ".join(path), "Reporting headers: " + ", ".join(years), "Units as disclosed: %", *[
            row["label"] + " | " + " | ".join(f"{label}: {value}" for label, value in zip(labels, row["values"], strict=True))
            for row in lines
        ]])
        identity = f'{filing["accession"]}-table-{ordinal}'
        found.append({**filing, "id": identity, "text": text, "source_text": raw_text,
                      "section_path": path, "locator": f"HTML table {ordinal} (document order)",
                      "source_html_sha256": hash_bytes(str(table).encode()), "unit": "%",
                      "scope_rule": "Preserve all original row labels. Total refers to the displayed grouping only.",
                      "reporting_year_headers": years, "columns": labels, "rows": lines})
    return found, omitted


def compatibility(tables, corpus):
    checks = []
    for table in tables:
        _, allowed = app.router.objective(
            "supported", [{"index": 1, "quote": table["text"], "support": "direct"}], [table]
        )
        assert allowed
        total = next((row for row in table["rows"] if row["label"].casefold() == "total"), None)
        if total:
            lossless_slice = " ".join(total["original_cells"]) in table["source_text"]
        else:
            lossless_slice = None
        checks.append({"id": table["id"], "schema_and_literal_check_against_serialization": bool(allowed),
                       "serialization_verbatim_in_original": table["text"] in table["source_text"],
                       "values_in_original_total_row": lossless_slice,
                       "source_locator_present": bool(table["source_url"] and table["locator"]),
                       "known_native_passage_id_collision": table["id"] in corpus,
                       "integration": "retrieval_only; validate row/column mapping and use literal original source separately"})
    return checks


def evaluation(gold, ranked, extra_indexed=()):
    ranks = {row["id"]: i for i, row in enumerate(ranked, 1)}
    judged = {item["id"]: item for item in gold}
    labels = [{**row, "rank": ranks.get(row["id"]),
               "indexed": row["indexed"] or row["id"] in extra_indexed} for row in gold]
    labels.extend({"id": row["id"], "rank": i, "label": "Unjudged", "indexed": True}
                  for i, row in enumerate(ranked, 1) if row["id"] not in judged)
    return {"strict": retrieval(labels, {"Direct"}), "inclusive": retrieval(labels, {"Direct", "Partial"}),
            "unjudged_in_top15": sum(row["label"] == "Unjudged" for row in labels),
            "direct_ranks": {row["id"]: row["rank"] for row in labels if row["label"] == "Direct"}}


def main(destination):
    fingerprint = read(PEP / "fingerprint.json")
    assert all(hash_bytes((ROOT / f).read_bytes()) == expected for f, expected in fingerprint["runtime_sha256"].items())
    pep_folder = PEP / "live-01"
    pep_filing = read(pep_folder / "structured.json")["filing"]
    cat_run = read(CAT)
    cat_filing = {k: cat_run["candidates"][0][k] for k in ("accession", "ticker", "source_url", "filing_date")}
    with ZipFile(CAT_ZIP) as archive:
        cat_html = archive.read("CAT.html").decode("utf-8-sig")
    companies = {"PEP": ((pep_folder / "PEP.html").read_text(encoding="utf-8-sig"), pep_filing),
                 "CAT": (cat_html, cat_filing)}
    docs = {ticker: app.paragraphs(html, filing) for ticker, (html, filing) in companies.items()}
    indexed = {t: {p["id"]: p for p in rows} for t, rows in docs.items()}
    gold = {f"PEP/{q}": d["evidence"] for q, d in read(GOLD)["PEP"]["questions"].items()}
    cat_source, = [doc for doc in docs["CAT"] if doc["id"].endswith("-p0323")]
    bad_cat, = [doc for doc in docs["CAT"] if doc["id"].endswith("-p0342")]
    gold["CAT/Q_OCF_001"] = [
        {**cat_source, "indexed": True, "label": "Direct",
         "reason": "Existing Step 5 original-source review: consolidated amount, change, cause, and offset."},
        {**bad_cat, "indexed": True, "label": "Context",
         "reason": "MP&E-only opposite movement; explicit scope exclusion from Step 5."},
    ]
    pep_tables = BeautifulSoup(companies["PEP"][0], "html.parser").find_all("table")
    for key, annotations in gold.items():
        ticker = key.split("/")[0]
        for row in annotations:
            if row["label"] not in {"Direct", "Partial"}:
                continue
            original = (app.structured.normalized(pep_tables[int(row["id"].rsplit("-", 1)[-1]) - 1])
                        if not row["indexed"] else indexed[ticker][row["id"]]["text"])
            assert original == row["text"], (key, row["id"])
    records = {f"PEP/{q}": read(pep_folder / f"{q}.json") for q in read(GOLD)["PEP"]["questions"]}
    records["CAT/Q_OCF_001"] = cat_run
    destination.mkdir(parents=True, exist_ok=True)
    save(destination / "ground-truth.frozen.json", {"original_sha256": hash_bytes(GOLD.read_bytes()),
         "cat_review_sha256": hash_bytes((EX/"final-answer-step5/RESULTS.zh-TW.md").read_bytes()),
         "status": {"PEP": "provisional", "CAT": "fixed known scoped control, not exhaustive"},
         "cases": gold})
    tables, skips = {}, {}
    for ticker, (html, filing) in companies.items():
        tables[ticker], skips[ticker] = index_tables(html, filing, docs[ticker])
    save(destination / "table-index.json", {"companies": tables, "omitted_tables": skips,
         "compatibility": {t: compatibility(tables[t], indexed[t]) for t in companies}})
    channel, augmented = {}, {}
    index_seconds = {}
    for ticker, texts in docs.items():
        start = time.perf_counter()
        channel[ticker] = index_bm25(texts)
        augmented[ticker] = index_bm25(texts + tables[ticker])
        index_seconds[ticker] = time.perf_counter() - start
    results = {}
    for label, record in records.items():
        ticker = label.split("/")[0]
        dense = record["candidates"]
        for row in dense:
            assert indexed[ticker][row["id"]]["text"] == row["text"]
        assert len(dense) == 15
        query = record["retrieval_query"]
        start = time.perf_counter()
        lex = bm25(docs[ticker], channel[ticker], query)
        hybrid = fuse(dense, [x["passage"] for x in lex])
        a_time = time.perf_counter() - start
        texts = docs[ticker] + tables[ticker]
        start = time.perf_counter()
        diagnostic = bm25(texts, augmented[ticker], query)
        diagnostic_time = time.perf_counter() - start
        base_rows = [{"passage": d} for d in dense]
        eval_rows = {}
        for name, rows in (("Baseline", base_rows), ("A", hybrid), ("table_bm25_diagnostic", diagnostic)):
            ranked = [x["passage"] for x in rows]
            by_rank = {row["id"]: i for i, row in enumerate(ranked, 1)}
            before = {row["id"]: i for i, row in enumerate(dense, 1)}
            eval_rows[name] = {
                "ranking": [{"rank": i, "id": x["passage"]["id"], "score": x.get("score"),
                             "text": x["passage"]["text"], "source_url": x["passage"]["source_url"]}
                            for i, x in enumerate(rows, 1)],
                "metrics": evaluation(gold[label], ranked, {t["id"] for t in tables[ticker]}
                                      if name == "table_bm25_diagnostic" else ()),
                "positive_rank_changes": [{"id": row["id"], "before": before.get(row["id"]),
                                           "after": by_rank.get(row["id"]), "label": row["label"]}
                                          for row in gold[label] if row["label"] in {"Direct", "Partial"}],
            }
        for blocked in ("B", "C"):
            eval_rows[blocked] = {"ranking": None, "metrics": None,
                                  "reason": "No compatible saved paragraph and query vector pairs. New non-table API embeddings prohibited."}
        eval_rows["Baseline"]["saved_retrieval_seconds"] = record["retrieval_seconds"]
        eval_rows["A"]["incremental_replay_seconds"] = a_time
        eval_rows["table_bm25_diagnostic"]["seconds"] = diagnostic_time
        results[label] = {"query": query, "arms": eval_rows}
    summary = {}
    for cohort, labels in (("PEP", [q for q in results if q.startswith("PEP")]),
                           ("CAT", ["CAT/Q_OCF_001"]), ("combined", list(results))):
        summary[cohort] = {arm: {kind: aggregate([results[q]["arms"][arm]["metrics"][kind] for q in labels])
                                  for kind in ("strict", "inclusive")}
                           for arm in ("Baseline", "A", "table_bm25_diagnostic")}
    coverage = {}
    for ticker in companies:
        full = {**indexed[ticker], **{tab["id"]: tab for tab in tables[ticker]}}
        positives = {row["id"] for label, annotation in gold.items() if label.startswith(ticker + "/")
                     for row in annotation if row["label"] in {"Direct", "Partial"}}
        coverage[ticker] = {"paragraphs": len(docs[ticker]), "added_tables": len(tables[ticker]),
                            "known_positives": len(positives),
                            "baseline_covered": len(positives & indexed[ticker].keys()),
                            "augmented_covered": len(positives & full.keys()),
                            "paragraph_text_bytes": sum(len(x["text"].encode()) for x in docs[ticker]),
                            "table_text_bytes": sum(len(x["text"].encode()) for x in tables[ticker]),
                            "bm25_index_build_seconds_both_variants": index_seconds[ticker]}
    save(destination / "rankings-and-metrics.json", {"status": "partial_ablation", "cases": results,
         "summary": summary, "coverage": coverage, "new_api_calls": 0, "new_tokens": 0, "new_usd": 0})
    print(json.dumps({"coverage": coverage, "summary": summary}, ensure_ascii=False))


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE)
