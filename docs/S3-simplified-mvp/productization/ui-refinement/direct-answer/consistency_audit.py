"""Read-only audit: answer status vs requirements, authorization, gaps, for every saved question."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "app"))
from s3_ui import presentation as p  # noqa: E402
from s3_ui import run_store as r  # noqa: E402

OBJ = {"Q_CA_001", "Q_CL_001", "Q_OCF_003"}
RAG_GENERIC = (
    "The evidence retrieved so far is insufficient",
    "No retrieved disclosure could be confirmed",
)
runs = [(e["run_id"], r.load_demo(e["run_id"])) for e in r.load_catalog()]
LIVE = "docs/S3-simplified-mvp/experiments/m4-live-orcl/var/runs/live-SBUX-20261210T082824Z-ccec46"
runs.append(("SBUX-live", r.load_run(ROOT / LIVE / "output")))
rows = []
for rid, run in runs:
    for q in run.questions:
        reqs = {x["requirement_id"]: x["llm_evaluation"]["status"] for x in q["requirements"]}
        gaps = (q.get("limitations_follow_up") or {}).get("information_gaps") or []
        gap = {
            g["requirement_id"]: (g["status"], g.get("category"), g["reason"][:70]) for g in gaps
        }
        expl = len(q.get("authorized_explanations") or [])
        opens = (q.get("limitations_follow_up") or {}).get("open_questions") or []
        issues = []
        unsup = {k for k, v in reqs.items() if v != "supported"}
        if set(gap) != unsup:
            issues.append(f"gap ids {sorted(gap)} != non-supported reqs {sorted(unsup)}")
        ds = q["display_status"]
        if ds == "Answered" and unsup:
            issues.append("Answered but requirement not supported")
        if ds != "Answered" and not unsup:
            issues.append(f"{ds} but all requirements supported")
        for k, (st, _cat, why) in gap.items():
            if q["question_id"] in OBJ and why.startswith(RAG_GENERIC):
                issues.append(f"{k}: objective question, RAG-generic reason")
            if st == "partial" and expl and why.startswith(RAG_GENERIC[1]):
                issues.append(f"{k}: partial with authorized expl. but 'no disclosure confirmed'")
        if expl and ds == "Insufficient Evidence":
            issues.append("authorized explanation shown but status Insufficient")
        if q["question_id"] in OBJ and ds != "Answered":
            issues.append("objective question not answered")
        rows.append(
            {
                "run": rid,
                "qid": q["question_id"],
                "status": ds,
                "mode": p.answer_mode(q),
                "reqs": reqs,
                "gaps": gap,
                "authorized_expl": expl,
                "open_questions": len(opens),
                "issues": issues,
            }
        )
out = Path(__file__).resolve().parent / "consistency-audit.json"
out.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
for x in rows:
    print(
        f"{x['run'][:13]:13} {x['qid']:9} {x['status'][:12]:12} reqs={x['reqs']} "
        f"expl={x['authorized_expl']} oq={x['open_questions']}"
    )
    for k, v in x["gaps"].items():
        print(f"{'':24}gap {k}: {v}")
    for i in x["issues"]:
        print(f"{'':24}!! {i}")
print(len(rows), "questions,", sum(bool(x["issues"]) for x in rows), "with issues")
