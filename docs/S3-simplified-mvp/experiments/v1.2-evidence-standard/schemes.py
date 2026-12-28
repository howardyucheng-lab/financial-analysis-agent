"""Five ways to authorize, replayed on the 46 saved answers of v1.2-scope-review-validation. Offline: no model call, no engine change.
  today           the current rules
  scope           tested proposal: new answer field `scope`, with the reverse check
  basis_literal   existing field only: the model's `basis` must be the same string as its own `target_basis`
  basis_names     existing field only: `basis` must name the measure the QUESTION asks for (basis_names.py); the model's `target_basis` is ignored
  names_and_scope both basis_names and `scope`
All other checks (verbatim quote, period, segment names, accounting basis, lead-in measure) stay those of the engine.   python schemes.py -> schemes.json"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / "v1.2-scope-review-validation")]
import run_check as C  # noqa: E402
import basis_names as N  # noqa: E402
SCHEMES = ("today", "scope", "basis_literal", "basis_names", "names_and_scope")


def role_with(filing, question, target_basis, scheme):
    def role_of(source, span, target, definitions, **kw):
        role, reason = C.ORIGINAL(source, span, target, definitions, **kw); path = source.get("section_path") or []
        same = (span.get("basis") == target_basis != "unknown") if scheme == "basis_literal" else N.compare(question, span.get("basis") or "")[0] == "same"
        if scheme == "names_and_scope": same = same and span.get("scope") == "whole_company"
        if target == "consolidated" and role is None and reason == "unconfirmed_financial_scope" and same and span.get("period_matches") is True and span.get("support") in ("direct", "partial"):
            fine = span["quote"].strip() and span["quote"] in source["text"] and not (path and filing.label(path[-1]) in filing.headings) and not C.names.segment_subject(span["quote"], filing.segments) and not filing.several
            role, reason = (span["support"], "confirmed") if fine else (None, "refused_by_python")
        elif role and not same: role, reason = None, "other_measure_or_scope"
        return role, reason
    return role_of


def decide(name, answer, scheme):
    if scheme in ("today", "scope"): return {p: v["role"] for p, v in C.decide(name, answer, rule=scheme == "scope")[0].items()}
    f, q, p = C.filing_of(name); C.engine.authorization_role = role_with(p, q["question_id"], answer["target_basis"], scheme)
    try: got = f.decide(q, {**C.record(name), "sol": {"parsed": answer}, "sol_input": C.sent(name)["payload"]})
    finally: C.engine.authorization_role = C.ORIGINAL
    return {C.short(k): next((x["role"] for x in v if x["role"]), None) for k, v in got.items()}


def one(name):
    out = {}
    for k in range(1, C.REPLICATES + 1):
        a = C.read(C.HERE / "runs" / f"{name}-{k}.json")["answer"]
        for s in SCHEMES:
            for p, role in decide(name, a, s).items():
                if role: out.setdefault(p, {}).setdefault(s, []).append(k)
    return name, out


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as ex: rows = dict(ex.map(one, C.CASES))
    C.write(HERE / "schemes.json", rows); old = C.read(HERE / "impact.json")
    pick = lambda r, a: {(q, p): tuple(s.get(a, [])) for q, ps in r.items() for p, s in ps.items() if s.get(a)}
    print("same as the earlier replay:", [pick(rows, new) == pick(old, was) for new, was in (("today", "today"), ("scope", "scope"), ("basis_literal", "basis"))])
    for q, ps in rows.items():
        for p, s in ps.items(): print(q, p, {k: len(v) for k, v in s.items()})
