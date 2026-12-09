"""BC-62 offline replay over every saved question record; no API calls.

authorization_role is unchanged, so each saved scope_authorization entry is the exact input to the new veto.
Lead-in governance is rebuilt from the run's own saved filing. Writes replay.json.
"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EX = HERE.parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import run_s3_mvp as app  # noqa: E402
from s3_metric_alignment import governance, metric_check  # noqa: E402

_cache = {}


def governed(folder):
    s = json.loads((folder / "settings.json").read_bytes())
    html = folder / f"{s['ticker']}.html"
    if not html.exists():
        return None
    key = hashlib.sha256(html.read_bytes()).hexdigest()
    if key not in _cache:
        filing = json.loads((folder / "structured.json").read_bytes())["filing"]
        _cache[key] = governance(app.paragraphs(html.read_text(encoding="utf-8-sig"), filing))
    return _cache[key]


def main():
    out = {"records": 0, "records_without_filing": [], "scope_entries": 0, "checked": [], "changed": []}
    for f in sorted(EX.glob("**/Q_*.json")):
        try:
            r = json.loads(f.read_bytes())
        except ValueError:
            continue
        if not isinstance(r, dict) or "candidates" not in r or not (f.parent / "settings.json").exists():
            continue
        out["records"] += 1
        gov = governed(f.parent)
        if gov is None:
            out["records_without_filing"].append(f.relative_to(EX).as_posix())
            continue
        for e in r.get("scope_authorization") or []:
            out["scope_entries"] += 1
            role, reason, check = metric_check(e["role"], f.stem, e["id"], e["quote"], gov)
            if check is None:
                continue
            row = {"record": f.relative_to(EX).as_posix(), "id": e["id"], "before": [e["role"], e["reason"]],
                   "after": [role, reason or e["reason"]], "check": check}
            out["checked"].append(row)
            if row["before"] != row["after"]:
                out["changed"].append(row)
    (HERE / "replay.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(out["records"], "records;", out["scope_entries"], "scope entries;", len(out["records_without_filing"]), "without saved filing")
    print("checked:", [(c["record"], c["id"][-5:], c["before"], c["after"]) for c in out["checked"]])
    print("changed:", [(c["record"], c["id"][-5:]) for c in out["changed"]])


if __name__ == "__main__":
    main()
