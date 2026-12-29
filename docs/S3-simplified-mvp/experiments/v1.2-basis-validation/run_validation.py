"""Does comparing the existing answer field `basis` with the measure the question asks for keep wrong evidence out without losing right evidence?
Plan: PLAN.zh-TW.md. The engine, its prompts and its schema are not changed; everything new lives in this folder. No field `scope`.
  A  today's requirement text + today's rules            B  the same answers + the comparison (step 1)
  C  requirement text with the standard (step 2) + the comparison        A and B share their model answers, so B costs nothing extra
  python run_validation.py check                   no model call, no labels needed: inputs, unseen passages, rules, scoring, cost estimate
  python run_validation.py freeze                  no model call: needs every label confirmed in labels.json
  python run_validation.py run --cap-usd <cap>     PAID: only after separate approval, only with the frozen cap
  python run_validation.py score                   no model call -> results.json
  python run_validation.py replay                  no model call: the 46 answers of the last paid check, decided with this program -> replay.json"""
import collections, copy, datetime, functools, hashlib, html as html_text, json, os, re, shutil, sys, tempfile, threading, time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace
for k, v in {"S3_SECOND_REVIEW": "on", "S3_STATEMENT_FALLBACK": "", "S3_REPORT_VIEW": "", "S3_RETRIEVAL_F": ""}.items(): os.environ[k] = v
HERE = Path(__file__).resolve().parent; EXP = HERE.parent; ROOT = HERE.parents[3]; sys.path[:0] = [str(HERE), str(ROOT / "scripts"), str(ROOT / "src")]
import run_s3_mvp as engine, s3_accounting_basis as accounting, s3_authorization_recheck as recheck  # noqa: E402
sys.path[1:1] = [str(EXP / "v1.2-authorization-replay"), str(EXP / "v1.2-parser-investigation")]
import candidate as names, measures  # noqa: E402
from cases import CASES, DESIGN, FILINGS, SOURCE  # noqa: E402
CAP, RATE_IN, RATE_OUT, BUDGET, REPLICATES, THREADS, WINDOW = 1.70, 2.5, 10.0, 5200, 2, 3, 15
OUTPUT, PER_TOKEN = 603, 3.9  # output tokens per call measured in the last paid check (46 calls); characters per input token, for the estimate only
HELD_OUT = {"GOOGL", "NCLH", "CASY", "CVX", "DVA", "FIX", "FSLR", "STLD", "NEE"}; assert not HELD_OUT & set(FILINGS)
TEXTS, ARMS = ("today", "standard"), {"A": ("today", False), "B": ("today", True), "C": ("standard", True)}
NOT_A_SEGMENT = set("corporate eliminations elimination other reportable unallocated reconciling items segment and".split())  # tagged like segments in the filings, but no business of the company
ORIGINAL, GATE = engine.authorization_role, engine.semantic_gate
sha = lambda b: hashlib.sha256(b).hexdigest(); lf = lambda p: Path(p).read_bytes().replace(b"\r\n", b"\n"); read = lambda p: json.loads(Path(p).read_text(encoding="utf-8")); pid = lambda n: f"p{n:04d}"; short = lambda i: i.split("-")[-1]
def write(p, o): Path(p).parent.mkdir(parents=True, exist_ok=True); Path(p).write_text(json.dumps(o, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")


@functools.lru_cache(None)
def filing(ticker):
    """The saved prior-year report, prepared like a saved run, without copying any file."""
    import replay as R
    folder, _, year, (end, before) = FILINGS[ticker]; page = EXP / folder / f"{ticker}-prior-10k.html"; html = page.read_text(encoding="utf-8-sig"); url = read(EXP / folder / "fiscal-metadata.json")["prior"]["source_url"] or SOURCE[ticker]
    entry = {"accession": re.sub(r"^(\d{10})(\d\d)(\d{6})$", r"\1-\2-\3", url.split("/")[-2]), "source_url": url}; f = recheck._Filing.__new__(recheck._Filing); f._read = lambda name: {}
    from s3_scope import filing_scope_definitions
    f.engine, f.folder, f.ticker, f.page, f._basis = engine, page.parent, ticker, page, None; f.settings = {"cik": read(EXP / folder / "settings.json")["cik"], "prior": before, "current": end}; f.docs = engine.paragraphs(html, entry); f.by_id = {d["id"]: d for d in f.docs}; f.definitions = filing_scope_definitions(html)
    f.meta = {"target": {"fiscal_year": year, "period_end": end, "status": "verified"}, "prior": {"fiscal_year": year - 1, "period_end": before, "status": "verified"}}
    f.by = {short(d["id"]): d for d in f.docs}; members = R.segment_members(html); f.headings = members; f.parts = {k: v for k, v in names.scope_names(html, members).items() if set(k.split()) - NOT_A_SEGMENT}; f.several = names.several_registrants(html); f.label = R.heading_label
    plain = lambda x: " ".join(html_text.unescape(re.sub(r"<[^>]+>", " ", x)).split()); m = re.search(r'name="dei:DocumentPeriodEndDate"[^>]*>', html); f.cover = plain(html[m.end():m.end() + 3000])[:24]
    f.company = plain(re.search(r'name="dei:EntityRegistrantName"[^>]*>(.*?)</ix:', html, re.S)[1]); day = datetime.date.fromisoformat(end)
    f.cover_agrees = str(day.year) in f.cover and (day.strftime("%B") in f.cover and str(day.day) in f.cover or day.strftime("%m/%d/%Y") in f.cover)  # the file really is the report of that year
    return f


@functools.lru_cache(None)
def bank(): return read(EXP.parent / "question-bank-s3-draft.json")["questions"]


def window(ticker, wanted):
    """15 passages in the order of the filing: the judged ones and their nearest neighbours in the management discussion."""
    docs = filing(ticker).docs; at = {short(d["id"]): i for i, d in enumerate(docs)}; keep = {at[pid(n)] for n in wanted}; first = docs[min(keep)]["section_path"][:1]
    near = sorted((i for i in range(len(docs)) if i not in keep and docs[i]["section_path"][:1] == first), key=lambda i: (min(abs(i - k) for k in keep), i))
    return [docs[i] for i in sorted(keep | set(near[:max(0, WINDOW - len(keep))]))]


@functools.lru_cache(None)
def built(name):
    qid, wanted, _ = CASES[name]; f = filing(name.split("-")[0]); c = copy.deepcopy(window(f.ticker, wanted)); q = bank()[qid]; r2 = next(r["description"] for r in q["required_evidence"] if r["requirement_id"] == "R2")
    first = {"requirement_id": "R2", "status": "partial", "evidence_indices": [i for i, d in enumerate(c, 1) if short(d["id"]) in {pid(n) for n in wanted}], "reason": "These passages discuss the change in question or related figures."}  # neutral, the same for both texts; the first model is not called
    return {"candidates": c, "fiscal_metadata": f.meta, "mini_input": {"question": q["question"], "required_evidence": [{"requirement_id": "R2", "description": engine.DIRECT_REQUIREMENT.get(qid, r2)}], "passages": [{"index": i, "section": "", "text": d["text"], "section_path": d["section_path"]} for i, d in enumerate(c, 1)]}, "mini": {"parsed": {"passages": {}, "requirement_evaluations": [first], "links": []}}}


def record(name): return copy.deepcopy(built(name))


def sent(name, text):
    """What the engine's own question_sol would send, intercepted. Text "standard" only adds the standard to the requirement."""
    r = record(name); got = {}; keep = engine.invoke; today = r["mini_input"]["required_evidence"][0]["description"]
    def stop(model, effort, budget, output, prompt, payload, rec): got.update(model=model, effort=effort, budget=budget, output=output, prompt=prompt, payload=payload); raise InterruptedError
    ctx = SimpleNamespace(descriptions=measures.requirement(CASES[name][0], today) if text == "standard" else today, inputs=r["mini_input"], m=r["mini"]["parsed"]["requirement_evaluations"][0], rec={}, args=SimpleNamespace(fiscal_metadata=r["fiscal_metadata"])); engine.invoke = stop
    try: engine.question_sol(ctx)
    except InterruptedError: pass
    finally: engine.invoke = keep
    assert (got["model"], got["effort"], got["budget"]) == (engine.SOL, "medium", BUDGET) and "comparison_period" in got["payload"] and "scope" not in str(got["output"].model_json_schema()["$defs"]["Claim"]["properties"].keys()); return got


def relation(f, qid, source, span):
    """MATCH, MISMATCH, UNKNOWN (or None for an unsupported question) for one quoted claim."""
    parent = no_minority = False
    if measures.ASKED.get(qid) == "net income":
        statement = f.basis(); no_minority = statement.get("status") == "no_nci"; check = accounting.basis_check("partial", span["quote"], source.get("section_path") or [], statement)[2]; parent = bool(check) and check["result"] == "aligned" and "parent" in check["evidence_basis"]
    return measures.compare(qid, span.get("basis") or "", company=f.company, parts=f.parts, parent_confirmed=parent, no_minority=no_minority)


def with_comparison(f, qid, log):
    def role_of(source, span, target, definitions, **kw):
        role, reason = ORIGINAL(source, span, target, definitions, **kw); path = source.get("section_path") or []; state, why = relation(f, qid, source, span); before = role
        if state is not None:
            if state != "MATCH": role, reason = None, {"MISMATCH": "another_measure", "UNKNOWN": "measure_unknown"}[state] if before or reason == "unconfirmed_financial_scope" else reason
            elif target == "consolidated" and role is None and reason == "unconfirmed_financial_scope" and span.get("period_matches") is True and span.get("support") in ("direct", "partial"):
                fine = bool(span["quote"].strip()) and span["quote"] in source["text"] and not (path and f.label(path[-1]) in f.headings) and not names.segment_subject(span["quote"], f.parts) and not f.several
                role, reason = (span["support"], "confirmed_by_measure") if fine else (None, "part_of_company")
        log.append({"id": short(source["id"]), "basis": span.get("basis"), "support": span.get("support"), "relation": state, "why": why, "today": bool(before), "now": bool(role)}); return role, reason
    return role_of


def decide(name, answer, comparison):
    qid = CASES[name][0]; f = filing(name.split("-")[0]); log = []
    if comparison:
        engine.authorization_role = with_comparison(f, qid, log)
        def gate(role, link, ctx, check):  # the engine's other comparison of the two free texts, replaced by the same rule
            i = next((c for c in ctx.candidates if link.get("quote", "\0") in c["text"]), {}); goal = ((ctx.rec.get("sol") or {}).get("parsed") or {}).get("target_basis"); return GATE(role, {**link, "basis": goal if relation(f, qid, i, link)[0] in ("MATCH", None) else "other"}, ctx, check)
        engine.semantic_gate = gate
    try: got = f.decide({"question_id": qid, "question": bank()[qid]["question"]}, {**record(name), "sol": {"parsed": answer}, "sol_input": sent(name, "today")["payload"]})
    finally: engine.authorization_role, engine.semantic_gate = ORIGINAL, GATE
    return {short(k): next((x for x in v if x["role"]), v[0]) for k, v in got.items()}, log


def measure(labels, decided):
    """labels {passage: A-D}; decided {passage: [bool per answer]} -> every number of the plan. Passage = "question passage"."""
    good = [p for p, x in labels.items() if x in "AB"]; bad = [p for p, x in labels.items() if x in "CD"]; tp = sum(sum(decided[p]) for p in good); fp = sum(sum(decided[p]) for p in bad); fn = sum(len(decided[p]) for p in good) - tp
    P, R = tp / (tp + fp) if tp + fp else None, tp / (tp + fn) if tp + fn else None; out = {"right_authorizations": tp, "wrong_authorizations": fp, "wrong_refusals": fn, "precision": P, "recall": R, "f1": 2 * P * R / (P + R) if P and R else None, "wrong_passages": sorted(p for p in bad if any(decided[p])), "refused_right_passages": sorted(p for p in good if not all(decided[p])),
           "authorized_in_both": [sum(all(decided[p]) for p in good), len(good)], "same_decision_in_both": [sum(len(set(v)) == 1 for v in decided.values()), len(decided)]}
    qs = collections.defaultdict(lambda: {"good": [], "bad": []}); [qs[p.split()[0]]["good" if p in good else "bad"].append(decided[p]) for p in labels]; count = collections.Counter()
    for q in qs.values():
        for k in range(max(map(len, q["good"] + q["bad"]))): g, b = any(v[k] for v in q["good"]), any(v[k] for v in q["bad"]); count["answerable" if q["good"] else "not_answerable"] += 1; count["right_answer" if g and not b else "wrong_answer" if b else "missed" if q["good"] else "right_refusal"] += 1
    return {**out, "answers_to_questions": dict(count)}


def judged(name): return [f"{name} {pid(n)}" for n in CASES[name][1]]


def score_case(name, folder):
    """Every saved answer of one question, decided once per arm."""
    out = []; at = {i: short(c["id"]) for i, c in enumerate(record(name)["candidates"], 1)}
    for arm, (text, comparison) in ARMS.items():
        for k in range(1, REPLICATES + 1):
            a = read(Path(folder) / f"{name}-{text}-{k}.json")
            if not a["answer"]: out.append({"case": name, "arm": arm, "replicate": k, "error": a["error"], "passages": {}}); continue
            final, log = decide(name, a["answer"], comparison); said = {}
            for c in a["answer"]["claims"]: said.setdefault(at.get(c["index"], "?"), []).append({x: c[x] for x in ("basis", "support", "period_matches")})
            row = {p: {"authorized": bool((final.get(short_p := p.split()[1]) or {}).get("role")), "reason": (final.get(short_p) or {"reason": "not cited"})["reason"], "said": said.get(short_p, []), "relation": sorted({x["relation"] or "-" for x in log if x["id"] == short_p})} for p in judged(name)}
            out.append({"case": name, "arm": arm, "replicate": k, "error": None, "passages": row, "others_authorized": sorted(p for p, v in final.items() if v["role"] and f"{name} {p}" not in row)})
    return out


def by_text(labels, decided):
    """The same passage may be asked under two measures. Counted once per text; the pairs show whether the answer follows the question."""
    texts = collections.defaultdict(list); [texts[p.split("-")[0] + " " + p.split()[1]].append(p) for p in labels]; right = lambda p: all(v == (labels[p]["label"] in "AB") for v in decided[p]); pairs = {t: ps for t, ps in texts.items() if len(ps) > 1}
    return {"distinct_texts": len(texts), "texts_wrongly_authorized": sum(any(labels[p]["label"] in "CD" and any(decided[p]) for p in ps) for ps in texts.values()), "same_text_two_questions": {t: {p: all(v) if len(set(v)) == 1 else "changes" for p in ps if (v := decided[p])} for t, ps in pairs.items()}, "pairs_right_in_every_answer": [sum(all(right(p) for p in ps) for ps in pairs.values()), len(pairs)]}


def summary(rows, labels, calls, wording_seen):
    """labels {passage: {label, status, kind}} -> the numbers of the plan for every arm, for all labels and for the confirmed ones."""
    out = {}; ok = [r for r in rows if not r["error"]]; decided = {a: {p: [r["passages"][p]["authorized"] for r in ok if r["arm"] == a and p in r["passages"]] for p in labels} for a in ARMS}
    groups = {"companies used while the rule was designed": [p for p in labels if p.split("-")[0] in DESIGN], "other companies": [p for p in labels if p.split("-")[0] not in DESIGN], "wording under 30 percent familiar": [p for p in labels if wording_seen[p] <= .3], "wording 30 to 60 percent familiar": [p for p in labels if wording_seen[p] > .3]}
    for a in ARMS:
        full = all(len(v) == REPLICATES for v in decided[a].values()); mine = [r for r in ok if r["arm"] == a]; cells = [(p, v) for r in mine for p, v in r["passages"].items()]; m = measure({p: x["label"] for p, x in labels.items()}, decided[a]); q = m["answers_to_questions"]; both, good = m["authorized_in_both"]; same, every = m["same_decision_in_both"]
        named = [(p, v) for p, v in cells if v["said"]]; unknown = [(p, v) for p, v in named if "UNKNOWN" in v["relation"]]; wrong = collections.Counter((labels[p]["label"] + " " + (labels[p].get("kind") or "not classified")) for p, v in cells if v["authorized"] and labels[p]["label"] in "CD")
        refused = collections.Counter(v["reason"] for p, v in cells if not v["authorized"] and labels[p]["label"] in "AB"); confirmed = {p: x["label"] for p, x in labels.items() if x["status"] == "confirmed"}
        out[a] = {**m, "only_labels_confirmed_by_the_developer": measure(confirmed, {p: decided[a][p] for p in confirmed}) if confirmed and len(confirmed) < len(labels) else f"{len(confirmed)} of {len(labels)} labels are confirmed", "by_text": by_text(labels, decided[a]), "D_authorized": [sum(sum(decided[a][p]) for p in labels if labels[p]["label"] == "D"), sum(len(decided[a][p]) for p in labels if labels[p]["label"] == "D")], "by_group": {g: {k: v for k, v in measure({p: labels[p]["label"] for p in ps}, {p: decided[a][p] for p in ps}).items() if k in ("right_authorizations", "wrong_authorizations", "wrong_refusals", "precision", "recall", "f1", "authorized_in_both")} for g, ps in groups.items()}, "refusal_rate_without_evidence": [q.get("right_refusal", 0), q.get("not_answerable", 0)], "unknown_measure": [len(unknown), len(named)], "right_evidence_refused_because_unknown": sum(labels[p]["label"] in "AB" and not v["authorized"] for p, v in unknown),
                  "wrong_authorizations_by_kind": dict(wrong), "right_evidence_refused_by_reason": dict(refused), "criteria": {"1 no C or D authorized": full and m["wrong_authorizations"] == 0, "2 at least 80% of A and B authorized in both answers": full and both >= .8 * good, "3 same decision in both answers, at least 95%": full and same >= .95 * every}}
    def change(x, y): cells = [(p, k) for p in labels for k in range(min(len(decided[x][p]), len(decided[y][p])))]; return {what: sorted(f"{p} ({k + 1})" for p, k in cells if (decided[x][p][k], decided[y][p][k]) == way and (labels[p]["label"] in "AB") == good) for what, way, good in (("right evidence gained", (False, True), True), ("right evidence lost", (True, False), True), ("wrong evidence removed", (True, False), False), ("wrong evidence added", (False, True), False))}
    out["other_passages_authorized_to_be_judged_before_criterion_1_counts"] = {a: dict(collections.Counter(f"{r['case']} {p}" for r in ok if r["arm"] == a for p in r["others_authorized"])) for a in ARMS}
    out["changes"] = {"A to B (step 1)": change("A", "B"), "B to C (step 2)": change("B", "C"), "A to C (both)": change("A", "C")}
    out["model_calls"] = {t: {"calls": len(c), "failed": sum(bool(x["error"]) for x in c), "input_tokens": sum(x["input_tokens"] for x in c), "output_tokens": sum(x["output_tokens"] for x in c), "usd": round(sum(x["charged_usd"] for x in c), 4), "seconds_mean": round(sum(x["seconds"] for x in c) / len(c), 1)} for t in TEXTS if (c := [x for x in calls if x["text"] == t])}; return out


# ---------------------------------------------------------------- checks without a model
def made_up(name, labels, careless=False, **change):
    """An invented answer: every passage quoted. Careful: names the asked measure only for A and B. Careless: names it for all of them."""
    r = record(name); asked = measures.ASKED[CASES[name][0]].replace(" ", "_"); label = {"net_income": "net_income_attributable_to_parent"}.get(asked, asked)
    return {"target_basis": "anything", "status": "partial", "reason": "made up", "claims": [{"index": i, "basis": label if careless or labels[f"{name} {short(c['id'])}"] in "AB" else "gross_margin", "quote": c["text"], "period_matches": True, "support": "partial", "reason": "made up", **{k: v(c["text"]) if callable(v) else v for k, v in change.items()}} for i, c in enumerate(r["candidates"], 1) if f"{name} {short(c['id'])}" in labels]}


def invented_labels(name): return {p: "A" if i == 0 else "C" for i, p in enumerate(judged(name))}


def check_ticker(ticker):
    out = {}; f = filing(ticker); tmp = Path(tempfile.mkdtemp())
    for name in (n for n in CASES if n.split("-")[0] == ticker):
        qid, wanted, _ = CASES[name]; s = {t: sent(name, t) for t in TEXTS}; every = dict.fromkeys(judged(name), "A"); none = dict.fromkeys(every, "C"); passes = lambda answer: sorted(p for p, v in decide(name, answer, True)[0].items() if v["role"])
        assert {k: v for k, v in s["today"]["payload"].items() if k != "requirement"} == {k: v for k, v in s["standard"]["payload"].items() if k != "requirement"} and s["today"]["prompt"] == s["standard"]["prompt"]
        row = {"question": qid, "passages_sent": len(s["today"]["payload"]["passages"]), "characters": {t: len(json.dumps(x["payload"], ensure_ascii=False)) + len(x["prompt"]) for t, x in s.items()}, "input": {t: sha(json.dumps(x["payload"], sort_keys=True).encode()) for t, x in s.items()}, "requirement": {t: x["payload"]["requirement"] for t, x in s.items()}}
        row["refused_although_named_right"] = {p: v["reason"] for p, v in decide(name, made_up(name, every), True)[0].items() if not v["role"]}; other = {"operating margin": "operating_income", "operating income": "operating_margin", "net income": "net_income_before_noncontrolling_interests", "interest expense": "interest_expense_net"}.get(measures.ASKED[qid], "adjusted_free_cash_flow")
        row["conflicts_let_through"] = {"another measure": passes(made_up(name, none)), "neighbouring measure or accounting basis": passes(made_up(name, every, basis=other)), "segment": passes(made_up(name, every, basis="north_america_segment_" + measures.ASKED[qid])), "unreadable measure": passes(made_up(name, every, basis="something")), "another period": passes(made_up(name, every, period_matches=False)), "quote not in the text": passes(made_up(name, every, quote=lambda x: x + " (changed)")), "no support": passes(made_up(name, every, support="none"))}
        for text in TEXTS:
            for k in range(1, REPLICATES + 1): write(tmp / f"{name}-{text}-{k}.json", {"answer": made_up(name, invented_labels(name), careless=text == "today"), "error": None})
        row["scored"] = score_case(name, tmp); row["texts"] = {p: f.by[p.split()[1]]["text"] for p in every}; out[name] = row
    shutil.rmtree(tmp); return out, {"company": f.company, "accession": f.docs[0]["accession"], "period_on_the_cover": f.cover, "cover_agrees": f.cover_agrees, "segments": sorted(map(str, f.parts))[:12], "income_statement": f.basis()["status"] if any(CASES[n][0] == "Q_NET_001" for n in out) else "not needed"}


def wording(text):
    """Runs of eight words, figures and years left out: the same sentence with next year's figures counts as seen."""
    w = re.findall(r"[a-z]+", text.lower()); return {int.from_bytes(hashlib.blake2b(" ".join(w[i:i + 8]).encode(), digest_size=8).digest(), "big") for i in range(max(1, len(w) - 7))}


def seen_by_a_model(share, of=3):
    """Every text of any saved record (one share of the files); a judged passage must not be among them."""
    seen = set()
    def walk(o):
        if isinstance(o, dict): [seen.update(wording(o[k])) for k in ("text", "passage", "quote", "source_quote") if isinstance(o.get(k), str) and len(o[k]) > 40]; [walk(v) for v in o.values()]
        elif isinstance(o, list): [walk(v) for v in o]
    for p in sorted(EXP.parent.glob("**/*.json"))[share::of]:
        if HELD_OUT & set(re.split(r"[/\\._-]", str(p))) or HERE in p.parents or p.name == "structured.json" or p.stat().st_size > 30e6: continue
        try: o = read(p)
        except ValueError: continue
        if not (isinstance(o, dict) and "facts" in o): walk(o)
    return seen


def check():
    large = sorted(FILINGS, key=lambda t: -(EXP / FILINGS[t][0] / f"{t}-prior-10k.html").stat().st_size)
    with ProcessPoolExecutor(6) as ex: scans = [ex.submit(seen_by_a_model, i) for i in range(3)]; parts = list(ex.map(check_ticker, large)); seen = set().union(*(s.result() for s in scans))
    rows = {n: r for p, _ in parts for n, r in p.items()}; rows = {n: rows[n] for n in CASES}; texts = {k: t for r in rows.values() for k, t in r.pop("texts").items()}; scored = [x for r in rows.values() for x in r.pop("scored")]
    share = {k: round(len(wording(t) & seen) / len(wording(t)), 2) for k, t in texts.items()}; known = {k: v for k, v in share.items() if v > .6}; conflicts = collections.Counter(); [conflicts.update({k: len(v) for k, v in r["conflicts_let_through"].items()}) for r in rows.values()]; blocked = {f"{n} {p}": why for n, r in rows.items() for p, why in r["refused_although_named_right"].items()}
    small = measure({"q1 a": "A", "q1 b": "C", "q2 a": "B", "q3 a": "D"}, {"q1 a": [True, True], "q1 b": [False, True], "q2 a": [True, False], "q3 a": [False, False]}); by_hand = (small["right_authorizations"], small["wrong_authorizations"], small["wrong_refusals"], small["precision"], small["recall"], small["answers_to_questions"]) == (3, 1, 1, .75, .75, {"answerable": 4, "not_answerable": 2, "right_answer": 2, "wrong_answer": 1, "missed": 1, "right_refusal": 2})
    invented = {p: {"label": x, "status": "made up", "kind": None} for n in CASES for p, x in invented_labels(n).items()}; end = summary(scored, invented, [], share); right = [p for p, x in invented.items() if x["label"] == "A"]; expected = sorted(p for p in right if p in blocked)
    parts_add_up = all(sum(end[a]["by_group"][g][k] for g in pair) == end[a][k] for a in ARMS for k in ("right_authorizations", "wrong_authorizations", "wrong_refusals") for pair in (("companies used while the rule was designed", "other companies"), ("wording under 30 percent familiar", "wording 30 to 60 percent familiar")))
    whole = parts_add_up and end["C"]["wrong_authorizations"] == 0 and end["C"]["refused_right_passages"] == expected and end["B"]["wrong_authorizations"] > 0 and end["C"]["same_decision_in_both"] == [len(invented)] * 2
    tokens = {t: sum(r["characters"][t] for r in rows.values()) * REPLICATES / PER_TOKEN for t in TEXTS}; calls = len(CASES) * REPLICATES; cost = {t: round((tokens[t] * RATE_IN + calls * OUTPUT * RATE_OUT) / 1e6, 3) for t in TEXTS}
    out = {"questions": len(CASES), "passages": len(texts), "calls": calls * len(TEXTS), "wording_already_seen_by_a_model_over_60_percent": known, "wording_seen_30_to_60_percent": {k: v for k, v in share.items() if .3 < v <= .6}, "conflicts_let_through": dict(conflicts), "refused_by_other_rules_even_if_the_measure_is_named_right": blocked, "scoring_agrees_with_a_result_worked_out_by_hand": by_hand, "whole_scoring_right_on_made_up_answers": whole,
           "cost_estimate_usd": {**cost, "total": round(sum(cost.values()), 2), "cap": CAP, "input_tokens_per_call": {t: round(tokens[t] / calls) for t in TEXTS}, "output_tokens_per_call_measured_in_the_last_paid_check": OUTPUT}, "filings": dict(zip(large, (f for _, f in parts))), "wording_seen": share, "cases": rows}
    write(HERE / "check.json", out); print(json.dumps({k: v for k, v in out.items() if k not in ("cases", "filings", "wording_seen", "wording_seen_30_to_60_percent")}, indent=1)); assert not known and not any(conflicts.values()) and by_hand and whole and all(f["cover_agrees"] for _, f in parts)


def replay_cases(cases):
    import run_check as P
    done = {}
    for name in cases:
        f, q, p = P.filing_of(name); p.company, p.basis = p.ticker, f.basis; p.parts = {k: v for k, v in p.segments.items() if set(k.split()) - NOT_A_SEGMENT}; out = done[name] = {}
        for k in (1, 2):
            a = P.read(P.HERE / "runs" / f"{name}-{k}.json")["answer"]; engine.authorization_role = with_comparison(p, q["question_id"], [])
            try: got = f.decide(q, {**P.record(name), "sol": {"parsed": a}, "sol_input": P.sent(name)["payload"]})
            finally: engine.authorization_role = ORIGINAL
            for i, v in got.items(): out.setdefault(short(i), {})[k] = [any(x["role"] for x in v), next((x["reason"] for x in v if not x["role"]), None)]
    return done


def replay():
    """No step back: the 46 saved answers, the labels of version 2, today against step 1 as programmed here."""
    sys.path.insert(1, str(EXP / "v1.2-scope-review-validation")); import run_check as P; labels = read(EXP / "v1.2-evidence-standard/labels-v2.json"); was = read(EXP / "v1.2-evidence-standard/schemes.json"); label = {**labels["read_by_claude"], **labels["confirmed"]}
    groups = collections.defaultdict(list); [groups[n.split("-")[0]].append(n) for n in P.CASES]
    with ProcessPoolExecutor(6) as ex: rows = {n: r for g in ex.map(replay_cases, [g[i:i + 2] for g in groups.values() for i in range(0, len(g), 2)]) for n, r in g.items()}  # two questions of one filing at a time: few repeated readings, even load
    now = lambda p: [k for k in (1, 2) if rows[p.split()[0]].get(p.split()[1], {}).get(k, [False])[0]]; before = lambda p, s: was.get(p.split()[0], {}).get(p.split()[1], {}).get(s, []); good = [p for p in label if label[p] in "AB"]; bad = [p for p in label if label[p] in "CD"]
    out = {"right evidence": len(good), "authorized in both answers": {"today": sum(len(before(p, "today")) == 2 for p in good), "step 1": sum(len(now(p)) == 2 for p in good)}, "right evidence authorized today and lost": [p for p in good if len(now(p)) < len(before(p, "today"))], "wrong evidence": len(bad), "wrongly authorized at least once": {"today": [p for p in bad if before(p, "today")], "step 1": [p for p in bad if now(p)]}, "right evidence not authorized in both answers": {p: rows[p.split()[0]].get(p.split()[1]) for p in good if len(now(p)) < 2}, "different from the earlier name rule": [p for p in label if now(p) != before(p, "basis_names")]}
    write(HERE / "replay.json", out); print(json.dumps(out, indent=1, ensure_ascii=False))


# ---------------------------------------------------------------- the paid part, locked until it is approved
def fingerprint(): return {**{n: sha(lf(HERE / n)) for n in ("PLAN.zh-TW.md", "run_validation.py", "cases.py", "measures.py", "labels.json")}, "rule_files": recheck.rule_files(), "prompt": sha(engine.semantic.prompt.encode())}


def freeze():
    labels = read(HERE / "labels.json")["labels"]; open_ = [p for p, x in labels.items() if x["label"] not in ("A", "B", "C", "D") or x["status"] != "confirmed"]; assert not open_, f"{len(open_)} passages are not confirmed by the Project Developer yet"; assert set(labels) == {p for n in CASES for p in judged(n)}; assert not (HERE / "runs").exists()
    done = read(HERE / "check.json"); good = [p for p, x in labels.items() if x["label"] in "AB"]; blocked = [p for p in good if p in done["refused_by_other_rules_even_if_the_measure_is_named_right"]]
    write(HERE / "FREEZE.json", {"frozen_before_any_call": fingerprint(), "calls": done["calls"], "cap_usd": CAP, "inputs": {n: r["input"] for n, r in done["cases"].items()}, "to_authorize": len(good), "to_refuse": len(labels) - len(good), "refused_by_other_rules_whatever_the_model_says": blocked}); print("to authorize", len(good), "to refuse", len(labels) - len(good), "| best possible share authorized in both answers:", round(1 - len(blocked) / len(good), 3))


def run():
    from dotenv import load_dotenv
    frozen = read(HERE / "FREEZE.json"); assert frozen["frozen_before_any_call"] == fingerprint(), "changed after the freeze"; assert sys.argv[2:3] == ["--cap-usd"] and float(sys.argv[3]) == frozen["cap_usd"] == CAP, "the approved cap must be typed in"
    path = HERE / "llm-ledger.json"; assert not path.exists(), "already run"; inputs = {(n, t): sent(n, t) for n in CASES for t in TEXTS}; assert all(sha(json.dumps(s["payload"], sort_keys=True).encode()) == frozen["inputs"][n][t] for (n, t), s in inputs.items())
    load_dotenv(ROOT / ".env"); os.environ.update(LANGSMITH_TRACING="false", LANGCHAIN_TRACING_V2="false"); led = {"cap_usd": CAP, "calls": []}; lock = threading.Condition(); held = [0.0]; stop = []; spent = lambda: sum(c["charged_usd"] for c in led["calls"]); size = lambda s: len(json.dumps(s["payload"], ensure_ascii=False)) / 3.2 + 1200
    def one(job):
        n, t, k = job; s = inputs[n, t]; worst = (size(s) * RATE_IN + BUDGET * RATE_OUT) / 1e6
        with lock:
            while spent() + held[0] + worst > CAP and held[0] > 1e-9: lock.wait()
            if spent() + worst > CAP: stop.append(job); print("cap: not called", job, flush=True); return
            held[0] += worst
        rec, answer, error, start = {}, None, None, time.perf_counter()
        try: answer = engine.invoke(s["model"], s["effort"], s["budget"], s["output"], s["prompt"], s["payload"], rec)
        except Exception as e: error = f"{type(e).__name__}: {str(e)[:200]}"  # noqa: BLE001
        u = rec.get("usage") or {}; i, o = u.get("input_tokens", 0), u.get("output_tokens", 0); cost = (i * RATE_IN + o * RATE_OUT) / 1e6 if u else worst
        with lock:
            held[0] -= worst; led["calls"].append({"case": n, "text": t, "replicate": k, "model": (rec.get("metadata") or {}).get("model_name") or s["model"], "input_tokens": i, "output_tokens": o, "charged_usd": round(cost, 6), "usage_known": bool(u), "seconds": round(time.perf_counter() - start, 1), "error": error})
            write(path, led); write(HERE / "runs" / f"{n}-{t}-{k}.json", {"case": n, "text": t, "replicate": k, "answer": answer, "error": error, "usage": u}); lock.notify_all(); print(n, t, k, error or answer["status"], f"USD {cost:.4f}", f"total {spent():.4f}", flush=True)
    with ThreadPoolExecutor(THREADS) as ex: list(ex.map(one, [(n, t, k) for k in range(1, REPLICATES + 1) for n in CASES for t in TEXTS]))  # the two texts alternate, so a slow hour affects both
    print("calls", len(led["calls"]), "charged", round(spent(), 4), "not called", stop)


def score():
    assert read(HERE / "FREEZE.json")["frozen_before_any_call"] == fingerprint(), "changed after the freeze"; labels = read(HERE / "labels.json")["labels"]; calls = read(HERE / "llm-ledger.json")["calls"]
    with ProcessPoolExecutor(6) as ex: rows = [x for g in ex.map(functools.partial(score_case, folder=HERE / "runs"), CASES) for x in g]
    out = {"summary": summary(rows, labels, calls, read(HERE / "check.json")["wording_seen"]), "answers": rows}; write(HERE / "results.json", out); print(json.dumps(out["summary"], ensure_ascii=False, indent=1)[:15000])


if __name__ == "__main__": {"check": check, "replay": replay, "freeze": freeze, "run": run, "score": score}[sys.argv[1]]()
