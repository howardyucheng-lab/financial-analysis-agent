"""Offline same-filing scorecard against the historical sequential SBUX E2E."""

from collections import Counter

from run_graph_e2e import HERE, EX, OUTPUT, read, save

BASELINE = EX / "sbux-source-replay-e2e"


def summary(metrics):
    result = {}
    for k in ("recall", "precision", "hit_rate"):
        items = [row[k] for row in metrics if row[k] is not None]
        numerator, denominator = (sum(row[i] for row in items) for i in (0, 1))
        result[k] = {"micro": [numerator, denominator],
                     "macro_sum": sum(n / d for n, d in items), "macro_count": len(items)}
    rr = [row["reciprocal_rank"] for row in metrics if row["reciprocal_rank"] is not None]
    result["mrr"] = {"sum": sum(rr), "count": len(rr)}
    return result


def retrieval(annotations, ranking, accepted):
    known = {identity for identity, row in annotations.items() if row["label"] in accepted}
    hits = [row["rank"] for row in ranking if row["id"] in known]
    return {"recall": [len(hits), len(known)] if known else None, "precision": [len(hits), len(ranking)],
            "hit_rate": [int(bool(hits)), 1] if known else None,
            "reciprocal_rank": (1 / min(hits) if hits else 0) if known else None}


def main():
    before = read(BASELINE / "audit.json")
    after = read(HERE / "audit.json")
    graph = read(OUTPUT / "workflow-trace.json")
    historical = read(BASELINE / "retrieval-provisional.json")
    match = {
        "validated_facts": before["facts"] == after["facts"],
        "signals": before["signals"] == after["signals"],
        "selection": list(before["questions"]) == list(after["questions"]),
        "selection_payload": read(BASELINE / "live-01/selection.json") == read(OUTPUT / "selection.json"),
        "screening_payload": read(BASELINE / "live-01/screening.json") == read(OUTPUT / "screening.json"),
    }
    assert all(match.values()), match
    company = graph["company_nodes"]
    assert company.count("document_index_preparation") == 1
    assert company.count("question_subgraph") == company.count("result_collection") == len(after["questions"])
    assert company[-1] == "report_composer" and (OUTPUT / "composer/investigation-report.md").is_file()
    assert list(after["questions"]) == [row["question_id"] for row in graph["questions"]]
    comparisons, labels, by_question = {}, [], {}
    for item in graph["questions"]:
        qid, nodes = item["question_id"], item["nodes"]
        record = read(OUTPUT / f"{qid}.json")
        earlier = before["questions"][qid]
        assert nodes[0] == "r1" and nodes[-1] == "question_result"
        assert ("mini" in nodes) == ("mini" in record)
        assert ("sol" in nodes) == ("sol" in record)
        assert ("final_answer" in nodes) == ("final" in record)
        if qid in {"Q_CA_001", "Q_CL_001"}:
            assert not {"mini", "sol", "final_answer"} & set(nodes)
        comparisons[qid] = {
            "financial_metrics_match": earlier["metrics"] == after["questions"][qid]["metrics"],
            "rank_ids_match": [r["id"] for r in earlier["ranked_source"]] == [r["id"] for r in record["top15_scores"]],
            "old_route": earlier["routing"], "new_route": record.get("routing"), "nodes": nodes,
            "before_requirements": {x["requirement_id"]: x["llm_evaluation"]["status"]
                                    for x in earlier["registry"]["requirements"]},
            "after_requirements": {x["requirement_id"]: x["llm_evaluation"]["status"]
                                   for x in record["registry"]["requirements"]},
            "before_scope": earlier["scope"], "after_scope": record.get("scope_authorization", []),
            "before_claims": len(earlier["claims"]), "after_claims": len(record["claims"]),
        }
        if qid not in historical["questions"]:
            continue
        gold = {x["id"]: x for x in historical["questions"][qid]["sources"]}
        ranking = record["top15_scores"]
        unjudged = [row["id"] for row in ranking if row["id"] not in gold]
        by_question[qid] = {"strict": retrieval(gold, ranking, {"Direct"}),
                            "inclusive": retrieval(gold, ranking, {"Direct", "Partial"}),
                            "unjudged": unjudged,
                            "ranked_source_review": [{**row, "reference": gold.get(row["id"])} for row in ranking]}
        for link in record["mini"]["parsed"]["links"]:
            if link["role"] not in {"direct", "partial", "context"}:
                continue
            row = ranking[link["evidence_index"] - 1]
            label = gold.get(row["id"], {}).get("label")
            labels.append({"question": qid, "id": row["id"], "actual_role": link["role"], "reference": label,
                           "matches": link["role"] == label.lower() if label else None})
    assert all(item["financial_metrics_match"] for item in comparisons.values())
    usage = read(HERE / "execution.json")["ledger_calls"]
    paths = Counter(row["stage"].rsplit("/", 1)[-1] for row in usage)
    filing_calls = [r for r in usage if r["stage"].endswith("/filing/embedding")]
    assert len(filing_calls) == read(OUTPUT / "run.json")["filing_embeddings"]["calls"]
    assert all(paths[k] == sum(k in x["nodes"] for x in graph["questions"]) for k in ("mini", "sol"))
    assert paths["final"] == sum("final_answer" in x["nodes"] for x in graph["questions"])
    save(HERE / "comparison.json", {
        "matches": match, "questions": comparisons, "retrieval_provisional": by_question,
        "retrieval_summary": {k: summary([question[k] for question in by_question.values()])
                              for k in ("strict", "inclusive")},
        "mini_link_review": labels, "fresh_model_calls": dict(paths), "filing_embedding_batches": len(filing_calls),
    })


if __name__ == "__main__":
    main()
