"""Offline R2 analytical table companion. The saved Dense list is immutable."""

import copy
import json
import re
import sys
import time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from zipfile import ZipFile

import numpy as np
from bs4 import BeautifulSoup

HERE = Path(__file__).resolve().parent
EX = HERE.parent
sys.path.insert(0, str(EX / "final-retrieval-ablation"))
from ablation import (CAT, CAT_ZIP, PEP, ROOT, aggregate, app, cells, evaluation, hash_bytes,
                      index_tables, read, save)
from s3_scope import normalize

GOLD = EX / "final-retrieval-ablation/ground-truth.frozen.json"
QB = EX.parent / "question-bank-s3-draft.json"
SBUX_ZIP = EX / "s3-stage6b-cross-company/source-cache.zip"
SBUX_CACHE = ROOT / "notebooks/agent_development/sbux_2025_embeddings.npz"
SB_SEMANTIC = EX / "s3-semantic-ablation-ocf/result.json"
SB_FULL = EX / "bc33-current-ranking/full-ranking.json"
SB_MIXED = EX / "bc33-current-ranking/result.json"

MEASURES = {
    "revenue": re.compile(r"\b(?:net sales|revenue)\b", re.I),
    "operating_income": re.compile(r"\boperating (?:income|profit)\b", re.I),
    "net_income": re.compile(r"\bnet (?:income|earnings)\b", re.I),
    "operating_cash_flow": re.compile(r"\b(?:operating cash flows?|cash (?:flow|provided) from operating)\b", re.I),
}
DRIVERS = re.compile(r"\b(?:pricing|volume|foreign exchange|acquisitions|divestitures|components|drivers|contributions)\b", re.I)


def archive_html(path, filename):
    with ZipFile(path) as archive:
        return archive.read(filename).decode("utf-8-sig")


def table_candidates(tables, soup, docs, question, fiscal):
    """Use the inquiry and documented table meaning, with an empty result allowed."""
    match = [name for name, pattern in MEASURES.items() if pattern.search(question["question"])]
    if len(match) != 1 or not re.search(r"explain|drivers|reasons|factors", question["question"], re.I):
        return [], {}
    target = match[0]
    winner, considered = [], {}
    for table in tables:
        title = table["section_path"][-1]
        if not MEASURES[target].search(title) or not DRIVERS.search(" ".join(table["columns"])):
            considered[table["id"]] = "analysis table measure or driver columns do not answer this inquiry"
            continue
        if str(fiscal["target"]["fiscal_year"]) not in table["reporting_year_headers"]:
            considered[table["id"]] = "target FY is not stated in the original table header"
            continue
        destination = next((normalize(h) for h in table["section_path"] if "review" in h.casefold()), "")
        pointer = next((p for p in docs if destination and destination in normalize(p["text"])
                        and MEASURES[target].search(p["text"]) and re.search(r"\bsee\b", p["text"], re.I)
                        and any("consolidated" in h.casefold() for h in p["section_path"])
                        and p["id"] != table["id"]), None)
        totals = [row for row in table["rows"] if row["label"].casefold() == "total"]
        if not pointer or len(totals) != 1:
            considered[table["id"]] = "no unique total with a consolidated source cross-reference"
            continue
        total, = totals
        ordinal = int(table["id"].rsplit("-", 1)[-1])
        original = soup.find_all("table")[ordinal - 1]
        assert hash_bytes(str(original).encode()) == table["source_html_sha256"]
        original_rows = [cells(r) for r in original.find_all("tr") if r.find_parent("table") is original]
        row_index, original_total = next((i, r) for i, r in enumerate(original_rows, 1)
                                         if 0 in r and r[0][1].casefold() == total["label"].casefold())
        header_index, header = next((i, r) for i, r in enumerate(original_rows, 1)
                                    if sum(value in table["columns"] or any(
                                        label.endswith(value) for label in table["columns"])
                                           for _, value in r.values()) == len(table["columns"]))
        quote = " ".join(total["original_cells"])
        assert quote in table["source_text"]
        columns = [{"column": offset + 1, "header": value, "value": original_total[offset][1]}
                   for offset, (_, value) in header.items() if offset > 0]
        assert [c["value"] for c in columns] == total["values"]
        winner.append({**table, "retrieval_text": table["text"], "text": table["source_text"],
                       "original_excerpt": quote, "table_number": ordinal, "row_number": row_index,
                       "header_row": header_index, "columns_with_coordinates": columns,
                       "scope_candidate": "total linked by consolidated MD&A cross-reference; requires normal authorization",
                       "scope_source": pointer, "measure": target,
                       "periods": {"target": fiscal["target"], "prior": fiscal["prior"]}})
        considered[table["id"]] = "selected analytical table with scope reference and literal row"
        if len(winner) == 2:
            break
    return winner, considered


def mini_payload(question, candidates, requirement):
    return {"question": question["question"], "required_evidence": [requirement], "passages": [
        {"index": i, "section": doc.get("section", ""), "text": doc["text"],
         "section_path": doc.get("section_path", [])} for i, doc in enumerate(candidates, 1)
    ]}


def compatibility(record, candidate, index, source, definitions, fiscal):
    """Test shape and downstream gates with one explicitly simulated Mini proposal."""
    original = copy.deepcopy(record["mini"]["parsed"])
    injected = copy.deepcopy(original)
    injected["passages"][f"p{index}"] = {
        "relevance": "highly_relevant", "reason": "Synthetic table nomination for the offline contract probe.",
        "limitation": "No model output. Original table total only.",
    }
    req, = [x for x in injected["requirement_evaluations"] if x["requirement_id"] == "R2"]
    req["evidence_indices"].append(index)
    link = {"requirement_id": "R2", "evidence_index": index, "source_basis": "net_sales", "role": "direct",
            "source_quote": candidate["original_excerpt"], "limitation": "Original table total only."}
    injected["links"].append(link)
    verified = app.schema(len(source)).model_validate(injected).model_dump()
    assert verified == injected
    links = app.cause_links({**req, "passages": verified["passages"]}, verified["links"], len(source))
    allowed = next(l for l in links if l["index"] == index)
    _, exact = app.router.objective(req["status"], [allowed], source)
    _, wrong = app.router.objective(req["status"], [{**allowed, "quote": candidate["retrieval_text"]}], source)
    assert exact and not wrong
    flags = app.router.flags(record["mini_input"]["required_evidence"][0]["description"], req, verified["links"])
    role, reason = app.authorization_role(candidate, allowed, "consolidated", definitions, regional_revenue=True)
    return {"synthetic_mini_proposal": True, "synthetic_schema_probe": injected,
            "official_mini_schema_accepts": True, "official_router_flags": flags,
            "literal_quote_passes": bool(exact), "serialization_as_quote_passes": bool(wrong),
            "prior_period_only": app.prior_only_disclosure(allowed["quote"], fiscal),
            "authorization_role": role, "authorization_reason": reason}


def replay_pep(question_id, question, record, company, candidates, model_output):
    """Recompute one existing question with saved or synthetic data at the Mini boundary."""
    args = SimpleNamespace(current=record["fiscal_metadata"]["target"]["period_end"],
                           prior=record["fiscal_metadata"]["prior"]["period_end"],
                           fiscal_metadata=record["fiscal_metadata"])
    out, phases = {}, []
    def local_invoke(model, effort, cap, schema, prompt, payload, details):
        phase = "final" if schema is app.EvidenceAnswer else "sol" if model == app.SOL else "mini"
        phases.append(phase)
        if phase == "mini":
            return copy.deepcopy(model_output)
        if phase == "sol" and "sol" in record:
            return copy.deepcopy(record["sol"]["parsed"])
        if phase == "final":
            return {"claims": [], "open_questions": []}
        raise AssertionError("Unexpected stage; no live dispatch is permitted.")
    with (
        patch.object(app, "embed", lambda *a, **k: np.zeros((1, 1))),
        patch.object(app, "rank_passages", lambda *a, **k: [{"passage": p} for p in candidates]),
        patch.object(app, "deduplicate_ranked", lambda ranked, **k: ranked),
        patch.object(app, "invoke", local_invoke),
    ):
        app.run_question(question_id, question, company, candidates, np.zeros((len(candidates), 1)), None, args, out)
    assert "evaluation_error" not in out
    return {"phases_simulated_or_replayed": phases, "final_gate_open": "final_input" in out,
            "financial_metrics": out["financial_metrics"], "structured_rows": out["structured_rows"],
            "registry": out["registry"], "scope_authorization": out.get("scope_authorization", []),
            "gaps": out["information_gaps"]}


def sbux_cases(filing):
    previous = read(SB_SEMANTIC)
    assert hash_bytes(SBUX_CACHE.read_bytes()) == previous["cache_sha256"]
    with np.load(SBUX_CACHE, allow_pickle=False) as cache:
        old = {item["id"]: item for item in json.loads(cache["passages"].item())}
    full = read(SB_FULL)
    ranked = [old[row["id"]] for row in full if "table_id" not in old[row["id"]]][:15]
    assert [p["id"] for p in ranked[:10]] == [r["evidence_id"] for r in previous["original_top10"]]
    cause, = [p for p in ranked if p["id"].endswith("-p0487")]
    metric, = [r for r in previous["hybrid15"] if r["route"] == "structured"]
    assert cause["source_url"] == filing["source_url"] and "4,747.5 USD millions" in metric["text"]
    return ranked, [{"id": cause["id"], "indexed": True, "label": "Direct", "text": cause["text"]}], {
        "historical_mixed_top15_ids": [r["passage"]["id"] for r in read(SB_MIXED)["top15"]],
        "historical_separate_numeric_evidence": metric,
        "historical_semantic_rank_p0487": 4,
        "historical_source_only": "BC-33 original query and filtered saved ranking, not current production E2E",
    }


def main(destination):
    fp = read(PEP / "fingerprint.json")
    assert all(hash_bytes((ROOT / f).read_bytes()) == expected for f, expected in fp["runtime_sha256"].items())
    bank = read(QB)["questions"]
    gold = read(GOLD)["cases"]
    pep = PEP / "live-01"
    pep_company = read(pep / "structured.json")
    cat = read(CAT)
    cat_filing = {k: cat["candidates"][0][k] for k in pep_company["filing"]}
    sb_filing = {"ticker": "SBUX", "accession": "0000829224-25-000114", "filing_date": "2025-11-14",
                 "source_url": "https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm"}
    companies = {
        "PEP": ((pep / "PEP.html").read_text(encoding="utf-8-sig"), pep_company["filing"]),
        "CAT": (archive_html(CAT_ZIP, "CAT.html"), cat_filing),
        "SBUX": (archive_html(SBUX_ZIP, "SBUX.html"), sb_filing),
    }
    cases = {f"PEP/{key}": read(pep / f"{key}.json") for key in ("Q_REV_001", "Q_OPI_001", "Q_NET_001")}
    cases["CAT/Q_OCF_001"] = cat
    sb_ranked, sb_gold, sb_note = sbux_cases(sb_filing)
    sb_fiscal = {"target": {"fiscal_year": 2025, "period_end": "2025-09-28", "status": "verified"},
                 "prior": {"fiscal_year": 2024, "period_end": "2024-09-29", "status": "verified"}}
    cases["SBUX/Q_OCF_001"] = {"candidates": sb_ranked, "fiscal_metadata": sb_fiscal}
    gold["SBUX/Q_OCF_001"] = sb_gold
    tables, omitted, docs, soups, times = {}, {}, {}, {}, {}
    for ticker, (html, filing) in companies.items():
        docs[ticker] = app.paragraphs(html, filing)
        soups[ticker] = BeautifulSoup(html, "html.parser")
        start = time.perf_counter()
        tables[ticker], omitted[ticker] = index_tables(html, filing, docs[ticker])
        times[ticker] = time.perf_counter() - start
    results = {}
    for case, record in cases.items():
        ticker, qid = case.split("/")
        original = record["candidates"]
        assert len(original) == 15
        base_ids = [d["id"] for d in original]
        question = bank[qid]
        r2, = [r for r in question["required_evidence"] if r["requirement_id"] == "R2"]
        start = time.perf_counter()
        addon, considered = table_candidates(tables[ticker], soups[ticker], docs[ticker], question, record["fiscal_metadata"])
        time_added = time.perf_counter() - start
        combined = original + addon
        assert combined[:15] == original and len(addon) <= 2
        b = json.dumps(mini_payload(question, original, r2), ensure_ascii=False, separators=(",", ":")).encode()
        a = json.dumps(mini_payload(question, combined, r2), ensure_ascii=False, separators=(",", ":")).encode()
        item = {
            "dense_top15_ids": base_ids, "complete_candidate_ids": [d["id"] for d in combined],
            "dense_retention": [15, 15], "additional_candidates": addon, "table_decisions": considered,
            "baseline_top15": evaluation(gold[case], original),
            "bypass_paragraph_top15": evaluation(gold[case], combined[:15]),
            "bypass_full_set": evaluation(gold[case], combined, {x["id"] for x in addon}),
            "evaluator_candidate_payload_increase_utf8_bytes": len(a) - len(b),
            "rough_added_tokens_bytes_over_four": round((len(a)-len(b))/4),
            "added_candidate_selection_seconds": time_added,
        }
        if ticker == "PEP":
            before = replay_pep(qid, question, record, pep_company, original, record["mini"]["parsed"])
            assert before["financial_metrics"] == record["financial_metrics"]
            assert before["structured_rows"] == record["structured_rows"]
            if addon:
                table, = addon
                probe = compatibility(record, table, 16, combined,
                                      pep_company["financial_scope_definitions"], record["fiscal_metadata"])
                after = replay_pep(qid, question, record, pep_company, combined, probe["synthetic_schema_probe"])
                item.update(offline_contract=probe, replay_before=before, replay_after=after)
                assert before["financial_metrics"] == after["financial_metrics"]
                assert before["structured_rows"] == after["structured_rows"]
                assert before["registry"] == after["registry"] or after["gaps"]
                assert not after["final_gate_open"] and probe["authorization_role"] is None
            else:
                item.update(replay_before=before, replay_after=before)
            item["screening_sha256"] = hash_bytes((pep / "screening.json").read_bytes())
        elif ticker == "CAT":
            assert not addon
            source, = [d for d in original if d["id"].endswith("-p0323")]
            allowed, = [row for row in record["scope_authorization"] if row["id"] == source["id"]]
            role, reason = app.authorization_role(source, {"quote": allowed["quote"], "support": "direct"},
                                                   "consolidated", app.filing_scope_definitions(companies[ticker][0]))
            assert role == "direct"
            item["cat_saved_control"] = {"role": role, "reason": reason, "r1_metrics_unchanged": record["financial_metrics"],
                                         "signal_coverage": "not available in this fixed question artifact"}
        else:
            assert not addon
            assert sb_note["historical_mixed_top15_ids"][1].endswith("-t0026-r024")
            assert base_ids[3].endswith("-p0487")
            item["sbux_saved_control"] = sb_note
        results[case] = item
    for qid in ("Q_OPI_001", "Q_NET_001"):
        assert not results["PEP/" + qid]["additional_candidates"]
    selected, = results["PEP/Q_REV_001"]["additional_candidates"]
    assert selected["id"].endswith("-table-14") and selected["row_number"] == 11
    summary = {cohort: {arm: {kind: aggregate([r[arm][kind] for key, r in results.items()
                         if cohort == "combined" or key.startswith(cohort + "/")])
                         for kind in ("strict", "inclusive")}
                         for arm in ("baseline_top15", "bypass_paragraph_top15", "bypass_full_set")}
               for cohort in ("PEP", "CAT", "SBUX", "combined")}
    destination.mkdir(parents=True, exist_ok=True)
    save(destination / "result.json", {"cases": results, "summary": summary, "new_api_calls": 0,
        "source_fingerprint": fp["runtime_tree_sha256"], "ground_truth_sha256": hash_bytes(GOLD.read_bytes()),
        "table_scan_seconds_by_company_excluding_paragraph_parse": times, "rejected_table_shapes": omitted})
    print(json.dumps({key: {"extra": len(row["additional_candidates"]),
                            "byte_delta": row["evaluator_candidate_payload_increase_utf8_bytes"],
                            "scope": row.get("offline_contract", {}).get("authorization_reason")}
                      for key, row in results.items()}))


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE)
