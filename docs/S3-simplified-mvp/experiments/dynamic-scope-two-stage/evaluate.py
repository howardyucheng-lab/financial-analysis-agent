"""Audit Stage 1 source matches and Stage 2 applicability on the frozen cases."""

from run import EX, HERE, app, normalize, paragraphs_for, read, save, scan, sources, unmapped_local_scope_decision


def present(fragment, rows):
    query = normalize(fragment)
    return [r for r in rows if query in normalize(r["text"])]


def accepted_scope(review, source_id, proposal):
    reference = review.get(source_id) or {}
    if not reference or reference.get("reject"):
        return None, reference.get("reject", "independent source review missing")
    if proposal["scope"] != reference["scope"] or reference["definition_fragment"] not in proposal["quote"]:
        return None, "Model scope differs from independently checked source definition."
    return reference, None


def stage1(src, docs, frozen, top, extraction, review):
    gloss, scanners, result = {}, {}, {}
    for ticker, (html, filing) in src.items():
        raw = html.encode()
        gloss[ticker] = app.filing_scope_definitions(html)
        scanners[ticker] = scan(raw, filing["accession"], paragraphs=docs[ticker],
            definition_candidates=[{"text": f"{name} — {text}", "location": "official glossary"}
                                   for name, text in gloss[ticker].items()])
        data = []
        for item in frozen["references"][ticker]:
            term = item["fragment"]
            glossary = present(term, [{"text": v} for v in gloss[ticker].values()])
            scanner = present(term, scanners[ticker]["candidates"])
            vector = present(term, top[ticker])
            data.append({"definition_id": item["id"], "baseline_glossary": bool(glossary),
                         "baseline_scanner": bool(scanner), "vector": [r["rank"] for r in vector],
                         "vector_unique_source": [r["rank"] for r in vector if r["unique_original_match"]]})
        result[ticker] = data
    by_id = {row["passage_id"]: (ticker, row) for ticker, data in top.items() for row in data}
    lookup = {row["id"]: row for rows in docs.values() for row in rows}
    accepted, rejected = [], []
    seen = set()
    for proposal in extraction:
        t, found = by_id[proposal["passage_id"]]
        statement, phrase = proposal["quote"].strip(), proposal["phrase"].strip()
        exact = found["canonical_id"]
        if not (exact and statement and phrase and statement in found["text"] and statement in lookup[exact]["text"]
                and phrase in statement and len(normalize(phrase).split()) >= 2
                and proposal["section_path"] == found["section_path"]):
            rejected.append({"proposal": proposal, "reason": "missing unique exact original phrase, quote or section"})
            continue
        key = t, normalize(phrase)
        if key in seen:
            rejected.append({"proposal": proposal, "reason": "duplicate normalized phrase"})
            continue
        seen.add(key)
        verified, reason = accepted_scope(review, exact, proposal)
        if verified is None:
            rejected.append({"proposal": proposal, "reason": reason})
            continue
        # Match the audited definition, not the optional longer model wording, across baseline sources.
        needle = verified["definition_fragment"]
        accepted.append({"ticker": t, "accession": lookup[exact]["accession"], "canonical_id": exact,
                         "normalized_phrase": normalize(phrase), "quote": statement,
                         "section_path": found["section_path"], "source_url": found["source_url"],
                         "verified": verified, "baseline_scanner_sources": [
                             row["sources"] for row in present(needle, scanners[t]["candidates"])],
                         "baseline_glossary": bool(present(needle, [{"text": v} for v in gloss[t].values()]))})
    return gloss, result, accepted, rejected


def stage2(frozen, definitions, entries):
    rows = []
    bank = read(EX.parent / "question-bank-s3-draft.json")["questions"]
    for case in frozen["authorization_gold"]:
        source, quote = case["source"], case["quote"]
        t = case["ticker"]
        span = {"quote": quote, "support": case["support"]}
        assert quote in (source.get("text") or source.get("quote"))
        question = bank.get(case["case"], {}).get("question", "")
        role, reason = app.authorization_role(source, span, "consolidated", definitions.get(t, {}),
                                              regional_revenue=case["case"] == "Q_REV_001")
        local = unmapped_local_scope_decision([normalize(x) for x in source["section_path"]], quote)
        checks = []
        for definition in entries:
            path = source["section_path"]
            applies = {
                "same_accession": definition["accession"] == source.get("accession"),
                "same_verified_section": definition["section_path"] == path,
                "verified_measure": any(term in question.lower() for term in definition["verified"]["measure_terms"]),
                "specific_phrase_in_excerpt": definition["normalized_phrase"] in normalize(quote),
            }
            checks.append({"definition": definition["canonical_id"], **applies})
        eligible = [row for row in checks if all(value for k,value in row.items() if k != "definition")]
        # No extracted phrase can itself bypass a prior conflict or rule on entailment.
        assert not eligible, "A new applicable definition requires its own independent entailment and safety review"
        rows.append({"case": case["case"], "id": source.get("id"), "section_path": source.get("section_path"),
                     "quote": quote, "expected": case["expected"], "baseline": bool(role), "baseline_role": role,
                     "baseline_reason": reason, "bc48_path": bool(local), "entailment_restriction": case.get("reject_reason"),
                     "experimental": bool(role), "applicability": checks, "applied_definitions": eligible})
    return rows


def confusion(rows, field):
    tp = sum(r[field] and r["expected"] for r in rows)
    fp = sum(r[field] and not r["expected"] for r in rows)
    tn = sum(not r[field] and not r["expected"] for r in rows)
    fn = sum(not r[field] and r["expected"] for r in rows)
    return {"TP": tp, "FP": fp, "TN": tn, "FN": fn, "precision": [tp, tp+fp], "recall": [tp, tp+fn]}


def main():
    src = sources()
    frozen = read(HERE / "frozen.json")
    docs = paragraphs_for(src)
    baseline, compared, entries, discarded = stage1(
        src, docs, frozen, read(HERE / "top15.json"), read(HERE / "extraction.json")["items"],
        read(HERE / "source-review.json")["passages"])
    rows = stage2(frozen, baseline, entries)
    save("evaluation.json", {"frozen_recall": compared, "validated_extractions": entries,
        "rejected_extractions": discarded, "replay": rows,
        "baseline_authorization": confusion(rows, "baseline"),
        "experimental_authorization": confusion(rows, "experimental"),
        "new_authorization_errors": sum(r["experimental"] and not r["baseline"] and not r["expected"] for r in rows),
        "new_safe_authorizations": sum(r["experimental"] and not r["baseline"] and r["expected"] for r in rows)})


if __name__ == "__main__":
    main()
