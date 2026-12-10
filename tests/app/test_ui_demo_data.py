"""AC3 and AC5: Cached Demo packaging, Held-out labelling and sensitive-content checks."""

import importlib.util
import json

import pytest
from s3_ui import presentation as p
from s3_ui import run_store

ROOT = run_store.APP.parent
SPEC = importlib.util.spec_from_file_location(
    "_ui_build_demo", ROOT / "app/tools/build_demo_data.py"
)
build = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(build)


@pytest.fixture(scope="module")
def catalog():
    return run_store.load_catalog()


def test_five_companies(catalog):
    assert [e["ticker"] for e in catalog] == ["MDLZ", "UNP", "ORCL", "SHW", "VZ"]


def test_roles_and_runtimes(catalog):
    roles = {e["ticker"]: e["role"] for e in catalog}
    assert roles == {
        "MDLZ": "development",
        "UNP": "development",
        "ORCL": "development",
        "SHW": "held_out",
        "VZ": "held_out",
    }
    runtimes = {e["ticker"]: e["runtime"][:8] for e in catalog}
    assert runtimes == {
        "MDLZ": "da2f8ed9",
        "UNP": "1c7a5f6b",
        "ORCL": "1c7a5f6b",
        "SHW": "1c7a5f6b",
        "VZ": "1c7a5f6b",
    }


def test_held_out_names_the_official_result(catalog):
    for entry in catalog:
        lines = " ".join(p.provenance_lines(entry))
        if entry["role"] == "held_out":
            assert p.role_label(entry["role"]) == "Held-out"
            assert "bb9bd377" in lines and "0/4" in lines and "does not replace it" in lines
        else:
            assert "bb9bd377" not in lines
        assert "382dd147" in lines  # relation to the frozen runtime is stated


def test_packaged_files_match_catalog_hashes(catalog):
    for entry in catalog:
        for name, digest in entry["files"].items():
            data = (run_store.DEMO_DIR / entry["ticker"] / name).read_bytes()
            assert build.sha(data) == digest, f"{entry['ticker']}/{name}"


def test_no_sec_html_or_company_facts_packaged():
    names = {p.name for p in run_store.DEMO_DIR.rglob("*") if p.is_file()}
    assert not [n for n in names if n.endswith(".html")]
    assert not ({"MDLZ.json", "UNP.json", "ORCL.json", "SHW.json", "VZ.json"} & names)


def test_no_sensitive_content():
    hits = []
    for path in run_store.DEMO_DIR.rglob("*"):
        if path.is_file():
            hits += build.scan(str(path.relative_to(run_store.DEMO_DIR)), path.read_bytes())
    assert hits == []
    for ticker in ("MDLZ", "UNP", "ORCL", "SHW", "VZ"):
        settings = json.loads(
            (run_store.DEMO_DIR / ticker / "settings.json").read_text(encoding="utf-8")
        )
        assert "output" not in settings


def test_scan_catches_planted_secrets():
    assert build.scan("x", b'{"output": "C:\\\\Users\\\\someone\\\\run"}')
    assert build.scan("x", b"contact research@example.com")
    assert build.scan("x", b"key sk-abcdefghijklmnopqrstuvwxyz")
    assert not build.scan("x", b'{"value": "38537000000"}')


def test_demo_matches_sources_when_available():
    sources = [
        ROOT / "docs/S3-simplified-mvp/experiments" / s["folder"] / f"live-{s['ticker']}"
        for s in build.RUNS
    ]
    if not all((s / f"{s.name[5:]}.html").is_file() for s in sources):
        pytest.skip("saved source runs (gitignored) are not present in this checkout")
    assert build.main(check=True) == 0
