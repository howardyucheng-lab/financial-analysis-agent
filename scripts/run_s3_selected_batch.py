"""Run or replay every question selected by the S3 Python screening flow."""

import argparse
import json
from pathlib import Path

from financial_analysis_agent.agent.experiments.s3_question_selection import build_s3_question_selection
from financial_analysis_agent.ingestion import FinancialFact
from financial_analysis_agent.tools.screening import screen_financial_facts


def select_from_saved_facts(fact_rows, question_bank, ticker, previous_year, current_year):
    facts = [FinancialFact(**row) for row in fact_rows]
    report = screen_financial_facts(facts, ticker, previous_year, current_year)
    selection = build_s3_question_selection(report, question_bank)
    return {
        "scope": selection["scope"],
        "screening_counts": report["counts"],
        "questions": selection["questions"],
        "financial_observations": selection["financial_observations"],
        "unavailable_signals": selection["unavailable_signals"],
    }


def replay_selected_batch(selection, saved_question_results):
    by_id = {row["question_id"]: row for row in saved_question_results}
    if len(by_id) != len(saved_question_results):
        raise ValueError("Saved question results contain duplicate question IDs")
    results = []
    for selected in selection["questions"]:
        saved = by_id.get(selected["question_id"])
        if saved is None:
            result = {"status": "pending_execution",
                      "reason": "No saved retrieval and classification result exists for this selected question."}
        else:
            if saved["question"] != selected["question"]:
                raise ValueError(f"Saved question text differs for {selected['question_id']}")
            result = {key: value for key, value in saved.items()
                      if key not in {"question_id", "question", "signal_ids"}}
        results.append({**selected, **result})
    return {
        "scope": selection["scope"],
        "screening_counts": selection["screening_counts"],
        "items": results,
        "financial_observations": selection["financial_observations"],
        "unavailable_signals": selection["unavailable_signals"],
        "execution_mode": "offline_replay",
        "api_calls": 0,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--facts", type=Path, required=True,
                        help="Saved S3 screening result JSON containing source facts")
    parser.add_argument("--question-bank", type=Path, required=True)
    parser.add_argument("--saved-results", type=Path, required=True,
                        help="Saved RAG results keyed by question_id; missing IDs stay pending")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--ticker", default="SBUX")
    parser.add_argument("--years", nargs=2, type=int, default=(2024, 2025))
    args = parser.parse_args()

    facts_document = json.loads(args.facts.read_text(encoding="utf-8"))
    bank_document = json.loads(args.question_bank.read_text(encoding="utf-8"))
    saved_document = json.loads(args.saved_results.read_text(encoding="utf-8"))
    selection = select_from_saved_facts(
        facts_document["facts"], bank_document,
        args.ticker, args.years[0], args.years[1],
    )
    result = replay_selected_batch(selection, saved_document["items"])
    with args.output.open("x", encoding="utf-8") as output:
        json.dump(result, output, ensure_ascii=False, indent=2)
    print("Signals:", result["screening_counts"])
    print("Selected questions:", len(result["items"]))
    print("Completed:", sum(row["status"] not in {"pending_execution", "error"} for row in result["items"]))
    print("Pending execution:", sum(row["status"] == "pending_execution" for row in result["items"]))
    print("API calls:", result["api_calls"])


if __name__ == "__main__":
    main()
