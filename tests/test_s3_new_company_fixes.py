"""Three reasons why a new company could not be analysed: the printed cover date (BC-66), two revenue amounts (BC-95) and a time-out of the SEC (BC-96)."""
import io
import json
import sys
from datetime import datetime
from http.client import IncompleteRead
from pathlib import Path
from types import SimpleNamespace
from urllib.error import HTTPError, URLError

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]
import fiscal_metadata  # noqa: E402
import run_s3_mvp as app  # noqa: E402
import run_s3_one_click as one_click  # noqa: E402
import sec_download  # noqa: E402
from financial_analysis_agent.ingestion import FinancialFact  # noqa: E402
from s3_components import verified_rows  # noqa: E402
from s3_concept_discovery import statement_revenue  # noqa: E402

CIK, ACCESSION, URL = 46080, "0000046080-26-000011", "https://www.sec.gov/Archives/edgar/data/46080/000004608026000011/x.htm"
YEARS = {"2025-12-31": ("2025-01-01", 2025), "2024-12-31": ("2024-01-01", 2024)}
ROW = "RevenueFromContractWithCustomerExcludingAssessedTax"


# ---- BC-66: the date on the cover

def cover_page(printed):
    tags = {"DocumentPeriodEndDate": printed, "DocumentFiscalYearFocus": "2025", "DocumentFiscalPeriodFocus": "FY"}
    return "".join(f'<ix:nonNumeric name="dei:{k}">{v}</ix:nonNumeric>' for k, v in tags.items())


@pytest.mark.parametrize("printed", ["12/31/2025", "December 31, 2025", "Dec. 31, 2025", "2025-12-31"])
def test_the_cover_date_is_read(printed):
    assert fiscal_metadata.cover(cover_page(printed), "x")["period_end"] == "2025-12-31"


@pytest.mark.parametrize("printed", ["31/12/2025", "12/31", "12/31/25", "13/13/2025"])
def test_another_way_of_writing_it_is_still_refused(printed):
    with pytest.raises(ValueError, match="Unrecognized"):
        fiscal_metadata.cover(cover_page(printed), "x")


def test_a_date_that_differs_from_the_sec_record_stops_the_run():
    """03/04/2025 is read as March 4. If the filing meant April 3, the SEC record says so and nothing is used."""
    read = fiscal_metadata.cover(cover_page("03/04/2025"), "x")
    assert read["period_end"] == "2025-03-04"
    with pytest.raises(ValueError, match="period end mismatch"):
        fiscal_metadata.resolve(read, None, "2025-04-03", "2024-04-03")


@pytest.mark.parametrize("printed, current, stops", [("12/31/2025", "2025-12-31", False), ("12/31/2025", "2025-12-30", True), ("03/04/2025", "2025-04-03", True)])
def test_the_statement_reading_accepts_the_same_date(tmp_path, printed, current, stops):
    cover = f'<ix:nonNumeric name="dei:EntityCentralIndexKey">{CIK:010d}</ix:nonNumeric><ix:nonNumeric name="dei:DocumentType">10-K</ix:nonNumeric>'
    (tmp_path / "HAS.html").write_text(f"<html><body>{cover}{cover_page(printed)}</body></html>", encoding="utf-8")
    try:
        with fiscal_metadata.numeric_cover_date(verified_rows):
            verified_rows.run_company(tmp_path, "HAS", (CIK, ACCESSION, "x", "2026-02-10", current, "2024-12-31"))
    except ValueError as error:
        assert stops == ("cover period mismatch" in str(error)), error
    else:
        assert not stops


def test_the_engine_reads_the_statements_with_it_and_restores_the_module(monkeypatch, tmp_path):
    seen = []

    def reads(*_):
        seen.extend(verified_rows.datetime.strptime(x, f).date().isoformat() for x, f in (("12/31/2025", "%Y-%m-%d"), ("2025-12-31", "%Y-%m-%d"), ("December 31, 2025", "%B %d, %Y")))
        with pytest.raises(ValueError):
            verified_rows.datetime.strptime("12/31/2025", "%B %d, %Y")
        raise InterruptedError
    monkeypatch.setattr(app.structured, "run_company", reads)
    spec = dict.fromkeys(("cik", "accession", "stem", "filed", "current", "prior", "ticker"), "x")
    with pytest.raises(InterruptedError):
        app.company_validation(SimpleNamespace(args=SimpleNamespace(**spec), out=tmp_path))
    assert seen == ["2025-12-31"] * 3 and verified_rows.datetime is datetime


# ---- BC-96: a temporary failure of the SEC

def server(*answers):
    """Each call takes the next answer: bytes are returned, an error is raised."""
    left, seen = list(answers), []

    def opener(request, timeout):
        seen.append(request.full_url)
        answer = left.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return io.BytesIO(answer)
    opener.seen = seen
    return opener


def status(code):
    return HTTPError("https://data.sec.gov/x", code, "answer", {}, None)


@pytest.fixture
def pauses(monkeypatch):
    waited = []
    monkeypatch.setattr(sec_download.time, "sleep", waited.append)
    return waited


@pytest.mark.parametrize("failure", [TimeoutError("timed out"), URLError("reset"), ConnectionResetError(), IncompleteRead(b"half"), status(503), status(429)])
def test_a_temporary_failure_is_tried_again(pauses, failure):
    opener, record = server(failure, b"{}"), {}
    assert sec_download.read("https://data.sec.gov/x", "agent", opener, record) == (None, b"{}")
    assert (record["attempts"], pauses) == (2, [2])


def test_it_gives_up_after_three_attempts_and_says_so(pauses):
    opener = server(*[TimeoutError("timed out")] * 9)
    with pytest.raises(sec_download.DownloadFailed, match=r"SEC download failed after 3 attempts \(timed out\)"):
        sec_download.read("https://data.sec.gov/x", "agent", opener)
    assert (len(opener.seen), pauses) == (3, [2, 5])


@pytest.mark.parametrize("code", [403, 404])
def test_a_lasting_error_is_not_tried_again(pauses, code):
    opener = server(status(code), b"{}")
    with pytest.raises(HTTPError):
        sec_download.read("https://data.sec.gov/x", "agent", opener)
    assert (len(opener.seen), pauses) == (1, [])


def fetch(monkeypatch, tmp_path, opener, questions=None):
    monkeypatch.setenv("SEC_USER_AGENT", "offline-test")
    monkeypatch.setattr(app, "urlopen", opener)
    app.fetch(SimpleNamespace(cik=CIK, accession=ACCESSION, stem="x", ticker="HAS", questions=questions), tmp_path)
    return json.loads((tmp_path / "download.json").read_text(encoding="utf-8"))


def test_the_engine_continues_after_one_time_out(pauses, monkeypatch, tmp_path):
    saved = fetch(monkeypatch, tmp_path, server(b"<html>", TimeoutError("timed out"), b"{}"))
    assert [saved[k]["attempts"] for k in ("html", "json")] == [1, 2] and "error" not in saved["json"]
    assert (tmp_path / "HAS.json").read_bytes() == b"{}"


def test_the_engine_stops_at_once_when_the_sec_data_cannot_be_read(pauses, monkeypatch, tmp_path):
    with pytest.raises(sec_download.DownloadFailed):
        fetch(monkeypatch, tmp_path, server(b"<html>", *[TimeoutError("timed out")] * 3))
    saved = json.loads((tmp_path / "download.json").read_text(encoding="utf-8"))
    assert "after 3 attempts" in saved["json"]["error"] and not (tmp_path / "HAS.json").exists()


@pytest.mark.parametrize("answers, questions", [([TimeoutError("timed out")] * 3, ["Q_REV_001"]), ([status(404)], None)])
def test_without_the_sec_data_the_other_ways_are_unchanged(pauses, monkeypatch, tmp_path, answers, questions):
    """Chosen questions can be answered from the filing alone; a company without SEC data is reported later, as before."""
    assert "error" in fetch(monkeypatch, tmp_path, server(b"<html>", *answers), questions)["json"]


def test_the_ticker_search_uses_the_same_download(pauses, monkeypatch):
    monkeypatch.setattr(one_click, "urlopen", server(TimeoutError("timed out"), b'{"a": 1}'))
    assert one_click.get_json("https://www.sec.gov/x", "agent") == {"a": 1} and pauses == [2]


# ---- BC-95: two revenue amounts (Hasbro, in millions: 5,365.9 with the sales between segments, 4,701.3 on the income statement)

def statement(rows, row_concept=ROW):
    contexts = "".join(
        f'<xbrli:context id="{end}"><xbrli:entity><xbrli:identifier>{CIK:010d}</xbrli:identifier></xbrli:entity><xbrli:period>'
        f"<xbrli:startDate>{start}</xbrli:startDate><xbrli:endDate>{end}</xbrli:endDate></xbrli:period></xbrli:context>" for end, (start, _) in YEARS.items())
    unit = '<xbrli:unit id="usd"><xbrli:measure>iso4217:USD</xbrli:measure></xbrli:unit><xbrli:unit id="shares"><xbrli:measure>shares</xbrli:measure></xbrli:unit>'
    body = "".join(
        f"<tr><td>{name}</td>" + "".join(
            f'<td><ix:nonFraction id="{name}-{end}" name="us-gaap:{name}" contextRef="{end}" unitRef="{kind}" scale="6">{value}</ix:nonFraction></td>'
            for end, value in zip(YEARS, values)) + "</tr>" for name, values, kind in rows)
    return f"<html><body>{contexts}{unit}<p>Consolidated Statements of Operations</p><table>{body}</table></body></html>"


HASBRO = [(ROW, ("4,701.3", "4,135.5"), "usd"), ("CostsAndExpenses", ("4,690.2", "3,445.5"), "usd"), ("OperatingIncomeLoss", ("11.1", "690.0"), "usd"),
          ("NetIncomeLoss", ("322.4", "385.6"), "usd"), ("WeightedAverageNumberOfSharesOutstandingBasic", ("140,100", "139,300"), "shares")]


def company(values=("4701300000", "4135500000")):
    row = {end: {"usd": v + ".0", "api_values": [v], "concept": "us-gaap:" + ROW, "dimensions": [], "period_start": YEARS[end][0]} for end, v in zip(YEARS, values)}
    return {"cik": CIK, "requirements": {"Q_REV_001": {"R1": {"status": "Pass", "rows": [{"statement": "income", "values": row}]}}},
            "filing": {"ticker": "HAS", "accession": ACCESSION, "filing_date": "2026-02-10", "source_url": URL}}


def fact(end, value, name="revenue", concept="Revenues"):
    start, year = YEARS[end]
    return FinancialFact("HASBRO", "HAS", str(CIK), year, start, end, name, concept, value, "USD", ACCESSION, "2026-02-10", URL)


IMPORTED = [fact("2025-12-31", 5365900000), fact("2024-12-31", 4745900000)]
OTHER = [fact("2025-12-31", 11100000, "operating_income", "OperatingIncomeLoss")]
NOTES = [{"name": "revenue", "category": "concept_mismatch"}, {"name": "interest_expense", "category": "concept_not_found"}]


def decide(rows=HASBRO, imported=IMPORTED, facts=OTHER, data=None, mappings=()):
    periods = {end: {"fiscal_year": year} for end, (_, year) in YEARS.items()}
    got, notes = statement_revenue(statement(rows), CIK, data or company(), imported, list(facts), list(NOTES), periods, "HASBRO", verified_rows, mappings)
    return [f.value for f in got if f.name == "revenue"], notes


def test_the_total_of_the_income_statement_is_used():
    values, notes = decide()
    assert values == [4701300000, 4135500000]
    used = [n for n in notes if n["name"] == "revenue"]
    assert [(n["category"], n["original_value"]) for n in used] == [("income_statement_revenue_used", "5365900000"), ("income_statement_revenue_used", "4745900000")]
    assert {"name": "interest_expense", "category": "concept_not_found"} in notes


def changed(position, row):
    return [*HASBRO[:position], row, *HASBRO[position:]]


@pytest.mark.parametrize("case", [
    dict(rows=changed(1, ("TotalRevenuesCustom", ("5,000.0", "4,500.0"), "usd"))),        # only a part of the revenue: a larger total follows
    dict(rows=changed(1, ("TotalRevenuesCustom", ("4,701.3", "4,500.0"), "usd"))),        # ... in one year is enough
    dict(rows=changed(1, ("Revenues", ("100.0", "90.0"), "usd"))),                        # the other concept is on this statement too
    dict(rows=[(ROW, ("4,701.3", "4,135.4"), "usd"), *HASBRO[1:]]),                       # the statement prints another amount
    dict(rows=[(ROW, ("900.0", "800.0"), "usd"), *HASBRO[1:]], data=company(("900000000", "800000000"))),  # costs above revenue: not certain
    dict(imported=[]),                                                                    # nothing was imported: the older rule decides
    dict(facts=[*OTHER, IMPORTED[0]]),                                                    # one year was already confirmed
    dict(mappings=[{"metric": "revenue", "accession": ACCESSION, "status": "rejected"}]),  # a person has decided
])
def test_everything_uncertain_stays_as_it_was(case):
    values, notes = decide(**case)
    assert values == [f.value for f in case.get("facts", OTHER) if f.name == "revenue"] and notes == NOTES


def test_an_unverified_statement_row_is_not_used():
    data = company()
    data["requirements"]["Q_REV_001"]["R1"]["status"] = "Unresolved"
    assert decide(data=data) == ([], NOTES)
