"""Run the S3 batch from an upstream selection. The CLI replays saved evidence."""
import argparse
import json
from pathlib import Path


def run_selected_batch(selection, run_question, only=()):
    questions = {}
    for row in selection["questions"]:
        qid = row["question_id"]
        item = questions.setdefault(qid, {"question_id": qid, "question": row["question"],
                                          "signal_ids": []})
        if item["question"] != row["question"] or not row["signal_ids"]:
            raise ValueError(f"Invalid upstream mapping: {qid}")
        for signal in row["signal_ids"]:
            if signal not in item["signal_ids"]:
                item["signal_ids"].append(signal)
    results = []
    for qid, item in questions.items():
        if only and qid not in only:
            continue
        try:
            result = run_question(item)
        except (ValueError, KeyError) as error:
            result = {"status": "error", "error_stage": "replay",
                      "error_type": type(error).__name__, "error": str(error)}
        results.append({**result, **item})
    return {"scope": selection["scope"], "items": results,
            "unavailable_signals": selection["unavailable_signals"],
            "financial_observations": selection["financial_observations"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("selection", type=Path)
    parser.add_argument("saved_batch", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--only", nargs="+", default=())
    args = parser.parse_args()
    selection = json.loads(args.selection.read_text(encoding="utf-8"))["s3_selection"]
    saved = json.loads(args.saved_batch.read_text(encoding="utf-8"))
    if selection["scope"] != {"ticker": "SBUX", "previous_year": 2024, "current_year": 2025}:
        raise ValueError("Saved evidence is scoped to SBUX FY2024–FY2025")
    by_id = {row["question_id"]: row for row in saved["items"]}
    def replay(item):
        qid = item["question_id"]
        record = by_id[qid]
        prompt_path = args.saved_batch.parent / f"{qid}_01_relevance_input.json"
        prompt = json.loads(prompt_path.read_text(encoding="utf-8"))
        if prompt["payload"]["question"] != item["question"]:
            raise ValueError("Upstream question differs from the saved experiment")
        return {k: v for k, v in record.items() if k != "embedding_tokens"}
    result = run_selected_batch(selection, replay, args.only)
    with args.output.open("x", encoding="utf-8") as output:
        json.dump({"mode": "offline_replay", "api_calls": 0, **result}, output, indent=2)
    print([(row["question_id"], row["signal_ids"], row["status"]) for row in result["items"]])


if __name__ == "__main__":
    main()
