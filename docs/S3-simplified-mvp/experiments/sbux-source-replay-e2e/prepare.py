"""Prepare locked 10-K and Company Facts snapshots for one-click source replay."""

import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

from bs4 import BeautifulSoup

from run_sbux import HERE, EX, PEP, ROOT, SAVED, app, fingerprint, read, save, sha

ARCHIVE = EX / "s3-stage6b-cross-company/source-cache.zip"
CURRENT_URL = "https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm"


def check_filing(raw, url, end, year):
    soup = BeautifulSoup(raw, "html.parser")
    identifiers = {int(tag.get_text(strip=True)) for tag in soup.find_all(
        "ix:nonnumeric", attrs={"name": "dei:EntityCentralIndexKey"})}
    kinds = {tag.get_text(strip=True) for tag in soup.find_all("ix:nonnumeric", attrs={"name": "dei:DocumentType"})}
    assert identifiers == {829224} and kinds == {"10-K"}
    actual = app.cover(raw, url)
    assert actual["status"] == "verified" and actual["fiscal_year"] == year and actual["period_end"] == end
    return actual


def main():
    frozen = read(PEP / "fingerprint.json")
    current = fingerprint()
    assert all(frozen[key] == value for key, value in current.items())
    stage5 = read(EX / "final-answer-step5/fingerprint.json")
    assert sha(ARCHIVE) == stage5["input_sha256"][ARCHIVE.relative_to(ROOT).as_posix()]
    with ZipFile(ARCHIVE) as archive:
        assert archive.testzip() is None
        source = {name: archive.read(name) for name in ("SBUX.html", "SBUX.json")}
    prior = read(HERE / "prior-capture.json")
    source["SBUX-prior-10k.html"] = (HERE / "SBUX-prior-10k.html").read_bytes()
    assert len(source["SBUX-prior-10k.html"]) == prior["bytes"]
    assert hashlib.sha256(source["SBUX-prior-10k.html"]).hexdigest() == prior["sha256"]
    facts = json.loads(source["SBUX.json"])
    assert int(facts["cik"]) == 829224
    anchors = [("2025-09-28", "0000829224-25-000114", "2025-11-14"),
               ("2024-09-29", "0000829224-24-000057", "2024-11-20")]
    entries = facts["facts"]["us-gaap"]["Assets"]["units"]["USD"]
    for end, accession, filed in anchors:
        assert any(row["end"] == end and row["accn"] == accession and row["filed"] == filed
                   and row["form"] == "10-K" for row in entries)
    meta = {"target": check_filing(source["SBUX.html"], CURRENT_URL, anchors[0][0], 2025),
            "prior": check_filing(source["SBUX-prior-10k.html"], prior["url"], anchors[1][0], 2024)}
    SAVED.mkdir(exist_ok=True)
    for name, raw in source.items():
        file = SAVED / name
        if file.exists():
            assert file.read_bytes() == raw
        else:
            with file.open("xb") as stream:
                stream.write(raw)
    save(SAVED / "source-hashes.json", {name: hashlib.sha256(raw).hexdigest() for name, raw in source.items()})
    save(SAVED / "settings.json", {"ticker": "SBUX", "cik": 829224, "accession": anchors[0][1],
         "filed": anchors[0][2], "stem": "sbux-20250928", "current": anchors[0][0], "prior": anchors[1][0]})
    save(SAVED / "fiscal-metadata.json", meta)
    save(SAVED / "download.json", {"html": {"url": CURRENT_URL, "bytes": len(source["SBUX.html"])},
              "json": {"url": "https://data.sec.gov/api/xbrl/companyfacts/CIK0000829224.json",
                       "bytes": len(source["SBUX.json"])}})
    print(json.dumps({"locked": anchors, "fingerprint": current["runtime_tree_sha256"],
                      "source_count": len(source)}))


if __name__ == "__main__":
    main()
