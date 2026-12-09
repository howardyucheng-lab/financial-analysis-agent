"""BC-63: a non-numeric iXBRL value in the long-term debt corroboration must be skipped, not crash the run.

Before the fix, `except (ValueError, InvalidOperation)` referenced a name that was never imported, so a value such
as an em dash raised NameError and stopped the whole company. The fix only adds the import; label discovery and
the corroboration rule (sum of the two debt rows equals the including-current-maturities tag) are unchanged.
"""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from s3_debt import discover_labels  # noqa: E402

spec = importlib.util.spec_from_file_location(
    "bc63_structured", ROOT / "docs/S3-simplified-mvp/experiments/stage7-costco-holdout/prototype.py")
structured = importlib.util.module_from_spec(spec)
spec.loader.exec_module(structured)

CIK, END = 1234567, "2025-12-31"
COMPANY = {"cik": CIK, "filing": {"ticker": "TEST", "accession": "0000000000-25-000001", "filing_date": "2026-02-01",
                                  "source_url": "https://www.sec.gov/Archives/test.htm"}}
MISSING = [("current_long_term_debt", END), ("noncurrent_long_term_debt", END)]
TOTAL = "us-gaap:LongTermDebtAndCapitalLeaseObligationsIncludingCurrentMaturities"


def fact(name, value, ident, context="c1"):
    return (f'<ix:nonfraction name="{name}" contextref="{context}" unitref="usd" scale="6" '
            f'decimals="-6" id="{ident}">{value}</ix:nonfraction>')


def filing(total_tags):
    rows = [("Total current assets", fact("us-gaap:AssetsCurrent", "500", "f1")),
            ("Total assets", fact("us-gaap:Assets", "2,000", "f2")),
            ("Current portion of long-term debt", fact("us-gaap:LongTermDebtCurrent", "100", "f3")),
            ("Total current liabilities", fact("us-gaap:LiabilitiesCurrent", "300", "f4")),
            ("Long-term debt", fact("us-gaap:LongTermDebtNoncurrent", "900", "f5"))]
    table = "".join(f"<tr><td>{label}</td><td>{tag}</td></tr>" for label, tag in rows)
    notes = "".join(f"<p>Total debt {tag}</p>" for tag in total_tags)
    return f"""<html><body>
<ix:header><ix:resources>
<xbrli:context id="c1"><xbrli:entity><xbrli:identifier scheme="http://www.sec.gov/CIK">{CIK:010d}</xbrli:identifier>
</xbrli:entity><xbrli:period><xbrli:instant>{END}</xbrli:instant></xbrli:period></xbrli:context>
<xbrli:unit id="usd"><xbrli:measure>iso4217:USD</xbrli:measure></xbrli:unit>
</ix:resources></ix:header>
<p>Consolidated Balance Sheets</p><table>{table}</table>{notes}</body></html>"""


def run(total_tags):
    return discover_labels(filing(total_tags), COMPANY, MISSING, structured)


def test_non_numeric_corroboration_value_is_skipped_and_numeric_match_kept():
    records, _ = run([fact(TOTAL, "—", "t1"), fact(TOTAL, "1,000", "t2")])
    assert [(r["metric"], r["value"]) for r in records] == [
        ("current_long_term_debt", "100000000"), ("noncurrent_long_term_debt", "900000000")]
    for r in records:
        assert r["corroboration"] == [{"value": "1000000000", "source_url": "https://www.sec.gov/Archives/test.htm#t2"}]


def test_only_non_numeric_values_leave_corroboration_empty():
    records, _ = run([fact(TOTAL, "—", "t1"), fact(TOTAL, "", "t2")])
    assert len(records) == 2
    assert all(r["corroboration"] == [] for r in records)


def test_numeric_mismatch_still_not_corroborated():
    records, _ = run([fact(TOTAL, "1,001", "t1")])
    assert all(r["corroboration"] == [] for r in records)
