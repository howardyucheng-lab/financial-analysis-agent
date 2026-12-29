"""Render S3 structured outputs to one Markdown report."""
import json
from pathlib import Path
from datetime import datetime, timezone

def read(path):
    return json.loads(path.read_text(encoding="utf8"))

SCOPE_REVIEW_REASONS={
    "different_financial_scope":"The source scope differs from the investigation target.",
    "unconfirmed_financial_scope":"The source scope could not be confirmed for the investigation target.",
    "conflicting_ocf_direction":"The evidence contains conflicting operating cash flow directions.",
    "accounting_basis_mismatch":"The source uses a different net income basis from the question.",
    "unconfirmed_accounting_basis":"The source's net income basis could not be confirmed for the question.",
    "financial_metric_mismatch":"The source explains a different financial metric from the question.",
    "unconfirmed_financial_metric":"The financial metric the source explains could not be confirmed for the question.",
    "ambiguous_financial_metric":"The lead-in names several financial metrics and the source does not say which one it explains.",
    "semantic_review_unconfirmed":"Semantic review did not confirm that the source explains the question's metric and basis.",
}

def append_unapproved_scope_evidence(lines,record):
    """Show rejected spans for review without changing authorization or answers."""
    denied=[r for r in record.get("scope_authorization",[]) if r.get("role") is None]
    if not denied:
        return
    lines.append("- **Not authorized — candidates for human review:** These excerpts must not be treated as supported findings.")
    seen=set()
    for row in denied:
        eid=row.get("id") or "(unknown evidence ID)"
        excerpt=row.get("quote") or ""
        reason=row.get("reason") or "unspecified"
        key=(eid,excerpt,reason,row.get("source_url"),tuple(row.get("section_path") or []))
        if key in seen:
            continue
        seen.add(key)
        source=row.get("source_url") or ""
        ref=f"[{eid}]({source})" if source else f"{eid} (source unavailable)"
        path=" → ".join(str(x) for x in (row.get("section_path") or [])) or "unavailable"
        candidates=[x for x in record.get("candidates",[]) if x.get("id")==eid]
        passage=candidates[0].get("text","") if len(candidates)==1 else ""
        lines.append(f"  - {ref} | Section: {path}")
        lines.append(f"    - Rejection: {reason} — {SCOPE_REVIEW_REASONS.get(reason,'Further review is required.')}")
        lines.append(f"    - Unapproved excerpt: {excerpt or '(unavailable)'}")
        for key in ("financial_metric_check","accounting_basis_check"):
            if (row.get(key) or {}).get("review_item"):
                lines.append(f"    - Human review: {row[key]['review_item']}")
        if passage and passage!=excerpt:
            lines.append(f"    - Retrieved passage: {passage}")
        elif not passage:
            lines.append("    - Full retrieved passage: unavailable or ambiguous in the saved candidates.")

def generate(folder):
    settings=read(folder/"settings.json")
    filing=read(folder/"structured.json")["filing"]
    meta=read(folder/"fiscal-metadata.json")
    selection=read(folder/"selection.json")
    screen=read(folder/"screening.json") if (folder/"screening.json").exists() else None
    lines=[f"# Financial analysis — {settings['ticker']}", "", 
           f"- Filing: [{filing['accession']}]({filing['source_url']})",
           f"- Filing date: {filing['filing_date']}",
           f"- Periods: {meta['prior']['period_end']} (FY {meta['prior']['fiscal_year']}, {meta['prior']['status']}) → {meta['target']['period_end']} (FY {meta['target']['fiscal_year']}, {meta['target']['status']})",
           "- This is a human-review aid. Figures and interpretations require analyst review.", ""]
    if screen:
        s=screen["screening"]
        lines+=["## Financial signals","",
                "Signal screening uses Company Facts selected from the same filing and exact period ends, matched to original consolidated iXBRL facts.", ""]
        if any(f["name"]=="net_income" and f["concept"]=="NetIncomeLoss" for f in screen.get("selected_facts",[])):
            lines+=["NetIncomeLoss represents income attributable to the parent. The cash flow reconciliation may start with consolidated ProfitLoss including noncontrolling interests; the two are presented separately.", ""]
        for x in s["signals"]:
            lines.append(f"- **{x['name']}** — {x['status']}")
            if x.get("values"): lines.append(f"  Calculation details: {x['values']}")
            if x.get("rule"): lines.append(f"  Screening rule: {x['rule']}")
            if x.get("reason"):lines.append(f"  {x['reason']}")
            if x.get("missing"):lines.append(f"  Missing: {x['missing']}")
            if x["status"]=="triggered":
                for source in x.get("sources",[]):
                    lines.append(f"  - {source['name']}: {source['value']} {source['unit']} | {source['period_end']} | [Company Facts]({source['source_url']})")
        lines+=[""]
        for issue in screen.get("missing",[]):
            lines.append(f"- **Data diagnostic — data_unavailable**: {issue.get('name')} | FY {issue.get('fiscal_year')} | {issue.get('concept')} | {issue.get('reason')}")
        for issue in screen.get("original_mismatches",[]):
            lines.append(f"- **Data diagnostic — {issue.get('category','data_unavailable')}**: {issue.get('name')} | {issue.get('period_end')} | {issue.get('reason','Candidate review required')}")
            for row in issue.get("source_rows",[]):
                lines.append(f"  - Original statement label: {row.get('label') or '(unavailable)'} | [source]({row.get('source_url','')})")
        review_path=folder/"pending_concept_mappings.json"
        if review_path.exists():
            for item in read(review_path):
                if (item.get("status")=="pending_approval" and
                        item.get("ticker")==settings["ticker"] and
                        item.get("accession")==filing["accession"]):
                    lines.append(f"- **Concept pending human approval**: {item['metric']} | {item['period_end']} | {item['original_concept']} → {item['candidate_concept']} | [original statement]({item['anchor']})")
        lines.append("")
    else:
        lines+=["Fixed-question mode.", ""]
    lines+=["## Investigation questions",""]
    qmap={q["question_id"]:q for q in selection.get("questions",[]) if isinstance(q,dict)}
    files=sorted(folder.glob("Q_*.json"))
    if not files:
        lines+=["No investigation questions were selected.",""]
    total_input=total_output=0
    total_cost=0.0
    for f in files:
        d=read(f);q=qmap.get(f.stem,{})
        lines += [f"### {f.stem} — {q.get('question',d.get('question',f.stem))}","",
                  f"- Execution: {d.get('status','unknown')}",
                  f"- Triggered by: {', '.join(q.get('signal_ids',[])) or 'fixed mode'}"]
        if d.get("error"):lines.append(f"- Error: {d['error']}")
        if d.get("evaluation_error"):lines.append(f"- Evaluation failure: {d['evaluation_error']}")
        append_unapproved_scope_evidence(lines,d)
        if d.get("candidate_evidence_pending_review"):
            lines.append("- Candidate passages require analyst review; they are not confirmed as answering this question.")
            for eid, candidate in d["candidate_evidence_pending_review"].items():
                lines.append(f"  - [{eid}]({candidate['source_url']})")
                for span in candidate["spans"]:
                    lines.append(f"    - Excerpt: {span['quote']} | Limitation: {span.get('limitation','')}")
        for m in d.get("financial_metrics",[]):
            links=" ".join(f"[source]({u})" for u in m.get("source_urls",[]))
            lines.append(f"- {m['label']}: {m['value']} {m['unit']} | {m['period']} | {links}")
        for item in d.get("registry",{}).get("requirements",[]):
            ev=item["llm_evaluation"]
            lines.append(f"- {item['requirement_id']}: **{ev['status']}** — {ev['reason']}")
        for claim in d.get("claims",[]):
            lines.append(f"- Finding: {claim['claim']}")
            for eid in claim["evidence_ids"]:
                s=next((x for x in d.get("evidence",[]) if x["id"]==eid),None)
                if s:
                    lines.append(f"  - [{eid}]({s.get('source_url','')}) — {s.get('text','')}")
                    for span in s.get("authorized_scope",[]):
                        lines.append(f"    - Support: {span.get('support')}; limitation: {span.get('limitation','')}")
        bridge=d.get("debt_reconciliation")
        if bridge:
            lines.append(f"- Debt reconciliation: issuance USD {bridge['issuance_usd']}; repayments USD {bridge['repayment_usd']}; preliminary residual USD {bridge['residual_usd']}.")
            for source in bridge["evidence"]:
                lines.append(f"  - [Financing disclosure]({source['source_url']}) | {source['text']}")
        for gap in d.get("information_gaps",[]):
            lines.append(f"- **Unconfirmed ({gap.get('category','unclassified')})**: {gap.get('reason',gap)}")
        for stage in ("mini","sol","final"):
            usage=d.get(stage,{}).get("usage",{})
            if not usage:continue
            i,o=usage.get("input_tokens",0),usage.get("output_tokens",0)
            detail=usage.get("input_token_details",{})
            cached=detail.get("cache_read",0);write=detail.get("cache_creation",0)
            ip,op,cp,wp=(2,10,.1,2.5) if stage=="sol" else (.1,.5,.01,.125) if d.get("first_model")=="gpt-6-luna" else (.75,4.5,.075,.75)
            total_input+=i;total_output+=o
            total_cost+=((i-cached-write)*ip+cached*cp+write*wp+o*op)/1e6
        lines.append("")
    run=read(folder/"run.json") if (folder/"run.json").exists() else {}
    emb=run.get("filing_embeddings",{}).get("tokens",0)
    for f in files:
        emb+=read(f).get("query_embedding",{}).get("tokens",0)
    total_cost+=emb*.02/1e6
    lines += ["## Execution and limits","",
              f"- Estimated API cost: USD {total_cost:.6f}. Model input/output: {total_input}/{total_output} tokens; embedding: {emb} tokens. Estimate uses configured standard rates, not billing data.",
              "- Unavailable facts and unsupported question interfaces remain visible as gaps.",
              "- Passage relevance and citation identity do not independently prove semantic support.",
              "- SEC fiscal metadata and filing links are recorded in fiscal-metadata.json.", ""]
    (folder/"report.md").write_text("\n".join(lines),encoding="utf8")
