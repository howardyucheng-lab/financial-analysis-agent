import json
import os
from pathlib import Path

import numpy as np

from financial_analysis_agent.agent.evidence import deduplicate_ranked, rank_passages, scope_retrieval

root = Path.home() / "Desktop/financial-analysis-agent"
nb = json.loads((root / "notebooks/agent_development/57_s3_qinv_direct_evidence.ipynb").read_text(encoding="utf-8"))
os.environ["S3_DIRECT_LIVE"] = "1"
os.environ["S3_DIRECT_OUTPUT"] = str(Path.cwd() / "qinv-golden-runs")
env = {}

def run_cell(index, transform=lambda text: text):
    exec(transform("".join(nb["cells"][index]["source"])), env)

run_cell(1)
save = env["save_json"]
out = env["RUN_DIR"]
(out / "golden-case.md").write_bytes(Path("qinv_golden.md").read_bytes())
from openai import OpenAI
client = OpenAI(timeout=60, max_retries=0)
with np.load(root / "notebooks/agent_development/sbux_2025_embeddings.npz", allow_pickle=False) as cache:
    passages, vectors = scope_retrieval(json.loads(cache["passages"].item()), cache["vectors"], "SBUX", "2025-11-14")
    embedding_model = cache["model"].item()
indices = [i for i, row in enumerate(passages) if row["accession"] == "0000829224-25-000114"
           and row["filing_date"] == "2025-11-14" and row["source_url"] == env["filing_url"]]
passages = [passages[i] for i in indices]
vectors = vectors[indices]
assert passages and len({r["id"] for r in passages}) == len(passages)

def retrieve(query, count, stage):
    response = client.embeddings.create(input=query, model=embedding_model)
    env["usage"].append({"stage": stage, "kind": "embedding", **response.usage.model_dump()})
    ranked = rank_passages(passages, vectors, response.data[0].embedding, top_k=len(passages))
    rows = [{"rank": i, "similarity": float(row["score"]), **row}
            for i, row in enumerate(deduplicate_ranked(ranked, top_k=count), 1)]
    save(stage + ".json", {"query": query, "rows": rows, "usage": env["usage"][-1]})
    return rows

env["initial"] = initial = retrieve(env["question"], 15, "initial_retrieval")
save("00_scope.json", {"question": env["question"], "filing_url": env["filing_url"],
                       "financial_context": env["financial"], "embedding_model": embedding_model})
run_cell(3, lambda s: s.replace("class Selection(BaseModel):", "class Selection(BaseModel):\n    followup_query: str")
    .replace("Do not classify every", "When direct evidence is absent, provide one focused search query if useful; otherwise use an empty followup_query. Do not classify every"))
first = env["selection"]
if not env["ids"] and first["followup_query"].strip():
    followup = retrieve(first["followup_query"].strip(), 5, "followup_retrieval")
    merged = {}
    for row in env["selected"] + followup:
        merged.setdefault(" ".join(row["passage"]["text"].split()), row)
    env["initial"] = list(merged.values())
    run_cell(3, lambda s: s.split("    p0487 = next", 1)[0]
        .replace("01_select", "followup_select").replace("02_selected_sources", "followup_selected_sources"))
else:
    save("followup_route.json", {"executed": False, "reason": "Direct evidence selected or no useful query proposed"})
run_cell(5, lambda s: s.replace("print(\"New embedding calls: 0\")", "").replace("supplied passages", "reviewed passages"))
save("run_summary.json", {"initial_selection": first, "final_selection": env["selection"],
                         "final_answer": env["final"], "usage": env["usage"]})
print(out)
