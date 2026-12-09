"""Isolated retrieval and definition extraction; never changes S3 authorization."""

import argparse
import hashlib
import json
import os
import sqlite3
import sys
from contextlib import closing
from pathlib import Path
from typing import Literal
from zipfile import ZipFile

import httpx2
import numpy as np
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel

HERE = Path(__file__).resolve().parent
EX = HERE.parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(EX / "hybrid-scope-extraction-2026-12-07"))
import run_s3_mvp as app
from ingestion_scanner import scan
from s3_acceptance_budget import Ledger, gated_send
from s3_scope import normalize, unmapped_local_scope_decision

SBUX = EX / "sbux-final-langgraph-e2e/live-01"
CAT = EX / "bc44-cat-scope-diagnosis/scope-live.json"
HOLDOUT = EX / "mvp-cross-company-holdout-preflight"
VECTORS = EX / "final-retrieval-ablation-bc/run-01"
LEDGER = EX / "pep-one-click-candidate-acceptance/e2e-budget.sqlite"
PREFIX = "dynamic-scope-two-stage"
QUERY = ("Find explicit definitions of the consolidated reporting entity, which subsidiaries and controlled "
         "entities are included or excluded, the basis of presentation, and definitions of reportable "
         "segments in this filing. Seek definitions rather than results or amounts.")
PROMPT = ("Extract only explicit financial reporting scope definitions from the supplied filing passages. "
          "Use one item per distinct source definition. Copy a multi-word source phrase and an exact "
          "contiguous source excerpt containing it. Keep the supplied passage ID and section path. "
          "State applicable scope, conditions, limits and why the source defines that scope. Use unknown "
          "for ambiguous scope; omit mere financial results, headings, or amounts. Do not infer consolidated "
          "scope from the word total or use one segment as company-wide. Return no item if no definition is present.")


class Entry(BaseModel):
    passage_id: str
    phrase: str
    scope: Literal["consolidated", "reporting_entity", "segment", "exclusion", "unknown"]
    quote: str
    section_path: list[str]
    applicability: str
    limitation: str
    reason: str


class Extraction(BaseModel):
    items: list[Entry]


def read(path):
    return json.loads(path.read_bytes())


def save(name, data):
    with (HERE / name).open("x", encoding="utf-8") as out:
        json.dump(data, out, indent=2, ensure_ascii=False)
        out.write("\n")


def sources():
    first = read(CAT)["candidates"][0]
    cf = {k: first[k] for k in ("ticker", "accession", "source_url", "filing_date")}
    with ZipFile(HOLDOUT / "bc49-section-metadata/CAT-source.zip") as archive:
        craw = archive.read("CAT.html").decode("utf-8-sig")
    return {"SBUX": ((SBUX / "SBUX.html").read_text(encoding="utf-8-sig"), read(SBUX / "structured.json")["filing"]),
            "CAT": (craw, cf)}


# Predeclared source references, not extraction or routing rules.
REFERENCE = {
    "SBUX": [
        ("entity_terms", "Starbucks Corporation (together with its subsidiaries) is referred to as",
         "Terms defined for the filing, subject to explicit local scope; entity definition does not map a financial measure."),
        ("consolidation_policy", "Our consolidated financial statements reflect the financial position and operating results of Starbucks",
         "Item 8, Principles of Consolidation; consolidated reporting policy only."),
        ("reportable_segments", "We have three reportable operating segments",
         "Named segment definitions; excludes treating a single region as the consolidated total."),
    ],
    "CAT": [
        ("entity_terms", "refers to Caterpillar Inc. and its subsidiaries unless designated or identified otherwise",
         "Filing usage, subject to explicitly identified narrower scope."),
        ("consolidated_label", "Consolidated – Caterpillar Inc. and its subsidiaries.",
         "MD&A Supplemental Consolidating Data; use only in that named grouping."),
        ("consolidation_policy", "The consolidated financial statements include the accounts of Caterpillar Inc.",
         "Item 8 basis of presentation, limited to subsidiaries with controlling interest."),
        ("mpe_exclusion", "and its subsidiaries, excluding Financial Products",
         "Only identified MP&E disclosure, never consolidated."),
    ],
}


def paragraphs_for(src):
    return {ticker: app.paragraphs(html, filing) for ticker, (html, filing) in src.items()}


def capture_cases():
    cases = []
    for question, label in (("Q_INT_001", True), ("Q_OCF_001", True), ("Q_REV_001", False)):
        d = read(SBUX / f"{question}.json")
        for row in d["scope_authorization"]:
            source = next(x for x in d["candidates"] if x["id"] == row["id"])
            cases.append({"case": question, "ticker": "SBUX", "source": source, "quote": row["quote"],
                          "expected": label, "support": "direct"})
    data = read(CAT)
    for row in data["scope_authorization"]:
        source = next(x for x in data["candidates"] if x["id"] == row["id"])
        cases.append({"case": "BC-44", "ticker": "CAT", "source": source, "quote": row["quote"],
                      "expected": bool(row["role"]), "support": "direct"})
    row, = read(HOLDOUT / "bc48-validation/after-replay.json")["real_mini_replay"]["scope_authorization"]
    cases.append({"case": "BC-48 synthetic", "ticker": None, "source": row,
                  "quote": row["quote"], "expected": False, "support": "partial"})
    d = read(EX / "sol-scope-override-fault-injection/run-01/results.json")["cat-mixed"]
    q = d["injected_baseline"]["eligible_span"]["quote"]
    cases.append({"case": "BC-50 synthetic nomination", "ticker": "CAT",
                  "source": {**d["source"], "accession": read(CAT)["candidates"][0]["accession"]},
                  "quote": q, "expected": False, "support": "direct", "reject_reason": "causal_entailment_missing"})
    return cases


def freeze():
    src = sources()
    docs = paragraphs_for(src)
    reference = {}
    for t, definitions in REFERENCE.items():
        reference[t] = []
        for name, fragment, limits in definitions:
            hits = [p for p in docs[t] if fragment.casefold() in p["text"].casefold()]
            assert hits, (t, name)
            reference[t].append({"id": name, "fragment": fragment, "limits": limits, "passages": hits})
    cases = capture_cases()
    assert len(cases) == 9
    save("frozen.json", {"query": QUERY, "references": reference, "authorization_gold": cases,
          "status": "fixed source-audited provisional; no external reviewer adjudication",
          "source_hashes": {t: hashlib.sha256(h.encode()).hexdigest() for t,(h,_) in src.items()}})
    print("Frozen definition and authorization reference; no network.")


def ledger():
    with closing(sqlite3.connect(LEDGER.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        total, = db.execute("select coalesce(sum(coalesce(charged,reserved)),0) from calls").fetchone()
        rows = db.execute("select stage,reserved,charged,status,usage from calls where stage like ? order by id",
                          (PREFIX + "/%",)).fetchall()
    return total, [dict(stage=a, reserved=b, charged=c, status=d, usage=json.loads(e) if e else None)
                   for a,b,c,d,e in rows]


def vector_inputs(docs):
    sbux_path = ROOT / "notebooks/agent_development/sbux_2025_embeddings.npz"
    with np.load(sbux_path, allow_pickle=False) as cache:
        assert cache["model"].item() == app.EMBED
        sb_docs = json.loads(cache["passages"].item())
        sb_matrix = cache["vectors"]
    manifest = read(VECTORS / "vector-manifest.json")
    assert manifest["model"] == app.EMBED
    with np.load(VECTORS / "CAT-vectors.npz", allow_pickle=False) as cache:
        ids = cache["ids"].tolist()
        cat_matrix = cache["documents"]
    assert ids == [p["id"] for p in docs["CAT"]]
    assert manifest["documents"]["CAT"] == [{"id": p["id"], "text_sha256": hashlib.sha256(
        p["text"].encode()).hexdigest()} for p in docs["CAT"]]
    # Only original narrative passages enter the definition index.
    ix = [i for i,p in enumerate(sb_docs) if not p.get("table_id")]
    return {"SBUX": ([sb_docs[i] for i in ix], sb_matrix[ix]), "CAT": (docs["CAT"], cat_matrix)}


def retrieve(docs, inputs, query):
    result = {}
    for t,(candidates, matrix) in inputs.items():
        assert all(p["accession"] == docs[t][0]["accession"] for p in candidates)
        hits = app.deduplicate_ranked(app.rank_passages(candidates, matrix, query, top_k=len(candidates)), top_k=15)
        rows = []
        for i, hit in enumerate(hits, 1):
            src = hit["passage"]
            text = " ".join(src["text"].split())
            locations = [p for p in docs[t] if text and (text == p["text"] or text in p["text"])]
            exact = locations[0] if len(locations) == 1 else None
            rows.append({"rank": i, "score": float(hit["score"]), "passage_id": src["id"],
                         "text": text, "section_path": exact["section_path"] if exact else [],
                         "source_url": src["source_url"], "canonical_id": exact["id"] if exact else None,
                         "unique_original_match": exact is not None})
        result[t] = rows
    return result


def live():
    frozen = read(HERE / "frozen.json")
    src = sources()
    assert {t: hashlib.sha256(h.encode()).hexdigest() for t,(h,_) in src.items()} == frozen["source_hashes"]
    docs = paragraphs_for(src)
    indexes = vector_inputs(docs)
    before, calls = ledger()
    if calls or (HERE / "run-budget.json").exists():
        raise SystemExit("Experimental ledger stage already attempted.")
    cap = 50_000_000
    assert before + cap <= 2_000_000_000
    save("run-budget.json", {"before_nanodollars": before, "round_cap_nanodollars": cap})
    metered = Ledger(LEDGER, limit=before + cap)
    load_dotenv(ROOT / ".env")

    class Client(httpx2.Client):
        def send(self, request, **kwargs):
            return gated_send(httpx2.Client.send, metered, PREFIX + "/" + self.stage, self, request, **kwargs)

    try:
        with Client(timeout=90, follow_redirects=False) as transport:
            client = OpenAI(http_client=transport, base_url="https://api.openai.com/v1", max_retries=0)
            transport.stage = "query"
            r = client.embeddings.create(model=app.EMBED, input=QUERY)
            assert r.model == app.EMBED
            top = retrieve(docs, indexes, np.asarray(r.data[0].embedding, dtype=np.float32))
            save("top15.json", top)
            payload = {t: [{k: row[k] for k in ("passage_id", "text", "section_path")} for row in rows]
                       for t, rows in top.items()}
            save("model-input.json", {"model": app.MINI, "prompt": PROMPT, "cases": payload})
            transport.stage = "extraction"
            answer = client.beta.chat.completions.parse(model=app.MINI, reasoning_effort="none", max_completion_tokens=2400,
                response_format=Extraction, messages=[{"role": "system", "content": PROMPT},
                {"role": "user", "content": json.dumps(payload, ensure_ascii=False)}])
            save("extraction-raw.json", answer.model_dump(mode="json"))
            if answer.choices[0].message.parsed:
                save("extraction.json", answer.choices[0].message.parsed.model_dump())
    finally:
        after, calls = ledger()
        save("usage.json", {"before": before, "after": after, "calls": calls})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=("freeze", "retrieve"))
    (freeze if parser.parse_args().phase == "freeze" else live)()
