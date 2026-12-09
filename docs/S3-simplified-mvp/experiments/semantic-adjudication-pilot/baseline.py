"""Offline Python arms for the semantic adjudication pilot; no model calls; runtime files are imported, never changed.

A0 = frozen runtime rules (da2f8ed9 basis_check / metric_check).
A  = A0 plus the proposed conservative rules F1 (BC-61 mixed parent + unqualified) and F3 (BC-62 lead-in metric
     takes precedence) and F3b (a multi-metric lead-in alone cannot authorize: if the lead-in names several metrics
     other than the question metric and its adjusted variant,
     and the passage itself does not name the question metric, reject), implemented here only.
flag = cases where F1 or F3 fires; in arm B these are the cases handed to Sol instead of a hard reject.
F3b stays a hard Python reject in both A and B (there is no passage text to adjudicate).
Writes baseline.json.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EX = HERE.parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import run_s3_mvp as app  # noqa: E402
from s3_accounting_basis import basis_check, named_bases  # noqa: E402
from s3_metric_alignment import QUESTION_METRIC, governance, metric_check  # noqa: E402

cases = json.loads((HERE / "cases.json").read_bytes())
_docs = {}


def filing(company):
    if company not in _docs:
        d = EX / "bc61-final-e2e" / f"live-{company}"
        _docs[company] = {x["id"][-5:]: x for x in app.paragraphs((d / f"{company}.html").read_text(encoding="utf-8-sig"),
                                                                  json.loads((d / "structured.json").read_bytes())["filing"])}
    return _docs[company]


def materialize(c):
    """Return (docs, passage) for the case: the lead-in (if any) followed by the passage, in one section."""
    real = filing(c["company"])
    lead = real[c["lead_in"]] if c.get("lead_in") else ({"id": "lead", "text": c["lead_in_text"]} if c.get("lead_in_text") else None)
    passage = real[c["passage"]] if c.get("passage") else {"id": c["id"], "text": c["text"]}
    path = ["Item 7. MD&A", "Consolidated Results of Operations"]
    docs = ([{"id": lead["id"], "text": lead["text"], "section_path": path}] if lead else []) + \
           [{"id": passage["id"], "text": passage["text"], "section_path": passage.get("section_path", path) if not lead else path}]
    return docs, docs[-1]


def arms(c, statement):
    docs, p = materialize(c)
    gov = governance(docs)
    qid = c["qid"]
    role, reason = "partial", None
    role, r1, m = metric_check(role, qid, p["id"], p["text"], gov)
    reason = r1 or reason
    b = None
    if qid in ("Q_NET_001", "Q_NPM_001"):
        role, r2, b = basis_check(role, p["text"], p.get("section_path", []), statement)
        reason = r2 or reason
    a0 = "accept" if role else "reject"
    # F1: parent + unqualified net income, and the statement does not show the two measures equal.
    f1 = qid in ("Q_NET_001", "Q_NPM_001") and {"parent", "unqualified"} <= named_bases(p["text"]) and statement["status"] != "no_nci"
    # F3: the lead-in names metrics and none is the question metric; the passage's own wording no longer overrides it.
    lead = gov.get(p["id"])
    f3 = bool(lead and lead["lead_metrics"] and QUESTION_METRIC[qid] not in lead["lead_metrics"])
    # Adjusted variants of the question metric (e.g. Adjusted Operating Income beside operating income) are the same
    # measure family and do not make the lead-in ambiguous; a different metric (revenue beside operating income) does.
    target = QUESTION_METRIC[qid]
    others = set(lead["lead_metrics"]) - {target, "adjusted_" + target} if lead else set()
    f3b = bool(lead and not f3 and others and target not in __import__("s3_metric_alignment").metrics_named(p["text"]))
    a = "reject" if (f1 or f3 or f3b) else a0
    return {"A0": a0, "A0_reason": reason, "A": a, "flag": f1 or f3, "F1": f1, "F3": f3, "F3b": f3b,
            "lead_metrics": lead["lead_metrics"] if lead else None, "docs": docs}


rows = []
for c in cases["cases"]:
    st = {"status": cases["statements"][c["company"]]["status"], "periods": {}}
    r = arms(c, st)
    rows.append({"id": c["id"], "qid": c["qid"], "expected": c["expected"], **{k: v for k, v in r.items() if k != "docs"},
                 "sol_payload_passages": r["docs"]})
def score(arm):
    fa = [r["id"] for r in rows if r[arm] == "accept" and r["expected"] == "reject"]
    fr = [r["id"] for r in rows if r[arm] == "reject" and r["expected"] == "accept"]
    return {"false_authorizations": fa, "false_rejections": fr, "correct": len(rows) - len(fa) - len(fr), "n": len(rows)}
for r in rows:  # arm B before Sol: A0 everywhere, F3b hard reject, flagged cases left to Sol
    r["B_python"] = "reject" if r["F3b"] else ("sol" if r["flag"] else r["A0"])
out = {"rows": rows, "A0": score("A0"), "A": score("A"), "flagged": [r["id"] for r in rows if r["flag"]]}
(HERE / "baseline.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
for r in rows:
    print(r["id"], r["qid"], "exp", r["expected"], "| A0", r["A0"], r["A0_reason"], "| A", r["A"], "| flag", r["flag"], r["lead_metrics"])
print("A0", out["A0"]); print("A", out["A"]); print("flagged", out["flagged"])
