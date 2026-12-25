"""Deterministic scoring of the end-to-end validation, plus a blinded packet for the rubric review. No API call.

  python score_e2e.py score    # -> scores-e2e.json
  python score_e2e.py packet   # -> review-blinded.md and blind-key.json (do not open the key before judging)
"""
import hashlib, json, random, re, statistics, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP = HERE.parents[1]
FREEZE = json.loads((HERE / "FREEZE.json").read_text(encoding="utf-8"))
CASES = json.loads((HERE / "final-cases.json").read_text(encoding="utf-8"))
ADD = json.loads((HERE.parent / "review21/additional-labels.json").read_text(encoding="utf-8"))
LAB = EXP / "v1.2-retrieval-granularity/fresh2"
LABELS = {"frozen": json.loads((LAB / "labels.fresh2.frozen.json").read_text(encoding="utf-8"))["labels"],
          "rev1": json.loads((LAB / "labels.fresh2.rev1.json").read_text(encoding="utf-8"))["labels"]}
RATES, MODELS = FREEZE["rates_usd_per_1M"], FREEZE["models"]
NON_ENGLISH = re.compile(r"[^\x00-\x7F\u2010-\u2027\u00A0-\u00FF\u2030-\u205E\u20AC\u2212]")
SCALE = {"thousand": 1e3, "million": 1e6, "billion": 1e9, "trillion": 1e12}
NUMBER = re.compile(r"(\$)?\s?(\d[\d,]*(?:\.\d+)?)[\s-]*(thousand|million|billion|trillion)?[\s-]*(%|percentage[ -]points?|percent|basis[ -]points?|bps|USD)?", re.I)
short = lambda i: i.rsplit("-", 1)[-1]


def final_input(case):
    return json.loads((EXP / case["record"]).read_text(encoding="utf-8-sig"))["final_input"]


def amounts(text):
    """(shown text, value, half a unit of the last shown digit, kind) for every money amount and percentage."""
    out = []
    for m in NUMBER.finditer(text):
        dollar, num, scale, unit = m.groups()
        unit = (unit or "").lower()
        kind = "money" if dollar or scale or unit == "usd" else "percent" if unit else None
        if not kind:
            continue
        k = SCALE.get((scale or "").lower(), 1) * (0.01 if unit.startswith(("basis", "bps")) else 1)
        dec = len(num.split(".")[1]) if "." in num else 0
        out.append((m.group(0).strip(), float(num.replace(",", "")) * k, 0.5 * 10 ** -dec * k, kind))
    return out


def source_values(fi):
    vals = {"money": [], "percent": []}
    for x in fi["financial_context"]:
        try:
            v = abs(float(x.get("value")))
        except (TypeError, ValueError):
            continue
        vals["percent" if "%" in x["unit"] or "point" in x["unit"] else "money"].append(v)
    for e in fi["evidence"]:
        for _, v, _, kind in amounts(e["text"]):
            vals[kind].append(v)
        # Tables often state the scale once ("in millions"), so bare numbers count at every scale.
        for n in re.findall(r"\d[\d,]*(?:\.\d+)?", e["text"]):
            v = float(n.replace(",", ""))
            vals["money"] += [v, v * 1e3, v * 1e6, v * 1e9]
            vals["percent"].append(v)
    return vals


def check_answer(rec, fi):
    claims, opens = rec.get("claims") or [], rec.get("open_questions") or []
    vals = source_values(fi)
    allowed = set(fi["evidence_authorization"]["R1"]) | set(fi["evidence_authorization"]["R2"]["spans"])
    suspects = []
    for where, texts in (("claim", [c["claim"] for c in claims]), ("open", opens)):
        for t in texts:
            for shown, v, tol, kind in amounts(t):
                if not any(abs(v - s) <= tol * 1.0001 + 1e-9 for s in vals[kind]):
                    suspects.append({"where": where, "number": shown, "text": t})
    failure = rec.get("failure")
    err = rec.get("final_error") or ""
    text = " ".join([c["claim"] for c in claims] + opens)
    return {"structured_failure": bool(failure and failure["structured"]),
            "citation_id_error": err.startswith("CitationMismatchError"), "other_error": err if err and not err.startswith("CitationMismatchError") else None,
            "unauthorized_citations": sorted({i for c in claims for i in c["evidence_ids"]} - allowed),
            "number_suspects": suspects,
            "unconfirmed_not_kept_open": bool(fi["question_sufficiency"]["unconfirmed"]) and not opens,
            "non_english": bool(NON_ENGLISH.search(text)), "claims": len(claims), "open_questions": len(opens),
            "cites_r2": any(i in fi["evidence_authorization"]["R2"]["spans"] for c in claims for i in c["evidence_ids"])}


def part2(arm, rep):
    rows = {}
    for c in CASES:
        p = HERE / "runs/part2" / f"{arm}-r{rep}" / f"{c['ticker']}-{c['question']}.json"
        if p.exists():
            rows[f"{c['ticker']}/{c['question']}"] = check_answer(json.loads(p.read_text(encoding="utf-8")), final_input(c))
    return rows


def part1(arm, rep, labels):
    rows = {}
    for t, q in FREEZE["part1"]["questions"]:
        key = f"{t}/{q}"
        p = HERE / "runs/part1" / f"{arm}-r{rep}" / f"{t}-{q}.json"
        if not p.exists():
            continue
        r = json.loads(p.read_text(encoding="utf-8"))
        lab = LABELS[labels][t][q]
        pos = {short(x) for x in lab["Direct"] + lab["Partial"]}
        seg, prior = set(ADD["segment_only"][key]), set(ADD["prior_year_traps"][key])
        auth = {short(a["id"]): a["role"] for a in r.get("scope_authorization") or [] if a["role"]}
        rejected = {short(a["id"]): a["reason"] for a in r.get("scope_authorization") or [] if not a["role"]}
        cands = {short(c["id"]) for c in r["candidates"]}
        claims = r.get("claims") or []
        cited = {short(i) for c in claims for i in c["evidence_ids"]}
        answered = bool(claims) and bool(cited & set(auth))
        if answered:
            why = "answered"
        elif r.get("evaluation_error") or r.get("final_error"):
            why = "error"
        elif auth:
            why = "authorized_but_no_causal_claim"
        elif not pos & cands:
            why = "no_positive_retrieved"
        elif pos & set(rejected):
            why = "positive_rejected_by_authorization"
        else:
            why = "positive_not_nominated"
        rows[key] = {"sol": bool(r.get("sol_needed")), "authorized": auth, "wrong_authorized": sorted(set(auth) - (pos - seg - prior)),
                     "rejected": rejected, "reached_final": r["reached_final"], "outcome": why,
                     "answer_check": check_answer(r, r["final_input"]) if r["reached_final"] else None,
                     "error": r.get("evaluation_error") or r.get("final_error")}
    return rows


def costs():
    """Part 1 cost per arm and run: reused review calls (their original usage) plus new Sol and final-answer calls."""
    review = [c for d in ("poc", "review21") for c in json.loads((HERE.parent / d / "llm-ledger.json").read_text(encoding="utf-8"))["calls"]]
    calls = json.loads((HERE / "llm-ledger.json").read_text(encoding="utf-8"))["calls"]
    out = {}
    for arm in ("luna", "mini"):
        for rep in (1, 2):
            groups = {"review": [c for c in review if (c["arm"], c["rep"]) == (arm, rep)]}
            for s in ("sol", "final"):
                groups[s] = [c for c in calls if (c["part"], c["arm"], c["rep"], c["stage"]) == (1, arm, rep, s)]
            secs = {}
            for g in groups.values():
                for c in g:
                    secs[c["question"]] = secs.get(c["question"], 0) + c["seconds"]
            out[f"{arm}-r{rep}"] = {**{k: {"calls": len(g), "usd": round(sum(c["cost_usd"] for c in g), 5)} for k, g in groups.items()},
                                    "total_usd": round(sum(c["cost_usd"] for g in groups.values() for c in g), 5),
                                    "llm_seconds_median": round(statistics.median(secs.values()), 2), "llm_seconds_max": round(max(secs.values()), 2)}
        f = [c for c in calls if c["part"] == 2 and c["arm"] == arm]
        out[f"{arm}-part2"] = {"calls": len(f), "usd": round(sum(c["cost_usd"] for c in f), 5),
                               "seconds_median": round(statistics.median(c["seconds"] for c in f), 2)}
    out["ledger_total_usd"] = round(sum(c["cost_usd"] for c in calls), 5)
    out["ledger_calls"], out["ledger_errors"] = len(calls), [c for c in calls if c["error"]]
    return out


def score():
    out = {"part2": {}, "part1": {"frozen": {}, "rev1": {}}, "costs": costs()}
    for arm in ("luna", "mini"):
        for rep in (1, 2, 3):
            rows = part2(arm, rep)
            out["part2"][f"{arm}-r{rep}"] = rows
            v = list(rows.values())
            print(f"part2 {arm}-r{rep}: n={len(v)} structured={sum(x['structured_failure'] for x in v)} badID={sum(x['citation_id_error'] for x in v)} "
                  f"other={sum(bool(x['other_error']) for x in v)} unauth={sum(len(x['unauthorized_citations']) for x in v)} "
                  f"num?={sum(len(x['number_suspects']) for x in v)} notOpen={sum(x['unconfirmed_not_kept_open'] for x in v)} "
                  f"nonEng={sum(x['non_english'] for x in v)} citesR2={sum(x['cites_r2'] for x in v)} claims={sum(x['claims'] for x in v)}")
        for labels in ("frozen", "rev1"):
            for rep in (1, 2):
                rows = part1(arm, rep, labels)
                out["part1"][labels][f"{arm}-r{rep}"] = rows
                v = rows.values()
                why = {}
                for x in v:
                    why[x["outcome"]] = why.get(x["outcome"], 0) + 1
                print(f"part1 [{labels}] {arm}-r{rep}: n={len(v)} sol={sum(x['sol'] for x in v)} authorized={sum(len(x['authorized']) for x in v)} "
                      f"wrong={[(k, x['wrong_authorized']) for k, x in rows.items() if x['wrong_authorized']]} {why}")
                if labels == "frozen":
                    print("   authorized:", {k: x["authorized"] for k, x in rows.items() if x["authorized"]},
                          "errors:", {k: x["error"] for k, x in rows.items() if x["error"]})
    for name, rows in out["part2"].items():
        for k, x in rows.items():
            for s in x["number_suspects"]:
                print("  number?", name, k, s["where"], repr(s["number"]), "|", s["text"][:260])
    print(json.dumps(out["costs"], indent=1))
    (HERE / "scores-e2e.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")


def packet():
    rng = random.Random(int(hashlib.sha256(b"e2e-blind-1").hexdigest()[:8], 16))
    key, md = {}, ["# Blinded final-answer packet (part 2)", ""]
    for n, c in enumerate(CASES, 1):
        fi = final_input(c)
        r2 = fi["evidence_authorization"]["R2"]
        md += [f"## Case {n:02d} {c['ticker']}/{c['question']}  R2={r2['state']}", f"Q: {fi['question']}",
               f"Period: {fi['comparison_period']['target'].get('fiscal_year')} vs {fi['comparison_period']['prior'].get('fiscal_year')}"]
        for x in fi["financial_context"]:
            md.append(f"- FIN {x.get('label')} {x.get('period')}: {str(x.get('value'))[:16]} {x.get('unit')}")
        for i, item in r2["spans"].items():
            for s in item["spans"]:
                md.append(f"- EVID {short(i)} [{s.get('support')}] {s['quote']}\n  limitation: {s.get('limitation')}")
        for u in fi["question_sufficiency"]["unconfirmed"]:
            md.append(f"- UNCONFIRMED {u['requirement_id']}: {str(u.get('reason'))[:200]}")
        runs = [(a, r) for a in ("luna", "mini") for r in (1, 2, 3)]
        rng.shuffle(runs)
        for lab, (a, r) in zip("ABCDEF", runs):
            p = HERE / "runs/part2" / f"{a}-r{r}" / f"{c['ticker']}-{c['question']}.json"
            key[f"{n:02d}{lab}"] = f"{a}-r{r}"
            rec = json.loads(p.read_text(encoding="utf-8"))
            md.append(f"### {n:02d}{lab}")
            md += [f"- C({x['kind'][0]}) {x['claim']} <{','.join(short(i) for i in x['evidence_ids'])}>" for x in rec.get("claims") or []] or ["- (no claims)"]
            md += [f"- O {o}" for o in rec.get("open_questions") or []]
        md.append("")
    (HERE / "review-blinded.md").write_text("\n".join(md), encoding="utf-8")
    (HERE / "blind-key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    print("packet written;", len(key), "answers")


if __name__ == "__main__":
    {"score": score, "packet": packet}[sys.argv[1]]()
