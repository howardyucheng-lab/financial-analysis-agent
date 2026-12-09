"""Runtime fingerprint after the approved s3_components refactor and the BC-63 fix.

File set: the 60da5a12 set without the seven experiment modules and the docs/ question bank, plus
scripts/s3_components/ (8 modules and the packaged question bank).
Hashing: SHA-256 of each file with CRLF normalized to LF, so Windows and Linux checkouts give the same value.
(60da5a12 and earlier hashed raw Windows working-tree bytes; those records stay as they are.)

Usage (repo root): python docs/S3-simplified-mvp/experiments/s3-components-refactor/fingerprint.py [--check]
"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
EX = HERE.parent
OUT = HERE / "candidate-fingerprint.json"
PREVIOUS = "60da5a12f7f534aa136e7280cc7840e3f7115d58cc46eabb5ad36508a4cf4375"
REMOVED = {
    "docs/S3-simplified-mvp/experiments/stage7-costco-holdout/prototype.py",
    "docs/S3-simplified-mvp/experiments/s3-stage6b-cross-company/stage6b_prototype.py",
    "docs/S3-simplified-mvp/experiments/s3-stage6c-integration/stage6c_adapter.py",
    "docs/S3-simplified-mvp/experiments/stage6c-router-holdout/frozen.py",
    "docs/S3-simplified-mvp/experiments/stage6c-model-ab/run.py",
    "docs/S3-simplified-mvp/experiments/stage6c-semantic-review/run.py",
    "docs/S3-simplified-mvp/experiments/stage6c-final-output-refinement/run.py",
    "docs/S3-simplified-mvp/question-bank-s3-draft.json",
}
ADDED = sorted(["scripts/s3_components/" + n for n in (
    "__init__.py", "verified_rows.py", "table_merge.py", "numeric_assembly.py", "routing_rules.py",
    "evaluator_schema.py", "semantic_review.py", "final_rules.py", "data/question-bank-s3-draft.json")])
ARTIFACTS = ["docs/S3-simplified-mvp/experiments/s3-components-refactor/regression.xml",
             "docs/S3-simplified-mvp/experiments/s3-components-refactor/replay-b1.json",
             "docs/S3-simplified-mvp/experiments/s3-components-refactor/derive.py",
             "tests/test_s3_components_equivalence.py", "tests/test_s3_debt_bc63.py"]


def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def build():
    old = json.loads((EX / "b1-integration/candidate-fingerprint.json").read_bytes())
    assert old["runtime_tree_sha256"] == PREVIOUS
    assert REMOVED <= set(old["runtime_sha256"]), REMOVED - set(old["runtime_sha256"])
    files = sorted((set(old["runtime_sha256"]) - REMOVED) | set(ADDED))
    runtime = {p: sha(p) for p in files}
    tree = hashlib.sha256(json.dumps(runtime, sort_keys=True).encode()).hexdigest()
    changed = sorted(p for p in files if p not in ADDED and _changed_since_freeze(p))
    return {"status": "candidate", "hashing": "sha256 of file bytes with CRLF normalized to LF",
            "runtime_tree_sha256": tree, "runtime_sha256": runtime,
            "previous_frozen_runtime_tree_sha256": PREVIOUS,
            "removed_files": sorted(REMOVED), "added_files": ADDED, "changed_files": changed,
            "validation_artifacts_sha256": {p: sha(p) for p in ARTIFACTS}}


def _changed_since_freeze(path):
    """True if the file differs (ignoring line endings) from its content at the 60da5a12 freeze commit 331364b."""
    import subprocess
    blob = subprocess.run(["git", "show", f"331364b:{path}"], cwd=ROOT, capture_output=True, check=True).stdout
    return blob.replace(b"\r\n", b"\n") != (ROOT / path).read_bytes().replace(b"\r\n", b"\n")


if __name__ == "__main__":
    fp = build()
    if "--check" in sys.argv:
        saved = json.loads(OUT.read_bytes())
        keys = ("runtime_tree_sha256", "runtime_sha256", "validation_artifacts_sha256")
        same = all(saved[k] == fp[k] for k in keys)
        print("tree", fp["runtime_tree_sha256"][:12], "ok" if same else "MISMATCH")
        sys.exit(0 if same else 1)
    OUT.write_text(json.dumps(fp, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: fp[k] for k in ("runtime_tree_sha256", "changed_files", "added_files")}, indent=1),
          len(fp["runtime_sha256"]), "files")
