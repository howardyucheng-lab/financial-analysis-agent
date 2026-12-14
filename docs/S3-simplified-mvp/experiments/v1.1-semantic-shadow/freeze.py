"""Fingerprint of prompt v1, the output schema, the model settings and the grading code.

  python freeze.py --write    record the freeze (once, before any held-out work)
"""
import hashlib
import inspect
import json
import sys
from pathlib import Path

import run_shadow as shadow

RECORD = Path(__file__).resolve().parent / "FREEZE.json"
GRADING = ("normal", "source_text", "invalid_evidence", "decision", "architectures", "score", "regrade")


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def fingerprint():
    return {"prompt_v1": digest(shadow.PROMPTS["v1"]),
            "output_schema": digest(json.dumps(shadow.Judgement.model_json_schema(), sort_keys=True)),
            "models": {arm: list(value) for arm, value in shadow.ARMS.items()},
            "max_output_tokens": shadow.MAX_OUTPUT,
            "grading": {name: digest(inspect.getsource(getattr(shadow, name))) for name in GRADING}}


if __name__ == "__main__":
    if "--write" in sys.argv:
        if RECORD.exists():
            raise SystemExit("FREEZE.json exists; a freeze is not rewritten.")
        RECORD.write_text(json.dumps({"frozen_on": "2026-12-13", "fingerprint": fingerprint()}, indent=2),
                          encoding="utf-8")
    print(json.dumps(fingerprint(), indent=1))
