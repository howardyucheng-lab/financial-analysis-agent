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

composer/presentation.json (the four-category view): a V1.2 run saved its own, which is copied
unchanged. It must not be computed again here: the engine rules it depends on have switches that
were on online and are off here, and the answers would change. For an earlier run, which has none,
it is computed here from the saved run; it only sorts and links what the run already holds, without
a model call.

Changes made while copying (nothing else is edited):
- settings.json: the `output` field is removed (it holds the development machine's absolute path).
Every packaged file is then scanned for local paths, e-mail addresses and API-key patterns; any
hit stops
the build.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "app"), str(ROOT / "scripts")]
import s3_presentation  # noqa: E402
from s3_ui.passage_links import passage_links  # noqa: E402
from s3_ui.sensitive import scan  # noqa: E402

EX = ROOT / "docs/S3-simplified-mvp/experiments"
OUT = ROOT / "app/demo-data"

EQUIVALENCE = (
    "Not re-run on the frozen runtime 382dd147. The changes from this runtime to 382dd147 were "
    "verified offline only (saved-record replay with 0 changes; saved-output equivalence); "
    "382dd147 has no new E2E. See docs/S3-simplified-mvp/release-v1/RELEASE-SUMMARY.zh-TW.md."
)
ORIGINAL_HELD_OUT = (
    "Original Held-out run, kept exactly as recorded. Later runtimes add the BC-61 (accounting "
    "basis) and BC-62 (financial metric) vetoes, so 382dd147 would not reproduce this output; "
    "the re-run on 1c7a5f6b is listed separately."
)
OFFICIAL_HELD_OUT = (
    "Official Held-out result: runtime bb9bd377 (SHW and VZ together) — 0/4 valid answers, "
    "1 incorrect authorization (BC-61, accounting basis, VZ)."
)
PRIMARY = (
    "Run on the frozen runtime 382dd147 through the Workbench Live entry (real engine), "
    "2026-12-10, approved by the developer; saved unchanged."
)
RERUN_NOTE = "This re-run does not replace the official Held-out result; open the bb9bd377 run."
V12 = (
    "Run on the online version V1.2 (engine 2d77e3b4, first review gpt-6-luna, second review "
    "gpt-6.2-sol) through the deployed Workbench Live entry, 2026-12-29 (UTC); saved unchanged."
)
CHOSEN = "Chosen for the demo after seeing its result, so it is not a test on an unseen company."
# The selector lists the runs that are not archived. Every archived run was made before V1.2 with
# gpt-5.4-mini as the first model (developer, 2026-12-30); each stays packaged and opens by link.
RUNS = [
    {
        "run_id": "SBUX-2d77e3b4",
        "ticker": "SBUX",
        "folder": "demo-v1.2",
        "role": "primary_demo",
        "version": "V1.2",
        "equivalence": V12,
        "note": f"Default Cached Demo. A development company. {CHOSEN}",
    },
    {
        "run_id": "CSCO-2d77e3b4",
        "ticker": "CSCO",
        "folder": "demo-v1.2",
        "role": "primary_demo",
        "version": "V1.2",
        "equivalence": V12,
        "note": CHOSEN,
    },
    {
        "run_id": "NVDA-2d77e3b4",
        "ticker": "NVDA",
        "folder": "demo-v1.2",
        "role": "primary_demo",
        "version": "V1.2",
        "equivalence": V12,
        "note": CHOSEN,
    },
    {
        "run_id": "SBUX-382dd147",
        "archived": True,
        "ticker": "SBUX",
        "folder": "demo-sbux",
        "role": "primary_demo",
        "equivalence": (
            "Run on the frozen runtime 382dd147 through the deployed Workbench Live entry (real "
            "engine), 2026-12-14, by the developer; saved unchanged."
        ),
        "note": (
            "Default Cached Demo until V1.2. FY2025 vs FY2024, chosen for the demo after seeing "
            "its result. A development company, not a Held-out result."
        ),
    },
    {
        "run_id": "MSFT-382dd147",
        "archived": True,
        "ticker": "MSFT",
        "folder": "demo-msft-nvda",
        "role": "primary_demo",
        "note": "Primary Cached Demo company. Questions selected automatically.",
    },
    {
        "run_id": "NVDA-382dd147",
        "archived": True,
        "ticker": "NVDA",
        "folder": "demo-msft-nvda",
        "role": "primary_demo",
        "note": "Primary Cached Demo company. Questions selected automatically.",
    },
    {
        "run_id": "MDLZ-da2f8ed9",
        "archived": True,
        "ticker": "MDLZ",
        "folder": "bc62-mdlz-e2e-attempt2",
        "role": "development",
        "note": "Final Composite Evaluation run (BC-62, second attempt).",
    },
    {
        "run_id": "UNP-1c7a5f6b",
        "archived": True,
        "ticker": "UNP",
        "folder": "bc61-final-e2e",
        "role": "development",
        "note": "Final Composite Evaluation run.",
    },
    {
        "run_id": "ORCL-1c7a5f6b",
        "archived": True,
        "ticker": "ORCL",
        "folder": "bc61-final-e2e",
        "role": "development",
        "note": "Final Composite Evaluation run.",
    },
    {
        "run_id": "SHW-bb9bd377",
        "archived": True,
        "ticker": "SHW",
        "folder": "final-e2e",
        "role": "held_out_official",
        "note": "Original Held-out run (official result).",
    },
    {
        "run_id": "SHW-1c7a5f6b",
        "archived": True,
        "ticker": "SHW",
        "folder": "bc61-final-e2e",
        "role": "held_out_rerun",
        "note": "Held-out company, re-run after BC-61.",
    },
    {
        "run_id": "VZ-bb9bd377",
        "archived": True,
        "ticker": "VZ",
        "folder": "final-e2e",
        "role": "held_out_official",
        "note": (
            "Original Held-out run (official result); contains the BC-61 incorrect authorization."
        ),
    },
    {
        "run_id": "VZ-1c7a5f6b",
        "archived": True,
        "ticker": "VZ",
        "folder": "bc61-final-e2e",
        "role": "held_out_rerun",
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


def sha(data: bytes) -> str:
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def source(spec: dict) -> Path:
    return EX / spec["folder"] / f"live-{spec['ticker']}"


def package(spec: dict, presentation: bytes) -> tuple[dict, dict[str, bytes]]:
    folder = source(spec)
    summary = json.loads((EX / spec["folder"] / "summary.json").read_bytes())
    company_summary = summary["companies"][spec["ticker"]]
    files: dict[str, bytes] = {}
    names = FILES + sorted(p.name for p in folder.glob("Q_*.json"))
    for name in names:
        data = (folder / name).read_bytes()
        if name == "settings.json":
            settings = json.loads(data)
            settings.pop("output", None)
            data = (json.dumps(settings, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
        files[name] = data
    report = json.loads(files["composer/investigation-report.json"])
    filing_html = (folder / f"{spec['ticker']}.html").read_text(encoding="utf-8", errors="replace")
    links = passage_links(report, filing_html)
    files["ui-links.json"] = (
        json.dumps(
            {"filing_sha256": sha(filing_html.encode("utf-8")), "links": links},
            indent=1,
            ensure_ascii=False,
        )
        + "\n"
    ).encode("utf-8")
    files[s3_presentation.FILE] = presentation
    screening = json.loads(files["screening.json"])
    company = next(
        (f.get("company") for f in screening.get("selected_facts") or [] if f.get("company")),
        spec["ticker"],
    )
    fiscal = json.loads(files["fiscal-metadata.json"])
    entry = {
        "ticker": spec["ticker"],
        "company": company,
        "run_id": spec["run_id"],
        "role": spec["role"],
        "archived": bool(spec.get("archived")),
        "version": spec.get("version"),
        "periods": f"FY{fiscal['target']['fiscal_year']} vs FY{fiscal['prior']['fiscal_year']}",
        "runtime": summary["runtime_tree_sha256"],
        "source_experiment": f"{spec['folder']}/live-{spec['ticker']}",
        "equivalence": spec.get("equivalence")
        or {"held_out_official": ORIGINAL_HELD_OUT, "primary_demo": PRIMARY}.get(
            spec["role"], EQUIVALENCE
        ),
        "note": spec["note"],
        "official_result": OFFICIAL_HELD_OUT if spec["role"].startswith("held_out") else None,
        "rerun_note": RERUN_NOTE if spec["role"] == "held_out_rerun" else None,
        "summary": {k: company_summary.get(k) for k in ("status", "calls", "usd", "seconds")},
        "links_located": f"{sum(v['located'] for v in links.values())}/{len(links)}",
        "files": {name: sha(data) for name, data in sorted(files.items())},
    }
    return entry, files


def build() -> tuple[dict, dict[str, dict[str, bytes]]]:
    entries, payload = [], {}
    four = {
        spec["run_id"]: (source(spec) / s3_presentation.FILE).read_bytes()
        for spec in RUNS
        if spec.get("version")
    }
    earlier = [spec for spec in RUNS if not spec.get("version")]
    with ProcessPoolExecutor(4) as pool:  # each run is checked again by the engine rules (seconds)
        computed = pool.map(s3_presentation.build, [source(spec) for spec in earlier])
        for spec, presentation in zip(earlier, computed, strict=True):
            four[spec["run_id"]] = s3_presentation.dumps(presentation).encode("utf-8")
    for spec in RUNS:
        entry, files = package(spec, four[spec["run_id"]])
        entries.append(entry)
        payload[spec["run_id"]] = files
    catalog = {
        "version": 2,
        "purpose": "Cached Demo for the S3 Workbench: read-only saved results, no API calls.",
        "frozen_runtime": "2d77e3b43ea0f27c19081c7c5f724e370e34752c16229721070edc91d8f545d5",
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
            e["run_id"],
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
