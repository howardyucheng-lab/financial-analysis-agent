"""Phase 2: the four-category report is off by default, never changes the report, and shows nothing it cannot support.

The saved run below is synthetic, but the decision about its passage is made by the real engine rules (s3_authorization_recheck.py)."""
import copy
import hashlib
import json
import os
import re
import sys
from decimal import Decimal
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
EX = ROOT / "docs/S3-simplified-mvp/experiments"
sys.path.insert(0, str(ROOT / "scripts"))
import run_s3_mvp as engine  # noqa: E402
import s3_authorization_recheck as R  # noqa: E402
import s3_presentation as P  # noqa: E402
import s3_statement_split as S  # noqa: E402
from s3_workflow import company as workflow  # noqa: E402

CUR, PRIOR = "2024-12-31", "2023-12-31"
URL = "https://www.sec.gov/Archives/edgar/data/42/000000004225000001/x-20241231.htm"
LINES = [("Net sales", "Revenues", 1000, 900), ("Cost of sales", "CostOfRevenue", 610, 500), ("Gross profit", "GrossProfit", 390, 400),
         ("Selling expenses", "SellingExpense", 200, 190), ("Research expenses", "ResearchExpense", 40, 40),
         ("Operating profit", "OperatingIncomeLoss", 150, 170), ("Income taxes", "IncomeTaxExpenseBenefit", 30, 40),
         ("Net income", "NetIncomeLoss", 120, 130)]
QUOTE = "Consolidated operating income decreased due to higher cost of sales."
OTHER = "Segment profit of the Tools business decreased due to lower volume."


def filing(lines=LINES):
    contexts = "".join(
        f'<xbrli:context id="y{i}"><xbrli:entity><xbrli:identifier>0000000042</xbrli:identifier></xbrli:entity><xbrli:period><xbrli:startDate>{e[:4]}-01-01'
        f"</xbrli:startDate><xbrli:endDate>{e}</xbrli:endDate></xbrli:period></xbrli:context>" for i, e in enumerate((CUR, PRIOR)))
    units = ('<xbrli:unit id="usd"><xbrli:measure>iso4217:USD</xbrli:measure></xbrli:unit><xbrli:unit id="eps"><xbrli:divide><xbrli:measure>iso4217:USD</xbrli:measure>'
             "<xbrli:measure>xbrli:shares</xbrli:measure></xbrli:divide></xbrli:unit>")
    cover = "".join(f'<ix:nonNumeric name="dei:{n}" contextRef="y0">{v}</ix:nonNumeric>' for n, v in (
        ("EntityCentralIndexKey", "0000000042"), ("EntityRegistrantName", "Example Corp"), ("DocumentType", "10-K"),
        ("DocumentPeriodEndDate", "December 31, 2024"), ("DocumentFiscalYearFocus", "2024")))

    def cell(concept, i, value, unit="usd", scale="6"):
        return (f'<td>{"(" if value < 0 else ""}<ix:nonFraction id="{concept}-{i}" name="us-gaap:{concept}" contextRef="y{i}" unitRef="{unit}" scale="{scale}"'
                f'{" sign=" + chr(34) + "-" + chr(34) if value < 0 else ""}>{abs(value)}</ix:nonFraction>{")" if value < 0 else ""}</td>')
    rows = "".join(f"<tr><td>{label}</td>{cell(c, 0, a)}{cell(c, 1, b)}</tr>" for label, c, a, b in lines)
    rows += f'<tr><td>Basic</td>{cell("EarningsPerShareBasic", 0, 1.2, "eps", "0")}{cell("EarningsPerShareBasic", 1, 1.3, "eps", "0")}</tr>'
    return (f"<html><body><div>{contexts}{units}{cover}</div><p>Consolidated Statements of Income</p><table><tr><td>(In millions)</td><td>2024</td><td>2023</td></tr>"
            f"{rows}</table><p>In 2024, {QUOTE}</p><p>{OTHER}</p></body></html>")


def fact(name, concept, end, value):
    return {"name": name, "period_end": end, "value": str(value * 10**6), "source_url": f"{URL}#{concept}-{0 if end == CUR else 1}", "concept": concept}


def finding(name, concept, end, value):
    return {"kind": "financial_metric", "metric_id": f"{concept}:{end}", "label": name, "value": str(value * 10**6), "unit": "USD", "period": end,
            "evidence_ids": [f"{concept}-{end}"], "source_urls": [f"{URL}#{concept}-{0 if end == CUR else 1}"]}


def mini(status="supported", role="direct", quote=QUOTE):
    """The first review: it names passage 1. Its role says how relevant the passage is."""
    return {"parsed": {"passages": {f"p{i}": {"relevance": "highly_relevant", "reason": "", "limitation": ""} for i in (1, 2)},
                       "requirement_evaluations": [{"requirement_id": "R2", "status": status, "evidence_indices": [1], "reason": ""}],
                       "links": [{"requirement_id": "R2", "evidence_index": 1, "source_basis": "unknown", "role": role, "source_quote": quote, "limitation": ""}]}}


def sol(support="direct", basis="consolidated_operating_income", target="consolidated_operating_income", quote=QUOTE):
    """The second review: only its field "support" says whether the passage gives a reason."""
    return {"parsed": {"target_basis": target, "status": "supported", "reason": "",
                       "claims": [{"index": 1, "basis": basis, "quote": quote, "period_matches": True, "support": support, "reason": ""}]}}


def make(folder, html=None, structured=None, record=None, report=None):
    """A saved run with one question (operating income); each part can be changed by a function."""
    html, source = html or filing(), {"source_url": URL, "accession": "0000000042-25-000001"}
    p1, p2 = (next(d["id"] for d in engine.paragraphs(html, source) if text in d["text"]) for text in (QUOTE, OTHER))
    names = (("revenue", "Revenues", 1000, 900), ("operating_income", "OperatingIncomeLoss", 150, 170), ("net_income", "NetIncomeLoss", 120, 130))
    data = {"filing": source, "dates": [PRIOR, CUR], "rows": [],
            "validated_facts": [fact(n, c, e, v) for n, c, a, b in names for e, v in ((CUR, a), (PRIOR, b))]}
    question = {"candidates": [{"id": p1, "text": f"In 2024, {QUOTE}", "section_path": ["Item 7. MD&A"], "source_url": URL}, {"id": p2, "text": OTHER, "section_path": [], "source_url": URL}],
                "mini": mini(), "sol": sol(),
                "scope_authorization": [{"id": p1, "quote": QUOTE, "role": "direct", "reason": "explicit_consolidated"}, {"id": p2, "quote": OTHER, "role": None, "reason": "unconfirmed_financial_scope"}]}
    years = {"target": {"period_end": CUR, "fiscal_year": 2024, "status": "verified"}, "prior": {"period_end": PRIOR, "fiscal_year": 2023, "status": "verified"}}
    out = {"ticker": "EXM", "filing": source, "fiscal_metadata": years,
           "questions": [{"question_id": "Q_OPI_001", "question": "Why did operating income change?", "display_status": "Answered",
                          "requirements": [{"requirement_id": "R1", "description": "", "llm_evaluation": {"status": "supported"}}, {"requirement_id": "R2", "description": "", "llm_evaluation": {"status": "supported"}}],
                          "verified_findings": [finding("Operating income", "OperatingIncomeLoss", CUR, 150), finding("Operating income", "OperatingIncomeLoss", PRIOR, 170)],
                          "authorized_explanations": [{"claim": {"claim": "Profit fell because costs rose, says the model."}, "sources": [{"id": p1, "text": QUOTE, "source_url": URL}]}],
                          "structured_reconciliation": {}, "evidence_cards": [{"id": p1, "state": "Authorized", "spans": [QUOTE], "source_url": URL, "section_path": [], "records": []},
                                                                              {"id": p2, "state": "Pending Review", "spans": [OTHER], "source_url": URL, "section_path": [], "records": []}],
                          "model_review": {}, "limitations_follow_up": {"information_gaps": [], "open_questions": [], "execution_error": None, "untraceable_saved_claims": []}}]}
    for change, target in ((structured, data), (record, question), (report, out)):
        if change:
            change(target)
    (folder / "composer").mkdir(parents=True)
    for name, value in (("structured.json", data), ("Q_OPI_001.json", question), ("composer/investigation-report.json", out),
                        ("fiscal-metadata.json", years), ("settings.json", {"cik": 42, "current": CUR, "prior": PRIOR})):
        (folder / name).write_text(json.dumps(value), encoding="utf-8")
    (folder / "EXM.html").write_text(html, encoding="utf-8")
    return folder


def show(folder, **changes):
    """The question as it is shown. Passage ids are shortened to p1 and p2, in the order of the filing."""
    folder = make(folder, **changes)
    shown = json.dumps(P.build(folder)["questions"][0])
    for i, c in enumerate(P.read(folder / "Q_OPI_001.json")["candidates"], 1):
        shown = shown.replace(c["id"], f"p{i}")
    return json.loads(shown)


def reasons(question, kind=None):
    return [g["reason"] for g in question["gaps"] if kind in (None, g["kind"])]


# ---- the four categories

def test_each_item_gets_the_category_it_can_support(tmp_path):
    q = show(tmp_path / "run")
    assert [(f["period"], f["display"], f["how"]) for f in q["facts"]] == [(CUR, "150", "Verified by the engine"), (PRIOR, "170", "Verified by the engine")]
    figure, split = q["calculations"]
    assert (figure["change"], figure["growth"]) == ("−20", "−11.8%")
    assert {x["label"]: x["effect"] for x in split["lines"]} == {"Gross profit": "−10", "Selling expenses": "−10", "Research expenses": "+0"} and split["total"] == "−20"
    assert [(e["id"], e["quotes"], e["verbatim"], e["support"]) for e in q["explanations"]] == [("p1", [QUOTE], True, "supported")]
    assert [(g["id"], g["reason"]) for g in q["gaps"]] == [("p2", "scope")]
    assert (q["numbers"], q["cause"]) == ("verified", "explained")
    for block, category in (("facts", "fact"), ("calculations", "calculation"), ("explanations", "explanation"), ("gaps", "gap")):
        assert {x["category"] for x in q[block]} == {category}


def test_model_text_is_only_in_the_technical_record(tmp_path):
    q = show(tmp_path / "run")
    record = q.pop("record")
    assert ["Model wording of the explanation", "Profit fell because costs rose, says the model."] in record["model_text"]
    assert "says the model" not in json.dumps(q)


def test_amount_from_a_fallback_table_says_so(tmp_path):
    folder = make(tmp_path / "run")
    (folder / "statement-fallback.json").write_text(json.dumps({"used": {"income": {"table": 1}}}), encoding="utf-8")
    assert {f["how"] for f in P.build(folder)["questions"][0]["facts"]} == {"Table found by the fallback reader; amount verified by the engine"}


# ---- what is not certain goes to block 4

def damaged(field, value, name="operating_income", end=CUR):
    return lambda s: [f.update({field: value}) for f in s["validated_facts"] if f["name"] == name and f["period_end"] == end]


@pytest.mark.parametrize("change", [damaged("value", "1500000000"), damaged("value", "-150000000"), damaged("source_url", f"{URL}#OperatingIncomeLoss-1"), damaged("source_url", f"{URL}#missing")])
def test_engine_amount_that_is_not_on_the_page_is_not_a_fact(tmp_path, change):
    def finding_too(report):
        report["questions"][0]["verified_findings"] = []
    q = show(tmp_path / "run", structured=change, report=finding_too)
    assert [f["period"] for f in q["facts"]] == [PRIOR] and q["calculations"] == []
    assert "not_on_page" in reasons(q, "number") and q["numbers"] == "partly"


def test_two_different_readings_are_listed_and_not_used(tmp_path):
    q = show(tmp_path / "run", structured=lambda s: s["validated_facts"].append(fact("operating_income", "OperatingIncomeLoss", CUR, 155)))
    conflict = next(g for g in q["gaps"] if g["reason"] == "conflict")
    assert [x[1] for x in conflict["shown"]] == ["150", "155"]
    assert [f["period"] for f in q["facts"]] == [PRIOR] and q["calculations"] == []


@pytest.mark.parametrize("change", [
    lambda r: r["scope_authorization"][0].update(role=None, reason="unconfirmed_financial_scope"),
    lambda r: r.update(prior_period_excluded_evidence=[r["candidates"][0]["id"]]),
    lambda r: r["scope_authorization"][0].update(quote=QUOTE.replace("decreased", "increased")),
])
def test_passage_that_is_not_authorized_word_for_word_is_not_an_explanation(tmp_path, change):
    q = show(tmp_path / "run", record=change)
    assert q["explanations"] == [] and "p1" in {g.get("id") for g in q["gaps"]} and q["cause"] in ("candidates_waiting", "not_identified")
    text = next(g for g in q["gaps"] if g["kind"] == "cause")
    assert text["label"] == "No sufficient explanation was identified" and "This does not mean that none exists." in text["text"]


def test_passage_the_report_does_not_cite_is_not_an_explanation(tmp_path):
    q = show(tmp_path / "run", report=lambda r: r["questions"][0].update(authorized_explanations=[]))
    assert q["explanations"] == [] and {g.get("id"): g["reason"] for g in q["gaps"]}["p1"] == "not_passed"


def test_similar_line_with_another_concept_is_named_but_not_used(tmp_path):
    lines = [(a, "NetIncomeLossAvailableToCommonStockholdersBasic" if c == "NetIncomeLoss" else c, x, y) for a, c, x, y in LINES]
    folder = make(tmp_path / "run", html=filing(lines), structured=lambda s: s.update(validated_facts=[]))
    value, missing = P.Run(folder, P.read(folder / "composer/investigation-report.json")).value("net_income", CUR)
    assert value is None and missing["reason"] == "definition_pending" and missing["shown"][0][:2] == ["Net income", "120"]


def test_item_without_a_place_is_listed_and_never_lost(tmp_path):
    odd = {"kind": "financial_metric", "metric_id": "odd", "label": "Special ratio", "value": "7.5", "unit": "%", "period": [PRIOR, CUR], "evidence_ids": ["z"], "source_urls": []}
    q = show(tmp_path / "run", report=lambda r: r["questions"][0]["verified_findings"].append(odd))
    assert [g["finding"] for g in q["gaps"] if g["reason"] == "not_reproduced"] == ["odd"]


# ---- breakdowns

def cut(html, verified=(150, 170), stop=()):
    st = S.Statements(html)
    return S.split(st, "income", st.find("income", "OperatingIncomeLoss-0"), {CUR: Decimal(verified[0] * 10**6), PRIOR: Decimal(verified[1] * 10**6)}, stop)


def changed(label, current, prior):
    return [(a, c, current, prior) if a == label else (a, c, x, y) for a, c, x, y in LINES]


def test_breakdown_needs_an_exact_sum_in_both_years():
    assert cut(filing())[1] is None
    assert cut(filing(changed("Research expenses", 41, 40))) == (None, "lines_do_not_add_up")
    assert cut(filing(changed("Research expenses", 40, 41))) == (None, "lines_do_not_add_up")


def test_breakdown_must_equal_the_verified_total():
    assert cut(filing(), verified=(151, 170)) == (None, "total_differs_from_verified_value")
    assert cut(filing(), verified=(170, 150)) == (None, "total_differs_from_verified_value")


def test_breakdown_is_refused_when_a_line_differs_from_its_tag_or_two_sums_fit():
    page, wrong_year = filing(), 'name="us-gaap:SellingExpense" contextRef="y0"'
    assert page.count('name="us-gaap:SellingExpense" contextRef="y1"') == 1
    assert cut(page.replace('name="us-gaap:SellingExpense" contextRef="y1"', wrong_year)) == (None, "line_differs_from_its_tag")
    twice = [("A", "ResearchExpense", 0, 0), ("B", "SellingExpense", 100, 100), ("C", "CostOfRevenue", 100, 100), ("D", "GrossProfit", 100, 100), ("Total", "OperatingIncomeLoss", 100, 100)]
    assert cut(filing(twice + LINES[6:]), verified=(100, 100))[0] is None


def test_breakdown_equals_the_approved_design_sample():
    """The production module and the approved prototype give the same lines for the four sample companies."""
    runs = {**{t: EX / f"v1.2-e2e-paired/runs/primary/F-forced-{t}" for t in ("CF", "DVN", "RTX")}, "SHW": EX / "bc61-final-e2e/live-SHW"}
    if not all((f / f"{t}.html").is_file() for t, f in runs.items()):
        pytest.skip("Saved SEC filings unavailable")
    sample = json.loads((EX / "v1.2-presentation-layer/report-model.json").read_text(encoding="utf-8"))
    count = 0
    for ticker, folder in runs.items():
        st, model = S.Statements((folder / f"{ticker}.html").read_text(encoding="utf-8-sig")), sample[ticker]
        ends = (model["current"], model["prior"])
        known = {(f["metric"], f["period"]): f for q in model["questions"] for f in q["facts"]}
        row = lambda metric, kind: st.find(kind, known[metric, ends[0]]["link"].split("#")[-1]) if (metric, ends[0]) in known else None  # noqa: B023, E731
        for q in model["questions"]:
            for c in (c for c in q["calculations"] if c["kind"] == "decomposition"):
                stops = {"operating_income": ["revenue"], "net_income": ["operating_income", "revenue"]}.get(c["metric"], [])
                stops = [r["row"] for r in (row(m, "income") for m in stops) if r]
                got, why = S.split(st, c["statement"], row(c["metric"], c["statement"]), {e: Decimal(known[c["metric"], e]["value_usd"]) for e in ends}, stops)
                assert why is None, (ticker, q["id"], why)
                sales = row("revenue", "income")["label"] if c["mode"] == "margin" else None
                mine = {(x["label"], str(x["current"]), str(x["prior"]), x["sign"]) for x in got["lines"] if x["label"] != sales}
                assert mine == {(x["label"], x["raw_current"], x["raw_prior"], x["sign"]) for x in c["lines"] + c["rest"]}
                count += len(mine)
    assert count == 136


# ---- the switch and the workflow step

@pytest.mark.parametrize("value", [None, "", "classic", "on", "1", "Four categories"])
def test_off_unless_the_switch_says_four(tmp_path, monkeypatch, value):
    monkeypatch.delenv(P.SWITCH, raising=False)
    if value is not None:
        monkeypatch.setenv(P.SWITCH, value)
    monkeypatch.setattr(P.subprocess, "run", lambda *a, **k: pytest.fail("started although the switch is off"))
    folder = make(tmp_path / "run")
    assert P.write_after_report(folder) is None and not (folder / P.FILE).exists()


def test_on_writes_one_file_and_leaves_the_report_unchanged(tmp_path, monkeypatch):
    monkeypatch.setenv(P.SWITCH, "four")
    folder = make(tmp_path / "run")
    report = folder / "composer/investigation-report.json"
    before = {p.relative_to(folder): p.read_bytes() for p in folder.rglob("*") if p.is_file()}
    assert P.write_after_report(folder) == "written"
    after = {p.relative_to(folder): p.read_bytes() for p in folder.rglob("*") if p.is_file()}
    assert set(after) - set(before) == {Path(P.FILE)} and all(after[k] == v for k, v in before.items())
    data = json.loads(after[Path(P.FILE)])
    assert data["report_sha256"] == hashlib.sha256(report.read_bytes()).hexdigest() and P.dumps(P.build(folder)).encode() == after[Path(P.FILE)]


@pytest.mark.parametrize("code, timeout, state", [("raise SystemExit(3)", 60, "failed"), ("import time; time.sleep(60)", 1, "failed (TimeoutExpired)")])
def test_a_failure_or_a_hang_never_stops_the_run(tmp_path, monkeypatch, code, timeout, state):
    monkeypatch.setenv(P.SWITCH, "four")
    folder, script = make(tmp_path / "run"), tmp_path / "broken.py"
    script.write_text(code, encoding="utf-8")
    assert P.write_after_report(folder, script=script, timeout=timeout) == state and not (folder / P.FILE).exists()


def test_the_api_key_is_not_passed_on(tmp_path, monkeypatch):
    monkeypatch.setenv(P.SWITCH, "four")
    monkeypatch.setenv("OPENAI_API_KEY", "placeholder-not-a-key")
    script = tmp_path / "look.py"
    script.write_text("import os, pathlib, sys; pathlib.Path(sys.argv[1], 'seen.txt').write_text(str('OPENAI_API_KEY' in os.environ))", encoding="utf-8")
    assert P.write_after_report(tmp_path, script=script) == "written" and (tmp_path / "seen.txt").read_text() == "False"
    assert os.environ["OPENAI_API_KEY"] == "placeholder-not-a-key"


def test_workflow_writes_the_report_first(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(workflow.engine, "generate_report", lambda out: calls.append("report"))
    monkeypatch.setattr(workflow, "write_report", lambda out, target: calls.append("composer"))
    monkeypatch.setattr(workflow, "write_after_report", lambda out: calls.append("four categories"))
    monkeypatch.setattr(workflow.engine, "dump", lambda *a: calls.append("trace"))
    state = {"execution": type("Context", (), {"out": tmp_path})(), "trace": (), "question_traces": []}
    workflow.report_composer(state)
    assert calls == ["report", "composer", "four categories", "trace"]


def test_no_model_and_no_network_in_the_new_modules():
    for module, mentions in ((P, ["OPENAI_API_KEY"]), (S, []), (R, [])):     # P names the key only to remove it from the child process
        source = Path(module.__file__).read_text(encoding="utf-8")
        assert re.findall(r"openai\w*", source, re.I) == mentions and not re.search(r"urlopen|import requests|httpx|socket|load_dotenv", source)


def test_wording_makes_no_claim_about_the_filing_or_the_cause(tmp_path):
    q = show(tmp_path / "run", report=lambda r: r["questions"][0].update(authorized_explanations=[]))
    calculated = " ".join(t for k, t in q["summary"] if k == "calculation")
    assert "arithmetic contributions" in calculated and not re.search(r"\b(because|due to|driven|caused|reason)\b", calculated)
    fixed = json.dumps([P.NUMBER_GAPS, P.PASSAGE_GAPS, P.CAUSE_TEXT, S.REFUSALS])
    assert not re.search(r"(filing|company|management) (does not|did not|has not) (explain|disclose|say)", fixed)


def test_input_is_not_modified(tmp_path):
    folder = make(tmp_path / "run")
    report = P.read(folder / "composer/investigation-report.json")
    saved = copy.deepcopy(report)
    P.build(folder, report)
    assert report == saved


# ---- B10: a saved authorization is a claim, the current rules decide

def test_the_decision_is_made_by_the_engine_without_a_model_call(tmp_path, monkeypatch):
    monkeypatch.setattr(engine, "ChatOpenAI", lambda *a, **k: pytest.fail("model call"))
    monkeypatch.setattr(engine, "urlopen", lambda *a, **k: pytest.fail("network"))
    original = engine.invoke
    q = show(tmp_path / "run")
    assert q["record"]["recheck"] == [["p1", "used", "accepted (direct)"]] and q["cause"] == "explained" and engine.invoke is original


def test_every_rule_file_is_part_of_the_version_check():
    """The app does not show a four-category file made with other rules; the list must hold every module that decides."""
    used = [engine.question_authorization, engine.question_mini, engine.question_sol, engine.authorization_role, engine.investigation_scope, engine.metric_check, engine.metric_governance,
            engine.basis_check, engine.income_statement_basis, engine.measure_check.decide, engine.router.objective, engine.structured.find_statements, engine.expand_context, R.recheck, P.strength]
    files = {Path(sys.modules[f.__module__].__file__).resolve().relative_to(ROOT / "scripts").as_posix() for f in used}
    assert files == set(R.RULE_FILES) == set(R.rule_files())


def withdrawn(q, reason):
    item = next(g for g in q["gaps"] if g.get("id") == "p1")
    return q["explanations"] == [] and item["reason"] == reason and item["used_by_run"] and item["history"] == P.WITHDRAWN and not item["low"] and item["quotes"]


def no_prior_year(folder):
    (folder / "fiscal-metadata.json").write_text("{}", encoding="utf-8")


@pytest.mark.parametrize("damage", [
    no_prior_year, lambda f: (f / "EXM.html").write_text(filing().replace("In 2024, ", "During 2024, "), encoding="utf-8"),
    lambda f: (f / "Q_OPI_001.json").write_text((f / "Q_OPI_001.json").read_text(encoding="utf-8").replace('"mini"', '"lost"'), encoding="utf-8")])
def test_a_decision_that_cannot_be_repeated_is_not_used(tmp_path, damage):
    folder = make(tmp_path / "run")
    damage(folder)
    q = P.build(folder)["questions"][0]
    item = next(g for g in q["gaps"] if g["kind"] == "passage" and g["used_by_run"])
    assert q["explanations"] == [] and item["reason"] == "not_rechecked" and item["history"] == P.WITHDRAWN and q["cause"] == "unconfirmed"


def test_a_rule_added_later_applies_to_a_saved_run(tmp_path, monkeypatch):
    """The rule is changed in the engine only: the presentation holds no copy of it."""
    monkeypatch.setattr(engine, "metric_check", lambda *a: (None, "financial_metric_mismatch", {}))
    assert withdrawn(show(tmp_path / "run"), "measure")


def test_the_check_never_adds_an_explanation(tmp_path):
    """The run rejected the passage, the current rules would accept it: it stays in block 4."""
    q = show(tmp_path / "run", record=lambda r: r["scope_authorization"][0].update(role=None, reason="unconfirmed_financial_scope"))
    assert q["explanations"] == [] and next(g for g in q["gaps"] if g.get("id") == "p1")["reason"] == "scope"


SAVED = [  # run, question, end of the passage id, where the passage is now, status of the reason
    ("final-e2e/live-VZ", "Q_NET_001", "p0263", "basis", "related"),                          # BC-82: made before the accounting basis rule
    ("bc61-final-e2e/live-MDLZ", "Q_REV_001", "p0349", "measure", "unconfirmed"),             # BC-82: made before the measure rule
    ("s3-gap-validation/live", "Q_REV_001", "p0698", "scope", "candidates_waiting"),          # made before the scope check
    ("stage6c-mvp-live/nvda-live", "Q_REV_001", "p0698", "not_rechecked", "unconfirmed"),     # no record of the prior fiscal year
    ("demo-sbux/live-SBUX", "Q_REV_001", "p0272", "cause_open", "unconfirmed"),               # BC-83: only states the change
    ("bc62-mdlz-e2e-attempt2/live-MDLZ", "Q_REV_001", "p0343", "cause_open", "unconfirmed"),  # BC-83
    ("demo-sbux/live-SBUX", "Q_OPI_001", "p0273", "related", "related"),                      # BC-84: explains operating margin
    ("v1.2-e2e-paired/runs/primary/F-forced-RTX", "Q_INT_001", "p0311", "related", "related"),  # BC-84: explains interest expense, net
    ("demo-sbux/live-SBUX", "Q_OPM_001", "p0273", "supported", "explained"),
    ("demo-sbux/live-SBUX", "Q_INT_001", "p0292", "supported", "explained"),
    ("bc62-mdlz-e2e-attempt2/live-MDLZ", "Q_OPI_001", "p0351", "partial", "partly_explained"),
    ("v1.2-sbux-year-and-retrieval-live/live-SBUX", "Q_NPM_001", "p0272", "input", "related"),    # BC-88: only states that revenue increased
    ("v1.2-sbux-year-and-retrieval-live/live-SBUX", "Q_NPM_001", "p0279", "related", "related"),  # BC-88: explains revenue
    ("v1.2-sbux-year-and-retrieval-live/live-SBUX", "Q_REV_001", "p0279", "supported", "explained"),
]


@pytest.fixture(scope="module")
def saved_runs():
    cache = {}

    def get(name):
        if not any("prior" not in p.name for p in (EX / name).glob("*.html")):
            pytest.skip("Saved SEC filings unavailable")
        if name not in cache:
            cache[name] = {q["question_id"]: q for q in P.build(EX / name, P.compose_run(EX / name))["questions"]}
        return cache[name]
    return get


@pytest.mark.parametrize("run, qid, passage, place, cause", SAVED)
def test_reviewed_quotations_of_saved_runs(saved_runs, run, qid, passage, place, cause):
    q = saved_runs(run)[qid]
    found = [e["support"] for e in q["explanations"] if e["id"].endswith(passage)] + [g["reason"] for g in q["gaps"] if (g.get("id") or "").endswith(passage)]
    assert (found, q["cause"]) == ([place], cause)
    if place not in ("supported", "partial"):
        assert next(g for g in q["gaps"] if (g.get("id") or "").endswith(passage))["used_by_run"]


# ---- B10: is it a reason, or only a change? Only the second review can say so

@pytest.mark.parametrize("second, place, cause", [
    (sol(), "supported", "explained"), (sol("partial"), "partial", "partly_explained"), (None, "cause_open", "unconfirmed"),
    (sol(basis="consolidated_operating_margin"), "related", "related")])
def test_only_a_confirmed_reason_is_an_explanation(tmp_path, second, place, cause):
    q = show(tmp_path / "run", record=lambda r: r.update(sol=second))
    assert ([e["support"] for e in q["explanations"]] + [g["reason"] for g in q["gaps"] if g.get("id") == "p1"], q["cause"]) == ([place], cause)


def test_the_relevance_given_by_the_first_review_is_not_a_reason(tmp_path):
    for i, role in enumerate(("direct", "partial")):
        q = show(tmp_path / str(i), record=lambda r, role=role: r.update(sol=None, mini=mini(role=role)))
        assert q["explanations"] == [] and "may only state the change" in next(g["text"] for g in q["gaps"] if g.get("id") == "p1")


@pytest.mark.parametrize("basis, place", [("consolidated_operating_income", "no_reason"), ("segment_profit", "other_subject")])
def test_no_reason_and_other_subject_are_told_apart(tmp_path, basis, place):
    def rejected(r):
        r.update(sol=sol("none", basis), scope_authorization=r["scope_authorization"][1:])
    q = show(tmp_path / "run", record=rejected, report=lambda r: r["questions"][0].update(authorized_explanations=[]))
    assert next(g for g in q["gaps"] if g.get("id") == "p1")["reason"] == place


def test_a_partial_explanation_says_so(tmp_path):
    q = show(tmp_path / "run", record=lambda r: r.update(sol=sol("partial")))
    assert ["explanation", f"Partial explanation, in the company's own words: “{QUOTE}”"] in q["summary"]
    assert ["gap", "The explanation covers only part of the change. See item 4.1."] in q["summary"]


# ---- B10: every reference leads to an item about the same thing

def references(q):
    """Numbers named in the summary and in the list of missing amounts, without quotations."""
    texts = [re.sub("“.*?”", "", t) for _, t in q["summary"]] + [g["see"] or "" for g in q["gaps"]]
    return {n for t in texts for part in re.findall(r"items? (4\.\d+(?:(?:, | and | to )4\.\d+)*)", t) for n in re.findall(r"4\.\d+", part)} | {x[3] for x in q["absent"] if x[3]}


STATES = [
    (lambda s: s["validated_facts"].append(fact("operating_income", "OperatingIncomeLoss", PRIOR, 171)), "conflict", "Conflicting values"),
    (lambda s: s.update(validated_facts=[f for f in s["validated_facts"] if (f["name"], f["period_end"]) != ("operating_income", PRIOR)]), "not_verified", "Not verified"),
    (lambda s: [f.update(value="1710000000") for f in s["validated_facts"] if (f["name"], f["period_end"]) == ("operating_income", PRIOR)], "not_on_page", "Not verified"),
]


@pytest.mark.parametrize("change, reason, state", STATES)
def test_a_missing_amount_names_its_state_and_its_item(tmp_path, change, reason, state):
    q = show(tmp_path / "run", structured=change, report=lambda r: r["questions"][0]["verified_findings"].pop())
    (line, end, shown, number), = q["absent"]
    item = next(g for g in q["gaps"] if g["no"] == number)
    assert (line, end, shown) == ("operating_income", PRIOR, state)
    assert (item["reason"], item["metric"], item["periods"], item["about"]) == (reason, "operating_income", [PRIOR], "Operating income, FY2023")


@pytest.mark.parametrize("reason, state", [("definition_pending", "Pending review"), ("different_definition", "Not available")])
def test_a_line_with_another_definition_is_not_called_unverified(reason, state):
    run = type("Run", (), {"current": CUR, "prior": PRIOR})()
    gaps = [{**P.gap("number", reason, "", "", "", metric="net_income", periods=[PRIOR]), "no": "4.1"}]
    assert P.absent(run, [{"metric": "net_income", "name": "", "period": CUR}], ["net_income"], gaps) == [["net_income", PRIOR, state, "4.1"]]


def test_a_year_nobody_asked_for_has_no_reference(tmp_path):
    """BC-85: such cells said "See block 4" although nothing was waiting there."""
    extra = lambda r: r["questions"][0]["verified_findings"].append(finding("Revenue", "Revenues", CUR, 1000))  # noqa: E731
    q = show(tmp_path / "run", report=extra)
    assert q["absent"] == [["revenue", PRIOR, "Not requested", None]] and reasons(q, "number") == []


def test_items_are_numbered_in_reading_order_and_references_exist(tmp_path, saved_runs):
    for q in [show(tmp_path / "run", record=lambda r: r.update(sol=None)), *saved_runs("demo-sbux/live-SBUX").values(), *saved_runs("final-e2e/live-VZ").values()]:
        assert [g["no"] for g in q["gaps"]] == [f"4.{i}" for i in range(1, len(q["gaps"]) + 1)]
        assert [g["low"] for g in q["gaps"]] == sorted(g["low"] for g in q["gaps"])
        assert references(q) <= {g["no"] for g in q["gaps"]}
        if q["cause"] in P.CAUSE_TEXT:
            assert references(q)


def test_references_are_short():
    item = lambda *n: [{"no": f"4.{i}"} for i in n]  # noqa: E731
    assert [P.items(item(*n)) for n in ((2,), (2, 3), (2, 3, 4), (1, 3, 4))] == ["item 4.2", "items 4.2 and 4.3", "items 4.2 to 4.4", "items 4.1, 4.3 and 4.4"]


# ---- B10: rounding is disclosed where it can be seen

@pytest.mark.parametrize("parts, total, note", [
    (["43.6%", "29.6%", "17.3%", "6.1%", "3.3%"], "100.0%", "Rounding: the rounded figures shown give 99.9%; the unrounded amounts give 100.0%."),
    (["50.0%", "50.0%"], "100.0%", None), (["+978.9", "+184.0", "−154.7"], "+1,008.2", None),
    (["7.90%", "−14.95%"], "−7.04 pp", "Rounding: the rounded figures shown give −7.05 pp; the unrounded amounts give −7.04 pp.")])
def test_rounding_is_disclosed_only_when_the_figures_do_not_add_up(parts, total, note):
    assert P.rounding(parts, total) == note


def test_every_shown_sum_adds_up_or_says_why(saved_runs):
    disclosed = 0
    for q in [*saved_runs("demo-sbux/live-SBUX").values(), *saved_runs("final-e2e/live-VZ").values()]:
        for c in (c for c in q["calculations"] if c["kind"] == "split"):
            shown = sum(P.shown_value(x["effect"]) for x in c["lines"]) + (P.shown_value(c["rest_effect"]) if c["rest"] else 0)
            assert (shown == P.shown_value(c["total"])) == (c["rounding"] is None)
            disclosed += c["rounding"] is not None
    assert disclosed


# ---- a review that failed (BC-86) ------------------------------------------------------------------------------

def failed(record):
    record.pop("sol"), record.pop("scope_authorization")
    record["evaluation_error"] = "TimeoutError: stub"


def nothing_authorized(report):
    report["questions"][0]["authorized_explanations"] = []
    report["questions"][0]["evidence_cards"] = []


def test_a_review_that_failed_is_not_reported_as_a_search_without_a_result(tmp_path):
    q = show(tmp_path / "run", record=failed, report=nothing_authorized)
    assert q["cause"] == "not_examined" and q["explanations"] == []
    reasons = {g["id"]: g["reason"] for g in q["gaps"] if g["kind"] == "passage"}
    assert reasons == {"p1": "unfinished"}
    text = json.dumps(q["gaps"]) + json.dumps(q["summary"])
    assert "did not finish" in text and "None was confirmed" not in text and "did not pass the later checks" not in text


def test_a_review_that_finished_still_reports_the_search(tmp_path):
    def none_found(record):
        record["sol"]["parsed"]["claims"], record["scope_authorization"] = [], []
    q = show(tmp_path / "run", record=none_found, report=nothing_authorized)
    assert q["cause"] == "not_identified" and "None was confirmed" in json.dumps(q["gaps"])


# ---- BC-88: net margin. Arithmetic, explanations of related numbers and explanations of net margin itself are three things

MARGIN = "In our consolidated financial results, net margin decreased due to higher cost of sales."
DIRECT = engine.DIRECT_REQUIREMENT["Q_NPM_001"]                    # asked for with S3_SECOND_REVIEW=on


def margin_run(folder, asked=P.ACCEPTS_INPUTS["Q_NPM_001"], structured=None, operating_income=None):
    """The synthetic run with the net margin question added. Its passage names net margin and both reviews accept it."""
    make(folder, html=filing().replace("</body>", f"<p>{MARGIN} The year was 2024.</p></body>"), structured=structured, record=operating_income)
    report = P.read(folder / "composer/investigation-report.json")
    p3 = next(d["id"] for d in engine.paragraphs((folder / "EXM.html").read_text(encoding="utf-8"), report["filing"]) if MARGIN in d["text"])
    record = {"candidates": [{"id": p3, "text": f"{MARGIN} The year was 2024.", "section_path": ["Item 7. MD&A"], "source_url": URL}], "mini": mini(quote=MARGIN),
              "sol": sol(basis="consolidated_net_margin", target="consolidated_net_margin", quote=MARGIN), "mini_input": {"required_evidence": [{"requirement_id": "R2", "description": asked}]},
              "scope_authorization": [{"id": p3, "quote": MARGIN, "role": "direct", "reason": "explicit_consolidated"}]}
    record["mini"]["parsed"]["passages"].pop("p2")
    question = {**copy.deepcopy(report["questions"][0]), "question_id": "Q_NPM_001", "question": "Why did net margin change?", "verified_findings": [],
                "authorized_explanations": [{"claim": {"claim": "The model's sentence."}, "sources": [{"id": p3, "text": MARGIN, "source_url": URL}]}],
                "evidence_cards": [{"id": p3, "state": "Authorized", "spans": [MARGIN], "source_url": URL, "section_path": [], "records": []}]}
    report["questions"].append(question)
    (folder / "Q_NPM_001.json").write_text(json.dumps(record), encoding="utf-8")
    (folder / "composer/investigation-report.json").write_text(json.dumps(report), encoding="utf-8")
    return {q["question_id"]: q for q in P.build(folder)["questions"]}


def test_net_margin_effects_add_up_exactly_in_both_orders(tmp_path):
    q = margin_run(tmp_path / "run")["Q_NPM_001"]
    item, = [c for c in q["calculations"] if c["kind"] == "effects"]
    shown = {x["metric"]: (x["change"], x["effect"], x["other_order"]) for x in item["rows"]}
    assert shown == {"revenue": ("+100", "−1.44", "−1.33"), "net_income": ("−10", "−1.00", "−1.11")} and item["total"] == "−2.44"      # 120 / 1,000 and 130 / 900
    total = (P.Fraction(120, 1000) - P.Fraction(130, 900)) * 100
    assert all(sum(P.Fraction(x[k]) for x in item["rows"]) == total == P.Fraction(item["exact_total"]) for k in ("exact", "exact_other_order"))
    assert ["calculation", "Arithmetic effect on net margin: revenue −1.44 pp, net income (parent company share) −1.00 pp."] in q["summary"]


def test_no_effect_is_shown_without_all_four_amounts(tmp_path):
    def lose(s):
        s["validated_facts"] = [f for f in s["validated_facts"] if (f["name"], f["period_end"]) != ("net_income", PRIOR)]
    q = margin_run(tmp_path / "run", structured=lose)["Q_NPM_001"]
    assert not [c for c in q["calculations"] if c["kind"] == "effects"] and "missing_input" in reasons(q, "calculation")


@pytest.mark.parametrize("asked, place, cause", [
    (P.ACCEPTS_INPUTS["Q_NPM_001"], "input", "related"), (None, "input", "related"), (DIRECT, "supported", "explained")])
def test_a_requirement_that_accepted_inputs_does_not_confirm_a_reason_for_net_margin(tmp_path, asked, place, cause):
    q = margin_run(tmp_path / "run", asked)["Q_NPM_001"]
    assert ([e["support"] for e in q["explanations"]] + reasons(q, "passage"), q["cause"]) == ([place], cause)
    if place == "input":
        item = next(g for g in q["gaps"] if g["kind"] == "passage")
        assert item["used_by_run"] and item["quotes"] == [MARGIN] and not item["low"]


def test_related_numbers_keep_their_own_names_and_states(tmp_path):
    done = margin_run(tmp_path / "run")
    related = {x["question_id"]: x for x in done["Q_NPM_001"]["related_explanations"]}
    assert {k: x["state"] for k, x in related.items()} == {"Q_OPM_001": "not_in_this_run", "Q_OPI_001": "explained", "Q_NET_001": "not_in_this_run", "Q_REV_001": "not_in_this_run"}
    assert related["Q_OPI_001"]["explanations"] == done["Q_OPI_001"]["explanations"] and related["Q_OPI_001"]["explanations"][0]["subject"] == "operating income"
    assert "related_explanations" not in done["Q_OPI_001"] and not [c for c in done["Q_OPI_001"]["calculations"] if c["kind"] == "effects"]
    assert ["explanation", "For related numbers, not for net margin itself: block 3 quotes the company's explanation of operating income."] in done["Q_NPM_001"]["summary"]


@pytest.mark.parametrize("change, state", [(lambda r: r.update(sol=None), "not_confirmed"), (lambda r: r.update(evaluation_error="x", scope_authorization=[]), "not_examined")])
def test_only_a_confirmed_explanation_is_used_for_a_related_number(tmp_path, change, state):
    q = margin_run(tmp_path / "run", operating_income=change)["Q_NPM_001"]
    row = next(x for x in q["related_explanations"] if x["question_id"] == "Q_OPI_001")
    assert (row["state"], row["explanations"]) == (state, []) and not any("For related numbers" in t for _, t in q["summary"])


def test_the_question_bank_still_has_the_requirement_known_here():
    """If the requirement of the net margin question is changed, ACCEPTS_INPUTS must keep the old text: saved runs were reviewed with it."""
    bank = json.loads((ROOT / "scripts/s3_components/data/question-bank-s3-draft.json").read_text(encoding="utf-8"))["questions"]
    texts = [r["description"] for r in bank["Q_NPM_001"]["required_evidence"] if r["requirement_id"] == "R2"]
    assert texts == [P.ACCEPTS_INPUTS["Q_NPM_001"]]
