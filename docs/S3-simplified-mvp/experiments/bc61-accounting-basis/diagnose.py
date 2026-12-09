"""BC-61 diagnosis: what accounting-basis information exists at each layer. Offline; no API calls.

1. Income statement NCI per saved filing: current-period ProfitLoss vs NetIncomeLoss and the NCI line.
2. Every saved Q_NET_001 / Q_NPM_001 record: R1 basis, Mini source_basis, Sol target_basis/basis, Python decision.
Writes diagnosis.json next to this file.
"""
import json
import re
from pathlib import Path

from bs4 import BeautifulSoup

HERE = Path(__file__).resolve().parent
EX = HERE.parent
FILINGS = {"MDLZ": "final-e2e/live-MDLZ", "UNP": "final-e2e/live-UNP", "ORCL": "final-e2e/live-ORCL",
           "SHW": "final-e2e/live-SHW", "VZ": "final-e2e/live-VZ",
           "SBUX": "bc56-company-level-scope/sbux-rerecord/live-01",
           "PEP": "pep-one-click-candidate-acceptance/live-01", "KO": "ko-e2e-retrieval-evaluation/live-01"}
WANT = {"us-gaap:profitloss": "ProfitLoss", "us-gaap:netincomeloss": "NetIncomeLoss",
        "us-gaap:netincomelossattributabletononcontrollinginterest": "NCI"}


def income_nci(ticker, rel):
    d = EX / rel
    s = json.loads((d / "structured.json").read_bytes())
    current = json.loads((d / "fiscal-metadata.json").read_bytes())["target"]["period_end"]
    idx = s["statement_matches"].get("income") or []
    if not idx:
        return {"income_statement": None, "note": "income statement not located"}
    soup = BeautifulSoup((d / f"{ticker}.html").read_text(encoding="utf-8-sig", errors="ignore"), "html.parser")
    ends = {}
    for c in soup.find_all("xbrli:context"):
        end = c.find(["xbrli:enddate", "xbrli:instant"])
        if end and not c.find("xbrli:segment"):
            ends[c.get("id")] = end.text.strip()
    table = soup.find_all("table")[idx[0] - 1]
    out = {}
    for x in table.find_all("ix:nonfraction"):
        name = WANT.get(x.get("name", "").lower())
        if name and ends.get(x.get("contextref")) == current:
            out.setdefault(name, x.text.strip())
    return {"income_statement_table": idx[0], "current_period_end": current, "values": out,
            "bases_differ": "ProfitLoss" in out and out.get("ProfitLoss") != out.get("NetIncomeLoss")}


def records():
    rows = []
    for f in sorted(EX.glob("**/Q_*_001.json")):
        if not re.search(r"Q_(NET|NPM)_001\.json$", f.name):
            continue
        try:
            r = json.loads(f.read_bytes())
        except ValueError:
            continue
        if not isinstance(r, dict) or "candidates" not in r:
            continue
        mini = (r.get("mini") or {}).get("parsed") or {}
        sol = (r.get("sol") or {}).get("parsed") or {}
        rows.append({"record": f.relative_to(EX).as_posix(),
                     "r1_basis": sorted({m.get("accounting_basis") for m in r.get("financial_metrics") or [] if m.get("accounting_basis")}),
                     "mini_source_basis": [l.get("source_basis") for l in mini.get("links") or []],
                     "sol_target_basis": sol.get("target_basis"),
                     "sol_claim_basis": [c.get("basis") for c in sol.get("claims") or []],
                     "python": [(a.get("role"), a.get("reason")) for a in r.get("scope_authorization") or []]})
    return rows


def main():
    data = {"income_statement_nci": {t: income_nci(t, rel) for t, rel in FILINGS.items()}, "net_income_records": records()}
    (HERE / "diagnosis.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for t, v in data["income_statement_nci"].items():
        print(t, v.get("values"), "differ" if v.get("bases_differ") else "same/unknown")
    print(len(data["net_income_records"]), "net income records;",
          sum(bool(r["python"]) for r in data["net_income_records"]), "reached Python authorization")


if __name__ == "__main__":
    main()
