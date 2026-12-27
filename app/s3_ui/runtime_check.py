"""Startup check that the S3 engine files match the frozen runtime.

`fingerprint.py --check` needs git history, which a container does not have. This check needs only
the two
saved records: freeze.json (which runtime is frozen) and candidate-fingerprint.json (the per-file
hashes).
Each listed file is re-hashed with CRLF normalized to LF, the same rule the freeze used.

Result: `ok` is True only when every listed file exists, every hash matches, and the recomputed
tree hash
equals the frozen one. The app disables Live Analysis when `ok` is False; Cached Demo stays
available with a
warning in the header.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FREEZE_DIR = ROOT / "docs/S3-simplified-mvp/experiments/v1.2-period-retrieval-integration"
EXPECTED_RUNTIME = "32158384fa99f1070114323f304571a868801145e6b32f9b8789972cda149d9d"


@dataclass
class RuntimeCheck:
    ok: bool
    expected: str
    actual: str | None
    files: int = 0
    mismatched: list[str] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)
    error: str | None = None

    @property
    def short(self) -> str:
        return (self.actual or self.expected)[:8]

    def reason(self) -> str:
        if self.ok:
            return f"Runtime {self.expected[:8]} verified ({self.files} files)."
        if self.error:
            return f"Runtime check could not run: {self.error}"
        parts = []
        if self.missing:
            parts.append(f"{len(self.missing)} file(s) missing")
        if self.mismatched:
            parts.append(f"{len(self.mismatched)} file(s) changed")
        if not parts:
            parts.append(
                f"tree hash {str(self.actual)[:8]} differs from frozen {self.expected[:8]}"
            )
        return "Runtime does not match the frozen version: " + ", ".join(parts) + "."


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def check(
    root: Path = ROOT, freeze_dir: Path = FREEZE_DIR, expected: str = EXPECTED_RUNTIME
) -> RuntimeCheck:
    try:
        freeze = json.loads((freeze_dir / "freeze.json").read_bytes())
        manifest = json.loads((freeze_dir / "candidate-fingerprint.json").read_bytes())
    except (OSError, ValueError) as exc:
        return RuntimeCheck(
            False, expected, None, error=f"freeze records unreadable ({type(exc).__name__})"
        )
    if freeze.get("status") != "frozen" or freeze.get("runtime_tree_sha256") != expected:
        return RuntimeCheck(
            False,
            expected,
            freeze.get("runtime_tree_sha256"),
            error="freeze.json does not name the expected frozen runtime",
        )
    listed: dict[str, str] = manifest.get("runtime_sha256") or {}
    actual_hashes, mismatched, missing = {}, [], []
    for rel, want in sorted(listed.items()):
        path = root / rel
        if not path.is_file():
            missing.append(rel)
            continue
        actual_hashes[rel] = file_sha256(path)
        if actual_hashes[rel] != want:
            mismatched.append(rel)
    tree = None
    if not missing:
        tree = hashlib.sha256(json.dumps(actual_hashes, sort_keys=True).encode()).hexdigest()
    ok = bool(listed) and not missing and not mismatched and tree == expected
    return RuntimeCheck(ok, expected, tree, len(listed), mismatched, missing)
