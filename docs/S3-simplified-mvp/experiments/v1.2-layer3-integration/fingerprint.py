"""Runtime fingerprint with the four-category report: the 73 files of d87ce72d plus the three new presentation scripts.

Same hashing as before: SHA-256 of each file with CRLF normalized to LF; tree = SHA-256 of the sorted JSON map.
The record of d87ce72d (v1.2-layer1-integration/) is not changed; to go back, restore its files and its two paths in runtime_check.py.

Usage (repo root): python docs/S3-simplified-mvp/experiments/v1.2-layer3-integration/fingerprint.py [--check]
"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = HERE / "candidate-fingerprint.json"
PREVIOUS = json.loads((HERE.parent / "v1.2-layer1-integration/candidate-fingerprint.json").read_bytes())
ADDED = ["scripts/s3_authorization_recheck.py", "scripts/s3_presentation.py", "scripts/s3_statement_split.py"]


def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def build():
    old = PREVIOUS["runtime_sha256"]
    runtime = {p: sha(p) for p in sorted([*old, *ADDED])}
    tree = hashlib.sha256(json.dumps(runtime, sort_keys=True).encode()).hexdigest()
    return {"hashing": "sha256 of file bytes with CRLF normalized to LF", "runtime_tree_sha256": tree, "runtime_sha256": runtime,
            "previous_frozen_runtime_tree_sha256": PREVIOUS["runtime_tree_sha256"], "added_files": ADDED,
            "changed_files": [p for p in old if runtime[p] != old[p]]}


if __name__ == "__main__":
    now = build()
    if "--check" in sys.argv:
        same = json.loads(OUT.read_bytes()) == now
        print("tree", now["runtime_tree_sha256"][:12], "ok" if same else "MISMATCH")
        sys.exit(0 if same else 1)
    OUT.write_text(json.dumps(now, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: now[k] for k in ("runtime_tree_sha256", "changed_files", "added_files")}, indent=1), len(now["runtime_sha256"]), "files")
