"""Build the BC-61 candidate runtime fingerprint: the bb9bd377 file set plus scripts/s3_accounting_basis.py."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
EX = HERE.parent
old = json.loads((EX / "final-e2e/candidate-fingerprint.json").read_bytes())
files = sorted(set(old["runtime_sha256"]) | {"scripts/s3_accounting_basis.py"})
sha = lambda p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest()  # noqa: E731
runtime = {p: sha(p) for p in files}
tree = hashlib.sha256(json.dumps(runtime, sort_keys=True).encode()).hexdigest()
changed = sorted(p for p in old["runtime_sha256"] if old["runtime_sha256"][p] != runtime[p])
artifacts = ["docs/S3-simplified-mvp/experiments/bc61-accounting-basis/regression.xml",
             "docs/S3-simplified-mvp/experiments/bc61-accounting-basis/replay.json",
             "tests/test_s3_accounting_basis_bc61.py"]
print(json.dumps({"runtime_tree_sha256": tree, "files": len(runtime), "changed": changed}))
out = {"status": "candidate", "runtime_tree_sha256": tree, "runtime_sha256": runtime,
       "previous_frozen_runtime_tree_sha256": old["runtime_tree_sha256"], "changed_files": changed,
       "added_files": ["scripts/s3_accounting_basis.py"],
       "validation": "pytest 277/277 (bc61-accounting-basis/regression.xml); BC-61 replay of saved records changes only final-e2e VZ Q_NET_001",
       "validation_artifacts_sha256": {p: sha(p) for p in artifacts}}
(HERE / "candidate-fingerprint.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
