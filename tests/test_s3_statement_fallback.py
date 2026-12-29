"""Layer 1, approach A: the fallback only points to a statement table, is off by default, and can never stop a run."""
import ast
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
EX = ROOT / "docs/S3-simplified-mvp/experiments"
sys.path.insert(0, str(ROOT / "scripts"))
from s3_components import statement_fallback as fb  # noqa: E402
from s3_components import statement_reader, verified_rows  # noqa: E402

YEARS = (("2024-01-01", "2024-12-31"), ("2023-01-01", "2023-12-31"))
INCOME = ["Revenues", "IncomeTaxExpenseBenefit", "NetIncomeLossAvailableToCommonStockholdersBasic", "EarningsPerShareBasic"]


def filing(title="Consolidated Statements of Operations", extra="", registrants=1, concepts=INCOME):
    """A small 10-K whose income statement the engine does not recognize (no OperatingIncomeLoss, no NetIncomeLoss)."""
    contexts = "".join(
        f'<xbrli:context id="y{i}"><xbrli:entity><xbrli:identifier>0000000042</xbrli:identifier></xbrli:entity>'
        f"<xbrli:period><xbrli:startDate>{s}</xbrli:startDate><xbrli:endDate>{e}</xbrli:endDate></xbrli:period></xbrli:context>"
        for i, (s, e) in enumerate(YEARS))
    cover = "".join(
        f'<ix:nonNumeric name="dei:EntityCentralIndexKey" contextRef="y0">{42 + n:010d}</ix:nonNumeric>' for n in range(registrants))
    cover += ('<ix:nonNumeric name="dei:EntityRegistrantName" contextRef="y0">Example Corp</ix:nonNumeric>'
              '<ix:nonNumeric name="dei:DocumentType" contextRef="y0">10-K</ix:nonNumeric>'
              '<ix:nonNumeric name="dei:DocumentPeriodEndDate" contextRef="y0">December 31, 2024</ix:nonNumeric>'
              '<ix:nonNumeric name="dei:DocumentFiscalYearFocus" contextRef="y0">2024</ix:nonNumeric>')
    rows = "".join(
        f"<tr><td>{c}</td>" + "".join(
            f'<td><ix:nonFraction name="us-gaap:{c}" contextRef="y{i}" unitRef="usd" scale="6">{100 - i}</ix:nonFraction></td>'
            for i in range(2)) + "</tr>" for c in concepts)
    return (f"<html><body><div>{contexts}{cover}</div><table><tr><td>Index</td></tr></table>{extra}<p>{title}</p>"
            f"<table><tr><td>(In millions)</td><td>2024</td><td>2023</td></tr>{rows}</table></body></html>")


def soup(html):
    return BeautifulSoup(html, "html.parser")


def record():
    return {"used": {}, "not_used": {}}


FILING = SimpleNamespace(cik=42, accession="0000000042-25-000001", filed="2025-02-01", current="2024-12-31", prior="2023-12-31")


def yes(*_):
    """Stands in for the Company Facts check where a test is about another rule."""
    return True


def company_facts(change=None, concepts=INCOME, **entry):
    """Company Facts that agrees with filing(); `change` = (concept, year index, amount), `entry` overrides fields of every fact."""
    units = {}
    for c in concepts:
        units[c] = {"units": {"USD": [
            {"val": change[2] if change and change[:2] == (c, i) else (100 - i) * 10**6, "start": start, "end": end,
             "accn": FILING.accession, "form": "10-K", "filed": FILING.filed, **entry} for i, (start, end) in enumerate(YEARS)]}}
    return {"cik": 42, "facts": {"us-gaap": units}}


# ---- what is copied is the validated code, and nothing that reads values

def test_copied_code_is_identical_to_the_validated_reader():
    def parts(path):
        tree = ast.parse(Path(path).read_text(encoding="utf-8"))
        out = {}
        for node in tree.body:
            if isinstance(node, ast.Assign):
                out[ast.unparse(node.targets[0])] = ast.dump(node.value)
            elif isinstance(node, ast.FunctionDef):
                out[node.name] = ast.dump(node)
            elif isinstance(node, ast.ClassDef):
                out.update({f"{node.name}.{n.name}": ast.dump(n) for n in node.body})
        return out
    new, old = parts(statement_reader.__file__), parts(EX / "v1.2-statement-reader/statement_reader.py")
    written_here = {"Reader.__init__", "locate"}
    assert set(new) - written_here <= set(old)
    assert {k: v for k, v in new.items() if k not in written_here} == {k: old[k] for k in new if k not in written_here}
    assert not {"Reader._extract", "Reader._reconcile", "Reader._get", "METRICS"} & set(new)


def test_reader_answer_holds_positions_only():
    answer = statement_reader.locate(filing())
    assert answer == {"refused": None, "table_count": 2, "statements": {"income": 2},
                      "status": {"income": "unique", "flow": "not_found", "balance": "not_found"}}


@pytest.mark.parametrize("html, refused", [
    (filing(registrants=2), "several_registrants"),
    (filing(title="Condensed Statements of Operations (Parent Company Only)"), None),
    (filing(concepts=["Revenues", "IncomeTaxExpenseBenefit"]), None),
])
def test_reader_gives_no_position_when_it_is_not_sure(html, refused):
    answer = statement_reader.locate(html)
    assert answer["statements"] == {} and answer["refused"] == refused


# ---- the connection rule

def test_position_is_used_only_when_the_engine_found_nothing():
    html, rec = filing(), record()
    assert verified_rows.find_statements(soup(html))[1]["income"] == []
    unique, matches = fb.choose(verified_rows.find_statements, statement_reader.locate(html), rec, soup(html), yes)
    assert matches["income"] == [2] and unique["income"][0] == 2
    assert "Revenues" in unique["income"][1].get_text() and rec["used"] == {"income": {"table": 2, "engine_candidates": []}}


def test_the_engines_own_unique_table_always_wins():
    page, rec = soup(filing()), record()
    own = ({"income": (1, "engine table")}, {"income": [1], "flow": [], "balance": []})
    assert fb.choose(lambda _: own, statement_reader.locate(filing()), rec, page, yes) == own and rec == record()


def test_several_engine_candidates_are_narrowed_but_never_replaced():
    page, answer = soup(filing()), statement_reader.locate(filing())
    rec = record()
    unique, matches = fb.choose(lambda _: ({}, {"income": [1, 2], "flow": [], "balance": []}), answer, rec, page, yes)
    assert matches["income"] == [2] and unique["income"][0] == 2 and rec["used"]["income"]["engine_candidates"] == [1, 2]
    rec = record()
    unique, matches = fb.choose(lambda _: ({}, {"income": [1, 7], "flow": [], "balance": []}), answer, rec, page, yes)
    assert unique == {} and matches["income"] == [1, 7] and rec["not_used"] == {"income": "not_among_engine_candidates"}


@pytest.mark.parametrize("answer, reason", [
    ({"table_count": 3, "statements": {"income": 2}}, "table_numbering_differs"),
    ({"table_count": 2, "statements": {"income": 1}}, "table_does_not_match"),
    ({"table_count": 2, "statements": {"income": 99}}, "table_does_not_match"),
])
def test_a_wrong_position_is_not_used(answer, reason):
    rec, page = record(), soup(filing())
    assert fb.choose(verified_rows.find_statements, answer, rec, page, yes) == verified_rows.find_statements(page)
    assert rec["used"] == {} and rec["not_used"] == {"income": reason}


def test_hidden_or_nested_tables_are_not_used():
    html = filing().replace("<table><tr><td>(In millions)", "<ix:hidden><table><tr><td>(In millions)").replace(
        "</table></body>", "</table></ix:hidden></body>")
    rec = record()
    fb.choose(verified_rows.find_statements, {"table_count": 2, "statements": {"income": 2}}, rec, soup(html), yes)
    assert rec["not_used"] == {"income": "table_does_not_match"}


# ---- Company Facts must confirm the table (without it the engine would check a row against the same table again)

def used_with(facts, html=None):
    html, rec = html or filing(), record()
    page = soup(html)
    fb.choose(verified_rows.find_statements, statement_reader.locate(html), rec, page,
              lambda *a: fb.confirmed(verified_rows, facts["facts"]["us-gaap"], FILING, *a))
    return rec


def test_company_facts_confirms_the_table():
    assert used_with(company_facts())["used"] == {"income": {"table": 2, "engine_candidates": []}}


@pytest.mark.parametrize("facts", [
    {"facts": {"us-gaap": {}}},
    company_facts(accn="0000000042-24-000001"),
    company_facts(filed="2025-03-01"),
    company_facts(form="10-K/A"),
    company_facts(concepts=["Revenues"]),
    company_facts(concepts=INCOME[:3]),
    company_facts(change=("NetIncomeLossAvailableToCommonStockholdersBasic", 0, 5 * 10**6)),
    company_facts(change=("Revenues", 1, 5 * 10**6)),
], ids=["no facts", "other filing", "other filing date", "amendment", "core lines missing", "one core line missing",
        "core line differs", "prior-year revenue differs"])
def test_a_table_company_facts_does_not_confirm_is_not_used(facts):
    assert used_with(facts) == {"used": {}, "not_used": {"income": "not_confirmed_by_company_facts"}}


def test_a_false_copy_in_front_of_the_statement_is_not_used():
    real = filing()
    table = real[real.index("<p>Consolidated"):real.index("</body>")]
    false = table.replace(">100<", ">900<").replace(">99<", ">800<").replace("Consolidated Statements", "Consolidated Statement")
    html = real.replace("<p>Consolidated", false + "<p>" + "Other text. " * 50 + "</p><p>Consolidated", 1).replace(
        table, table.replace("Consolidated Statements of Operations", "Condensed information"))
    assert statement_reader.locate(html)["statements"] == {"income": 2}
    assert used_with(company_facts(), html)["not_used"] == {"income": "not_confirmed_by_company_facts"}


@pytest.mark.parametrize("content", [None, "not json", "[]", "{}", '{"cik": 7, "facts": {"us-gaap": {"Revenues": {}}}}'])
def test_an_unusable_company_facts_file_confirms_nothing(tmp_path, content):
    if content is not None:
        (tmp_path / "X.json").write_text(content, encoding="utf-8")
    assert fb.company_facts(tmp_path / "X.html", 42) == {}


# ---- a failing reader means no fallback

@pytest.mark.parametrize("code, error", [
    ("raise SystemExit(3)", "reader_failed"),
    ("raise RuntimeError('broken')", "reader_failed"),
    ("import time; time.sleep(30)", "reader_timeout"),
    ("print('not json')", "reader_answer_invalid"),
    ("print('[]')", "reader_answer_invalid"),
    ("print('{\"refused\": null, \"table_count\": 2, \"statements\": {\"income\": -1}}')", "reader_answer_invalid"),
    ("print('{\"refused\": null, \"table_count\": 2, \"statements\": {\"other\": 1}}')", "reader_answer_invalid"),
    ("print('{\"refused\": \"several_registrants\", \"table_count\": 2, \"statements\": {\"income\": 2}}')", "reader_answer_invalid"),
])
def test_reader_failures_leave_the_engine_result_unchanged(tmp_path, code, error):
    script, page = tmp_path / "reader.py", tmp_path / "X.html"
    script.write_text(code, encoding="utf-8")
    page.write_text(filing(), encoding="utf-8")
    answer = fb.locate(page, reader=script, timeout=3 if "sleep" in code else 30)
    assert answer == {"error": error}
    rec = record()
    assert fb.choose(verified_rows.find_statements, answer, rec, soup(filing()), yes) == verified_rows.find_statements(soup(filing()))
    assert rec == record()


def test_reader_process_gives_the_same_answer_as_the_function(tmp_path):
    page = tmp_path / "X.html"
    page.write_text(filing(), encoding="utf-8")
    assert fb.locate(page) == statement_reader.locate(filing())
    assert fb.locate(tmp_path / "missing.html") == {"error": "reader_failed"}


# ---- the switch

def stage(tmp_path, seen, fail=False):
    module = SimpleNamespace(**{n: getattr(verified_rows, n) for n in ("find_statements", "read_contexts", "concept", "normalized")})

    @fb.applied(module)
    def company_validation(ctx):
        seen.append(module.find_statements(soup(filing()))[1]["income"])
        if fail:
            raise ValueError("later step failed")
        return "result"
    (tmp_path / "X.html").write_text(filing(), encoding="utf-8")
    (tmp_path / "X.json").write_text(json.dumps(company_facts()), encoding="utf-8")
    return module, company_validation, SimpleNamespace(out=tmp_path, args=SimpleNamespace(ticker="X", **vars(FILING)))


@pytest.mark.parametrize("value", [None, "", "off", "true", "1", "yes"])
def test_off_by_default_and_for_every_other_value(tmp_path, monkeypatch, value):
    monkeypatch.delenv(fb.SWITCH, raising=False)
    if value is not None:
        monkeypatch.setenv(fb.SWITCH, value)
    monkeypatch.setattr(fb, "locate", lambda *_: pytest.fail("the reader must not run"))
    seen = []
    _, run, ctx = stage(tmp_path, seen)
    assert run(ctx) == "result" and seen == [[]] and not (tmp_path / fb.RECORD).exists()


def test_on_uses_the_position_writes_the_record_and_restores_the_engine(tmp_path, monkeypatch):
    monkeypatch.setenv(fb.SWITCH, "on")
    seen = []
    module, run, ctx = stage(tmp_path, seen)
    assert run(ctx) == "result" and seen == [[2]] and module.find_statements is verified_rows.find_statements
    saved = json.loads((tmp_path / fb.RECORD).read_text(encoding="utf-8"))
    assert saved["switch"] == "on" and saved["used"] == {"income": {"table": 2, "engine_candidates": []}}


def test_on_without_company_facts_gives_the_engine_result(tmp_path, monkeypatch):
    monkeypatch.setenv(fb.SWITCH, "on")
    seen = []
    _, run, ctx = stage(tmp_path, seen)
    (tmp_path / "X.json").unlink()
    assert run(ctx) == "result" and seen == [[]]
    assert json.loads((tmp_path / fb.RECORD).read_text(encoding="utf-8"))["not_used"] == {"income": "not_confirmed_by_company_facts"}


def test_a_later_error_is_kept_and_the_engine_is_restored(tmp_path, monkeypatch):
    monkeypatch.setenv(fb.SWITCH, "on")
    module, run, ctx = stage(tmp_path, [], fail=True)
    with pytest.raises(ValueError, match="later step failed"):
        run(ctx)
    assert module.find_statements is verified_rows.find_statements and (tmp_path / fb.RECORD).exists()


def test_the_engine_stage_is_connected():
    import run_s3_mvp
    assert run_s3_mvp.company_validation.__wrapped__.__name__ == "company_validation"
    assert run_s3_mvp.structured is verified_rows


# ---- one saved filing whose income statement the engine cannot find (BC-70)

def test_saved_dvn_filing(tmp_path):
    page = EX / "v1.2-e2e-paired/runs/primary/F-forced-DVN/DVN.html"
    if not page.exists():
        pytest.skip("Saved filing unavailable")
    parsed, rec = soup(page.read_bytes()), record()
    assert verified_rows.find_statements(parsed)[1]["income"] == []
    filing_settings = SimpleNamespace(**json.loads((page.parent / "settings.json").read_text(encoding="utf-8")))
    gaap = fb.company_facts(page, filing_settings.cik)
    unique, matches = fb.choose(verified_rows.find_statements, fb.locate(page), rec, parsed,
                                lambda *a: fb.confirmed(verified_rows, gaap, filing_settings, *a))
    assert list(rec["used"]) == ["income"] and matches["income"] == [unique["income"][0]]
    assert "Total revenues" in unique["income"][1].get_text(" ")
