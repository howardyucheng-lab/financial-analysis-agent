"""Reproduce A/B/C using the same frozen original evaluator outputs."""
import json
from pathlib import Path

from ablation import load_old_functions, replay

ROOT = Path.home() / "Desktop/financial-analysis-agent"
EX = ROOT / "docs/S3-simplified-mvp/experiments"
CASES = EX / "stage6c-claim-evaluator-integration"
OLD = EX / "s3-stage6c-integration/final/stage6c_final.py"


def run():
    old = load_old_functions(OLD)
    results = {}
    for name in ("walmart_working_capital", "starbucks_cash_flow", "starbucks_policy", "fictional_direct"):
        original = json.loads((CASES / (name + ".json")).read_text(encoding="utf8"))
        payload, source = original["full_input"], dict(original["source"])
        reqs = payload["required_evidence"]
        evaluations = original["A"]["raw_evaluation"]
        source.setdefault("locator", "synthetic fixture" if original["fictional"] else "saved passage")
        expected = {"ticker": source.get("ticker"), "accession": source.get("accession")}
        if original["fictional"]:
            source["accession"] = "demo"
            expected["accession"] = "demo"
        sources = {source["id"]: source}
        result = replay(reqs, evaluations, sources, expected, old)
        result.update({"fictional": original["fictional"], "input": payload, "source": source,
                       "original_evaluator": original["A"], "new_model_calls": 0})
        results[name] = result
        print(name, [(arm, result[arm]["requirements"][1]["llm_evaluation"]["status"],
                      result[arm]["requirements"][1]["llm_evaluation"]["evidence_ids"],
                      result[arm]["fully_answered"]) for arm in ("A", "B", "C")])
    Path(__file__).with_name("A_B_C_comparison.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf8")


if __name__ == "__main__":
    run()
