"""Package the Cached Demo data from saved S3 runs (read-only on the sources).

Usage (repo root):
    python app/tools/build_demo_data.py          # write app/demo-data/
    python app/tools/build_demo_data.py --check  # verify app/demo-data/ against the sources,
    write nothing

What is copied: the engine's JSON outputs and the composed report that the UI reads. Not copied:
SEC HTML
(10-K and prior 10-K) and the Company Facts JSON. Passage links are computed here from the saved
10-K, so the
filing does not have to be in the repository.

Changes made while copying (nothing else is edited):
- settings.json: the `output` field is removed (it holds the development machine's absolute path).
Every packaged file is then scanned for local paths, e-mail addresses and API-key patterns; any
hit stops
the build.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "app"))
from s3_ui.passage_links import passage_links  # noqa: E402

EX = ROOT / "docs/S3-simplified-mvp/experiments"
OUT = ROOT / "app/demo-data"

EQUIVALENCE = (
    "Not re-run on the frozen runtime 382dd147. The changes from this runtime to 382dd147 were "
    "verified "
    "offline only (saved-record replay with 0 changes; saved-output equivalence); 382dd147 has no "
    "new E2E. "
    "See docs/S3-simplified-mvp/release-v1/RELEASE-SUMMARY.zh-TW.md."
)
HELD_OUT_OFFICIAL = (
    "Official Held-out result: runtime bb9bd377 (SHW and VZ) — 0/4 valid answers, 1 incorrect "
    "authorization (BC-61, accounting basis). This saved re-run does not replace it."
)
RUNS = [
    {
        "ticker": "MDLZ",
        "folder": "bc62-mdlz-e2e-attempt2",
        "role": "development",
        "note": "Final Composite Evaluation run for MDLZ (BC-62, second attempt).",
    },
    {
        "ticker": "UNP",
        "folder": "bc61-final-e2e",
        "role": "development",
        "note": "Final Composite Evaluation run.",
    },
    {
        "ticker": "ORCL",
        "folder": "bc61-final-e2e",
        "role": "development",
        "note": "Final Composite Evaluation run.",
    },
    {
        "ticker": "SHW",
        "folder": "bc61-final-e2e",
        "role": "held_out",
        "note": "Held-out company, re-run after BC-61.",
    },
    {
        "ticker": "VZ",
        "folder": "bc61-final-e2e",
        "role": "held_out",
        "note": "Held-out company, re-run after BC-61; now a regression case for BC-61.",
    },
]
FILES = [
    "composer/investigation-report.json",
    "composer/investigation-report.md",
    "screening.json",
    "selection.json",
    "fiscal-metadata.json",
    "workflow-trace.json",
    "run.json",
    "settings.json",
]
SENSITIVE = [
    ("local Windows path", re.compile(r"[A-Za-z]:\\\\(Users|home)", re.I)),
    ("local Windows path", re.compile(r"[A-Za-z]:/(Users|home)/", re.I)),
    ("local POSIX home path", re.compile(r"(?<![\w.])/(home|Users)/[\w.-]+")),
    ("e-mail address", re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")),
    ("API key pattern", re.compile(r"\bsk-[A-Za-z0-9_-]{16,}")),
    ("secret variable", re.compile(r"OPENAI_API_KEY|SEC_USER_AGENT")),
]


def sha(data: bytes) -> str:
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def scan(name: str, data: bytes) -> list[str]:
    text = data.decode("utf-8", errors="replace")
    return [
        f"{name}: {label} ({m.group(0)[:40]!r})"
        for label, rx in SENSITIVE
        for m in [rx.search(text)]
        if m
    ]


def package(spec: dict) -> tuple[dict, dict[str, bytes]]:
    source = EX / spec["folder"] / f"live-{spec['ticker']}"
    summary = json.loads((EX / spec["folder"] / "summary.json").read_bytes())
    company_summary = summary["companies"][spec["ticker"]]
    files: dict[str, bytes] = {}
    names = FILES + sorted(p.name for p in source.glob("Q_*.json"))
    for name in names:
        data = (source / name).read_bytes()
        if name == "settings.json":
            settings = json.loads(data)
            settings.pop("output", None)
            data = (json.dumps(settings, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
        files[name] = data
    report = json.loads(files["composer/investigation-report.json"])
    filing_html = (source / f"{spec['ticker']}.html").read_text(encoding="utf-8", errors="replace")
    links = passage_links(report, filing_html)
    files["ui-links.json"] = (
        json.dumps(
            {"filing_sha256": sha(filing_html.encode("utf-8")), "links": links},
            indent=1,
            ensure_ascii=False,
        )
        + "\n"
    ).encode("utf-8")
    screening = json.loads(files["screening.json"])
    company = next(
        (f.get("company") for f in screening.get("selected_facts") or [] if f.get("company")),
        spec["ticker"],
    )
    entry = {
        "ticker": spec["ticker"],
        "company": company,
        "role": spec["role"],
        "runtime": summary["runtime_tree_sha256"],
        "source_experiment": f"{spec['folder']}/live-{spec['ticker']}",
        "equivalence": EQUIVALENCE,
        "note": spec["note"],
        "official_result": HELD_OUT_OFFICIAL if spec["role"] == "held_out" else None,
        "summary": {k: company_summary.get(k) for k in ("status", "calls", "usd", "seconds")},
        "links_located": f"{sum(v['located'] for v in links.values())}/{len(links)}",
        "files": {name: sha(data) for name, data in sorted(files.items())},
    }
    return entry, files


def build() -> tuple[dict, dict[str, dict[str, bytes]]]:
    entries, payload = [], {}
    for spec in RUNS:
        entry, files = package(spec)
        entries.append(entry)
        payload[spec["ticker"]] = files
    catalog = {
        "version": 1,
        "purpose": "Cached Demo for the S3 Workbench: read-only saved results, no API calls.",
        "frozen_runtime": "382dd147be40aea6b12dbafcf078cda55cb877286516a778385f50423bfba366",
        "excluded": "SEC HTML filings and Company Facts JSON are not packaged.",
        "runs": entries,
    }
    return catalog, payload


def main(check: bool) -> int:
    catalog, payload = build()
    problems = [
        hit
        for ticker, files in payload.items()
        for name, data in files.items()
        for hit in scan(f"{ticker}/{name}", data)
    ]
    catalog_bytes = (json.dumps(catalog, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    problems += scan("catalog.json", catalog_bytes)
    if problems:
        print("Sensitive content found; nothing written:\n  " + "\n  ".join(problems))
        return 1
    if check:
        stale = (
            []
            if (OUT / "catalog.json").is_file()
            and sha((OUT / "catalog.json").read_bytes()) == sha(catalog_bytes)
            else ["catalog.json"]
        )
        for ticker, files in payload.items():
            stale += [
                f"{ticker}/{n}"
                for n, d in files.items()
                if not (OUT / ticker / n).is_file()
                or sha((OUT / ticker / n).read_bytes()) != sha(d)
            ]
        print("demo-data up to date" if not stale else "stale: " + ", ".join(stale))
        return 1 if stale else 0
    if OUT.exists():
        shutil.rmtree(OUT)
    for ticker, files in payload.items():
        for name, data in files.items():
            target = OUT / ticker / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
    (OUT / "catalog.json").write_bytes(catalog_bytes)
    size = sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())
    for e in catalog["runs"]:
        print(
            e["ticker"],
            e["role"],
            e["runtime"][:8],
            "links",
            e["links_located"],
            len(e["files"]),
            "files",
        )
    print(f"total {size / 1e6:.2f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main("--check" in sys.argv))
