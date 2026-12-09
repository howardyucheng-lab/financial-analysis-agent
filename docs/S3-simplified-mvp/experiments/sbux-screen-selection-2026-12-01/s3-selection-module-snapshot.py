"""S3 selection experiment: combines notebook-tested functions; not production."""

from copy import deepcopy

from financial_analysis_agent.tools.metrics import calculate_interest_coverage


def select_direct_questions(screened_signals, question_bank):
    # TODO: collect direct questions and merge the signal IDs for shared questions.
    selected = {}

    for signal in screened_signals:
        if signal["status"] != "triggered":
            continue

        signal_name = signal["name"]

        if signal_name not in question_bank["signals"]:
            raise ValueError(f"Unknown signal: {signal_name}")

        signal_config = question_bank["signals"][signal_name]

        for question_id in signal_config["direct_questions"]:
            if question_id not in question_bank["questions"]:
                raise ValueError(f"Unknown question: {question_id}")

            if question_id not in selected:
                question = question_bank["questions"][question_id]["question"]

                selected[question_id] = {
                    "question_id": question_id,
                    "question": question,
                    "signal_ids": [],
                }

            if signal_name not in selected[question_id]["signal_ids"]:
                selected[question_id]["signal_ids"].append(signal_name)

    return list(selected.values())


def collect_unavailable_signals(screened_signals):
    # TODO:
    # 1. Find signals with status "unavailable".
    
    # 2. Keep each signal's name and missing data.
    # 3. Return the results as a list.
    unavailable_signals = []
    for signal in screened_signals:
        if signal["status"] == "unavailable":
            unavailable_signals.append({
                "signal_id": signal["name"],
                "missing": signal["missing"]
            })
    return unavailable_signals


def select_divergence_questions(signal):
    if signal["name"] != "revenue_profit_divergence":
        raise ValueError("Unexpected signal name.")

    if signal["status"] != "triggered":
        raise ValueError("The signal must be triggered.")

    previous_year = signal["previous_year"]
    current_year = signal["current_year"]

    def get_value(year, name):
        matches = [
            source
            for source in signal["sources"]
            if source["fiscal_year"] == year and source["name"] == name
        ]

        if len(matches) != 1:
            raise ValueError(f"Expected one source for {year}: {name}")

        return matches[0]["value"]

    previous_operating = get_value(previous_year, "operating_income")
    current_operating = get_value(current_year, "operating_income")

    previous_net = get_value(previous_year, "net_income")
    current_net = get_value(current_year, "net_income")

    question_ids = ["Q_REV_001"]

    if current_operating < previous_operating:
        question_ids.append("Q_OPI_001")

    if current_net < previous_net:
        question_ids.append("Q_NET_001")

    return question_ids


def build_low_coverage_observation(signal):
    if signal["name"] != "low_interest_coverage":
        raise ValueError("Unexpected signal name.")

    if signal["status"] != "triggered":
        raise ValueError("The signal must be triggered.")

    current_year = signal["current_year"]

    def get_source(name):
        matches = [
            source
            for source in signal["sources"]
            if source["fiscal_year"] == current_year and source["name"] == name
        ]

        if len(matches) != 1:
            raise ValueError(f"Expected one source for {current_year}: {name}")

        return matches[0]

    operating_source = get_source("operating_income")
    interest_source = get_source("interest_expense")

    operating_income = operating_source["value"]
    interest_expense = interest_source["value"]

    ratio = calculate_interest_coverage(operating_income, interest_expense)

    if ratio is None:
        raise ValueError("Interest coverage cannot be calculated.")

    return {
        "signal_id": signal["name"],
        "fiscal_year": current_year,
        "operating_income": operating_income,
        "interest_expense": interest_expense,
        "interest_coverage_ratio": ratio,
        "sources": [
            operating_source.copy(),
            interest_source.copy(),
        ],
    }


def build_special_signal_handoff(signal):
    signal_name = signal["name"]

    if signal_name == "revenue_profit_divergence":
        question_ids = select_divergence_questions(signal)

        return {
            "question_ids": question_ids,
            "financial_observations": [],
        }

    if signal_name == "low_interest_coverage":
        observation = build_low_coverage_observation(signal)

        return {
            "question_ids": [],
            "financial_observations": [observation],
        }

    raise ValueError(f"Unsupported signal: {signal_name}")


def build_s3_question_selection(screening_report, question_bank):
    """Experimental selection for one screening report; no model or retrieval."""
    ticker = screening_report["ticker"]
    previous_year = screening_report["previous_year"]
    current_year = screening_report["current_year"]
    if not ticker or previous_year >= current_year:
        raise ValueError("Invalid screening scope")
    signals = screening_report["signals"]
    names = [signal["name"] for signal in signals]
    if len(names) != len(set(names)):
        raise ValueError("Duplicate signal names")

    # Work on a copy: special-signal decisions are local to this screening run.
    run_bank = deepcopy(question_bank)
    observations = []
    for signal in signals:
        if signal["status"] not in {"triggered", "not_triggered", "unavailable"}:
            raise ValueError("Unknown signal status")
        for year_key, expected in (("previous_year", previous_year), ("current_year", current_year)):
            if year_key in signal and signal[year_key] != expected:
                raise ValueError("Signal period does not match screening scope")
        for source in signal.get("sources", []):
            if source.get("ticker") != ticker or source.get("fiscal_year") not in (previous_year, current_year):
                raise ValueError("Source does not match screening scope")
        if signal["status"] != "triggered":
            continue
        signal_id = signal["name"]
        mapping = run_bank["signals"].get(signal_id)
        if mapping is None:
            raise ValueError(f"Unknown signal: {signal_id}")
        if mapping.get("review_status") != "mapping_confirmed_pending_implementation":
            raise ValueError(f"Signal mapping is not confirmed: {signal_id}")
        if signal_id in {"revenue_profit_divergence", "low_interest_coverage"}:
            handoff = build_special_signal_handoff(signal)
            mapping["direct_questions"] = handoff["question_ids"]
            observations.extend(handoff["financial_observations"])
        elif mapping.get("implementation_status") in {"selection_rule_pending", "financial_observation_pending"}:
            raise ValueError(f"Signal mapping requires implementation: {signal_id}")

    return {
        "scope": {"ticker": ticker, "previous_year": previous_year, "current_year": current_year},
        "questions": select_direct_questions(signals, run_bank),
        "financial_observations": observations,
        "unavailable_signals": deepcopy(collect_unavailable_signals(signals)),
    }
