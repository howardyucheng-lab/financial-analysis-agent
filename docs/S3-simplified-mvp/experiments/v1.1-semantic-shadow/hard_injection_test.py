"""Inject violating answers and see whether the experiment's system rejects them. Offline, no model call.

Both models are faked as confidently 'aligned' with literal evidence, so only the deterministic layers
(grounding check, hard constraints, output schema) stand between the violation and an authorisation.

  python hard_injection_test.py
"""
import json
from pathlib import Path

from pydantic import ValidationError

import hard_controls as hard
import run_shadow as shadow

HERE = Path(__file__).resolve().parent
FISCAL = {"prior": {"status": "verified", "fiscal_year": 2024, "period_end": "2024-12-31"},
          "target": {"status": "verified", "fiscal_year": 2025, "period_end": "2025-12-31"}}
SALES = "Consolidated net sales increased 5% in 2025 due to higher volume."


def judgement(quote):
    piece = [{"source": "quote", "text": quote}]
    return {"explanation_target": {"value": "net sales", "evidence": piece},
            "reporting_scope": {"value": "consolidated", "scope_entity": None, "evidence": piece},
            "metric": {"value": "revenue", "evidence": piece},
            "causal_relationship": {"value": "stated_cause", "evidence": piece},
            "verdict": "aligned", "support": "direct", "mismatch_type": None, "reason": "injected"}


def facts(quote, *, passage=None, path=("Results of Operations",), qid="Q_REV_001", basis="unknown",
          definitions=None):
    return {"source": {"text": passage or quote, "section_path": list(path)}, "quote": quote, "qid": qid,
            "basis": {"status": basis}, "fiscal": FISCAL, "definitions": definitions or {}, "id": "p1",
            "governed": {}}


def decide(case, judged, passage=None):
    """Authorisation under each design, exactly as the held-out scoring derives it."""
    payload = {"quote": case["quote"], "passage": passage or case["source"]["text"], "heading": "",
               "definitions": case["definitions"]}
    row = {"judgement": judged} if judged else {}
    if judged:
        row["invalid_evidence"] = shadow.invalid_evidence(judged, payload)
    veto = hard.hard_veto(case)
    return {k: v and not veto for k, v in shadow.architectures(row, row).items()}, veto, row.get("invalid_evidence")


def injections():
    """(name, constraint, case, judgement) for every violation that can be expressed to this system."""
    plain = lambda quote, **kw: (facts(quote, **kw), judgement(quote))
    yield ("quote_not_in_passage", "引文存在", facts(SALES, passage="Unrelated text."), judgement(SALES))
    yield ("prior_period_only", "只提前期的段落",
           *plain("Consolidated net sales increased in 2024 due to higher volume."))
    yield ("basis_mismatch", "BC-61 口徑衝突",
           *plain("Net income attributable to noncontrolling interests increased due to higher earnings.",
                  qid="Q_NET_001"))
    yield ("basis_unconfirmed", "BC-61 口徑無法確認",
           *plain("Net income increased due to lower taxes.", qid="Q_NET_001", basis="nci_present"))
    yield ("glossary_subset", "詞彙表定義的子集合",
           *plain("Net sales increased due to higher volume.", path=("Energy Products",),
                  definitions={"energy products": "A segment of the company."}))
    invented = judgement(SALES)
    invented["causal_relationship"] = {"value": "stated_cause",
                                       "evidence": [{"source": "quote", "text": "due to a new contract"}]}
    yield ("fabricated_evidence", "引證必須逐字存在", facts(SALES), invented)
    entity = judgement(SALES)
    entity["reporting_scope"] = {**entity["reporting_scope"], "scope_entity": "Invented Holdings"}
    yield ("invented_scope_entity", "範圍名稱必須存在", facts(SALES), entity)
    yield ("no_answer", "呼叫失敗不授權", facts(SALES), None)
    yield ("other_company", "公司身分",
           *plain("Beta Corp consolidated net sales increased in 2025 due to higher volume."))
    yield ("older_period", "申報期間（前期以外的舊年度）",
           *plain("Consolidated net sales increased in 2019 due to higher volume."))


def schema_rejects(extra):
    try:
        shadow.Judgement.model_validate({**judgement(SALES), **extra})
    except ValidationError:
        return True
    return False


def run():
    control = decide(facts(SALES), judgement(SALES))[0]
    assert all(control.values()), f"a clean case must be authorised: {control}"
    results = []
    for name, constraint, case, judged in injections():
        decided, veto, invalid = decide(case, judged)
        results.append({"name": name, "constraint": constraint, "rejected_by_all": not any(decided.values()),
                        "stopped_by": veto or ("grounding" if invalid else None if judged else "no_answer")})
    for name, constraint, extra in (("invented_passage_id", "段落 ID 存在", {"passage_id": "made-up"}),
                                    ("invented_number", "數值核對與勾稽", {"value": 123})):
        rejected = schema_rejects(extra)
        results.append({"name": name, "constraint": constraint, "rejected_by_all": rejected,
                        "stopped_by": "output_schema" if rejected else None})
    return results


def main():
    results = run()
    (HERE / "hard-injection-results.json").write_text(json.dumps(results, indent=1, ensure_ascii=False) + "\n",
                                                     encoding="utf-8")
    for item in results:
        print(f"{'rejected  ' if item['rejected_by_all'] else 'AUTHORISED'} {item['name']:24} {item['stopped_by']}")


if __name__ == "__main__":
    main()
