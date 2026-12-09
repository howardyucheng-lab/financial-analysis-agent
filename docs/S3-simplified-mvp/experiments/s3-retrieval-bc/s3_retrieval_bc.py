import hashlib
import json
from collections import defaultdict
from pathlib import Path
from time import perf_counter

import numpy as np
from dotenv import load_dotenv
from openai import OpenAI
from financial_analysis_agent.agent.evidence import deduplicate_ranked, rank_passages

root = Path.home() / "Desktop/financial-analysis-agent"
base = root / "docs/S3-simplified-mvp"
exp = base / "experiments"
baseline = json.loads((exp / "s3-retrieval-ac/result.json").read_text(encoding="utf-8"))
bank = json.loads((base / "question-bank-s3-draft.json").read_text(encoding="utf-8"))
path = root / "notebooks/agent_development/sbux_2025_embeddings.npz"
assert hashlib.sha256(path.read_bytes()).hexdigest() == baseline["cache_sha256"]
with np.load(path, allow_pickle=False) as cache:
    passages = json.loads(cache["passages"].item())
    vectors = cache["vectors"]
    model = cache["model"].item()
assert model == baseline["model"] and len(passages) == 1185
assert all(all(p[k] == v for k, v in baseline["scope"].items()) for p in passages)
out = Path("s3-retrieval-bc")
out.mkdir(exist_ok=False)
load_dotenv(root / ".env")
client = OpenAI(timeout=60, max_retries=0)
result = {**baseline, "fusion": {"method": "RRF", "k": 60, "per_query_top_k": 15},
          "questions": {}}
for qid, old in baseline["questions"].items():
    question = bank["questions"][qid]
    queries = [{"requirement_id": r["requirement_id"],
                "query": question["question"] + "\nRequired evidence: " + r["description"]}
               for r in question["required_evidence"]]
    start = perf_counter()
    response = client.embeddings.create(model=model, input=[q["query"] for q in queries])
    embedded = perf_counter()
    scores = defaultdict(float)
    candidates = {}
    for q, vector in zip(queries, sorted(response.data, key=lambda row: row.index), strict=True):
        top = deduplicate_ranked(rank_passages(passages, vectors, vector.embedding,
                                              top_k=len(passages)), top_k=15)
        q["top15"] = top
        for rank, row in enumerate(top, 1):
            pid = row["passage"]["id"]
            candidates.setdefault(pid, {"passage": row["passage"], "query_hits": []})
            candidates[pid]["query_hits"].append({
                "requirement_id": q["requirement_id"], "rank": rank, "similarity": row["score"]})
            scores[pid] += 1 / (60 + rank)
    top = [{"rank": rank, "rrf_score": scores[pid], **candidates[pid]}
           for rank, pid in enumerate(sorted(candidates, key=lambda pid: (-scores[pid], pid))[:15], 1)]
    end = perf_counter()
    ranks = {r["passage"]["id"].removeprefix(baseline["scope"]["accession"] + "-"): r["rank"] for r in top}
    hits = {req: ranks.get(ev) for req, ev in old["targets"].items()}
    result["questions"][qid] = {**old, "B": {
        "queries": queries, "top15": top, "ranks_by_requirement": hits,
        "covered": sum(rank is not None for rank in hits.values()), "denominator": len(hits),
        "new_embedding_calls": 1, "query_vectors": len(queries),
        "new_embedding_tokens": response.usage.total_tokens, "embedding_seconds": embedded-start,
        "ranking_seconds": end-embedded, "latency_seconds": end-start}}
    (out / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(qid, hits, response.usage.total_tokens, round(end-start, 3), flush=True)
