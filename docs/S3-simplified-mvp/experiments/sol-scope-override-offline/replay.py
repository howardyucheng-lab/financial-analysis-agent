"""Replay saved Scope Review outputs with a standalone, fail-closed override gate."""

import hashlib
import io
import json
import sys
from pathlib import Path
from zipfile import ZipFile

EXPERIMENTS = Path(__file__).resolve().parents[1]
ROOT = EXPERIMENTS.parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import run_s3_mvp as app
from bs4 import BeautifulSoup
from s3_scope import normalize, unmapped_local_scope_decision

REVIEW = "lightweight-scope-review-prep/limited-scope-review-v2"
HOLDOUT = "mvp-cross-company-holdout-preflight"
ARCHIVES = {
    "CAT": f"{HOLDOUT}/bc49-section-metadata/CAT-source.zip",
    "AAPL": "s3-stage6b-cross-company/source-cache.zip",
    "SBUX": "s3-stage6b-cross-company/source-cache.zip",
    "MSFT": "s3-stage6c-integration/e2e/holdout/source-cache.zip",
}
HASHES = {}


def read_file(path):
    data = path.read_bytes()
    HASHES[path.relative_to(ROOT).as_posix()] = hashlib.sha256(data).hexdigest()
    return data


def read(name):
    return json.loads(read_file(EXPERIMENTS / name))


def source_document(ticker, url):
    if ticker in ARCHIVES:
        with ZipFile(io.BytesIO(read_file(EXPERIMENTS / ARCHIVES[ticker]))) as archive:
            html = archive.read(f"{ticker}.html")
    else:
        html = read_file(EXPERIMENTS / "s3-question-coverage-integration/live/KO.html")
    parsed = app.cover(html, url)
    accession = url.split("/")[-2]
    accession = f"{accession[:10]}-{accession[10:12]}-{accession[12:]}"
    return html, parsed, app.paragraphs(
        html.decode("utf-8-sig"), {"accession": accession, "source_url": url}
    )


def refusal(reason, source, quote):
    if reason == "different_financial_scope":
        return "confirmed_mismatch"
    if reason == "unconfirmed_financial_scope":
        path = [normalize(part) for part in source["section_path"]]
        return ("scope_conflict" if unmapped_local_scope_decision(path, quote)
                else "insufficient_recognition")
    return None


def override(baseline, denial, mini_role, sol_alignment, checks):
    if (baseline is None and denial == "insufficient_recognition" and mini_role == "direct"
            and sol_alignment == "aligned" and checks and all(checks.values())):
        return "direct", "llm_verified_scope"
    return baseline, None


def microsoft_period_and_basis(html, path, comparison):
    """Check consolidated annual revenue rows independently of Mini and Sol."""
    soup = BeautifulSoup(html, "html.parser")
    contexts = app.structured.read_contexts(soup, 789019)
    current, prior = comparison["current_end"], comparison["prior_end"]
    values = {current: "281724", prior: "245122"}
    period = f"Fiscal Year {current[:4]} Compared with Fiscal Year {prior[:4]}"
    statements, _ = app.structured.find_statements(soup)
    if "income" not in statements or period not in path:
        return None
    usd = {unit.get("id") for unit in soup.find_all("xbrli:unit")
           if [app.structured.normalized(m).lower() for m in unit.find_all("xbrli:measure")] == ["iso4217:usd"]}
    rows = {end: [] for end in values}
    for tag in statements["income"][1].find_all("ix:nonfraction"):
        if tag.get("name", "").split(":")[-1] not in app.structured.REVENUE:
            continue
        start, end = contexts.get(tag.get("contextref"), (None, None))
        if (start and end in values and tag.get("scale") == "6" and not tag.get("sign")
                and tag.get("unitref") in usd and tag.get("id")):
            rows[end].append({"amount_usd_millions": app.structured.normalized(tag).replace(",", ""),
                              "anchor": tag["id"], "start": start, "concept": tag["name"]})
    if all(len(rows[end]) == 1 and rows[end][0]["amount_usd_millions"] == amount
           for end, amount in values.items()):
        return {end: matches[0] for end, matches in rows.items()}
    return None


def main(destination):
    cases = read(f"{REVIEW}/scope-review-frozen-inputs-v2.json")
    gold = {row["case_id"]: row for row in read(f"{REVIEW}/scope-review-frozen-expected.json")}
    controls = read("bc44-cat-scope-diagnosis/scope-offline.json")
    fixtures = read("stage6c-router-holdout/fixtures.json")
    documents = {}
    results = []
    for case in cases:
        cid = case["case_id"]
        ticker = cid.split("-", 1)[0]
        saved = read(f"{REVIEW}/live-v2/{cid}.json")
        sol_rows = {row["candidate_id"]: row for row in saved["checked"]["items"]}
        assert len(sol_rows) == len(case["candidates"])
        mini_saved = (read(f"stage6c-router-holdout/mini/{cid}.json")
                      if ticker == "MSFT" else None)
        if ticker not in documents and ticker != "IBM":
            documents[ticker] = source_document(ticker, case["candidates"][0]["source_url"])
        html, cover, paragraphs = documents.get(ticker, (None, None, []))
        definitions = app.filing_scope_definitions(html) if ticker == "CAT" else {}
        comparison = case["comparison_period"]
        for candidate in case["candidates"]:
            model = sol_rows[candidate["candidate_id"]]
            sol = model["result"]
            assert model["evidence_id"] == candidate["evidence_id"]
            assert model["source_url"] == candidate["source_url"]
            hits = [p for p in paragraphs if candidate["text"] in p["text"]]
            current = hits[0] if len(hits) == 1 else None
            source = current or candidate
            mini = candidate["mini_assessment"]
            mini_passage = None
            nominated = None
            mini_reason = None
            if mini_saved:
                parsed = mini_saved["parsed"]
                fixture = fixtures[cid]["sources"]
                index, = [i for i, item in enumerate(fixture, 1)
                          if item["id"] == candidate["evidence_id"]
                          and item["text"] == candidate["text"]
                          and item["source_url"] == candidate["source_url"]]
                assert mini_saved["payload"]["passages"][index - 1]["text"] == candidate["text"]
                mini = next((link for link in parsed["links"] if link["requirement_id"] == "R2"
                             and link["evidence_index"] == index), None)
                mini_passage = parsed["passages"][f"p{index}"]
                requirement, = [r for r in parsed["requirement_evaluations"] if r["requirement_id"] == "R2"]
                mini_reason = requirement["reason"]
                links = app.cause_links({**requirement, "passages": parsed["passages"]},
                                        [mini] if mini else [], len(fixture))
                _, concrete = app.router.objective(requirement["status"], links, fixture)
                nominated = bool(concrete)

            role = (mini.get("role") or mini.get("span_role")) if mini else None
            quote = (mini.get("source_quote") or mini.get("span")) if mini else None
            hard_stop = None
            gold_row = next(row for row in gold[cid]["expected"] if row["candidate_id"] == candidate["candidate_id"])
            if ticker == "KO":
                record = controls["ko"]
                assert app.prior_only_disclosure(quote, record["fiscal_metadata"])
                assert candidate["evidence_id"] in record["prior_period_excluded_evidence"]
                hard_stop = "prior_period_only"
            if ticker == "SBUX":
                prior_review = controls["starbucks"]["sol"]["parsed"]
                assert prior_review["status"] == "unresolved" and prior_review["target_basis"] == "ending_inventory"
                assert any(claim["basis"] == "operating_cash_flow_inventory_adjustment"
                           and quote in claim["quote"] for claim in prior_review["claims"])
                hard_stop = "accounting_basis_mismatch"

            baseline, reason = None, hard_stop
            if not hard_stop and mini and nominated is not False and role in {"direct", "partial"}:
                baseline, reason = app.authorization_role(
                    source, {"quote": quote, "support": role}, case["target_scope"], definitions,
                    regional_revenue=ticker in {"AAPL", "MSFT"},
                )
            elif not hard_stop:
                reason = "not_nominated" if mini else "missing_mini"
            denial = refusal(reason, source, quote) if quote else None
            sol_quote = sol["source_quote"]
            verified_revenue = None
            if (denial == "insufficient_recognition" and ticker == "MSFT" and role == "direct"
                    and mini["source_basis"] == "net_sales" and current):
                verified_revenue = microsoft_period_and_basis(html, current["section_path"], comparison)
            checks = {
                "real_mini_nominated_and_passed_objective_gate": nominated is True,
                "sol_quote_matches_mini_span_verbatim": bool(quote and sol_quote == quote
                    and model["valid_quote_and_source"] and sol_quote in candidate["text"]),
                "unique_verbatim_source_in_current_parser": current is not None,
                "filing_cover_matches_comparison": bool(cover and cover["status"] == "verified"
                    and cover["period_end"] == comparison["current_end"]),
                "independent_period_and_accounting_basis": bool(verified_revenue),
                "no_hard_stop": hard_stop is None,
            }
            new_role, marker = override(baseline, denial, role, sol["scope_alignment"], checks)
            results.append({
                "case": cid, "candidate_id": candidate["candidate_id"], "evidence_id": candidate["evidence_id"],
                "source_url": candidate["source_url"], "source_text": candidate["text"],
                "frozen_section_path": candidate["section_path"],
                "bc49_section_path": current["section_path"] if current else None,
                "bc49_passage_id": current["id"] if current else None,
                "metadata_changed_vs_frozen": current["section_path"] != candidate["section_path"] if current else None,
                "exact_source_match_count": len(hits) if html else None,
                "comparison_period": comparison, "mini": mini, "mini_passage_review": mini_passage,
                "mini_requirement_reason": mini_reason, "mini_passed_objective_gate": nominated,
                "sol": sol, "reference": gold_row, "baseline_role": baseline, "python_reason": reason,
                "denial_class": denial, "checks": checks, "hard_stop": hard_stop,
                "independent_revenue_rows": verified_revenue,
                "override_scope_role": new_role, "override_marker": marker,
                "recovered": bool(marker and gold_row["scope_alignment"] == "aligned"),
                "new_wrong_authorization": bool(marker and gold_row["scope_alignment"] != "aligned"),
                "hard_stop_bypassed": bool(hard_stop and new_role),
                "comparison_status": ("incomplete_missing_mini" if not mini else
                    "saved_early_gate_control" if hard_stop else "not_nominated" if nominated is False
                    else "scope_only_replay"),
            })

    bc48_dir = f"{HOLDOUT}/bc48-validation"
    previous = read(f"{bc48_dir}/after-replay.json")["real_mini_replay"]
    actual_mini = read(f"{bc48_dir}/live-mini.json")["record"]["mini"]["parsed"]
    item, = previous["scope_authorization"]
    role, reason = app.authorization_role(item, {"quote": item["quote"], "support": "partial"},
                                          "consolidated", {})
    denial = refusal(reason, item, item["quote"])
    new_role, marker = override(role, denial, "partial", None, {})
    bc48 = {"case": "BC-48", "synthetic_passage": True, "source": item, "mini": actual_mini, "sol": None,
            "baseline_role": role, "python_reason": reason, "denial_class": denial,
            "override_scope_role": new_role, "override_marker": marker, "original_gap": previous["information_gaps"],
            "status": "hard_stop_confirmed; no saved Sol"}
    assert len(results) == 9 and denial == "scope_conflict" and new_role is None
    assert override(None, denial, "direct", "aligned", {"objective": True}) == (None, None)
    for alignment in ("partial", "unknown", "mismatch"):
        assert override(None, "insufficient_recognition", "direct", alignment, {"objective": True}) == (None, None)
    assert all(row["override_scope_role"] == row["baseline_role"]
               for row in results if row["baseline_role"] or row["hard_stop"] or not row["mini"])
    assert not any(row["new_wrong_authorization"] or row["hard_stop_bypassed"] for row in results)
    for path in ("scripts/s3_scope.py", "scripts/run_s3_mvp.py", "scripts/fiscal_metadata.py"):
        read_file(ROOT / path)
    with destination.open("x", encoding="utf-8") as out:
        json.dump({"cases": results, "bc48_control": bc48, "new_model_calls": 0, "new_cost_usd": 0,
                   "input_sha256": HASHES}, out, ensure_ascii=False, indent=2)
        out.write("\n")
    for row in results:
        print(row["case"], row["candidate_id"], row["python_reason"], "=>",
              row["override_scope_role"], row["override_marker"], row["metadata_changed_vs_frozen"])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
