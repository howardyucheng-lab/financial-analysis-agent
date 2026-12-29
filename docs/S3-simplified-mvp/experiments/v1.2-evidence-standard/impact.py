"""What each authorization scheme would let through on the 46 saved answers of v1.2-scope-review-validation. Offline: no model call, no engine change.
  today   the current rules on these answers
  scope   the tested proposal (new answer field `scope`)
  basis   no new field: the existing rule of the prompt, checked by Python. The model's own `basis` must equal its own `target_basis`,
          both to accept a passage whose scope the rules cannot confirm and to keep one they accept
python impact.py   -> impact.json"""
import collections, json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "v1.2-scope-review-validation"))
import run_check as C  # noqa: E402


def by_basis(filing, target_basis, log):
    def role_of(source, span, target, definitions, **kw):
        role, reason = C.ORIGINAL(source, span, target, definitions, **kw); path = source.get("section_path") or []; same = span.get("basis") == target_basis and target_basis != "unknown"
        if target == "consolidated" and role is None and reason == "unconfirmed_financial_scope" and same and span.get("period_matches") is True and span.get("support") in ("direct", "partial"):
            fine = span["quote"].strip() and span["quote"] in source["text"] and not (path and filing.label(path[-1]) in filing.headings) and not C.names.segment_subject(span["quote"], filing.segments) and not filing.several
            role, reason = (span["support"], "confirmed_by_basis") if fine else (None, "refused_by_python")
        elif role and not same: role, reason = None, "other_basis"
        log.append(C.short(source["id"])); return role, reason
    return role_of


def decide_by_basis(name, answer):
    f, q, p = C.filing_of(name); C.engine.authorization_role = by_basis(p, answer["target_basis"], [])
    try: got = f.decide(q, {**C.record(name), "sol": {"parsed": answer}, "sol_input": C.sent(name)["payload"]})
    finally: C.engine.authorization_role = C.ORIGINAL
    return {C.short(k): next((x["role"] for x in v if x["role"]), None) for k, v in got.items()}


def one(name):
    out = {}
    for k in range(1, C.REPLICATES + 1):
        a = C.read(C.HERE / "runs" / f"{name}-{k}.json")["answer"]
        for scheme, got in (("today", C.decide(name, a, rule=False)[0]), ("scope", C.decide(name, a)[0]), ("basis", decide_by_basis(name, a))):
            for p, v in got.items():
                role = v if scheme == "basis" else v["role"]
                if role: out.setdefault(p, {}).setdefault(scheme, []).append(k)
    return name, out


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as ex: rows = dict(ex.map(one, C.CASES))
    C.write(HERE / "impact.json", rows)
    for n, ps in rows.items():
        for p, s in ps.items(): print(n, p, {k: len(v) for k, v in s.items()}, C.CASES[n][2].get(p, "must stay" if p in C.CASES[n][3] else "-"))
    for scheme in ("today", "scope", "basis"): print(scheme, "questions with an explanation in both answers:", sum(any(len(s.get(scheme, [])) == 2 for s in ps.values()) for ps in rows.values()), "in at least one:", sum(any(s.get(scheme) for s in ps.values()) for ps in rows.values()))
