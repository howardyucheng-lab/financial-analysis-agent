"""BC-87: do the saved model outputs already say which year a passage is about?   python scan.py  ->  scan.json   (offline, no model call, no download)
Part 1 the second review's `period_matches`; part 2 the first review; part 3 the MD&A passages of the development filings that the current rule
excludes. The engine is only read. The nine final held-out companies are skipped by name before any file is opened."""
import json, re, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; EXP = HERE.parent; ROOT = HERE.parents[3]; sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]
HELD_OUT = {"GOOGL", "NCLH", "CASY", "CVX", "DVA", "FIX", "FSLR", "STLD", "NEE"}
norm = lambda s: re.sub(r"\s+", " ", s or "").strip(); read = lambda p: json.loads(p.read_text(encoding="utf-8")); plain = lambda t: {int(y) for y in re.findall(r"\b(20[0-4]\d)\b", t)}


def kind(text, prior, target):
    """By plain year numbers only, no phrases: names the target year / an even earlier year as well / only the prior year."""
    y = plain(text); return "names the target year" if target in y else "names an even earlier year" if any(x < prior for x in y) else "names only the prior year"


def part3(folder):
    import run_s3_mvp as e
    d = Path(folder); s, fm = read(d / "structured.json"), read(d / "fiscal-metadata.json"); t, p = fm["target"]["fiscal_year"], fm["prior"]["fiscal_year"]; html = next(x for x in d.glob("*.html") if "prior" not in x.name)
    docs = [x for x in e.paragraphs(html.read_bytes(), s["filing"]) if any("MD&A" in h or "Item 7." in h for h in (x.get("section_path") or [])[:1])]
    return html.stem, s["filing"]["accession"], t, len(docs), [{"id": x["id"][-5:], "kind": kind(x["text"], p, t), "section_path": x["section_path"], "text": norm(x["text"])} for x in docs if e.prior_only_disclosure(x["text"], fm)]


def main():
    import run_s3_mvp as e
    claims, first, asked, roles = {}, {}, Counter(), Counter(); filings = {}
    for p in sorted(EXP.glob("**/Q_*.json")):
        if any(h in p.as_posix().split("experiments/")[1] for h in HELD_OUT): continue
        r = read(p)
        fm = r.get("fiscal_metadata") if isinstance(r, dict) else None
        if not fm or fm["target"].get("status") != "verified" or fm["prior"].get("status") != "verified": continue
        t, y, c = fm["target"]["fiscal_year"], fm["prior"]["fiscal_year"], r.get("candidates") or []; at = lambda i: (c[i - 1].get("id") or "") if 0 < i <= len(c) else ""
        sol = (r.get("sol") or {}).get("parsed") or {}
        if sol.get("claims") and r.get("sol_input"): asked["inputs that state the target year in the request"] += str(t) in json.dumps(r["sol_input"]["requirement"]); asked["inputs"] += 1
        for x in sol.get("claims") or []:
            k = "|".join((at(x["index"]), p.stem, norm(x["quote"]))); d = claims.setdefault(k, {"passage": at(x["index"]), "question": p.stem, "quote": norm(x["quote"]), "kind": kind(x["quote"], y, t), "excluded_by_the_current_rule": e.prior_only_disclosure(x["quote"], fm), "period_matches": Counter(), "support": Counter(), "reason": x["reason"]}); d["period_matches"][str(x["period_matches"])] += 1; d["support"][x["support"]] += 1
        for l in ((r.get("mini") or {}).get("parsed") or {}).get("links") or []:
            if e.prior_only_disclosure(l.get("source_quote") or "", fm): roles[kind(l["source_quote"], y, t) + ": " + l["role"]] += 1; first[p.stem + "|" + norm(l["source_quote"])] = {"question": p.stem, "role": l["role"], "limitation": l.get("limitation"), "quote": norm(l["source_quote"])}
    for p in sorted(EXP.glob("**/structured.json")):
        h = [x for x in p.parent.glob("*.html") if "prior" not in x.name]
        if h and h[0].stem not in HELD_OUT and (p.parent / "fiscal-metadata.json").is_file() and "target" in read(p.parent / "fiscal-metadata.json"): filings.setdefault((h[0].stem, read(p)["filing"]["accession"]), str(p.parent))
    with ProcessPoolExecutor(6) as ex: found = list(ex.map(part3, filings.values()))
    out = [c for c in claims.values() if c["excluded_by_the_current_rule"]]; labels = read(HERE / "labels.json") if (HERE / "labels.json").is_file() else {}
    result = {"second_review": {"asked": dict(asked), "distinct_claims": len(claims), "excluded_by_the_current_rule": out, "of_these_period_matches_true_at_least_once": sum(c["period_matches"]["True"] > 0 for c in out), "of_these_also_direct_or_partial": sum(c["period_matches"]["True"] > 0 and (c["support"]["direct"] + c["support"]["partial"]) > 0 for c in out), "kept_by_the_rule_but_period_matches_false": [c for c in claims.values() if not c["excluded_by_the_current_rule"] and c["period_matches"]["False"]]},
              "first_review": {"fields_of_a_link": ["requirement_id", "evidence_index", "source_basis", "role", "source_quote", "limitation"], "roles_given_to_excluded_quotes": dict(roles), "quotes": list(first.values())},
              "filings": [{"ticker": a, "accession": b, "target_year": t, "mdna_passages": n, "excluded": len(x), "by_kind": dict(Counter(i["kind"] for i in x))} for a, b, t, n, x in found],
              "excluded_passages_total": dict(Counter(i["kind"] for *_, x in found for i in x)), "excluded_passages_without_an_even_earlier_year": [{"filing": f"{a} {t}", **i, "label": labels.get(f"{a} {t} {i['id']}")} for a, b, t, n, x in found for i in x if i["kind"] != "names an even earlier year"]}
    result["labels_of_these"] = {k: dict(Counter((i["label"] or "not labelled") for i in result["excluded_passages_without_an_even_earlier_year"] if i["kind"] == k)) for k in ("names only the prior year", "names the target year")}
    (HERE / "scan.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"); return result


if __name__ == "__main__":
    r = main(); print(json.dumps({k: v for k, v in r["second_review"].items() if not isinstance(v, list)})); print(r["first_review"]["roles_given_to_excluded_quotes"], r["excluded_passages_total"], r["labels_of_these"])
