import json
import os
import sys
from pathlib import Path

import numpy as np
from dotenv import load_dotenv
from openai import OpenAI

from financial_analysis_agent.agent.evidence import deduplicate_ranked, rank_passages

root = Path.home() / "Desktop/financial-analysis-agent"
base = root / "docs/S3-simplified-mvp"
definition = json.loads((base / "question-bank-s3-draft.json").read_text(encoding="utf-8"))["questions"]["Q_OCF_001"]
with np.load(root / "notebooks/agent_development/sbux_2025_embeddings.npz", allow_pickle=False) as cache:
    rows = json.loads(cache["passages"].item())
    idx = [i for i, p in enumerate(rows) if p["ticker"] == "SBUX"
           and p["accession"] == "0000829224-25-000114" and p["filing_date"] == "2025-11-14"]
    vectors = cache["vectors"][idx]
    model_name = cache["model"].item()
rows = [rows[i] for i in idx]
assert len(rows) == 1185
out = Path("bc33-current-ranking")
out.mkdir(exist_ok=False)
def save(name, data):
    (out / name).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

load_dotenv(root / ".env")
response = OpenAI(timeout=60, max_retries=0).embeddings.create(model=model_name, input=definition["question"])
ranked = rank_passages(rows, vectors, response.data[0].embedding, top_k=len(rows))
unique = deduplicate_ranked(ranked, top_k=len(rows))
full = [{"rank": i, "id": r["passage"]["id"], "score": float(r["score"]),
         "duplicate_ids": [p["id"] for p in r["duplicates"]]} for i, r in enumerate(unique, 1)]
targets = {suffix: next(r for r in full if any(x.endswith("-" + suffix) for x in [r["id"], *r["duplicate_ids"]]))
           for suffix in ("t0026-r024", "p0487")}
result = {"question": definition["question"], "passage_count": len(rows), "ranked_count": len(full),
          "embedding_model": model_name, "embedding_usage": response.usage.model_dump(),
          "targets": targets, "cutoff": full[14], "top15": unique[:15],
          "evaluation": "not_run_missing_target"}
save("full-ranking.json", full)
save("result.json", result)
print(targets, full[14], flush=True)
if all(r["rank"] <= 15 for r in targets.values()):
    sys.path.insert(0, str(root / "scripts"))
    from run_s3_full_selected_batch import indexed_classification, ChatOpenAI
    from financial_analysis_agent.agent.experiments.s3_requirements import validate_and_register_requirements
    llm = ChatOpenAI(model=os.getenv("OPENAI_MODEL") or "gpt-5.4-mini", reasoning_effort="none",
                     max_tokens=1800, max_retries=0, timeout=60, use_responses_api=False)
    passages = [{"id": r["passage"]["id"], "text": r["passage"]["text"]} for r in unique[:15]]
    requirements = definition["required_evidence"]
    reviews, evaluations = indexed_classification(
        llm, {"question": definition["question"], "required_evidence": requirements, "passages": passages},
        1800, lambda record: save("classification.json", record))
    result["evaluation"] = validate_and_register_requirements(requirements, evaluations, {p["id"] for p in passages})
    save("result.json", result)
