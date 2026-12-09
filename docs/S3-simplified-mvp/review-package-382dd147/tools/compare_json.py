"""Compare two JSON files, ignoring formatting and line endings.

Usage (repo root): python <package>/tools/compare_json.py <regenerated.json> <committed.json>
Prints SAME or DIFFERENT; exit 1 when different.
"""
import json
import sys
from pathlib import Path

a, b = (json.loads(Path(p).read_bytes()) for p in sys.argv[1:3])
print("SAME" if a == b else "DIFFERENT", sys.argv[1], sys.argv[2])
sys.exit(0 if a == b else 1)
