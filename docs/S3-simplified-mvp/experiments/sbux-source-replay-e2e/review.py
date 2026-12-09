"""Provisional source judgments and claim-by-claim audit of the single saved run."""

from bs4 import BeautifulSoup

from run_sbux import HERE, OUTPUT, app, read, save

# Mark only evidenced positives. Rank annotations below separately review the entire Top 15.
POSITIVE = {
    "Q_REV_001": {"p0279": ("Direct", "Consolidated net revenue change and its three component movements."),
                  "p0280": ("Partial", "Explains the consolidated company-operated component."),
                  "p0281": ("Partial", "Explains the licensed-store component and offsets."),
                  "p0282": ("Partial", "Explains the other revenue component."),
                  "p0295": ("Partial", "North America contribution only, consistent with company store drivers."),
                  "p0266": ("Partial", "Regional store growth and offsets only, not a consolidated explanation.")},
    "Q_OPM_001": {"p0273": ("Direct", "Consolidated margin change, causes and approximate basis-point effects."),
                  **{f"p{i:04d}": ("Partial", "Consolidated operating components linked by the p0290 margin summary.")
                     for i in range(283, 290)}},
    "Q_OPI_001": {"p0273": ("Partial", "Consolidated operating income amounts, with causes scoped to operating margin."),
                  **{f"p{i:04d}": ("Partial", "A reported operating expense or operating component and its cause.")
                     for i in (285, 287, 288, 289)}},
    "Q_OCF_001": {"p0327": ("Direct", "Consolidated operating cash flow year-over-year causes and offsets.")},
    "Q_INT_001": {"p0292": ("Direct", "FY2025 interest expense change, hedging benefit and refinancing offset.")},
    "Q_DEBT_001": {"f-348": ("Partial", "One of two required financing rows, issuance proceeds."),
                   "f-351": ("Partial", "One of two required financing rows, repayments.")},
    "Q_NPM_001": {}, "Q_NET_001": {}, "Q_INV_001": {},
}
CONTEXT = {
    "Q_REV_001": {2, 3, 4, 8},
    "Q_OPM_001": {1, 2, 4, 5, 6, 7, 11, 12, 13},
    "Q_OPI_001": {1, 2, 3, 4, 5, 6, 11, 13, 14},
    "Q_OCF_001": {1, 3, 4, 6, 12, 15},
    "Q_INT_001": {7, 8, 10, 15},
    "Q_DEBT_001": {3, 5, 6, 7, 8, 13, 14, 15},
    "Q_NPM_001": {1, 4, 6, 7, 8, 10, 11, 12, 14, 15},
    "Q_NET_001": {1, 2, 7, 8, 9, 12},
    "Q_INV_001": {1, 3, 5, 12},
}


def measure(items, labels):
    positive = [x for x in items if x["label"] in labels]
    hits = sorted(x["rank"] for x in positive if x["rank"] is not None)
    return {"recall": [len(hits), len(positive)] if positive else None,
            "precision": [len(hits), 15], "hit_rate": [int(bool(hits)), 1] if positive else None,
            "reciprocal_rank": (1/hits[0] if hits else 0) if positive else None}


def main():
    company = read(OUTPUT / "structured.json")
    html = (OUTPUT / "SBUX.html").read_text(encoding="utf-8-sig")
    soup = BeautifulSoup(html, "html.parser")
    docs = {x["id"].split("-")[-1]: x for x in app.paragraphs(html, company["filing"])}
    archive = {}
    comparisons = []
    for qid, positives in POSITIVE.items():
        d = read(OUTPUT / f"{qid}.json")
        rows, seen = [], set()
        for candidate, rank in zip(d["candidates"], d["top15_scores"], strict=True):
            key = candidate["id"].split("-")[-1]
            assert docs[key]["text"] == candidate["text"]
            seen.add(key)
            label, reason = positives.get(key, ("Context", "Adjacent financial scope, period, policy or measure without the requested cause.")
                if rank["rank"] in CONTEXT[qid] else ("Irrelevant", "No evidence of the requested measure's cause; unrelated disclosure or header."))
            rows.append({**rank, "label": label, "reason": reason, "text": candidate["text"],
                         "source_url": candidate["source_url"], "indexed": True})
        for key, (label, reason) in positives.items():
            if key in seen:
                continue
            if key.startswith("f-"):
                tag = soup.find(id=key)
                row = tag.find_parent("tr")
                text = app.structured.normalized(row)
                url = company["filing"]["source_url"] + "#" + key
                indexed = False
            else:
                text, url = docs[key]["text"], docs[key]["source_url"]
                indexed = True
            rows.append({"id": key, "rank": None, "indexed": indexed, "label": label, "reason": reason,
                         "text": text, "source_url": url})
        for link in d["mini"]["parsed"]["links"]:
            if link["role"] in {"direct", "partial", "context"}:
                row = rows[link["evidence_index"]-1]
                comparisons.append({"question": qid, "id": row["id"], "model": link["role"], "reference": row["label"],
                                    "matches": link["role"] == row["label"].lower()})
        archive[qid] = {"sources": rows, "strict": measure(rows, {"Direct"}),
                        "inclusive": measure(rows, {"Direct", "Partial"})}
    save(HERE / "retrieval-provisional.json", {"status": "provisional_source_review", "questions": archive,
         "mini_link_comparison": comparisons})
    # Independently reviewed claims. See report for financial and semantic distinctions.
    claims = {"Q_OPM_001": ["Reported 710 bp and four approximate drivers agree with p0273."],
              "Q_OPI_001": ["Rounded two-period operating income agrees with p0273 and original f-90/f-91.",
                           "Causes are expressly limited to margin contraction, supported by p0273."]}
    records = []
    for qid, reasons in claims.items():
        d = read(OUTPUT / f"{qid}.json")
        by_id = {row["id"]: row for row in d["evidence"]}
        for claim, reason in zip(d["claims"], reasons, strict=True):
            citations = [by_id[eid] for eid in claim["evidence_ids"]]
            records.append({"question": qid, "supported": True, "review_reason": reason, "claim": claim,
                            "verified_citations": citations})
    save(HERE / "claim-review.json", {"claims": records, "count": len(records),
         "citations": sum(len(x["verified_citations"]) for x in records), "unsupported_claims": 0})


if __name__ == "__main__":
    main()
