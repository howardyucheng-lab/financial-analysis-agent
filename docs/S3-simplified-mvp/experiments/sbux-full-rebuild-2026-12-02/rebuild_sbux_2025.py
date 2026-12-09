"""Rebuild the full filing index from SEC HTML using Notebook 17 preparation."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from openai import OpenAI
from dotenv import load_dotenv
from financial_analysis_agent.agent.evidence import deduplicate_ranked, rank_passages

root = Path.home() / "Desktop/financial-analysis-agent"
exp = root / "docs/S3-simplified-mvp/experiments"
html = Path("sbux-bc28.html")
out = Path("sbux-full-rebuild-2026-12-02")
nb = json.loads((root / "notebooks/agent_development/17_embedding_retrieval.ipynb").read_text(encoding="utf-8"))
env = {}
for index in (1, 2, 3, 8):
    code = "".join(nb["cells"][index]["source"])
    if index == 3:
        code = code.replace('Path.home() / "Downloads" / "sbux-20250928.html"', repr(str(html)))
        code = code.replace("filing_path.read_text", "Path(filing_path).read_text")
    if index == 8:
        code = code.split("RUN_PAID_CALL =", 1)[0]
    exec(compile(code, f"Notebook 17 cell {index}", "exec"), env)
rows = env["eligible"]
assert len(rows) == len({row["id"] for row in rows})
assert all(row["text"].strip() for row in rows)
assert all(all(row.get(key) == val for key, val in env["metadata"].items()) for row in rows)
out.mkdir(exist_ok=True)

def save(name, data):
    (out / name).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

model = env["EMBEDDING_MODEL"]
manifest = {"model": model, "source": env["metadata"],
            "html_sha256": hashlib.sha256(html.read_bytes()).hexdigest(),
            "passages": len(rows), "table_rows": len(env["table_chunks"]),
            "tables_pending_review": len(env["pending_tables"]),
            "utf8_bytes_to_embed": sum(len(row["text"].encode("utf-8")) for row in rows)}
save("manifest.json", manifest)
save("pending-tables.json", env["pending_tables"])
print(manifest, flush=True)
if "--live" not in sys.argv:
    sys.exit(0)

load_dotenv(root / ".env")
client = OpenAI(max_retries=2, timeout=60)
vectors, corpus_tokens = [], 0
for start in range(0, len(rows), 64):
    values, tokens = env["embed_texts"](client, [r["text"] for r in rows[start:start + 64]])
    vectors.extend(values)
    corpus_tokens += tokens
    print(f"Embedded {len(vectors)}/{len(rows)}", flush=True)
matrix = np.asarray(vectors, dtype=np.float32)
assert matrix.shape == (len(rows), 1536) and np.isfinite(matrix).all()
with (out / "sbux_2025_full_reembedded.npz").open("xb") as stream:
    np.savez_compressed(stream, vectors=matrix, passages=json.dumps(rows, ensure_ascii=False), model=model)
bank = json.loads((exp.parent / "question-bank-s3-draft.json").read_text(encoding="utf-8"))
question = bank["questions"]["Q_DEBT_001"]["question"]
query, query_tokens = env["embed_texts"](client, [question])
ranked = rank_passages(rows, matrix, query[0], top_k=len(rows))
top = deduplicate_ranked(ranked, top_k=15)
targets = {"Repayments of long-term debt", "Net proceeds from issuance of long-term debt"}
hits = {r["passage"]["row_label"]: i for i, r in enumerate(top, 1)
        if r["passage"].get("row_label") in targets}
save("retrieval.json", {"question": question, "top15": top, "target_ranks": hits})
manifest.update(corpus_tokens=corpus_tokens, query_tokens=query_tokens, target_ranks=hits)
save("manifest.json", manifest)
print(manifest, flush=True)
