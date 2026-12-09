"""Compare a regenerated JSON file with its committed version, ignoring formatting and line endings.

Usage (repo root): python <package>/tools/same_json.py <repo-relative path> [<path> ...]
Reads the committed version with `git show HEAD:<path>`. Prints SAME or DIFFERENT per file; exit 1 on any difference.
"""
import json
import subprocess
import sys
from pathlib import Path


def main(paths):
    bad = 0
    for path in paths:
        committed = json.loads(subprocess.run(["git", "show", f"HEAD:{path}"], capture_output=True, check=True).stdout)
        current = json.loads(Path(path).read_bytes())
        same = committed == current
        bad += not same
        print("SAME" if same else "DIFFERENT", path)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
