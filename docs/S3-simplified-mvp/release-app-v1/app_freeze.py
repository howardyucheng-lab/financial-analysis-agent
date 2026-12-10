"""S3 Workbench V1.0 application scope freeze.

File set: every git-tracked file under app/ (code, styles, metadata, requirements, tools, the 90
saved Cached Demo files) and the desktop launcher. Hashing: SHA-256 of each file with CRLF
normalized to LF (same rule as the core runtime fingerprint), then SHA-256 of the sorted JSON map.
The core analysis runtime is frozen separately (382dd147, s3-components-refactor/freeze.json).

  python docs/S3-simplified-mvp/release-app-v1/app_freeze.py           # write app-freeze.json
  python docs/S3-simplified-mvp/release-app-v1/app_freeze.py --check   # compare with it
"""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / "app-freeze.json"
EXTRA = ["Start S3 Workbench (Live).cmd"]


def files() -> list[str]:
    tracked = subprocess.run(["git", "ls-files", "app"], cwd=ROOT, capture_output=True,
                             text=True, check=True).stdout.split()  # fmt: skip
    return sorted(tracked + EXTRA)


def sha(path: str) -> str:
    return hashlib.sha256((ROOT / path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def build() -> dict:
    hashes = {p: sha(p) for p in files()}
    tree = hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()
    return {"app_tree_sha256": tree, "file_count": len(hashes), "files_sha256": hashes}


def main() -> None:
    now = build()
    if "--check" in sys.argv:
        frozen = json.loads(OUT.read_text(encoding="utf-8"))
        ok = now["app_tree_sha256"] == frozen["app_tree_sha256"]
        a, b = now["files_sha256"], frozen["files_sha256"]
        changed = sorted(p for p in set(a) | set(b) if a.get(p) != b.get(p))
        print(f"app tree {now['app_tree_sha256'][:12]} {'ok' if ok else 'CHANGED'}")
        for p in changed:
            print("  changed:", p)
        sys.exit(0 if ok else 1)
    record = json.loads(OUT.read_text(encoding="utf-8")) if OUT.is_file() else {}
    record.update(now)
    OUT.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"app tree {now['app_tree_sha256'][:12]} ({now['file_count']} files) -> {OUT.name}")


if __name__ == "__main__":
    main()
