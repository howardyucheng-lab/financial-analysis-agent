"""Deterministic trace of the paired A/F runs: Retrieval -> Nomination -> Authorization -> Final answer, plus
quote and citation checks, cost and latency. Also writes a blinded review packet (X/Y) for claim-level judgement.

  python trace.py --tag primary
"""
import argparse
import hashlib
import json
import random
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
FACTORS = json.loads((HERE / "factors.frozen.json").read_text(encoding="utf-8"))
LABELS = json.loads((HERE.parent / "v1.2-retrieval-granularity/fresh2/labels.fresh2.frozen.json").read_text(encoding="utf-8"))["labels"]
OFFLINE = json.loads((HERE.parent / "v1.2-retrieval-granularity/fresh2/results-fresh2.json").read_text(encoding="utf-8"))
COMPANIES = ["RTX", "DVN", "CF"]
QUESTIONS = ["Q_REV_001", "Q_OPI_001", "Q_OPM_001", "Q_NET_001", "Q_OCF_001", "Q_INV_001", "Q_INT_001"]
BILL = {"gpt-5.4-mini-2026-03-17": (0.75, 4.5), "gpt-6.2-sol": (2.0, 10.0)}


def short(i):
    return i.rsplit("-", 1)[-1]


def norm(s):
    return re.sub(r"\s+", " ", s.replace("’", "'").replace("“", '"').replace("”", '"')).strip()


def load(tag, arm, t, q):
    p = HERE / "runs" / tag / f"{arm}-forced-{t}" / f"{q}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def nominated(r):
    cands = r.get("candidates", [])
    pick = lambda i: short(cands[i - 1]["id"]) if 0 < i <= len(cands) else None  # noqa: E731
    mini = {pick(l["evidence_index"]) for l in ((r.get("mini") or {}).get("parsed") or {}).get("links", [])
            if l.get("requirement_id") == "R2" and l.get("role") in ("direct", "partial")}
    sol_parsed = (r.get("sol") or {}).get("parsed")
    sol = {pick(c["index"]) for c in (sol_parsed or {}).get("claims", []) if c.get("period_matches") and c.get("support") in ("direct", "partial")} if sol_parsed else None
    return mini - {None}, (sol - {None}) if sol is not None else None


def usage(r):
    out = {}
    for k in ("mini", "sol", "final"):
        u = (r.get(k) or {}).get("usage")
        if u:
            model = "gpt-6.2-sol" if k == "sol" else "gpt-5.4-mini-2026-03-17"
            out[k] = {"in": u["input_tokens"], "out": u["output_tokens"], "seconds": round(r[k].get("seconds", 0), 2),
                      "usd": (u["input_tokens"] * BILL[model][0] + u["output_tokens"] * BILL[model][1]) / 1e6}
    return out


def trace_one(r, t, q):
    pos = set(LABELS[t][q]["Direct"] + LABELS[t][q]["Partial"])
    direct = set(LABELS[t][q]["Direct"])
    cands = r.get("candidates", [])
    text = {short(c["id"]): c["text"] for c in cands}
    retrieved = set(text)
    mini, sol = nominated(r)
    nom = sol if sol is not None else mini
    auth = [a for a in r.get("scope_authorization") or []]
    authorized = {short(a["id"]): a for a in auth if a.get("role")}
    rejected = {short(a["id"]): a.get("reason") for a in auth if not a.get("role")}
    claims = r.get("claims") or []
    cited = {short(e) for c in claims for e in c["evidence_ids"] if "-live-" in e}
    quote_bad = [short(a["id"]) for a in auth if a.get("role") and a.get("quote") and norm(a["quote"]) not in norm(text.get(short(a["id"]), ""))]
    cite_unauth = sorted(cited - set(authorized))
    stage = {}
    for p in sorted(pos):
        if p not in retrieved:
            s = "retrieval"
        elif p not in nom:
            s = "nomination"
        elif p not in authorized:
            s = "authorization:" + str(rejected.get(p, "not_submitted_R2_status"))
        elif p not in cited:
            s = "answer_not_cited"
        else:
            s = "cited"
        stage[p] = s
    u = usage(r)
    return {"status": r.get("status"), "error": r.get("error") or r.get("evaluation_error"),
            "retrieved_pos": sorted(pos & retrieved), "retrieved_direct": sorted(direct & retrieved),
            "nominated_mini": sorted(mini), "nominated_sol": sorted(sol) if sol is not None else None,
            "authorized": {k: {"role": v["role"], "reason": v.get("reason")} for k, v in authorized.items()},
            "authorized_non_positive": sorted(set(authorized) - pos), "rejected": rejected,
            "cited": sorted(cited), "cited_unauthorized": cite_unauth, "quote_not_verbatim": quote_bad,
            "positive_stage": stage, "claims": len(claims), "open_questions": r.get("open_questions"),
            "usage": u, "llm_usd": sum(v["usd"] for v in u.values()), "llm_seconds": sum(v["seconds"] for v in u.values()),
            "retrieval_seconds": r.get("retrieval_seconds")}


def packet(tag, rows):
    """Blinded review packet: per question, two answers labelled X/Y in a seeded random order."""
    rng = random.Random(int(hashlib.sha256(tag.encode()).hexdigest()[:8], 16))
    key, out = {}, ["# Blinded review packet", ""]
    for t in COMPANIES:
        for q in QUESTIONS:
            arms = ["A", "F"]
            rng.shuffle(arms)
            key[f"{t}/{q}"] = {"X": arms[0], "Y": arms[1]}
            out.append(f"## {t}/{q}")
            for lab, arm in zip("XY", arms):
                r = load(tag, arm, t, q)
                if r is None:
                    continue
                cands = {short(c["id"]): c for c in r.get("candidates", [])}
                out.append(f"### {lab}  status={r.get('status')}")
                for a in r.get("scope_authorization") or []:
                    if a.get("role"):
                        sp = " > ".join((cands.get(short(a["id"])) or {}).get("section_path", [])[1:])
                        out.append(f"- AUTH {short(a['id'])} {a['role']}/{a.get('reason')} [{sp}]: {norm(a.get('quote') or '')[:600]}")
                for c in r.get("claims") or []:
                    ids = [short(e) if '-live-' in e else e.rsplit('-', 2)[-2] + '-' + e.rsplit('-', 1)[-1] for e in c["evidence_ids"]]
                    out.append(f"- CLAIM ({c['kind']}) {c['claim']}  <{', '.join(ids)}>")
                if r.get("open_questions"):
                    out.append(f"- OPEN {r['open_questions']}")
                if not r.get("claims"):
                    gaps = [g.get("category") for g in (r.get("information_gaps") or []) if isinstance(g, dict)]
                    out.append(f"- NO FINAL ANSWER; gaps={gaps}")
            out.append("")
    return "\n".join(out), key


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="primary")
    a = ap.parse_args()
    rows = {}
    for arm in ("A", "F"):
        for t in COMPANIES:
            for q in QUESTIONS:
                r = load(a.tag, arm, t, q)
                if r is not None:
                    rows[f"{arm}-{t}/{q}"] = trace_one(r, t, q)
                    off = [x for x in OFFLINE[f"{t}/{q}"]["lists"][arm]]
                    top = [short(c["id"]) for c in r.get("candidates", []) if c.get("retrieval_method") != "context_expansion"]
                    rows[f"{arm}-{t}/{q}"]["top15_matches_offline"] = [short(x) for x in off] == top
    (HERE / f"trace-{a.tag}.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    md, key = packet(a.tag, rows)
    (HERE / f"review-{a.tag}.md").write_text(md, encoding="utf-8")
    (HERE / f"blind-key-{a.tag}.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    for arm in ("A", "F"):
        rs = [v for k, v in rows.items() if k.startswith(arm)]
        print(arm, "questions", len(rs), "usd", round(sum(r["llm_usd"] for r in rs), 4), "llm s", round(sum(r["llm_seconds"] for r in rs), 1),
              "quote_bad", sum(len(r["quote_not_verbatim"]) for r in rs), "cite_unauth", sum(len(r["cited_unauthorized"]) for r in rs),
              "auth_nonpos", sum(len(r["authorized_non_positive"]) for r in rs), "top15 match", sum(r["top15_matches_offline"] for r in rs))


if __name__ == "__main__":
    main()
