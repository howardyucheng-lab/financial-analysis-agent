"""BC-61 offline replay over every saved question record; no API calls.

authorization_role is unchanged, so each saved scope_authorization entry is the exact input to the new veto.
Net-income questions (Q_NET_001, Q_NPM_001) get basis_check with the income statement of that run's saved filing;
every other question is outside the gate and must be untouched. Writes replay.json.
"""
import importlib.util
import json
import sys
from pathlib import Path

from bs4 import BeautifulSoup

HERE = Path(__file__).resolve().parent
EX = HERE.parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from s3_accounting_basis import basis_check, income_statement_basis  # noqa: E402
from s3_r1_mapping import INPUTS  # noqa: E402

spec = importlib.util.spec_from_file_location("st", EX / "stage7-costco-holdout/prototype.py")
st = importlib.util.module_from_spec(spec)
spec.loader.exec_module(st)
_cache = {}


def statement(folder):
    if folder not in _cache:
        s = json.loads((folder / "settings.json").read_bytes())
        html = folder / f"{s['ticker']}.html"
        _cache[folder] = (income_statement_basis(BeautifulSoup(html.read_bytes(), "html.parser"), int(s["cik"]),
                                                 [s["prior"], s["current"]], st)
                          if html.exists() else {"status": "unknown", "reason": "saved filing unavailable", "periods": {}})
    return _cache[folder]


def main():
    out = {"net_income_records": [], "other_records": 0, "other_scope_entries": 0, "changed": []}
    for f in sorted(EX.glob("**/Q_*.json")):
        try:
            r = json.loads(f.read_bytes())
        except ValueError:
            continue
        if not isinstance(r, dict) or "candidates" not in r or not (f.parent / "settings.json").exists():
            continue
        qid = f.stem
        entries = r.get("scope_authorization") or []
        if "net_income" not in INPUTS.get(qid, ()):
            out["other_records"] += 1
            out["other_scope_entries"] += len(entries)
            continue
        stmt = statement(f.parent)
        rows = []
        for e in entries:
            role, reason, check = basis_check(e["role"], e["quote"], e.get("section_path", []), stmt)
            row = {"id": e["id"], "before": [e["role"], e["reason"]], "after": [role, reason or e["reason"]], "check": check}
            rows.append(row)
            if row["before"] != row["after"]:
                out["changed"].append({"record": f.relative_to(EX).as_posix(), **row})
        out["net_income_records"].append({"record": f.relative_to(EX).as_posix(), "income_statement": stmt["status"],
                                          "entries": rows})
    (HERE / "replay.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(len(out["net_income_records"]), "net income records;", out["other_records"], "other records with",
          out["other_scope_entries"], "scope entries (outside gate); changed:",
          [(c["record"], c["before"], c["after"]) for c in out["changed"]])


if __name__ == "__main__":
    main()
