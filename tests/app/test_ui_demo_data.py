"""AC3 and AC5: Cached Demo packaging (3 results of V1.2, SBUX first, and 10 earlier ones),
Held-out versions, offline passages,
sensitive-content rules."""

import importlib.util
import json
import sys
import types

import pytest
from s3_ui import presentation as p
from s3_ui import run_store, sensitive

ROOT = run_store.APP.parent
SPEC = importlib.util.spec_from_file_location(
    "_ui_build_demo", ROOT / "app/tools/build_demo_data.py"
)
build = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(build)

EXPECTED = {
    "SBUX-2d77e3b4": ("SBUX", "primary_demo", "2d77e3b4", "demo-v1.2"),
    "CSCO-2d77e3b4": ("CSCO", "primary_demo", "2d77e3b4", "demo-v1.2"),
    "NVDA-2d77e3b4": ("NVDA", "primary_demo", "2d77e3b4", "demo-v1.2"),
    "SBUX-382dd147": ("SBUX", "primary_demo", "382dd147", "demo-sbux"),
    "MSFT-382dd147": ("MSFT", "primary_demo", "382dd147", "demo-msft-nvda"),
    "NVDA-382dd147": ("NVDA", "primary_demo", "382dd147", "demo-msft-nvda"),
    "MDLZ-da2f8ed9": ("MDLZ", "development", "da2f8ed9", "bc62-mdlz-e2e-attempt2"),
    "UNP-1c7a5f6b": ("UNP", "development", "1c7a5f6b", "bc61-final-e2e"),
    "ORCL-1c7a5f6b": ("ORCL", "development", "1c7a5f6b", "bc61-final-e2e"),
    "SHW-bb9bd377": ("SHW", "held_out_official", "bb9bd377", "final-e2e"),
    "SHW-1c7a5f6b": ("SHW", "held_out_rerun", "1c7a5f6b", "bc61-final-e2e"),
    "VZ-bb9bd377": ("VZ", "held_out_official", "bb9bd377", "final-e2e"),
    "VZ-1c7a5f6b": ("VZ", "held_out_rerun", "1c7a5f6b", "bc61-final-e2e"),
}


@pytest.fixture(scope="module")
def catalog():
    return run_store.load_catalog()


def test_only_the_v12_results_are_listed_and_the_ten_earlier_ones_are_kept(catalog):
    listed = [e["run_id"] for e in catalog if not e["archived"]]
    assert listed == ["SBUX-2d77e3b4", "CSCO-2d77e3b4", "NVDA-2d77e3b4"]
    for entry in catalog:  # the engine records the first model only when it was not gpt-5.4-mini
        questions = (run_store.DEMO_DIR / entry["run_id"]).glob("Q_*.json")
        models = {json.loads(f.read_text(encoding="utf-8")).get("first_model") for f in questions}
        assert ("gpt-6-luna" in models) == (not entry["archived"]), entry["run_id"]
        assert ("not a test on an unseen company" in entry["note"]) == (not entry["archived"])


def test_v12_answers_are_the_ones_given_online(catalog):
    """The four-category file is copied from the run. Computed again here, with the V1.2 switches
    off, three answers of Cisco change to "Scope to be confirmed"."""
    causes = {
        e["run_id"]: {
            q["question_id"]: q["cause"]
            for q in run_store.load_demo(e["run_id"]).presentation["questions"]
        }
        for e in catalog
        if not e["archived"]
    }
    cisco = causes["CSCO-2d77e3b4"]
    assert (cisco["Q_OCF_001"], cisco["Q_INV_001"]) == ("explained", "explained")
    assert cisco["Q_REV_001"] == "partly_explained"
    assert list(causes["SBUX-2d77e3b4"].values()).count("explained") == 4
    assert "explained" not in causes["NVDA-2d77e3b4"].values()


def test_thirteen_saved_results_nine_companies_sbux_first(catalog):
    assert [e["run_id"] for e in catalog] == list(EXPECTED)
    assert {e["ticker"] for e in catalog} == {
        "SBUX",
        "CSCO",
        "MSFT",
        "NVDA",
        "MDLZ",
        "UNP",
        "ORCL",
        "SHW",
        "VZ",
    }
    for e in catalog:
        ticker, role, runtime, folder = EXPECTED[e["run_id"]]
        assert (e["ticker"], e["role"], e["runtime"][:8]) == (ticker, role, runtime)
        assert e["source_experiment"] == f"{folder}/live-{ticker}"


def test_the_container_check_expects_this_catalog(catalog):
    """deploy/container_check.py runs only when an image is built, after the merge; compare here."""
    path = ROOT / "deploy/container_check.py"
    spec = importlib.util.spec_from_file_location("_container_check", path)
    check = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(check)
    assert (check.DEFAULT_RUN, check.CATALOG_RUNS) == (catalog[0]["run_id"], len(catalog))


def test_every_result_is_its_own_folder_and_selector_entry(catalog):
    labels = [p.run_option_label(e) for e in catalog]
    assert len(set(labels)) == 13
    for e in catalog:
        run = run_store.load_demo(e["run_id"])
        assert run.folder.name == e["run_id"] and run.ticker == e["ticker"]


def test_original_held_out_is_kept_not_replaced():
    """VZ original keeps the BC-61 incorrect authorization (Q_NET_001 answered);
    the re-run vetoes it."""
    original = run_store.load_demo("VZ-bb9bd377").question("Q_NET_001")
    rerun = run_store.load_demo("VZ-1c7a5f6b").question("Q_NET_001")
    assert original["authorized_explanations"] and original["display_status"] == "Answered"
    assert not rerun["authorized_explanations"]
    assert rerun["display_status"] == "Insufficient Evidence"


def test_held_out_labels(catalog):
    for entry in catalog:
        lines = " ".join(p.provenance_lines(entry))
        engine = "382dd147" if entry["archived"] else "2d77e3b4"
        assert engine in lines or entry["role"] == "held_out_official"
        if p.is_held_out(entry["role"]):
            assert "bb9bd377" in lines and "0/4" in lines
        else:
            assert "bb9bd377" not in lines
        if entry["role"] == "held_out_rerun":
            assert "does not replace the official Held-out result" in lines
        if entry["role"] == "held_out_official":
            assert "kept exactly as recorded" in lines


def test_packaged_files_match_catalog_hashes(catalog):
    for entry in catalog:
        for name, digest in entry["files"].items():
            data = (run_store.DEMO_DIR / entry["run_id"] / name).read_bytes()
            assert build.sha(data) == digest, f"{entry['run_id']}/{name}"


def test_no_sec_html_or_company_facts_packaged():
    names = {f.name for f in run_store.DEMO_DIR.rglob("*") if f.is_file()}
    assert not [n for n in names if n.endswith(".html")]
    assert not ({"SBUX.json", "CSCO.json", "NVDA.json", "MSFT.json"} & names)
    assert not ({"MDLZ.json", "UNP.json", "ORCL.json", "SHW.json", "VZ.json"} & names)


def test_every_cited_passage_is_readable_offline(catalog):
    """Every narrative passage cited or shown has its full text in the package (no SEC HTML)."""
    for entry in catalog:
        run = run_store.load_demo(entry["run_id"])
        cited = {
            s["id"]
            for q in run.questions
            for e in q["authorized_explanations"]
            for s in e["sources"]
        }
        cited |= {c["id"] for q in run.questions for c in q["evidence_cards"] if c.get("id")}
        passages = {i for i in cited if "-live-p" in i}
        assert passages <= set(run.passages), passages - set(run.passages)
        for i in passages:
            assert run.passage(i)["text"].strip()


def test_no_sensitive_content():
    hits = []
    for path in run_store.DEMO_DIR.rglob("*"):
        if path.is_file():
            hits += sensitive.scan(str(path.relative_to(run_store.DEMO_DIR)), path.read_bytes())
    assert hits == []
    for entry in run_store.load_catalog():
        settings = json.loads(
            (run_store.DEMO_DIR / entry["run_id"] / "settings.json").read_text(encoding="utf-8")
        )
        assert "output" not in settings


@pytest.mark.parametrize(
    "rule,sample",
    [
        ("local Windows user path", '{"output": "C:\\\\Users\\\\someone\\\\run"}'),
        ("local Windows user path", "saved at D:\\Users\\someone\\x"),
        ("local Windows user path", "C:/Users/someone/x"),
        ("local POSIX home path", "/home/someone/project"),
        ("e-mail address", "contact research@example.com"),
        ("OpenAI-style API key", "key sk-abcdefghijklmnopqrstuvwxyz"),
        ("bearer token", "Authorization: Bearer abcdefghijklmnopqrstu"),
        ("credential assignment", 'api_key = "abcdefgh12345"'),
        ("secret environment variable name", "OPENAI_API_KEY"),
    ],
)
def test_scan_rule_catches_planted_value(rule, sample):
    assert f"x: {rule}" in sensitive.scan("x", sample)


@pytest.mark.parametrize(
    "sample",
    [
        '{"value": "38537000000", "unit": "USD"}',
        "https://www.sec.gov/Archives/edgar/data/1103982/000162828026005345/mdlz-20251231.htm#f-75",
        "Operating income margin decreased from 17.4% in 2024 to 9.2% in 2025.",
        "the token was 12345",  # word without an assignment
    ],
)
def test_scan_ignores_ordinary_filing_content(sample):
    assert sensitive.scan("x", sample) == []


def test_demo_matches_sources_when_available(monkeypatch):
    sources = [
        ROOT / "docs/S3-simplified-mvp/experiments" / s["folder"] / f"live-{s['ticker']}"
        for s in build.RUNS
    ]
    if not all((s / f"{s.name[5:]}.html").is_file() for s in sources):
        pytest.skip("saved source runs (gitignored) are not present in this checkout")
    # An earlier page test leaves Streamlit's temporary script as __main__, and the build's worker
    # processes would run it again. An empty __main__ makes the result independent of the order.
    monkeypatch.setitem(sys.modules, "__main__", types.ModuleType("__main__"))
    assert build.main(check=True) == 0
