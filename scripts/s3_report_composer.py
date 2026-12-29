"""Compose a deterministic investigation report from saved S3 records."""

import argparse
import json
import os
import re
from decimal import Decimal, InvalidOperation
from pathlib import Path


def read(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def named_model(record):
    """What reports call the first model if it was not Mini (S3_LUNA=on): {} or {"model_label": "LUNA"}."""
    return {"model_label": "LUNA"} if record.get("first_model") == "gpt-6-luna" else {}


def stage_label(stage, entry):
    return entry.get("model_label") or stage.upper() if stage == "mini" else stage.upper()


def observations(record):
    candidates = record.get("candidates") or []
    by_id = {entry.get("id"): entry for entry in candidates}
    results = []
    for phase, field, index_key, quote_key in (
        ("mini", "links", "evidence_index", "source_quote"), ("sol", "claims", "index", "quote"),
    ):
        parsed = (record.get(phase) or {}).get("parsed") or {}
        for item in parsed.get(field) or []:
            index = item.get(index_key)
            candidate = candidates[index - 1] if type(index) is int and 0 < index <= len(candidates) else {}
            excerpt = item.get(quote_key)
            results.append({
                "stage": phase, **(named_model(record) if phase == "mini" else {}), "id": candidate.get("id"), "source_url": candidate.get("source_url"),
                "section_path": candidate.get("section_path") or [], "quote": excerpt,
                "model_item": item, "assessment": (parsed.get("passages") or {}).get(f"p{index}", {}),
                "verbatim_in_candidate": bool(excerpt and excerpt in candidate.get("text", "")),
            })
    results.extend({**row, "stage": "scope_rejection"} for row in record.get("scope_authorization") or []
                   if row.get("role") is None)
    for identity in record.get("prior_period_excluded_evidence") or []:
        source = by_id.get(identity, {})
        results.append({"id": identity, "stage": "period_rejection", "reason": "prior_period_only",
                        "source_url": source.get("source_url"), "quote": source.get("text"),
                        "section_path": source.get("section_path") or []})
    for identity, source in (record.get("candidate_evidence_pending_review") or {}).items():
        for span in source.get("spans") or []:
            results.append({"id": identity, "stage": "pending_review", "reason": "pending_human_review",
                "source_url": source.get("source_url"), "quote": span.get("quote"),
                "section_path": by_id.get(identity, {}).get("section_path") or []})
    return results


METRICS = (
    ("operating cash flow", "營業現金流"), ("operating margin", "營業利益率"),
    ("operating income", "營業利益"), ("net margin", "淨利率"), ("net income", "淨利"),
    ("interest expense", "利息費用"), ("inventory", "期末存貨餘額"),
    ("long-term debt", "長期債務"), ("revenue", "營收"),
    ("current assets", "流動資產"), ("current liabilities", "流動負債"),
)
STATUS_LABELS = {
    "Answered": "已回答", "Partially Answered": "部分回答",
    "Pending Financial Scope Verification": "財務範圍待確認",
    "Insufficient Evidence": "證據不足", "Partial Reconciliation": "勾稽未完成",
    "Undetermined": "查核狀態未確認",
}
SCOPE_REASONS = {"unconfirmed_financial_scope", "different_financial_scope"}
SUPPORT = {"direct": "直接支持", "partial": "部分支持", "context": "背景",
           "none": "無支持", "unsupported": "無支持"}


def support_role(item):
    model = item.get("model_item") or {}
    return model.get("role") or model.get("support")


def evidence_cards(record, reviews):
    """Group one passage, keeping distinct spans and stage associations."""
    candidates = record.get("candidates") or []
    by_id = {row.get("id"): row for row in candidates if row.get("id")}
    cards = {}
    all_reviews = [*reviews, *({**row, "stage": "scope_authorization"}
                              for row in record.get("scope_authorization") or [] if row.get("role"))]
    for item in all_reviews:
        stage, role = item["stage"], support_role(item)
        if stage in {"mini", "sol"} and role not in {"direct", "partial", "context", "none", "unsupported"}:
            continue
        identity = item.get("id")
        key = identity or ("unresolved", stage, item.get("quote"))
        candidate = by_id.get(identity, {})
        if key not in cards:
            cards[key] = {"id": identity, "source_url": item.get("source_url") or candidate.get("source_url"),
                          "section_path": item.get("section_path") or candidate.get("section_path") or [],
                          "spans": [], "records": []}
        cards[key]["records"].append(item)
        excerpt = item.get("quote")
        if excerpt and excerpt not in cards[key]["spans"]:
            cards[key]["spans"].append(excerpt)
    for card in cards.values():
        rows = card["records"]
        if any(r["stage"] in {"scope_rejection", "period_rejection", "pending_review"} for r in rows):
            card["state"] = "Pending Review"
        elif any(r["stage"] == "scope_authorization" for r in rows):
            card["state"] = "Authorized"
        elif any(support_role(r) in {"direct", "partial"} and
                 ((r.get("model_item") or {}).get("source_basis") not in {"inventory_policy", "operating_cash_flow_movement"}
                  or (r.get("model_item") or {}).get("source_basis") == "operating_cash_flow_movement"
                  and "operating cash flow" in (record.get("retrieval_query") or "").lower())
                 for r in rows):
            card["state"] = "Pending Review"
        else:
            card["state"] = "Context Only"
    if not cards:
        assessments = ((record.get("mini") or {}).get("parsed") or {}).get("passages") or {}
        for index, candidate in enumerate(candidates, 1):
            assessment = assessments.get(f"p{index}") or {}
            if assessment.get("relevance") != "context" or not candidate.get("text"):
                continue
            identity = candidate.get("id")
            cards[identity] = {
                "id": identity, "source_url": candidate.get("source_url"),
                "section_path": candidate.get("section_path") or [], "spans": [candidate["text"]],
                "records": [{"stage": "mini", **named_model(record), "quote": candidate["text"], "assessment": assessment,
                             "model_item": {"role": "context"}, "verbatim_in_candidate": True}],
                "state": "Context Only",
            }
            break
    return list(cards.values())


def display_status(question):
    requirements = [(r.get("llm_evaluation") or {}).get("status") for r in question["requirements"]]
    explanation = next(((r.get("llm_evaluation") or {}).get("status") for r in question["requirements"]
                        if r.get("requirement_id") == "R2"), None)
    if any(v.get("status") == "partial" and v.get("residual_usd") is not None
           for v in question["structured_reconciliation"].values()):
        return "Partial Reconciliation"
    if question["limitations_follow_up"]["execution_error"] and not requirements:
        return "Undetermined"
    if requirements and all(r == "supported" for r in requirements):
        return "Answered"
    if explanation == "partial" or question["authorized_explanations"]:
        return "Partially Answered"
    if any(r["stage"] == "scope_rejection" and r.get("reason") == "unconfirmed_financial_scope"
           for r in question["review_observations"]):
        return "Pending Financial Scope Verification"
    return "Insufficient Evidence"


def compose_question(qid, record, selection):
    registry = record.get("registry") or {}
    eligible = (record.get("final_input") or {}).get("evidence", record.get("evidence")) or []
    sources = {row["id"]: row for row in eligible if row.get("id") and row.get("source_url")}
    scope = record.get("scope_authorization") or []
    denied = {r.get("id") for r in scope if r.get("role") is None}
    denied.difference_update(r.get("id") for r in scope if r.get("role") is not None)
    denied.update(record.get("prior_period_excluded_evidence") or [])
    denied.update((record.get("candidate_evidence_pending_review") or {}).keys())
    authorized, withheld = [], []
    for claim in record.get("claims") or []:
        ids = claim.get("evidence_ids") or []
        if claim.get("claim") and ids and all(eid in sources and eid not in denied for eid in ids):
            authorized.append({"claim": claim, "sources": [sources[eid] for eid in ids]})
        else:
            withheld.append(claim)
    gaps = record.get("information_gaps")
    question = selection.get("question") or record.get("question") or (record.get("mini_input") or {}).get("question") or qid
    reviews = observations(record)
    cards = evidence_cards(record, reviews)
    result = {
        "question_id": qid, "question": question,
        "signal_ids": selection.get("signal_ids") or [], "execution_status": record.get("status"),
        "target_scope": record.get("target_financial_scope"),
        "metric_label": next((label for name, label in METRICS if name in question.lower()), "本題財務指標"),
        "retrieved_count": len(record.get("candidates") or []),
        "requirements": registry.get("requirements") or [],
        "verified_findings": record.get("financial_metrics") or [],
        "authorized_explanations": authorized,
        "structured_reconciliation": {key: record[key] for key in ("debt_reconciliation", "reconciliation")
                                      if record.get(key) is not None},
        "review_observations": reviews, "evidence_cards": cards, **named_model(record),
        "model_review": {phase: {k: parsed[k] for k in ("requirement_evaluations", "status", "reason") if k in parsed}
                         for phase in ("mini", "sol")
                         if (parsed := (record.get(phase) or {}).get("parsed"))},
        "limitations_follow_up": {
            "information_gaps": gaps if gaps is not None else registry.get("unconfirmed") or [],
            "open_questions": record.get("open_questions") or [],
            "execution_error": record.get("error") or record.get("evaluation_error"),
            "untraceable_saved_claims": withheld,
        },
    }
    result["display_status"] = display_status(result)
    result["evidence_status"] = next((state for state in ("Authorized", "Pending Review", "Context Only")
                                     if any(card["state"] == state for card in cards)),
                                    "Evidence Not Found" if record.get("candidates") is not None
                                    and record.get("status") == "completed" else None)
    objective_evidence = not record.get("mini") and any(
        req.get("requirement_id") == "R2" and (req.get("llm_evaluation") or {}).get("status") == "supported"
        and (req.get("llm_evaluation") or {}).get("evidence_ids") for req in result["requirements"]
    )
    if authorized or objective_evidence:
        result["evidence_status"] = "Authorized"
    return result


def compose_run(folder):
    filing = read(folder / "structured.json").get("filing") or {}
    selection = {(q.get("question_id") if isinstance(q, dict) else q): q if isinstance(q, dict) else {}
                 for q in read(folder / "selection.json").get("questions") or []}
    files = {file.stem: file for file in sorted(folder.glob("Q_*.json"))}
    order = dict.fromkeys([qid for qid in selection if qid] + list(files))
    questions = [compose_question(qid, read(files[qid]) if qid in files else
                 {"status": "unavailable", "error": "No saved question result."}, selection.get(qid, {}))
                 for qid in order]
    return {"composer_version": 2, "ticker": read(folder / "settings.json").get("ticker") or filing.get("ticker"),
            "filing": filing, "fiscal_metadata": read(folder / "fiscal-metadata.json"), "questions": questions}


def link(url, label="原表"):
    return f"[{label}]({url})" if url else f"{label}（來源未保存）"


def formatted(value, unit):
    """Change presentation units only; preserve the original JSON values."""
    try:
        amount = Decimal(str(value))
        if not amount.is_finite():
            raise InvalidOperation
        if unit == "USD":
            return f"{amount / Decimal(1000000):,.2f}", "USD million"
        if unit in {"%", "percentage points", "pp", "bps"}:
            return f"{amount:,.2f}", unit
    except InvalidOperation:
        pass
    return str(value) if value is not None else "缺值", unit or "未記錄"


def cell(value):
    return " ".join(str(value).split()).replace("|", r"\|")


def period_text(value, fiscal):
    years = {x["period_end"]: x.get("fiscal_year") for x in fiscal.values()
             if isinstance(x, dict) and x.get("period_end")}
    if isinstance(value, list):
        return " → ".join(period_text(x, fiscal) for x in value)
    return f"FY{years[value]}（{value}）" if value in years and years[value] else value or "期間未記錄"


def scope_text(q):
    scope = q["target_scope"]
    return "合併財務範圍" if scope == "consolidated" else scope or "本題要求的財務範圍"


def reject_text(code, q, fiscal, section):
    metric, scope = q["metric_label"], scope_text(q)
    periods = " 相對 ".join(f"FY{fiscal[key]['fiscal_year']}" for key in ("target", "prior")
                       if (fiscal.get(key) or {}).get("fiscal_year")) or "查核期間"
    messages = {
        "unconfirmed_financial_scope": (
            f"系統無法確認該摘錄所描述的{metric}變動原因是否適用於{scope}。",
            f"核對摘錄前後文及原表，確認管理階層是否解釋 {periods} 的{metric}變動，以及說明是否涵蓋{scope}。"),
        "different_financial_scope": (
            f"此摘錄的財務範圍與本題要求不同。保存來源章節為{section}。",
            f"查看該章節的公司或部門定義，並確認是否有同期間、符合{scope}的{metric}說明。"),
        "prior_period_only": ("摘錄僅說明較早年度。", f"找出涵蓋{periods}的{metric}說明。"),
        "conflicting_ocf_direction": ("候選摘錄所述的現金流變動方向互相衝突。", "依原表核對各摘錄的方向及範圍。"),
        "pending_human_review": ("現有查核對應尚待人工確認。", f"核對{metric}的來源、財務範圍及期間。"),
    }
    return messages.get(code, ("此摘錄未獲授權。", f"回查原文，核對{metric}的科目、期間及財務範圍。"))


def model_basis(item):
    return (item.get("model_item") or {}).get("source_basis")


def candidate_lines(q, fiscal, record_url):
    cards = [c for c in q["evidence_cards"] if c["state"] == "Pending Review"]
    contexts = [c for c in q["evidence_cards"] if c["state"] == "Context Only"]
    shown = cards + contexts[:1]
    if not shown and q["evidence_status"] != "Evidence Not Found":
        return [], False
    if not shown and not q["retrieved_count"]:
        return [], False
    lines = ["", "### 候選證據與人工覆核 · Candidate Evidence & Review", ""]
    scope_followup = False
    for card in shown:
        section = " → ".join(card["section_path"]) or "章節未記錄"
        label = "待覆核" if card["state"] == "Pending Review" else "背景線索"
        lines += [f"#### {label} · {link(card['source_url'], card['id'] or '候選')}", "", section, ""]
        rows = card["records"]
        for index, excerpt in enumerate(card["spans"], 1):
            associated = [r for r in rows if r.get("quote") == excerpt]
            confirmed = any(r.get("verbatim_in_candidate") or r["stage"].startswith("scope_") for r in associated)
            lines += [f"**摘錄 {index}**" + ("" if confirmed else "（尚未逐字確認）"), "",
                      *("> " + part for part in excerpt.splitlines()), ""]
        statements = {}
        restrictions = {}
        for item in rows:
            stage = item["stage"]
            excerpt = item.get("quote")
            ordinal = f"（摘錄 {card['spans'].index(excerpt) + 1}）" if excerpt in card["spans"] else ""
            if stage in {"mini", "sol"}:
                role = SUPPORT.get(support_role(item), support_role(item) or "未記錄")
                statements.setdefault(f"{stage_label(stage, item)}：{role}{ordinal}", None)
            if code := item.get("reason"):
                restrictions.setdefault(code, []).append(ordinal)
            if stage == "scope_authorization":
                statements.setdefault(f"Python 授權：{SUPPORT.get(item.get('role'), item.get('role'))}{ordinal}", None)
        if statements:
            lines.append("- 判定 · " + "、".join(statements))
        for code, references in restrictions.items():
            message, followup = reject_text(code, q, fiscal, section)
            spans = "、".join(dict.fromkeys(ref for ref in references if ref))
            decision = "保留待審" if code == "pending_human_review" else "拒絕"
            lines += [f"- Python 授權結果 · {decision}（{code}）{spans} · {message}", f"- 人工覆核 · {followup}"]
            scope_followup |= code in SCOPE_REASONS
        if not restrictions and card["state"] == "Pending Review":
            lines.extend(["- 目前未保存此提名的正式授權結果。",
                          f"- 人工覆核 · 確認摘錄是否支持同期間、同口徑的{q['metric_label']}變動。"])
        if not restrictions and card["state"] == "Context Only":
            bases = {model_basis(r) for r in rows}
            if "inventory_policy" in bases:
                lines.append("- 此摘錄說明存貨政策或準備，仍須找出直接連結兩期期末存貨餘額變動的原文。")
            elif "operating_cash_flow_movement" in bases:
                lines.append("- 此摘錄說明現金流量表變動，需另核對本題財務科目的同口徑變動原因。")
            else:
                lines.append("- 此摘錄可供定位相關章節，本次保存結果未認定它能解釋所問變動。")
        lines.append("")
    if q["retrieved_count"]:
        tail = f"檢索 {q['retrieved_count']} 筆，正文列出 {len(shown)} 筆候選。"
        lines.append(tail + (" " + link(record_url, "查看完整候選") if record_url else ""))
    return lines, scope_followup


def technical_lines(q):
    lines = [f"- 執行狀態 · {q['execution_status'] or '未記錄'}"]
    for req in q["requirements"]:
        ev = req.get("llm_evaluation") or {}
        lines.append(f"- {req.get('requirement_id', '?')} · {ev.get('status', '未記錄')} · {ev.get('reason') or ''}")
    for phase, review in q["model_review"].items():
        for ev in review.get("requirement_evaluations") or []:
            lines.append(f"- {stage_label(phase, q)} {ev.get('requirement_id', '?')} · {ev.get('status', '?')} · {ev.get('reason', '')}")
        if review.get("reason"):
            lines.append(f"- {stage_label(phase, q)} 覆核 · {review.get('status', '?')} · {review['reason']}")
    details = []
    for number, card in enumerate(q["evidence_cards"], 1):
        for item in card["records"]:
            if model := item.get("model_item"):
                assessor = item.get("assessment") or {}
                details.append("| " + " | ".join(cell(x) for x in (
                    f"候選 {number}", stage_label(item["stage"], item), assessor.get("relevance") or "—",
                    support_role(item) or "—",
                    "；".join(dict.fromkeys(r for r in (model.get("reason"), assessor.get("reason"),
                                                        model.get("limitation"), assessor.get("limitation")) if r))
                )) + " |")
    if details:
        lines += ["", "| 候選紀錄 | 階段 | 相關性 | 支持角色 | 理由與限制 |", "| --- | --- | --- | --- | --- |", *details]
    return lines


def question_lines(q, fiscal=None, record_url=None):
    fiscal = fiscal or {}
    status = q["display_status"]
    summaries = {
        "Answered": "本題的保存查核需求均已獲支持。",
        "Partially Answered": "已核對部分需求，其他查核缺口仍列在下方。",
        "Pending Financial Scope Verification": "已找到可供覆核的候選，財務範圍尚未確認，原因暫未納入正式結論。",
        "Insufficient Evidence": "目前可採用的證據不足以回答本題全部需求。",
        "Partial Reconciliation": "已核對部分勾稽項目，仍有差額待釐清。",
        "Undetermined": "保存結果不足以確認本題的證據狀態。",
    }
    lines = [f"## {q['question_id']} · {q['question']}", "", "### 查核摘要 · Investigation Summary", "",
             f"**查核狀態：{STATUS_LABELS[status]}（{status}）**", "", summaries[status]]
    if q["evidence_status"] == "Evidence Not Found":
        lines.append("本次保存的檢索候選未找到可呈現的提名。")
    if q["verified_findings"]:
        lines += ["", "### 已驗證財務事實 · Verified Findings", "",
                  "| 項目 | 財務期間 | 數值 | 單位 | 來源 |", "| --- | --- | ---: | --- | --- |"]
        for metric in q["verified_findings"]:
            value, unit = formatted(metric.get("value"), metric.get("unit"))
            refs = " ".join(link(url) for url in metric.get("source_urls") or []) or "來源未保存"
            values = (metric.get("label", "財務指標"), period_text(metric.get("period"), fiscal), value, unit, refs)
            lines.append("| " + " | ".join(cell(v) for v in values) + " |")
    if q["authorized_explanations"]:
        lines += ["", "### 已授權解釋 · Authorized Explanations", ""]
        for entry in q["authorized_explanations"]:
            lines.append(f"- {entry['claim']['claim']} · " + " ".join(
                link(s.get("source_url"), s["id"]) for s in entry["sources"]))
    if q["structured_reconciliation"]:
        lines += ["", "### 結構化勾稽 · Structured Reconciliation", ""]
        for item in q["structured_reconciliation"].values():
            for key, label in (("residual_usd", "未解釋差額"), ("issuance_usd", "發行"),
                               ("repayment_usd", "償還"), ("sum_usd", "核對合計")):
                if item.get(key) is not None:
                    value, unit = formatted(item[key], "USD")
                    lines.append(f"- {label} · {unit} {value}")
            for row in item.get("evidence") or item.get("rows") or []:
                if row.get("text"):
                    label = row["text"].partition(":")[0] if "issuance_usd" in item else row["text"]
                    lines.append(f"- {label} · {link(row.get('source_url'))}")
                else:
                    value, unit = formatted(row.get("value"), row.get("unit"))
                    lines.append(f"- {row.get('label', '原表科目')} · {value} {unit} · {link(row.get('source_url'))}")
    evidence, scope_followup = candidate_lines(q, fiscal, record_url)
    lines.extend(evidence)
    followups = {}
    limit = q["limitations_follow_up"]
    for gap in limit["information_gaps"]:
        gap = gap if isinstance(gap, dict) else {"reason": gap}
        requirement = gap.get("requirement_id")
        reason = gap.get("reason") or ""
        if requirement == "R2" and scope_followup and "financial scope" in reason.casefold():
            continue
        if requirement == "R3" and q["display_status"] == "Partial Reconciliation":
            message = "逐項核對債務帳面調整及融資活動，追查上方未解釋差額。"
        elif gap.get("category") == "data_unavailable":
            message = f"補查同一申報及相同財務期間的{q['metric_label']}原表項目與數值。"
        elif gap.get("status") == "partial":
            message = f"查閱同期間的管理階層說明，釐清已呈現證據尚未支持的{q['metric_label']}變動部分。"
        elif requirement == "R2":
            message = f"補查同期間、同口徑的原始披露，確認{q['metric_label']}變動的主要因素。"
        else:
            message = reason or gap.get("description") or "查核缺口原因未記錄。"
        followups.setdefault(message, None)
    for text in limit["open_questions"]:
        followups.setdefault(text, None)
    if limit["execution_error"]:
        followups[f"執行限制 · {limit['execution_error']}"] = None
    if limit["untraceable_saved_claims"]:
        followups[f"{len(limit['untraceable_saved_claims'])} 筆保存主張缺少可核對的授權來源，請回查。"] = None
    if followups:
        lines += ["", "### 缺口與後續查核 · Limitations & Follow-up", "", *("- " + t for t in followups)]
    lines += ["", "### 技術判定紀錄 · Technical Details", "", *technical_lines(q), ""]
    return lines


def markdown(report, source=None, output=None):
    lines = [f"# S3 查核報告 · {report['ticker'] or '公司未記錄'}", ""]
    if filing := report["filing"]:
        lines.append(f"- 申報 {filing.get('accession', '未記錄')} · {link(filing.get('source_url'), '原始申報')}")
    if fiscal := report["fiscal_metadata"]:
        lines.append("- 比較期 " + " → ".join(f"FY{fiscal[k].get('fiscal_year')} ({fiscal[k].get('period_end')})"
                                             for k in ("prior", "target") if fiscal.get(k)))
    lines.append("")
    if not report["questions"]:
        lines.append("沒有可用的保存查核題。")
    for question in report["questions"]:
        record_url = None
        if source is not None and output is not None:
            original = source / (question["question_id"] + ".json")
            if original.is_file():
                record_url = Path(os.path.relpath(original.resolve(), output.resolve())).as_posix()
        lines.extend(question_lines(question, report["fiscal_metadata"], record_url))
    return "\n".join(lines).rstrip() + "\n"


def write_report(source, output):
    report = compose_run(source)
    output.mkdir(parents=True, exist_ok=False)
    (output / "investigation-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (output / "investigation-report.md").write_text(markdown(report, source, output), encoding="utf-8")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not args.source.is_dir():
        parser.error("--source must be a saved S3 result directory")
    write_report(args.source, args.output)
