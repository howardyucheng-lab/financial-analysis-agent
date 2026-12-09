"""Offline shadow comparison using saved filings and explicitly simulated claims."""
import ast
import json
import re
from pathlib import Path

import numpy as np
from claim_guard import validate_claim

ROOT = Path.home() / "Desktop/financial-analysis-agent"
EXPERIMENTS = ROOT / "docs/S3-simplified-mvp/experiments"
old_path = EXPERIMENTS / "s3-stage6c-integration/final/stage6c_final.py"
tree = ast.parse(old_path.read_text(encoding="utf8"))
functions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "compatibility"]
module = ast.Module(body=functions, type_ignores=[])
namespace = {"re": re}
exec(compile(module, str(old_path), "exec"), namespace)
old = namespace["compatibility"]


def passage(cache, suffix):
    with np.load(cache, allow_pickle=False) as archive:
        rows = json.loads(archive["passages"].item())
    return next(row for row in rows if row["id"].endswith("-" + suffix))


wmt = passage(EXPERIMENTS / "s3-stage6c-integration/e2e/WMT-vectors.npz", "p0443")
sbux = passage(ROOT / "notebooks/agent_development/sbux_2025_embeddings.npz", "p0487")
policy = passage(ROOT / "notebooks/agent_development/sbux_2025_embeddings.npz", "p0648")

examples = [
    ("walmart", wmt, "2025-01-31", "ending_balance", "partial",
     "partially offset by increased inventories and receivables related to higher sales growth.",
     ["Grouped with receivables; no separate quantified contribution."]),
    ("starbucks_cash_flow", sbux, "2025-09-28", "cash_flow_adjustment", "supported",
     "a net increase of $451.2 million in inventories", ["Cash-flow adjustment, not a balance-sheet bridge."]),
    ("policy", policy, "2025-09-28", "ending_balance", "context",
     "Inventories are stated at the lower of cost", ["Accounting policy rather than a period driver."]),
    ("simulated_direct", {"id": "demo-1", "ticker": "DEMO", "source_url": "https://example.test",
                          "locator": "demo", "text": "Ending inventory increased due to new store openings."},
     "2025-12-31", "ending_balance", "supported",
     "Ending inventory increased due to new store openings.", []),
]
result = []
for name, row, period, basis, support, quote, limits in examples:
    source = {"company": row["ticker"], "filing_period": period, "source_url": row["source_url"],
              "locator": row.get("locator") or "saved passage", "text": row["text"]}
    objective = {"company": row["ticker"], "period": period, "target_account": "inventory",
                 "accounting_basis": "ending_balance"}
    claim = {"evidence_id": row["id"], "target_account": "inventory", "period": period,
             "accounting_basis": basis, "explicit_claim": support != "context", "source_quote": quote,
             "support_level": support, "limitations": limits}
    # Demo's semantic truth is a manually supplied fixture, not a model verdict.
    approved = [claim] if name == "simulated_direct" else []
    result.append({"case": name, "old": old("Explain the change in ending inventory", row["text"]),
                   "claim_origin": "simulated fixture, not model output", "claim": claim,
                   "new": validate_claim(claim, {row["id"]: source}, objective, approved)})

assert [x["new"]["status"] for x in result] == ["partial", "unresolved", "unresolved", "supported"]
Path(__file__).with_name("shadow-results.json").write_text(json.dumps(result, indent=2), encoding="utf8")
print("Four fixed-input shadow fixtures passed; no LLM calls.")
