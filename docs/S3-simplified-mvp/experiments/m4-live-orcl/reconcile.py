"""M4 cost reconciliation and evidence-authorization summary for one Live run.

  python docs/S3-simplified-mvp/experiments/m4-live-orcl/reconcile.py <run folder>

Cost: every ledger row is recomputed independently from the usage that OpenAI returned and the
engine's price table (scripts/s3_acceptance_budget.RATES, integer nanodollars per token), then
compared with the charge the gate settled. Also checks that each reservation covered its charge
and that the committed total stayed within the per-run limit. OpenAI's own billing is not
available here; the developer can compare the total with the OpenAI usage dashboard.
"""

from __future__ import annotations

import json
import sqlite3
import sys
from collections import Counter
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts"))
from s3_acceptance_budget import RATES  # noqa: E402


def recompute(model: str, usage: dict) -> int:
    a, b, c, d = RATES[model]
    inputs = usage["prompt_tokens"]
    outputs = usage.get("completion_tokens", 0) if b else 0
    details = usage.get("prompt_tokens_details") or {}
    cached = details.get("cached_tokens", 0) or 0
    writes = details.get("cache_write_tokens", 0) or 0
    return (inputs - cached - writes) * a + outputs * b + cached * c + writes * d


def cost(folder: Path, limit_usd: float) -> dict:
    with closing(sqlite3.connect(folder / "ledger.sqlite")) as db:
        rows = db.execute("SELECT id, stage, model, reserved, charged, status, usage FROM calls")
        rows = rows.fetchall()
    by_model: dict[str, dict] = {}
    mismatches, uncovered, unknown = [], [], []
    tokens = Counter()
    for rid, _stage, model, reserved, charged, status, usage in rows:
        m = by_model.setdefault(model, {"calls": 0, "charged_nanousd": 0, "reserved_nanousd": 0})
        m["calls"] += 1
        m["reserved_nanousd"] += reserved
        if status != "settled" or charged is None:
            unknown.append(rid)
            m["charged_nanousd"] += reserved  # unknown usage is charged at the reservation
            continue
        m["charged_nanousd"] += charged
        u = json.loads(usage)
        tokens[f"{model}:input"] += u.get("prompt_tokens", 0)
        tokens[f"{model}:output"] += u.get("completion_tokens", 0)
        tokens[f"{model}:cached"] += (u.get("prompt_tokens_details") or {}).get("cached_tokens", 0)
        if recompute(model, u) != charged:
            mismatches.append(rid)
        if charged > reserved:
            uncovered.append(rid)
    committed = sum(m["charged_nanousd"] for m in by_model.values())
    return {
        "calls": len(rows),
        "by_model": {
            k: {**v, "charged_usd": v["charged_nanousd"] / 1e9} for k, v in by_model.items()
        },
        "tokens": dict(tokens),
        "committed_usd": committed / 1e9,
        "per_run_limit_usd": limit_usd,
        "within_limit": committed <= round(limit_usd * 1e9),
        "recompute_mismatches": mismatches,
        "charge_above_reservation": uncovered,
        "unknown_usage_rows": unknown,
        "max_single_reservation_usd": max((r[3] for r in rows), default=0) / 1e9,
    }


def evidence(folder: Path) -> list[dict]:
    report = json.loads(
        (folder / "output/composer/investigation-report.json").read_text(encoding="utf-8")
    )
    out = []
    for q in report.get("questions", []):
        cards = Counter(c.get("state") for c in q.get("evidence_cards") or [])
        gaps = (q.get("limitations_follow_up") or {}).get("information_gaps") or []
        out.append(
            {
                "question_id": q.get("question_id"),
                "display_status": q.get("display_status"),
                "evidence_status": q.get("evidence_status"),
                "retrieved": q.get("retrieved_count"),
                "authorized_explanations": len(q.get("authorized_explanations") or []),
                "cards_authorized": cards.get("Authorized", 0),
                "cards_pending_review": cards.get("Pending Review", 0),
                "cards_context_only": cards.get("Context Only", 0),
                "information_gaps": len(gaps),
            }
        )
    return out


def main() -> None:
    folder = Path(sys.argv[1])
    status = json.loads((folder / "status.json").read_text(encoding="utf-8"))
    result = {
        "run_id": status["run_id"],
        "state": status["state"],
        "cost": cost(folder, status["per_run_limit_usd"]),
        "status_ledger_committed_usd": (status.get("ledger") or {}).get("committed_usd"),
        "questions": evidence(folder) if status["state"] == "succeeded" else [],
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
