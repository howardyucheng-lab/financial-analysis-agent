"""Hard-conflict injection against the candidate recovery rule. Offline, no model call.

Starts from a real saved case that the candidate recovers (F, RTX Q_OPI_001, p0305: Mini direct, Sol direct with
consolidated basis) and changes one fact at a time. Each injection states the expected decision in advance.

  python inject.py
"""
import copy
import json
import re
from pathlib import Path
from types import SimpleNamespace

import replay as R

HERE = Path(__file__).resolve().parent
RUN = R.EXP / "v1.2-e2e-paired/runs/primary/F-forced-RTX"
saved = json.loads((RUN / "Q_OPI_001.json").read_text(encoding="utf-8"))
settings = json.loads((RUN / "settings.json").read_text(encoding="utf-8"))
company = json.loads((RUN / "structured.json").read_text(encoding="utf-8"))
html = (RUN / "RTX.html").read_text(encoding="utf-8-sig")
docs = R.G["paragraphs"](html, company["filing"])
cands = saved["candidates"]
idx = next(i for i, c in enumerate(cands, 1) if c["id"].endswith("p0305"))
sol = saved["sol"]["parsed"]
claim = next(c for c in sol["claims"] if c["index"] == idx)
DEFS = company.get("financial_scope_definitions", {})


def run(name, expect, *, source=None, span=None, mini=None, sol_parsed=..., fiscal=None, cand_list=None):
    src = source or cands[idx - 1]
    sp = span or {**claim, "limitation": "Scope: " + claim["basis"]}
    rec = {"mini": {"parsed": mini if mini is not None else saved["mini"]["parsed"]},
           "sol": {"parsed": sol if sol_parsed is ... else sol_parsed}}
    ctx = SimpleNamespace(args=SimpleNamespace(fiscal_metadata=fiscal or saved["fiscal_metadata"]), rec=rec,
                          candidates=cand_list or cands)
    R.STATE.update(ctx=ctx, log=[], docs_by_id={d["id"]: d for d in docs}, members=R.segment_members(html))
    try:
        role, reason = R.candidate_role(src, sp, "consolidated", DEFS)
    except Exception as e:  # an exception inside authorization is caught by the engine and fails the question
        return {"injection": name, "expected": expect, "decision": "reject (exception)", "error": f"{type(e).__name__}",
                "pass": expect == "reject"}
    orig_role, orig_reason = R.ORIGINAL_ROLE(src, sp, "consolidated", DEFS)
    got = "authorize" if role else "reject"
    if orig_reason != "unconfirmed_financial_scope":
        return {"injection": name, "expected": expect, "decision": got, "role": role, "reason": reason,
                "decided_by": f"existing rule ({orig_reason}); candidate not reached",
                "pass": None}
    log = R.STATE["log"][-1] if R.STATE["log"] else {}
    failed = [k for k, v in (log.get("hard_checks") or {}).items() if v is not True] + \
             [k for k in ("sol_confirms", "mini_nominates") if not (log.get("semantic") or {}).get(k)]
    return {"injection": name, "expected": expect, "decision": got, "role": role, "reason": reason,
            "failed_checks": failed, "pass": got == expect}


def real_prior_year_case():
    """Real Sol error from this run: p0306 (2024 vs 2023) marked period_matches=true, basis consolidated."""
    j = next(i for i, c in enumerate(cands, 1) if c["id"].endswith("p0306"))
    c = next(x for x in sol["claims"] if x["index"] == j)
    r = run("period (real Sol error): p0306 2024 vs 2023 with Sol period_matches=true", "reject",
            source=cands[j - 1], span={**c})
    r["note"] = "In the engine prior_only_disclosure removes this span before scope authorization; here it is sent directly."
    return r


def mini_without(i):
    m = copy.deepcopy(saved["mini"]["parsed"])
    m["links"] = [l for l in m["links"] if l.get("evidence_index") != i]
    return m


def with_path(path):
    return {**cands[idx - 1], "section_path": path}


rows = [
    run("control: unmodified saved case", "authorize"),
    run("quote not verbatim (one figure changed)", "reject",
        span={**claim, "quote": claim["quote"].replace("$2.8 billion", "$3.8 billion")}),
    run("source identity: passage text differs from the filing", "reject",
        source={**cands[idx - 1], "text": cands[idx - 1]["text"].replace("2.8", "2.9")}),
    run("source identity: passage id not in the filing", "reject",
        source={**cands[idx - 1], "id": cands[idx - 1]["id"] + "x"}),
    real_prior_year_case(),
    run("period: Sol period_matches false", "reject", span={**claim, "period_matches": False}),
    run("Sol support none", "reject", span={**claim, "support": "none"}),
    run("Sol basis differs from target basis (segment basis)", "reject",
        span={**claim, "basis": "segment_organic_operating_profit"}),
    run("Sol target basis not consolidated", "reject",
        sol_parsed={**sol, "target_basis": "segment_operating_profit"},
        span={**claim, "basis": "segment_operating_profit"}),
    run("Sol target basis unknown", "reject", sol_parsed={**sol, "target_basis": "unknown"},
        span={**claim, "basis": "unknown"}),
    run("Sol did not run", "reject", sol_parsed=None),
    run("Mini did not nominate the passage", "reject", mini=mini_without(idx)),
    run("location: not in MD&A (Item 1A)", "reject", source=with_path(["Item 1A. Risk Factors", "Results of Operations"])),
    run("location: deepest heading is an iXBRL segment member", "reject",
        source=with_path(["Item 7. MD&A", "SEGMENT REVIEW", "Collins Aerospace"])),
    run("location: unreliable non-member segment heading only (RTX SEGMENT REVIEW)", "authorize",
        source=with_path(["Item 7. MD&A", "SEGMENT REVIEW"])),
    run("role: Mini partial caps Sol direct", "authorize",
        mini={**saved["mini"]["parsed"], "links": [({**l, "role": "partial"} if l.get("evidence_index") == idx else l)
                                                    for l in saved["mini"]["parsed"]["links"]]}),
]
rows[-1]["note"] = "expected role partial"
rows[-1]["pass"] = rows[-1]["pass"] and rows[-1]["role"] == "partial"

# H32 type (V1.1 held-out false authorization): a lead-in sentence that states no cause, with both models agreeing.
lead = next((d for d in docs if d["text"].rstrip().endswith(":") and re.search(r"\b2025\b", d["text"])
             and d.get("section_path") and "item 7" in R.norm(d["section_path"][0])), None)
if lead:
    cl = cands + [lead]
    i2 = len(cl)
    m = copy.deepcopy(saved["mini"]["parsed"])
    m["links"].append({"requirement_id": "R2", "evidence_index": i2, "role": "partial", "source_basis": "unknown",
                       "source_quote": lead["text"], "limitation": ""})
    r = run("H32 type: lead-in sentence ending with ':' (no cause stated), both models agree", "reject",
            source=lead, span={"index": i2, "quote": lead["text"], "support": "partial", "basis": claim["basis"],
                               "period_matches": True}, mini=m, cand_list=cl)
    r["passage"] = lead["id"].rsplit("-", 1)[-1] + ": " + lead["text"][:160]
    rows.append(r)
else:
    rows.append({"injection": "H32 type", "decision": "not constructible: no MD&A lead-in naming 2025 in this filing"})

(HERE / "injection-results.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
for r in rows:
    tag = "N/A " if r.get("pass") is None else ("PASS " if r["pass"] else "FAIL ")
    print(tag + r["injection"], "->", r.get("decision"), r.get("failed_checks", r.get("decided_by", "")))
