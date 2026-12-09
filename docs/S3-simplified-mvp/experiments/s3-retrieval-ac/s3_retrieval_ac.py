"""Compare saved original-query retrieval with expanded queries on the same corpus."""
import hashlib
import json
from pathlib import Path
from time import perf_counter

import numpy as np
from dotenv import load_dotenv
from openai import OpenAI

from financial_analysis_agent.agent.evidence import deduplicate_ranked, rank_passages

root = Path.home() / "Desktop/financial-analysis-agent"
base = root / "docs/S3-simplified-mvp"
exp = base / "experiments"
cache_path = root / "notebooks/agent_development/sbux_2025_embeddings.npz"
candidate = exp / "sbux-table-unit-retest/sbux_2025_table_units_candidate.npz"
digest = hashlib.sha256(cache_path.read_bytes()).hexdigest()
assert digest == hashlib.sha256(candidate.read_bytes()).hexdigest()
with np.load(cache_path, allow_pickle=False) as cache:
    rows = json.loads(cache["passages"].item())
    model = cache["model"].item()
    vectors = cache["vectors"]
scope = {"ticker": "SBUX", "accession": "0000829224-25-000114", "filing_date": "2025-11-14",
         "source_url": "https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm"}
assert len(rows) == 1185 and all(all(p[k] == v for k, v in scope.items()) for p in rows)
ocf = json.loads((exp / "bc33-current-ranking/result.json").read_text(encoding="utf-8"))
interest = json.loads((exp / "sbux-table-unit-retest/result.json").read_text(encoding="utf-8"))
bank = json.loads((base / "question-bank-s3-draft.json").read_text(encoding="utf-8"))
assert ocf["question"] == bank["questions"]["Q_OCF_001"]["question"]
assert ocf["embedding_model"] == model
baseline = {"Q_OCF_001": ocf["top15"], "Q_INT_001": interest["questions"]["Q_INT_001"]["top15_after"]
            if "top15_after" in interest["questions"]["Q_INT_001"] else interest["questions"]["Q_INT_001"]["top15"]}
expected = {"Q_OCF_001": {"R1": "t0026-r024", "R2": "p0487"},
            "Q_INT_001": {"R1": "t0023-r022", "R2": "p0424"}}
def evaluate(top, labels):
    ranks = {r["passage"]["id"].removeprefix(scope["accession"] + "-"): i
             for i, r in enumerate(top, 1)}
    hits = {req: ranks.get(eid) for req, eid in labels.items()}
    return {"ranks_by_requirement": hits, "covered": sum(rank is not None for rank in hits.values()),
            "denominator": len(hits)}

assert evaluate(baseline["Q_OCF_001"], expected["Q_OCF_001"])["ranks_by_requirement"] == {"R1": 2, "R2": None}
assert evaluate(baseline["Q_INT_001"], expected["Q_INT_001"])["ranks_by_requirement"] == {"R1": 5, "R2": 1}
out = Path("s3-retrieval-ac")
out.mkdir(exist_ok=False)
load_dotenv(root / ".env")
client = OpenAI(timeout=60, max_retries=0)
report = {"cache_sha256": digest, "scope": scope, "passage_count": len(rows),
          "model": model, "top_k": 15, "questions": {}}
for qid, labels in expected.items():
    question = bank["questions"][qid]
    query = question["question"] + "\nRequired evidence:\n" + "\n".join(
        row["description"] for row in question["required_evidence"])
    start = perf_counter()
    response = client.embeddings.create(model=model, input=query)
    embedded_at = perf_counter()
    ranked = rank_passages(rows, vectors, response.data[0].embedding, top_k=len(rows))
    top = deduplicate_ranked(ranked, top_k=15)
    finished = perf_counter()
    report["questions"][qid] = {
        "targets": labels,
        "A": {"query": question["question"], "reused": True, "historical_query_vectors": 1,
              "historical_api_calls": 1 if qid == "Q_OCF_001" else "shared request with Q_CA_001",
              "new_embedding_calls": 0, "new_embedding_tokens": 0, "latency_seconds": None,
              "top15": baseline[qid], **evaluate(baseline[qid], labels)},
        "C": {"query": query, "new_embedding_calls": 1, "new_embedding_tokens": response.usage.total_tokens,
              "embedding_seconds": embedded_at - start, "ranking_seconds": finished - embedded_at,
              "latency_seconds": finished - start, "top15": top, **evaluate(top, labels)},
    }
    (out / "result.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(qid, {k: v["ranks_by_requirement"] for k,v in report["questions"][qid].items() if k in ("A","C")},
          response.usage.total_tokens, round(finished - start, 3), flush=True)
