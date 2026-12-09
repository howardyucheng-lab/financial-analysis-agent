"""Offline source checks and limited HTML-only diagnostics for UNP and ORCL."""

import hashlib
import importlib.util
import json
import sys
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
EX = HERE.parent
PRE = EX / "three-company-golden-preflight"
sys.path.insert(0, str(ROOT / "scripts"))

import run_s3_mvp as app
from financial_analysis_agent.ingestion.sec import FinancialFact


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    freeze = read(EX / "bc53-current-subtotal-boundaries/reviewed-candidate-fingerprint.json")
    hashes = freeze["runtime_sha256"]
    assert hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest() == freeze["runtime_tree_sha256"]
    assert all(sha(ROOT / path) == expected for path, expected in hashes.items())
    golden_path = PRE / "golden-provisional.json"
    golden = read(golden_path)["cases"]
    bank = read(EX.parent / "question-bank-s3-draft.json")
    manifest = read(PRE / "filings.json")
    spec = importlib.util.spec_from_file_location("golden_source_checks", PRE / "build.py")
    checks = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checks)
    cases = {}
    for ticker in ("UNP", "ORCL"):
        filing = manifest[ticker]
        file = PRE / "sources" / f"{ticker}.html"
        raw = file.read_bytes()
        assert len(raw) == filing["bytes"] and sha(file) == filing["sha256"]
        keys = ("cik", "accession", "stem", "filed", "current", "prior")
        company = app.structured.run_company(file.parent, ticker, tuple(filing[key] for key in keys))
        assert company["filing"]["source_url"] == filing["url"]
        requirements = app.structured.evaluate(company)
        company["requirements"] = requirements
        cover = app.cover(raw, filing["url"])
        fiscal = app.resolve(cover, None, filing["current"], filing["prior"])
        reconstructed = checks.check(ticker, filing)["facts"]
        comparison = [
            {"actual": actual, "expected": expected, "match": actual == expected}
            for actual, expected in zip(reconstructed, golden[ticker]["facts"], strict=True)
        ]
        # These six HTML fact types are diagnostic inputs, never a Company Facts substitute.
        diagnostic = [FinancialFact(
            company=ticker, ticker=ticker, cik=str(filing["cik"]),
            fiscal_year=2025 if row["end"] == filing["current"] else 2024,
            period_start=row["start"], period_end=row["end"], name=row["metric"],
            concept=row["concept"].split(":")[-1], value=int(Decimal(row["usd"])),
            unit="USD", accession=filing["accession"], filed=filing["filed"], source_url=row["source"],
        ) for row in reconstructed]
        screening = app.screen_with_details(diagnostic, ticker, 2024, 2025)
        selection = app.build_s3_question_selection(screening, bank)
        expected_signals = golden[ticker]["signals_conditional_on_accepted_facts"]
        signal_comparison = {
            signal["name"]: {"expected": expected_signals[signal["name"]], "actual": signal,
                             "trigger_matches": signal["status"] ==
                             ("triggered" if expected_signals[signal["name"]]["trigger"] else "not_triggered")}
            for signal in screening["signals"] if signal["name"] in expected_signals
        }
        paths = {}
        for qid in ("Q_CA_001", "Q_CL_001"):
            result = requirements[qid]["R1"]
            rows = result["rows"]
            route = ("gap" if result["status"] != "Pass" else
                     "BC-53" if any("reconciled current subtotal group" in r["reason"] for r in rows)
                     else "explicit_heading")
            metric = "current assets" if qid == "Q_CA_001" else "current liabilities"
            parser_rows = [row for row in company["rows"] if row["metric"] == metric]
            paths[qid] = {"route": route, "explicit_heading_rows_found": any(
                row["section"] == metric and "reconciled current subtotal group" not in row["reason"]
                for row in parser_rows),
                "result": result, "parser_rows": parser_rows}
        cases[ticker] = {
            "source": filing, "fiscal": fiscal, "company_facts_available": company["company_facts_available"],
            "standalone_prior_cover_available": False,
            "formal_screening": "blocked: saved Company Facts and standalone FY2024 cover unavailable",
            "structured": company, "ca_cl": paths, "golden_fact_comparison": comparison,
            "golden_signal_comparison": signal_comparison,
            "html_only_diagnostic_screening": screening, "html_only_diagnostic_selection": selection,
        }
    result = {"runtime_tree_sha256": freeze["runtime_tree_sha256"], "runtime_files_verified": len(hashes),
              "golden_sha256": sha(golden_path), "api_calls": 0, "cases": cases}
    (HERE / "results.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
