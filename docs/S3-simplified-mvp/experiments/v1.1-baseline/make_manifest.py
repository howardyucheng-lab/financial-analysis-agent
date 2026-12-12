"""Record hashes of the retained (git-ignored) baseline files and consolidate the failure logs. Offline.

Writes MANIFEST.json and FAILURES.json. Retrieval time is the file's modification time.
"""
import hashlib
import json
import platform
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
TICKERS = "MSI WST RCL RTX NOC DVN CF GIS ED TKO".split()
# Fetched after the run: the run rejected this filing's cover date before writing it to disk.
RETRIEVED_LATER = {"NOC-prior-10k.html"}


def read(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def main():
    companies, failures = [], []
    for ticker in TICKERS:
        folder = HERE / f"live-{ticker}"
        cfg, result = read(folder / "settings.json"), read(folder / "baseline-result.json")
        download, fiscal = read(folder / "download.json"), read(folder / "fiscal-metadata.json")
        urls = {f"{ticker}.html": download.get("html", {}).get("url"),
                f"{ticker}.json": download.get("json", {}).get("url")}
        files = []
        for path in sorted(folder.iterdir()):
            stamp = datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat(timespec="seconds")
            item = {"name": path.name, "bytes": path.stat().st_size,
                    "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "modified_utc": stamp}
            if urls.get(path.name):
                item["url"] = urls[path.name]
            if path.name in RETRIEVED_LATER:
                item["note"] = "retrieved after the baseline run; not an original run artifact"
            files.append(item)
        companies.append({"ticker": ticker, "cik": result.get("cik"), "accession": result.get("accession"),
                          "filed": cfg.get("filed"), "current": cfg.get("current"), "prior": cfg.get("prior"),
                          "prior_source_url": (fiscal.get("prior") or {}).get("source_url"), "files": files})
        if result.get("status") != "completed":
            text = json.dumps(result, ensure_ascii=False).replace(json.dumps(str(ROOT))[1:-1], "<repo>")
            failures.append(json.loads(text))
    manifest = {"engine_runtime": "382dd147", "list_commit": "6c9ed39", "python": platform.python_version(),
                "not_retained": "SEC submissions metadata responses were not saved by the run.",
                "companies": companies}
    (HERE / "MANIFEST.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
    (HERE / "FAILURES.json").write_text(json.dumps(failures, indent=2, ensure_ascii=False), encoding="utf-8")
    print(len(companies), "companies,", sum(len(c["files"]) for c in companies), "files,", len(failures), "failures")


if __name__ == "__main__":
    main()
