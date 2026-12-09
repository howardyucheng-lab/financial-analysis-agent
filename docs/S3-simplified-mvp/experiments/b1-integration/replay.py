"""B1 + BC-57 integration: four historical replays plus a routing replay, frozen runtime da2f8ed9 vs working tree.

No API calls. Old modules are read from the freeze commit 1ef25b0 with `git show`; new modules are the working tree.
Every saved question record (experiments/**/Q_*.json with candidates and settings) is replayed. Earlier replay
outputs (bc57/bc58/bc61/bc62 folders) are never rewritten; results go to this folder's replay.json.

1. BC-62 + B1 metric: old metric_check vs new metric_check; a semantic-review verdict is resolved with the record's
   own saved Sol claim (runtime semantic_gate), or marked `needs_sol` when the record has no Sol output.
2. BC-61 + B1 basis: same for basis_check on net income questions, statement read from the run's saved filing.
3. BC-58 expansion: s3_context_expansion must be byte-identical to the freeze, and re-expansion of saved candidates
   must reproduce the committed bc58 replay.
4. BC-57 reconciliation: old vs new on every saved filing; new receives the income statement basis.
5. Routing: questions that would gain a Sol call under the new semantic_risk trigger.
"""
import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace

from bs4 import BeautifulSoup

HERE = Path(__file__).resolve().parent
EX = HERE.parent
ROOT = HERE.parents[3]
FREEZE = "1ef25b0"
sys.path.insert(0, str(ROOT / "scripts"))
import run_s3_mvp as app  # noqa: E402
import s3_accounting_basis as new_basis  # noqa: E402
import s3_metric_alignment as new_metric  # noqa: E402
import s3_reconciliation as new_recon  # noqa: E402
from s3_context_expansion import expand  # noqa: E402
from s3_r1_mapping import INPUTS  # noqa: E402

TMP = Path(tempfile.mkdtemp())


def frozen(name):
    src = subprocess.run(["git", "show", f"{FREEZE}:scripts/{name}.py"], cwd=ROOT, capture_output=True, check=True).stdout
    (TMP / f"frozen_{name}.py").write_bytes(src)
    spec = importlib.util.spec_from_file_location(f"frozen_{name}", TMP / f"frozen_{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, hashlib.sha256(normalized(src)).hexdigest()


def normalized(data):
    """git stores LF; the Windows working tree has CRLF. Compare content with line endings normalized."""
    return data.replace(bytes([13, 10]), bytes([10]))


old_metric, _ = frozen("s3_metric_alignment")
old_basis, _ = frozen("s3_accounting_basis")
old_recon, _ = frozen("s3_reconciliation")
_, old_expansion_hash = frozen("s3_context_expansion")
spec = importlib.util.spec_from_file_location("st", EX / "stage7-costco-holdout/prototype.py")
st = importlib.util.module_from_spec(spec)
spec.loader.exec_module(st)
_docs, _stmt = {}, {}


def settings(folder):
    return json.loads((folder / "settings.json").read_bytes())


def html_path(folder):
    p = folder / f"{settings(folder)['ticker']}.html"
    return p if p.exists() else None


def docs(folder):
    p = html_path(folder)
    if p is None:
        return None
    key = hashlib.sha256(p.read_bytes()).hexdigest()
    if key not in _docs:
        _docs[key] = app.paragraphs(p.read_text(encoding="utf-8-sig"), json.loads((folder / "structured.json").read_bytes())["filing"])
    return _docs[key]


def statement(folder):
    if folder not in _stmt:
        s, p = settings(folder), html_path(folder)
        _stmt[folder] = (new_basis.income_statement_basis(BeautifulSoup(p.read_bytes(), "html.parser"), int(s["cik"]),
                                                          [s["prior"], s["current"]], st)
                         if p else {"status": "unknown", "reason": "saved filing unavailable", "periods": {}})
    return _stmt[folder]


def sol_link(record, entry):
    """The saved Sol claim behind a scope entry, shaped as question_sol passes it to authorization."""
    sol = (record.get("sol") or {}).get("parsed")
    if not sol:
        return None
    for c in sol["claims"]:
        if c["period_matches"] and 1 <= c["index"] <= len(record["candidates"]) and \
                record["candidates"][c["index"] - 1]["id"] == entry["id"] and c["quote"] == entry["quote"]:
            return c
    return {}


def resolve(role, reason, check, record, entry):
    if reason != new_metric.SEMANTIC_REVIEW:
        return role, reason, None
    link = sol_link(record, entry)
    if link is None:
        return None, "needs_sol", "record has no Sol output; the new runtime would route this question to Sol"
    role, reason = app.semantic_gate(entry["role"], link, SimpleNamespace(rec={"sol": record["sol"]}), check)
    return role, reason, "resolved with the record's saved Sol claim"


def records():
    for f in sorted(EX.glob("**/Q_*.json")):
        try:
            r = json.loads(f.read_bytes())
        except ValueError:
            continue
        if isinstance(r, dict) and "candidates" in r and (f.parent / "settings.json").exists():
            yield f, r


def main():
    out = {"freeze": FREEZE, "records": 0, "records_without_filing": [], "scope_entries": 0,
           "metric": {"checked": 0, "changed": []}, "basis": {"checked": 0, "changed": []},
           "expansion": {}, "reconciliation": {}, "routing": {"mini_records": 0, "new_sol_calls": [], "already_sol": []}}
    for f, r in records():
        out["records"] += 1
        rel = f.relative_to(EX).as_posix()
        d = docs(f.parent)
        if d is None:
            out["records_without_filing"].append(rel)
            continue
        gov = new_metric.governance(d)
        net = "net_income" in INPUTS.get(f.stem, ())
        stmt = statement(f.parent) if net else None
        for e in r.get("scope_authorization") or []:
            out["scope_entries"] += 1
            o = old_metric.metric_check(e["role"], f.stem, e["id"], e["quote"], gov)
            n = new_metric.metric_check(e["role"], f.stem, e["id"], e["quote"], gov)
            if n[2] is not None:
                out["metric"]["checked"] += 1
                role, reason, note = resolve(*n, r, e)
                if (o[0], o[1]) != (role, reason):
                    out["metric"]["changed"].append({"record": rel, "id": e["id"], "saved": [e["role"], e["reason"]],
                                                     "frozen": [o[0], o[1]], "new": [role, reason], "note": note,
                                                     "check": n[2]})
            if net:
                o = old_basis.basis_check(e["role"], e["quote"], e.get("section_path", []), stmt)
                n = new_basis.basis_check(e["role"], e["quote"], e.get("section_path", []), stmt)
                if n[2] is not None:
                    out["basis"]["checked"] += 1
                    role, reason, note = resolve(*n, r, e)
                    if (o[0], o[1]) != (role, reason):
                        out["basis"]["changed"].append({"record": rel, "id": e["id"], "saved": [e["role"], e["reason"]],
                                                        "frozen": [o[0], o[1]], "new": [role, reason], "note": note,
                                                        "income_statement": stmt["status"], "check": n[2]})
        # Routing: rebuild Mini's links exactly as question_mini does and evaluate the new trigger.
        mini = (r.get("mini") or {}).get("parsed")
        if mini:
            out["routing"]["mini_records"] += 1
            m = next((x for x in mini["requirement_evaluations"] if x["requirement_id"] == "R2"), None)
            filtered = [x for x in mini.get("links", []) if x["requirement_id"] == "R2"]
            try:
                links = app.cause_links({**m, "passages": mini["passages"]}, filtered, len(r["candidates"])) if m else []
            except ValueError:
                links = []
            ctx = SimpleNamespace(docs=d, qid=f.stem, candidates=r["candidates"],
                                  company={"income_statement_basis": statement(f.parent) if net else {"status": "unknown"}})
            risk = app.semantic_risk(ctx, links)
            if risk:
                row = {"record": rel, "risk": risk, "saved_route": "sol" if (r.get("sol") or {}).get("parsed") else "mini"}
                out["routing"]["already_sol" if row["saved_route"] == "sol" else "new_sol_calls"].append(row)
    # 3. BC-58
    cur = hashlib.sha256(normalized((ROOT / "scripts/s3_context_expansion.py").read_bytes())).hexdigest()
    saved58 = json.loads((EX / "bc58-context-expansion/replay.json").read_bytes())
    runs58 = {"MDLZ": "three-company-bc56-e2e/live-MDLZ", "UNP": "three-company-bc56-e2e/live-UNP",
              "ORCL": "three-company-bc56-e2e/live-ORCL", "SBUX": "bc56-company-level-scope/sbux-rerecord/live-01",
              "PEP": "pep-one-click-candidate-acceptance/live-01", "KO": "ko-e2e-retrieval-evaluation/live-01"}
    again = {}
    for t, relp in runs58.items():
        folder = EX / relp
        for q in sorted(folder.glob("Q_*.json")):
            saved = json.loads(q.read_bytes()).get("candidates") or []
            if saved:
                after, audit = expand(saved, docs(folder))
                if audit:
                    again[f"{t}/{q.stem}"] = {"before": [c["id"] for c in saved], "added": [c["id"] for c in after[len(saved):]],
                                              "audit": audit}
    out["expansion"] = {"module_identical_to_freeze": cur == old_expansion_hash,
                        "replay_identical_to_committed_bc58": json.loads(json.dumps(again)) == saved58,
                        "questions_with_expansion": len(again)}
    # 4. BC-57
    seen = set()
    for st_json in sorted(EX.glob("**/structured.json")):
        folder = st_json.parent
        if not (folder / "settings.json").exists() or html_path(folder) is None or not (folder / "fiscal-metadata.json").exists():
            continue
        key = hashlib.sha256(html_path(folder).read_bytes()).hexdigest()
        if key in seen:
            continue
        seen.add(key)
        s = json.loads(st_json.read_bytes())
        current = json.loads((folder / "fiscal-metadata.json").read_bytes())["target"]["period_end"]
        html = html_path(folder).read_text(encoding="utf-8-sig")
        a = old_recon.reconciliation(html, s["filing"], current, int(s["cik"]), st)
        b = new_recon.reconciliation(html, s["filing"], current, int(s["cik"]), st, income_basis=statement(folder))

        def brief(x):
            y = {"status": x["status"], "reason": x.get("reason")}
            if x["status"] == "verified":
                rows = x["rows"]
                y.update(rows=len(rows), values=[z["value"] for z in rows],
                         residual=str(Decimal(rows[-1]["value"]) - sum(Decimal(z["value"]) for z in rows[:-1])),
                         start_concept=x.get("start_concept"))
            return y
        ba, bb = brief(a), brief(b)
        strip = lambda x: {k: v for k, v in x.items() if k != "start_concept"}  # noqa: E731
        out["reconciliation"][folder.relative_to(EX).as_posix()] = {
            "income_statement": statement(folder)["status"], "frozen": strip(ba), "new_start_concept": bb.get("start_concept"),
            "numbers_and_status_unchanged": strip(ba) == strip(bb)}
    (HERE / "replay.json").write_text(json.dumps(out, indent=2, ensure_ascii=False, default=str) + "\n", encoding="utf-8")
    recon = out["reconciliation"]
    print(out["records"], "records;", out["scope_entries"], "scope entries;", len(out["records_without_filing"]), "without filing")
    print("metric checked", out["metric"]["checked"], "changed", [(c["record"], c["id"][-5:], c["frozen"], c["new"]) for c in out["metric"]["changed"]])
    print("basis checked", out["basis"]["checked"], "changed", [(c["record"], c["id"][-5:], c["frozen"], c["new"]) for c in out["basis"]["changed"]])
    print("expansion", out["expansion"])
    print("reconciliation", len(recon), "filings; changed", [k for k, v in recon.items() if not v["numbers_and_status_unchanged"]],
          "fallback", [(k, v["income_statement"]) for k, v in recon.items() if v["new_start_concept"]])
    print("routing mini records", out["routing"]["mini_records"], "new Sol calls", [(x["record"], x["risk"]) for x in out["routing"]["new_sol_calls"]],
          "already Sol", [(x["record"], x["risk"]) for x in out["routing"]["already_sol"]])


if __name__ == "__main__":
    main()
