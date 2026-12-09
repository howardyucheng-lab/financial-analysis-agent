"""Build the B1 + BC-57 candidate runtime fingerprint from the da2f8ed9 file set (no files added)."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
EX = HERE.parent
old = json.loads((EX / "bc62-mdlz-e2e-attempt2/candidate-fingerprint.json").read_bytes())
assert old["runtime_tree_sha256"].startswith("da2f8ed9")
files = sorted(old["runtime_sha256"])
sha = lambda p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest()  # noqa: E731
runtime = {p: sha(p) for p in files}
tree = hashlib.sha256(json.dumps(runtime, sort_keys=True).encode()).hexdigest()
changed = sorted(p for p in files if old["runtime_sha256"][p] != runtime[p])
expected = {"scripts/run_s3_mvp.py", "scripts/s3_accounting_basis.py", "scripts/s3_delivery_report.py",
            "scripts/s3_metric_alignment.py", "scripts/s3_reconciliation.py", "scripts/s3_workflow/routing.py"}
missing = sorted(expected - set(files))
artifacts = ["docs/S3-simplified-mvp/experiments/b1-integration/regression.xml",
             "docs/S3-simplified-mvp/experiments/b1-integration/replay.json",
             "tests/test_s3_semantic_review_b1.py", "tests/test_s3_metric_alignment_bc62.py",
             "tests/test_s3_reconciliation_bc57.py", "tests/test_s3_accounting_basis_bc61.py"]
print(json.dumps({"runtime_tree_sha256": tree, "files": len(runtime), "changed": changed, "outside_file_set": missing}))
out = {"status": "candidate", "runtime_tree_sha256": tree, "runtime_sha256": runtime,
       "previous_frozen_runtime_tree_sha256": old["runtime_tree_sha256"], "changed_files": changed,
       "added_files": [], "changed_files_outside_file_set": missing,
       "validation": "offline only: pytest 330/330 (b1-integration/regression.xml); replay of 137 saved records vs frozen "
                     "1ef25b0 modules: 0 authorization changes, 0 reconciliation changes, BC-58 identical, 0 new Sol routes",
       "validation_artifacts_sha256": {p: sha(p) for p in artifacts}}
(HERE / "candidate-fingerprint.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
