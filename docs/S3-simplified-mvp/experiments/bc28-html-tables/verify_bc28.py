import json
from pathlib import Path

import numpy as np
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from openai import OpenAI

from financial_analysis_agent.ingestion.filing_tables import extract_financial_tables
from financial_analysis_agent.agent.evidence import deduplicate_ranked, rank_passages

root = Path.home() / "Desktop/financial-analysis-agent"
accession = "0000829224-25-000114"
filing = dict(ticker="SBUX", accession=accession, filing_date="2025-11-14",
              source_url="https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm")
html = Path("sbux-bc28.html").read_bytes()
chunks, pending = extract_financial_tables(html, filing)
labels = {
    "Net proceeds from issuance of long-term debt": ["1,748.5", "1,995.3", "1,497.8"],
    "Repayments of long-term debt": ["-1,250.0", "-1,825.1", "-1,000.0"],
}
dates = ["2025-09-28", "2024-09-29", "2023-10-01"]
targets = {}
for label, expected in labels.items():
    row, = [r for r in chunks if r["row_label"] == label]
    assert row["period_values"] == dict(zip(dates, expected))
    assert row["unit"] == "USD millions"
    targets[row["id"]] = label

# Mutate the period tag of a real value while keeping the displayed column unchanged.
soup = BeautifulSoup(html, "html.parser")
row = next(t for t in soup.find_all("tr") if t.get_text(" ", strip=True).startswith("Repayments of long-term debt"))
first, second, *_ = row.find_all("ix:nonfraction")
first["contextref"] = second["contextref"]
bad_chunks, bad_pending = extract_financial_tables(str(soup), filing)
assert not any(r["row_label"] == "Repayments of long-term debt" for r in bad_chunks)
assert any("Repayments of long-term debt" in r["html"] and
           any("Year, unit" in reason for reason in r["reasons"]) for r in bad_pending)

out = Path("bc28-results")
out.mkdir(exist_ok=False)
def save(name, data):
    (out / name).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

save("table-chunks.json", chunks)
save("pending-tables.json", pending)
with np.load(root / "notebooks/agent_development/sbux_2025_embeddings.npz", allow_pickle=False) as cache:
    vectors = cache["vectors"]
    passages = json.loads(cache["passages"].item())
    model = cache["model"].item()
assert all(all(p[k] == v for k,v in filing.items()) for p in passages)
load_dotenv(root / ".env")
client = OpenAI(timeout=60, max_retries=0)
added = client.embeddings.create(model=model, input=[r["text"] for r in chunks])
query = json.loads((root / "docs/S3-simplified-mvp/question-bank-s3-draft.json").read_text(encoding="utf-8"))["questions"]["Q_DEBT_001"]["question"]
query_response = client.embeddings.create(model=model, input=query)
q = query_response.data[0].embedding
new_vectors = np.concatenate([vectors, np.asarray([r.embedding for r in added.data], dtype=vectors.dtype)])
all_passages = passages + chunks

def rank(rows, vecs):
    return deduplicate_ranked(rank_passages(rows, vecs, q, top_k=len(rows)), top_k=15)

before, after = rank(passages, vectors), rank(all_passages, new_vectors)
hits = {row["passage"]["id"]: i for i, row in enumerate(after, 1) if row["passage"]["id"] in targets}
with (out / "sbux_2025_with_tables.npz").open("xb") as file:
    np.savez_compressed(file, passages=json.dumps(all_passages, ensure_ascii=False), vectors=new_vectors, model=model)
metrics = {"query": query, "chunks": len(chunks), "pending_tables": len(pending), "targets": targets,
           "target_ranks": hits, "before": before, "after": after,
           "embedding_tokens": {"new_table_chunks": added.usage.total_tokens,
                                "query": query_response.usage.total_tokens},
           "mismatched_year_rejected": True}
save("retrieval-result.json", metrics)
print({key: metrics[key] for key in ("chunks", "pending_tables", "target_ranks", "embedding_tokens")})
