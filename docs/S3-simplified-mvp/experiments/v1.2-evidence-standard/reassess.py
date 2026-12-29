"""The Project Developer's labels against five ways to authorize: passages, questions, S2-S4 read again, stability of `basis`.
Offline, reads saved files only; the frozen result of the paid check stays 4 of 6.   python reassess.py [labels.json]   (needs schemes.json)
labels-confirmed.json (version 1) -> reassess.json; labels-v2.json (version 2, the default) -> reassess-v2.json"""
import collections, json, sys
from pathlib import Path
import basis_names as N
HERE = Path(__file__).resolve().parent; EXP = HERE.parent; read = lambda p: json.loads(Path(p).read_text(encoding="utf-8")); CHECK = EXP / "v1.2-scope-review-validation"
HELD_OUT = {"GOOGL", "NCLH", "CASY", "CVX", "DVA", "FIX", "FSLR", "STLD", "NEE"}; FILE = sys.argv[1] if len(sys.argv) > 1 else "labels-v2.json"; NO_REASON, RIGHT = "company, no reason", "company, reason"; ONLY = "confirmed eight only" if FILE == "labels-confirmed.json" else "confirmed only"; SCHEMES = ("today", "scope", "basis_literal", "basis_names", "names_and_scope")
rows, L, frozen = read(HERE / "schemes.json"), read(HERE / FILE), read(CHECK / "results.json"); base = {**L["read_by_claude"], **L["confirmed"]}
times = lambda key, s: len(rows[key.split()[0]].get(key.split()[1], {}).get(s, []))
unlabelled = [f"{q} {p}" for q, ps in rows.items() for p in ps if f"{q} {p}" not in base]; assert not unlabelled, unlabelled


def passages(label, s):
    good = [k for k, v in label.items() if v in "AB"]; bad = [k for k, v in label.items() if v in "CD"]
    return {"should_be_authorized": len(good), "right_both_answers": sum(times(k, s) == 2 for k in good), "right_one_answer": [k for k in good if times(k, s) == 1], "wrongly_refused_both": [k for k in good if times(k, s) == 0],
            "should_be_refused": len(bad), "wrongly_authorized_both": [k for k in bad if times(k, s) == 2], "wrongly_authorized_one": [k for k in bad if times(k, s) == 1], "wrong_authorizations_in_answers": [sum(times(k, s) for k in bad), 2 * len(bad)], "right_authorizations_in_answers": [sum(times(k, s) for k in good), 2 * len(good)],
            "authorized_today_and_right_but_lost": [k for k in good if times(k, "today") == 2 and times(k, s) < 2]}


def questions(label, s):
    out = collections.defaultdict(list)
    for q in rows:
        ks = [k for k in label if k.split()[0] == q]; can = any(label[k] in "AB" for k in ks); good = max((times(k, s) for k in ks if label[k] in "AB"), default=0); bad = any(times(k, s) for k in ks if label[k] in "CD")
        out["right: explained in both answers" if can and good == 2 else "missed" if can else "right: no explanation" if not bad else "wrong: explained only by C or D"].append(q)
        if can and good == 2 and bad: out["explained, but C or D was let in as well"].append(q)
    return {k: sorted(v) for k, v in out.items()}


def criteria(label):
    """S2-S4 of the paid check with these labels instead of the frozen readings. Same passages, same counting; the frozen verdict does not change."""
    T = frozen["passages"]; N_ = [k for k, v in T.items() if v["reading"] == NO_REASON or label[k] == "D"]; W_ = [k for k, v in T.items() if v["reading"] == RIGHT and label[k] in "AB"]; M_ = [k for k, v in T.items() if v["reading"] == "must stay" and label[k] in "AB"]
    asked = [k for k, v in label.items() if v == "C" and (times(k, "scope") or k in L["confirmed"] or k in T)]
    return {"S2 D accepted by the scope step": [sum(T[k]["scope_accepted"] for k in N_ if k in T), sum(T[k]["answers"] for k in N_ if k in T)], "S3 A or B authorized in both answers": [sum(T[k]["authorized"] == 2 for k in W_), len(W_)], "S4 authorized today, A or B, still authorized": [sum(T[k]["authorized"] for k in M_), sum(T[k]["answers"] for k in M_)],
            "not in the frozen criteria: C authorized at least once": [sorted(k for k in asked if times(k, "scope")), len(asked)]}


def stability():
    new = collections.defaultdict(list)
    for f in sorted((CHECK / "runs").glob("*.json")):
        a = read(f)["answer"]; case, k = f.stem.rsplit("-", 1); by = collections.defaultdict(list)
        for c in a["claims"]: by[c["index"]].append((c["basis"], a["target_basis"], c["support"], c["period_matches"]))
        new[case].append((a["target_basis"], by))
    q_of = {n: v["question"] for n, v in QUESTION.items()}; pairs = [(case, i, x[1][i], y[1][i]) for case, (x, y) in new.items() for i in x[1] if i in y[1]]
    rel = lambda case, c: N.compare(q_of[case], c[0])[0]; one = lambda cs: cs[0]
    return {"passages_cited_in_both_answers": len(pairs), "same_string": sum(one(x)[0] == one(y)[0] for *_, x, y in pairs), "same_relation_by_names": sum(rel(c, one(x)) == rel(c, one(y)) for c, _, x, y in pairs), "relation_changed": [[c, i, one(x)[0], one(y)[0]] for c, i, x, y in pairs if rel(c, one(x)) != rel(c, one(y))],
            "same_support": sum(one(x)[2] == one(y)[2] for *_, x, y in pairs), "same_period": sum(one(x)[3] == one(y)[3] for *_, x, y in pairs), "target_name_changed_between_answers": [[c, x[0], y[0]] for c, (x, y) in new.items() if x[0] != y[0]]}


def older():
    seen, claims, targets = set(), [], collections.defaultdict(collections.Counter)
    for p in sorted(EXP.glob("**/Q_*.json")):
        path = p.relative_to(EXP).as_posix()
        if HELD_OUT & set(path.replace("/", "-").split("-")) or "semantic-shadow" in path: continue
        try: r = read(p); s = (r.get("sol") or {}).get("parsed")
        except (ValueError, AttributeError): continue
        if not s or not s.get("claims") or not isinstance(r.get("candidates"), list) or (key := json.dumps(s, sort_keys=True)) in seen: continue
        seen.add(key); targets[p.stem][s["target_basis"]] += 1
        for c in s["claims"]:
            if c["support"] != "none" and 0 < c["index"] <= len(r["candidates"]): claims.append((p.stem, r["candidates"][c["index"] - 1]["id"], s["target_basis"], c["basis"], c["basis"] == s["target_basis"], N.compare(p.stem, c["basis"])))
    group = collections.defaultdict(set)
    for q, i, _, b, *_, n in claims: group[q, i].add(n[0])
    many = collections.Counter((q, i) for q, i, *_ in claims); repeated = [k for k, n in many.items() if n > 1]
    return {"answers": len(seen), "supported_claims": len(claims), "target_names_per_question": {q: dict(v) for q, v in targets.items()}, "passages_seen_more_than_once": len(repeated), "relation_not_always_the_same": [[*k, sorted(group[k])] for k in repeated if len(group[k]) > 1],
            "names_and_strings_disagree": [dict(zip(("question", "passage", "asked", "about", "times"), (*k, n))) for k, n in sorted(collections.Counter((q, i, t, b) for q, i, t, b, lit, n in claims if lit != (n[0] == "same")).items())], "names_unknown": sorted({b for *_, b, _, n in claims if n[0] == "unknown"}), "names": dict(collections.Counter(n[0] for *_, n in claims))}


QUESTION = {n: {"question": q} for n, q in {**{k: "Q_REV_001" for k in rows if k.endswith("revenue")}, **{k: "Q_OCF_001" for k in rows if k.endswith("cash-flow")}, **{k: "Q_OPI_001" for k in rows if k.endswith("operating-income")}, **{k: "Q_NET_001" for k in rows if k.endswith("net-income")}, **{k: "Q_INT_001" for k in rows if k.endswith("interest")}, **{k: "Q_INV_001" for k in rows if k.endswith("inventory")}}.items()}; assert set(QUESTION) == set(rows)
if __name__ == "__main__":
    out = {"labels": {"confirmed": len(L["confirmed"]), "read_by_claude": len(L["read_by_claude"])}, "today_against_the_labels": {f"{'authorized' if t else 'refused'} today, label {v}": sum(1 for k, x in base.items() if x == v and bool(times(k, "today")) == t) for t in (True, False) for v in "ABCD"}}
    for name, change in {"as labelled": {}, **L["variants"]}.items():
        label = {**base, **change}; out[name] = {s: {"passages": passages(label, s), "questions": questions(label, s)} for s in SCHEMES}; out[name]["criteria read again"] = criteria(label)
    out[ONLY] = {s: passages(L["confirmed"], s) for s in SCHEMES}; out["basis_in_repeated_answers"], out["basis_in_older_answers"] = stability(), older()
    (HERE / ("reassess.json" if FILE == "labels-confirmed.json" else "reassess-v2.json")).write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"); print(out["labels"], out["today_against_the_labels"])
    for name in ("as labelled", *L["variants"]): print(name, "| S2-S4 read again:", out[name]["criteria read again"])
    for name in ("as labelled", *L["variants"], ONLY):
        print("==", name)
        for s in SCHEMES:
            x = out[name][s]; p = x.get("passages", x); print(f"  {s:16}", {k: (v if isinstance(v, int) or k.endswith("answers") else len(v)) for k, v in p.items()}, "|", {k: len(v) for k, v in x["questions"].items()} if "questions" in x else "")
    print(json.dumps({k: v for k, v in out["basis_in_repeated_answers"].items()}, ensure_ascii=False)); print(json.dumps(out["basis_in_older_answers"], ensure_ascii=False)); print("results.json keys", list(frozen))
