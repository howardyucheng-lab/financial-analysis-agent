"""Sensitive-content scan for anything the Workbench packages, stores or offers for download.

Used by the Cached Demo packager (a hit stops packaging), by the review service (refuses such text)
and by the M2 tests on the audit trail, review store and download files.
Rules: docs/S3-simplified-mvp/productization/SENSITIVE-SCAN.zh-TW.md.
Hits report the rule and a short excerpt, so callers must not log them anywhere persistent.
"""

from __future__ import annotations

import re

# Sensitive-content rules (documented in productization/SENSITIVE-SCAN.zh-TW.md).
SENSITIVE = [
    # one or two backslashes: raw text and JSON-escaped paths
    ("local Windows user path", re.compile(r"[A-Za-z]:\\{1,2}(Users|home)\b", re.I)),
    ("local Windows user path", re.compile(r"[A-Za-z]:/(Users|home)/", re.I)),
    ("local POSIX home path", re.compile(r"(?<![\w.])/(home|Users)/[\w.-]+")),
    ("e-mail address", re.compile(r"[\w.+-]+@[\w-]+\.[A-Za-z]{2,}")),
    ("OpenAI-style API key", re.compile(r"\bsk-[A-Za-z0-9_-]{16,}")),
    ("bearer token", re.compile(r"\bBearer\s+[A-Za-z0-9._~+/-]{16,}")),
    (
        "credential assignment",
        re.compile(
            r"\b(api[_-]?key|secret|password|access[_-]?token)\b[\"']?\s*[:=]\s*[\"']?[^\s\"']{8,}",
            re.I,
        ),
    ),
    ("secret environment variable name", re.compile(r"OPENAI_API_KEY|SEC_USER_AGENT")),
]


def scan(name: str, data: bytes | str) -> list[str]:
    text = data.decode("utf-8", errors="replace") if isinstance(data, bytes) else data
    return [f"{name}: {label}" for label, rx in SENSITIVE if rx.search(text)]
