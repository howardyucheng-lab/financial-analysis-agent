"""Verify the frozen runtime 60da5a12 in a checkout: file hashes, tree hash, freeze record and the diff to da2f8ed9.

Usage (repo root): python <package>/tools/verify_runtime.py
The fingerprint hashes Windows working-tree bytes (CRLF). A checkout with LF line endings is accepted when the
CRLF form of each file matches; the output says which form matched. No network, no API.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path.cwd()
E = ROOT / "docs/S3-simplified-mvp/experiments"
EXPECTED = "60da5a12f7f534aa136e7280cc7840e3f7115d58cc46eabb5ad36508a4cf4375"
PREVIOUS = "da2f8ed9b0980d095fac3b3305e991722c4775ad60d5615ee79754a6c145ce20"
CHANGED = {"scripts/run_s3_mvp.py", "scripts/s3_accounting_basis.py", "scripts/s3_delivery_report.py",
           "scripts/s3_metric_alignment.py", "scripts/s3_reconciliation.py", "scripts/s3_workflow/routing.py"}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def file_hash(path, want):
    raw = (ROOT / path).read_bytes()
    if digest(raw) == want:
        return "raw"
    crlf = raw.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    return "crlf" if digest(crlf) == want else None


def main():
    ok = True
    fp = json.loads((E / "b1-integration/candidate-fingerprint.json").read_bytes())
    old = json.loads((E / "bc62-mdlz-e2e-attempt2/candidate-fingerprint.json").read_bytes())
    freeze = json.loads((E / "b1-integration/freeze.json").read_bytes())
    tree = digest(json.dumps(fp["runtime_sha256"], sort_keys=True).encode())
    print("tree", "ok" if tree == fp["runtime_tree_sha256"] == EXPECTED else "MISMATCH", tree[:12])
    ok &= tree == EXPECTED
    forms = {}
    for path, want in fp["runtime_sha256"].items():
        form = file_hash(path, want)
        forms[form] = forms.get(form, 0) + 1
        if form is None:
            print("  file MISMATCH", path)
            ok = False
    print("files", "ok" if None not in forms else "MISMATCH", len(fp["runtime_sha256"]), "matched as", forms)
    changed = {p for p in fp["runtime_sha256"] if old["runtime_sha256"].get(p) != fp["runtime_sha256"][p]}
    same_set = set(old["runtime_sha256"]) == set(fp["runtime_sha256"])
    print("vs da2f8ed9:", "file set identical" if same_set else "FILE SET DIFFERS",
          "| changed", "ok" if changed == CHANGED else f"UNEXPECTED {sorted(changed ^ CHANGED)}", sorted(changed))
    ok &= same_set and changed == CHANGED and old["runtime_tree_sha256"] == PREVIOUS
    fz = freeze["runtime_tree_sha256"] == EXPECTED and freeze["replaces"] == PREVIOUS
    fz &= file_hash("docs/S3-simplified-mvp/experiments/b1-integration/candidate-fingerprint.json",
                    freeze["candidate_fingerprint_sha256"]) is not None
    fz &= file_hash("docs/S3-simplified-mvp/experiments/b1-mdlz-revenue-e2e/summary.json",
                    freeze["evidence"]["e2e_summary_sha256"]) is not None
    print("freeze record", "ok" if fz else "MISMATCH")
    ok &= fz
    for path, want in fp["validation_artifacts_sha256"].items():
        form = file_hash(path, want)
        print("artifact", "ok" if form else "MISMATCH", path)
        ok &= form is not None
    print("ALL OK" if ok else "FAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
