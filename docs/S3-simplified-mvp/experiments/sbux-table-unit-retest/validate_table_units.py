"""Validate the unit fix against Starbucks HTML and optionally test retrieval."""
import json
import sys
from pathlib import Path

import numpy as np
from dotenv import load_dotenv
from openai import OpenAI

from financial_analysis_agent.ingestion.filing_tables import extract_financial_tables
from financial_analysis_agent.agent.evidence import deduplicate_ranked, rank_passages

root = Path.home() / "Desktop/financial-analysis-agent"
base = root / "docs/S3-simplified-mvp"
out = Path("sbux-table-unit-retest")
filing = dict(ticker="SBUX", accession="0000829224-25-000114", filing_date="2025-11-14",
              source_url="https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm")
html = Path("sbux-bc28.html").read_bytes()
chunks, pending = extract_financial_tables(html, filing)
by_suffix = {row["id"].split(filing["accession"] + "-")[1]: row for row in chunks}
assert by_suffix["t0023-r022"]["period_values"] == {
    "2025-09-28": "-542.6", "2024-09-29": "-562.0", "2023-10-01": "-550.1"}
assert by_suffix["t0025-r010"]["period_values"] == {
    "2025-09-28": "7,382.3", "2024-09-29": "6,847.4"}
assert all(by_suffix[f"t0025-r{i:03d}"]["unit"] == "USD millions" for i in range(5, 11))
assert not any(x["table_id"].endswith("t0023") and "per share" in x["row_label"].lower() for x in chunks)
assert any(x["table_id"].endswith("t0023") and "Row 29:" in " ".join(x["reasons"]) for x in pending)
bad, rejected = extract_financial_tables(html.replace(b"(in millions, except per share data)",
                                                       b"(in unsupported units)"), filing)
assert not any(x["table_id"].endswith(("t0023", "t0025")) for x in bad)
assert sum(x["table_id"].endswith(("t0023", "t0025")) and "Unrecognized table unit declaration" in x["reasons"]
           for x in rejected) == 2
print("Offline HTML checks passed.", flush=True)
if "--live" not in sys.argv:
    sys.exit(0)

with np.load(root / "notebooks/agent_development/sbux_2025_embeddings.npz", allow_pickle=False) as cache:
    passages = json.loads(cache["passages"].item())
    vectors = cache["vectors"]
    model = cache["model"].item()
old = {row["id"]: row for row in passages}
added = [row for row in chunks if row["id"] not in old]
assert all(old[r["id"]]["text"] == r["text"] for r in chunks if r["id"] in old)
out.mkdir(exist_ok=False)
load_dotenv(root / ".env")
client = OpenAI(timeout=60, max_retries=0)
response = client.embeddings.create(model=model, input=[row["text"] for row in added])
extra = np.asarray([r.embedding for r in sorted(response.data, key=lambda r: r.index)], dtype=vectors.dtype)
assert extra.shape == (len(added), vectors.shape[1])
assert np.isfinite(extra).all()
combined = np.concatenate([vectors, extra])
all_rows = passages + added
with (out / "sbux_2025_table_units_candidate.npz").open("xb") as f:
    np.savez_compressed(f, vectors=combined, passages=json.dumps(all_rows, ensure_ascii=False), model=model)
bank = json.loads((base / "question-bank-s3-draft.json").read_text(encoding="utf-8"))
qids = ("Q_CA_001", "Q_INT_001")
query = client.embeddings.create(model=model, input=[bank["questions"][q]["question"] for q in qids])
result = {"added_rows": len(added), "pending_tables": len(pending), "embedding_tokens": response.usage.total_tokens,
          "query_tokens": query.usage.total_tokens, "questions": {}}
for qid, vector in zip(qids, sorted(query.data, key=lambda r: r.index)):
    before = deduplicate_ranked(rank_passages(passages, vectors, vector.embedding, top_k=len(passages)), top_k=15)
    after = deduplicate_ranked(rank_passages(all_rows, combined, vector.embedding, top_k=len(all_rows)), top_k=15)
    targets = ({f"t0025-r{i:03d}" for i in range(5, 11)} if qid == "Q_CA_001" else {"t0023-r022", "p0424"})
    def ranks(rows):
        return {s: i for i, row in enumerate(rows, 1)
                if (s := row["passage"]["id"].split(filing["accession"] + "-")[1]) in targets}
    result["questions"][qid] = {"before": ranks(before), "after": ranks(after),
                               "target_count": len(targets), "top15": after}
    print(qid, ranks(before), ranks(after), flush=True)
for name, data in [("result.json", result), ("added-rows.json", added), ("pending-tables.json", pending)]:
    (out / name).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
print(len(added), response.usage.total_tokens, query.usage.total_tokens)
