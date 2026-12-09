"""Score the two new responses using the existing Stage 6C scorer and Guard."""
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
prior = (Path.home() / "Desktop/financial-analysis-agent/docs/S3-simplified-mvp/experiments"
         / "stage6c-expanded-model-ab")
sys.path.insert(0, str(prior))
from score import aggregate, rates, read, save, score


def main():
    inputs = read(prior / "inputs.json")["cases"]
    refs = read(prior / "source-review.json")
    baseline = read(prior / "comparison.json")["cases"]
    results = {}
    for name, paired in read(here / "pairing.json").items():
        path = here / "raw" / (name + "--sol--1.json")
        result = read(path)
        assert result["input_sha256"] == paired["input_sha256"]
        assert result["output_token_limit"] == 5200
        before = baseline[name]["sol"][0]
        usage = result.get("usage") or {}
        ip, op, cached_rate = rates["sol"]
        cached = usage.get("input_token_details", {}).get("cache_read", 0)
        cost = (ip * (usage.get("input_tokens", 0) - cached) + cached_rate * cached
                + op * usage.get("output_tokens", 0)) / 1_000_000
        row = {"expected_count": len(refs[name]["expected"]), "usage": usage, "cost_usd": cost,
               "seconds": result["seconds"], "score": score(inputs[name], result, refs[name]),
               "finish_reason": (result.get("metadata") or {}).get("finish_reason"),
               "error": result.get("error")}
        results[name] = {"before": before, "after": row, "source_review": refs[name]}
        print(name, row["finish_reason"], row["usage"], cost, row["seconds"])
        for rid, item in row["score"]["requirements"].items():
            print(rid, item["model"], item["model_citations"], item["guard_ceiling"],
                  item["guard_retained_ids"], item["reason"])
        for link in row["score"]["links"]:
            print(link["requirement_id"], link["evidence_id"], link["original"]["role"],
                  link["verbatim_and_source"], repr(link["original"]["source_quote"]))
    save(here / "comparison.json", {"cases": results, "totals": aggregate(
        [result["after"] for result in results.values()])})


if __name__ == "__main__":
    main()
