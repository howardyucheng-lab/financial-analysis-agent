"""Phase 2: the four-category view. Off by default; page, Markdown and download agree."""

import hashlib
import io
import json
import re
import shutil
import zipfile
from types import SimpleNamespace

import pytest

pytest.importorskip("streamlit")
from bs4 import BeautifulSoup  # noqa: E402
from s3_ui import categories as cat  # noqa: E402
from s3_ui import export, report_md, review, run_store, theme  # noqa: E402
from s3_ui.pages import category_view  # noqa: E402
from streamlit.testing.v1 import AppTest  # noqa: E402

RUNS = [e["run_id"] for e in run_store.load_catalog()]
FINGERPRINT = {"matches_freeze": True, "computed_runtime": "x" * 64, "frozen_runtime": "x" * 64}
TITLES = [title for _, _, title in cat.CATEGORIES.values()]


def four(monkeypatch):
    monkeypatch.setenv(cat.SWITCH, "four")


def service(run):
    return review.ReviewService(run, runtime="test")


def copy_run(tmp_path, change=None, run_id="SBUX-382dd147"):
    """A demo folder whose presentation.json can be damaged or removed."""
    demo = tmp_path / "demo"
    shutil.copytree(run_store.DEMO_DIR / run_id, demo / run_id)
    shutil.copyfile(run_store.DEMO_DIR / "catalog.json", demo / "catalog.json")
    if change:
        change(demo / run_id / "composer/presentation.json")
    return run_store.load_demo(run_id, demo)


@pytest.mark.parametrize("value", [None, "", "classic", "on", "1"])
def test_classic_view_unless_the_switch_says_four(monkeypatch, value):
    monkeypatch.delenv(cat.SWITCH, raising=False)
    if value is not None:
        monkeypatch.setenv(cat.SWITCH, value)
    run = run_store.load_demo("SBUX-382dd147")
    assert run.presentation and cat.shown(run, "Q_OPM_001") is None
    text = report_md.review_edition(service(run), FINGERPRINT)
    assert "**Direct answer**" in text and not any(t in text for t in TITLES)


@pytest.mark.parametrize("run_id", RUNS)
def test_every_question_has_four_blocks_and_page_equals_markdown(monkeypatch, run_id):
    four(monkeypatch)
    run = run_store.load_demo(run_id)
    pieces = []
    monkeypatch.setattr(category_view, "html_block", pieces.append)
    for q in run.questions:
        shown = cat.shown(run, q["question_id"])
        assert [b.category for b in cat.document(run, shown)] == list(cat.CATEGORIES)
        pieces.clear()
        category_view.render_categories(run, shown, lambda _: "")
        category_view.render_record(run, shown, lambda _: "")
        soup = BeautifulSoup("".join(pieces), "html.parser")
        markdown = "\n".join(cat.to_markdown(run, shown))
        page_links = {a["href"] for a in soup.find_all("a")}
        assert page_links == set(re.findall(r"\]\((https?://[^)\s]+)\)", markdown))
        assert words(soup.get_text(" ")) == words(markdown_text(markdown)), q["question_id"]


def markdown_text(text: str) -> str:
    text = re.sub(r"\]\(https?://[^)\s]+\)", " ", text)
    text = re.sub(r"^_(.+)_$", r"\1", text, flags=re.M)  # emphasis around a folded title
    text = re.sub(r"^\| (?:-+:? ?\| ?)+$", " ", text, flags=re.M).replace("<br>", " ")
    lines = [x for x in text.split("\n") if not x.startswith("Status: **")]
    return "\n".join(lines).replace(
        "Technical record\n\n**Technical record.**", "Technical record Technical record.", 1
    )


def words(text: str) -> list[str]:
    return re.findall(r"\w+", text)


def test_fixed_text_of_every_demo_result(monkeypatch):
    """No causal words among the calculations, and never "the filing has no explanation"."""
    four(monkeypatch)
    causal = re.compile(r"\b(because|due to|driven|caused|resulted|led to)\b", re.I)
    absolute = re.compile(
        r"(filing|company|management) (does not|did not) (explain|disclose|say)", re.I
    )
    for run_id in RUNS:
        run = run_store.load_demo(run_id)
        for q in run.questions:
            shown = cat.shown(run, q["question_id"])
            for kind, text in cat.summary(shown):
                text = re.sub("“[^”]*”", "", text) if kind == "explanation" else text
                assert not absolute.search(text)
                assert kind != "calculation" or not causal.search(text), text
            for block in cat.document(run, shown):
                own = " ".join(f"{x.lead} {x.text}" for x in block.items if isinstance(x, cat.Text))
                assert not absolute.search(own)
                assert block.category != "calculation" or not causal.search(own)
            if not shown["explanations"] and shown["cause"] not in (
                "not_applicable",
                "not_examined",
            ):
                assert "No sufficient explanation was identified" in json.dumps(shown["gaps"])


@pytest.mark.parametrize("run_id", ["SBUX-382dd147", "MDLZ-da2f8ed9"])
def test_net_margin_keeps_three_kinds_of_information_apart(monkeypatch, run_id):
    """BC-88: arithmetic, explanations of related numbers, explanations of net margin itself."""
    four(monkeypatch)
    run = run_store.load_demo(run_id)
    shown = cat.shown(run, "Q_NPM_001")
    blocks = {b.category: b.items for b in cat.document(run, shown)}
    effects = next(c for c in shown["calculations"] if c["kind"] == "effects")
    table = next(x for x in blocks["calculation"] if isinstance(x, cat.Table) and x.total)
    assert [row[0].text for row in table.rows] == [x["name"] for x in effects["rows"]] + ["Total"]
    leads = [x.lead for x in blocks["explanation"] if isinstance(x, cat.Text) and x.lead]
    assert leads[:2] == ["Explanations of net margin itself.", "Explanations of related numbers."]
    names = ("Operating margin", "Operating income", "Net income", "Revenue")
    assert len(leads) == 6 and all(sum(x.startswith(n) for x in leads) == 1 for n in names)
    quoted = [x.text for x in blocks["explanation"] if isinstance(x, cat.Quote)]
    own = cat.shown(run, "Q_OPM_001")["explanations"]
    assert own and all(text in quoted for e in own for text in e["quotes"])
    for q in run.questions:
        text = "\n".join(cat.to_markdown(run, cat.shown(run, q["question_id"])))
        assert ("Explanations of related numbers." in text) is (q["question_id"] == "Q_NPM_001")


LABEL = re.compile(r"^(?:\*\*|_)(4\.\d+)(?: to (4\.\d+))?", re.M)
REFERENCE = re.compile(r"[Ss]ee items? (4\.\d+)((?:, 4\.\d+)*)(?: (and|to) (4\.\d+))?")


def number(text: str) -> int:
    return int(text.split(".")[1])


@pytest.mark.parametrize("run_id", RUNS)
def test_every_reference_leads_to_an_item_about_the_same_thing(monkeypatch, run_id):
    """BC-85: seven cells said "See block 4", four questions had nothing there."""
    four(monkeypatch)
    run = run_store.load_demo(run_id)
    for q in run.questions:
        shown = cat.shown(run, q["question_id"])
        text = "\n".join(cat.to_markdown(run, shown)).split("### Technical record")[0]
        assert "block 4" not in text.lower()
        items = {number(g["no"]): g for g in shown["gaps"]}
        listed = set()
        for first, last in LABEL.findall(text.split("### 4. ")[1]):
            listed |= set(range(number(first), number(last or first) + 1))
        assert listed == set(items), q["question_id"]
        named = set()
        for first, middle, word, last in REFERENCE.findall(re.sub("“[^”]*”", "", text)):
            one = [number(x) for x in re.findall(r"4\.\d+", f"{first} {middle} {last}")]
            named |= set(range(one[0], one[-1] + 1)) if word == "to" else set(one)
        assert named <= set(items)
        if "Nothing is waiting for review." in text:
            assert not named and not items
        for line, year, state, found in shown["absent"]:
            if state == "Not requested":
                assert found is None
                continue
            g = items[number(found)]
            assert g["metric"] == line and year in g["periods"] and g["text"] and g["about"]


def test_what_is_not_confirmed_is_never_called_supported(monkeypatch):
    """BC-82 to BC-84: the badge, the summary and block 3 follow the current rules."""
    four(monkeypatch)
    expected = {
        ("VZ-bb9bd377", "Q_NET_001"): "Related measure only",
        ("SBUX-382dd147", "Q_REV_001"): "Explanation not confirmed",
        ("SBUX-382dd147", "Q_OPI_001"): "Related measure only",
        ("SBUX-382dd147", "Q_OPM_001"): "Supported explanation",
        ("MDLZ-da2f8ed9", "Q_OPI_001"): "Partial explanation",
    }
    for (run_id, qid), badge in expected.items():
        run = run_store.load_demo(run_id)
        shown = cat.shown(run, qid)
        text = "\n".join(cat.to_markdown(run, shown))
        third = text.split("### 3. ")[1].split("### 4. ")[0]
        assert cat.cause_badge(shown)[0] == badge
        assert (badge + ".**" in third) == (
            badge in ("Supported explanation", "Partial explanation")
        )
        if badge not in ("Supported explanation", "Partial explanation"):
            assert "None confirmed. See item 4." in third and ">" not in third
            assert "The saved run used this passage as an explanation." in text


def test_a_missing_amount_shows_its_state_and_item():
    """States that no demo result has."""
    f = {"metric": "revenue", "name": "Revenue", "printed_label": "Revenue", "period": "b"}
    f |= {"display": "1", "link": "https://x", "how": "Verified by the engine"}
    data = {"current": "b", "prior": "a", "years": {"a": "FY1", "b": "FY2"}}
    run = SimpleNamespace(presentation=data)
    other = {**f, "metric": None, "name": "Cash", "period": "a"}
    for state in ("Conflicting values", "Not verified", "Not available", "Pending review"):
        q = {"facts": [f, other], "gaps": [], "absent": [["revenue", "a", state, "4.1"]]}
        q["absent"].append(["Cash", "b", "Not requested", None])
        table = cat._facts(run, q)[0]
        assert [c.text for r in table.rows for c in r] == [
            "Revenue", "1", state, f["how"], "Cash", "Not requested", "1", f["how"],
        ]  # fmt: skip
        assert table.rows[0][2].note == "See item 4.1" and not table.rows[1][1].note


def damage(text: str):
    return lambda path: path.write_text(text, encoding="utf-8")


def other_report(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    path.write_text(json.dumps({**data, "report_sha256": "0" * 64}), encoding="utf-8")


def older_rules(path):
    """Made before a rule was changed: the decisions in it may no longer hold (BC-82)."""
    data = json.loads(path.read_text(encoding="utf-8"))
    data["rule_files"]["s3_accounting_basis.py"] = "0" * 64
    path.write_text(json.dumps(data), encoding="utf-8")


def without(key):
    def change(path):
        data = json.loads(path.read_text(encoding="utf-8"))
        path.write_text(json.dumps({k: v for k, v in data.items() if k != key}), encoding="utf-8")

    return change


@pytest.mark.parametrize(
    "change",
    [
        lambda p: p.unlink(),
        damage("{not json"),
        damage("[]"),
        other_report,
        older_rules,
        without("rule_files"),
        without("presentation_version"),
    ],
)
def test_without_usable_data_the_classic_view_and_a_note_are_shown(monkeypatch, tmp_path, change):
    run = copy_run(tmp_path, change)
    monkeypatch.delenv(cat.SWITCH, raising=False)
    classic = report_md.review_edition(service(run), FINGERPRINT)
    four(monkeypatch)
    text = report_md.review_edition(service(run), FINGERPRINT)
    assert run.presentation == {} and text.count(cat.UNAVAILABLE) == len(run.questions)
    assert text.replace(cat.UNAVAILABLE + "\n\n", "") == classic


def test_download_holds_the_same_four_categories(monkeypatch):
    four(monkeypatch)
    svc = service(run_store.load_demo("UNP-1c7a5f6b"))
    name, data = export.markdown_report(svc)
    text = data.decode("utf-8")
    assert all(
        text.count(f"### {n}. {t}") == len(svc.run.questions) for n, _, t in cat.CATEGORIES.values()
    )
    assert text.index("# Appendix: original AI analysis") > text.rindex(f"### 4. {TITLES[3]}")
    original = (svc.run.folder / "composer/investigation-report.md").read_bytes()
    assert data.endswith(original)
    decided = SimpleNamespace(
        decided=True, state="approved", label="Approved", current=None, superseded=[]
    )
    monkeypatch.setattr(svc, "report_status", lambda: decided)
    _, package = export.review_package(svc)
    with zipfile.ZipFile(io.BytesIO(package)) as zf:
        inside = zf.read("ai/UNP-1c7a5f6b-four-categories.json")
        manifest = json.loads(zf.read("manifest.json"))
    assert inside == (svc.run.folder / "composer/presentation.json").read_bytes()
    assert (
        manifest["files"]["ai/UNP-1c7a5f6b-four-categories.json"]
        == hashlib.sha256(inside).hexdigest()
    )


def _page(page: str):
    import sys
    from importlib import import_module
    from pathlib import Path

    sys.path.insert(0, str(Path.cwd() / "app"))
    from s3_ui import shell

    shell.inject_css()
    ctx = shell.context()
    shell.header(ctx)
    import_module(f"s3_ui.pages.{page}").render(ctx)


@pytest.mark.parametrize("page", ["investigation", "reports", "review", "overview"])
@pytest.mark.parametrize("view", ["four", "classic"])
def test_pages_render_with_both_views(monkeypatch, page, view):
    monkeypatch.setenv(cat.SWITCH, view)
    at = AppTest.from_function(_page, args=(page,), default_timeout=60)
    at.session_state["mode"] = "Cached Demo"
    at.session_state["run"] = "SBUX-382dd147"
    at.session_state["reviewer_name"] = "Test Reviewer"
    at.run()
    assert not at.exception
    text = " ".join(m.value for m in at.markdown)
    if page == "investigation":
        assert all((t in text) == (view == "four") for t in TITLES)
        assert ("Evidence assessment" in text) == (view == "classic")


def _q(numbers, cause, error=None):
    return {"numbers": numbers, "cause": cause, "record": {"execution_error": error}}


@pytest.mark.parametrize(
    "question,expected",
    [
        (_q("verified", "explained"), "found"),
        (_q("verified", "partly_explained"), "partial"),
        (_q("verified", "not_applicable"), "figures"),
        (_q("partly", "not_applicable"), "partly"),
        (_q("partly", "explained"), "partly"),  # figures only partly verified are never green
        (_q("review", "explained"), "unverified"),
        (_q("unavailable", "not_applicable"), "unverified"),
        (_q("verified", "explained", "timeout"), "unverified"),
        (_q("not_applicable", "not_applicable"), "analyst"),
        *[
            (_q("verified", cause), "analyst")
            for cause in cat.CAUSE
            if cause not in ("explained", "partly_explained", "not_applicable")
        ],
    ],
)
def test_one_status_per_question(question, expected):
    """Developer, 2026-12-30: green only for what passed, red only for what could not be
    verified; an open question is grey, because leaving it to an analyst is not an error."""
    assert cat.outcome(question) == expected
    tones = {k: v[1] for k, v in cat.OUTCOMES.items()}
    assert tones["found"] == "success" and tones["figures"] == "figures"
    assert tones["partial"] == tones["partly"] == "warning"
    assert tones["analyst"] == "analyst" and tones["unverified"] == "error"


def test_overview_counts_explanations_and_figures_apart(monkeypatch):
    monkeypatch.setenv(cat.SWITCH, "four")
    at = AppTest.from_function(_page, args=("overview",), default_timeout=60)
    at.session_state["mode"] = "Cached Demo"
    at.session_state["run"] = "SBUX-2d77e3b4"
    at.run()
    assert not at.exception
    text = " ".join(m.value for m in at.markdown)
    counts = dict(re.findall(r"</span>([\w ]+)</span></td><td class='s3-num'>(\d+)</td>", text))
    assert counts == {
        "Explanation found": "4",
        "Figures verified": "2",
        "Partly verified": "1",
        "No confirmed explanation": "4",
    }
    assert "does not prove that the answer is right" in text


def test_question_list_shows_the_status(monkeypatch):
    monkeypatch.setenv(cat.SWITCH, "four")
    at = AppTest.from_function(_page, args=("investigation",), default_timeout=60)
    at.session_state["mode"] = "Cached Demo"
    at.session_state["run"] = "NVDA-2d77e3b4"
    at.run()
    assert not at.exception
    captions = list(at.radio(key="question").proto.captions)
    assert ":gray-badge[:material/close: Not verified] Q_OCF_003 · Not reviewed" in captions
    assert sum("Partial explanation" in c for c in captions) == 2
    css = theme.css()
    for _label, _tone, icon in cat.OUTCOMES.values():  # each icon has its colour in the list
        assert f'[aria-label="{icon} icon"]' in css
