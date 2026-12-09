import json
import os
import sys
from dataclasses import fields

from financial_analysis_agent.ingestion import FinancialFact
from financial_analysis_agent.tools.screening import screen_financial_facts
from financial_analysis_agent.agent.experiments.s3_question_selection import build_s3_question_selection
from pathlib import Path

import numpy as np
from openai import APIError, OpenAI
from financial_analysis_agent.agent.evidence import deduplicate_ranked, rank_passages

root = Path.home() / "Desktop/financial-analysis-agent"
experiments = root / "docs/S3-simplified-mvp/experiments"
bank = json.loads((root / "docs/S3-simplified-mvp/question-bank-s3-draft.json").read_text(encoding="utf-8"))
saved = json.loads((experiments / "sbux-screen-selection-2026-12-01/s3_real_screening_trial_result.json").read_text(encoding="utf-8"))
missing_test = "--missing-inventory" in sys.argv
names = [f.name for f in fields(FinancialFact)]
facts = [FinancialFact(**{k: row[k] for k in names}) for row in saved["facts"]
         if not (missing_test and row["name"] == "inventory" and row["fiscal_year"] == 2025)]
screen = screen_financial_facts(facts, "SBUX", 2024, 2025)
selection = build_s3_question_selection(screen, bank)
pilot = {"Q_INV_001", "Q_REV_001", "Q_OPM_001", "Q_DEBT_001"}
selected = [row for row in selection["questions"] if row["question_id"] in pilot]
assert len(selected) == len({row["question_id"] for row in selected})
upstream = {"fact_count": len(facts), "screening_report": screen, "selection": selection,
            "eligible_pilot_questions": selected}
if missing_test:
    assert [row["question_id"] for row in selected] == ["Q_REV_001"]
    assert any(row["signal_id"] == "inventory_outgrows_revenue" and "2025:inventory" in row["missing"]
               for row in selection["unavailable_signals"])
    Path("missing-inventory-result.json").write_text(json.dumps(upstream, indent=2), encoding="utf-8")
    print("Missing-inventory check passed; revenue remains eligible.")
    sys.exit(0)
baseline = json.loads((experiments / "s3-two-question-replay-2026-12-01/two-question-result.json").read_text(encoding="utf-8"))
nb = json.loads((root / "notebooks/agent_development/57_s3_qinv_direct_evidence.ipynb").read_text(encoding="utf-8"))
os.environ["S3_DIRECT_LIVE"] = "1"
os.environ["S3_DIRECT_OUTPUT"] = os.getenv("S3_DIRECT_OUTPUT", str(Path.cwd() / "s3-live-batch-runs"))
env = {}
for i in (1, 3, 5):
    code = "".join(nb["cells"][i]["source"])
    exec(code.split("if RUN_LIVE:", 1)[0] if i == 5 else code, env)

with np.load(root / "notebooks/agent_development/sbux_2025_embeddings.npz", allow_pickle=False) as cache:
    passages = json.loads(cache["passages"].item())
    indices = [i for i, p in enumerate(passages)
               if (p["ticker"], p["accession"], p["filing_date"], p["source_url"])
               == ("SBUX", "0000829224-25-000114", "2025-11-14", env["filing_url"])]
    vectors = cache["vectors"][indices]
    passages = [passages[i] for i in indices]
    embedding_model = cache["model"].item()

assert selection["scope"] == {"ticker": "SBUX", "previous_year": 2024, "current_year": 2025}
saved_by_id = {row["question_id"]: row["answer"] for row in baseline["items"]}
client = OpenAI(timeout=60, max_retries=0)
save = env["save_json"]
save("upstream.json", upstream)
items = []
for entry in selected:
    qid = entry["question_id"]
    fields_by_question = {"Q_OPM_001": {"operating_income", "revenue"},
                          "Q_DEBT_001": {"current_long_term_debt", "noncurrent_long_term_debt"}}
    old = saved_by_id.get(qid, {
        "financial_context": {"facts": [row for row in saved["facts"] if row["name"] in fields_by_question.get(qid, set())]},
        "disclosures": [], "reviewed_explanations": {},
        "unconfirmed": ["Management explanation remains pending source review."],
    })
    item = {**entry}
    stage = "retrieval"
    try:
        question = entry["question"]
        embedding = client.embeddings.create(model=embedding_model, input=question)
        item["embedding_tokens"] = embedding.usage.total_tokens
        ranked = rank_passages(passages, vectors, embedding.data[0].embedding, top_k=len(passages))
        rows = deduplicate_ranked(ranked, top_k=15)
        save(qid + "_retrieval.json", rows)
        originals = {row["passage"]["id"]: row["passage"] for row in rows}
        notes = {row["evidence_id"]: row["limitation"] for row in old["disclosures"]}
        env["save_json"] = lambda name, value: save(qid + "_" + name, value)
        scope = {"Q_INV_001": "ending inventory balance", "Q_REV_001": "consolidated revenue",
                 "Q_OPM_001": "consolidated operating margin",
                 "Q_DEBT_001": "ending long-term debt carrying amount and current-year financing movements"}[qid]
        stage = "classification"
        reviews = env["classify"](question, "SBUX FY2025 vs FY2024 " + scope, originals, notes)
        stage = "answer"
        ids = env["selected_ids"](reviews)
        old_by_id = {p["evidence_id"]: p for p in old["disclosures"]}
        checked = {key: value for key, value in old["reviewed_explanations"].items()
                   if key in ids and originals[key]["text"] == old_by_id[key]["text"]
                   and originals[key]["source_url"] == old_by_id[key]["source_url"]}
        gaps = old["unconfirmed"]
        if old["reviewed_explanations"] and not checked:
            gaps = ["No previously reviewed consolidated explanation was selected."]
        item["answer"] = env["build_answer"](old["financial_context"], ids, originals, reviews, gaps, checked)
        assert all(p["evidence_id"] in originals for p in item["answer"]["disclosures"])
        item["status"] = "reviewed_explanation_available" if checked else "gap_retained"
    except (APIError, ValueError, KeyError) as error:
        item.update(status="error", error_stage=stage, error_type=type(error).__name__,
                    error=str(error) if not isinstance(error, APIError) else type(error).__name__)
    items.append(item)
    save("batch-result.json", {"items": items, "llm_usage": env["usage"]})
    print(qid, item["status"], flush=True)
