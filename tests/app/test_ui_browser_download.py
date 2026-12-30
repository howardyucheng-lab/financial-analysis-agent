"""M2 downloads in a real browser: start the Workbench, click the download buttons, and check the
saved files and the matching audit events. Offline; storage in a temporary folder.

Skipped when Playwright or a usable browser is missing (Edge on Windows, else Playwright's
Chromium) or when S3_SKIP_BROWSER_TESTS=1.
"""

import hashlib
import io
import json
import os
import socket
import subprocess
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

import pytest
from s3_ui import identity, run_store
from s3_ui import review as rv

ROOT = Path(__file__).resolve().parents[2]
RUN = "SHW-1c7a5f6b"

if os.environ.get("S3_SKIP_BROWSER_TESTS") == "1":
    pytest.skip("browser tests turned off", allow_module_level=True)
sync_api = pytest.importorskip("playwright.sync_api")
pytest.importorskip("streamlit")


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture
def server(tmp_path):
    port = _free_port()
    env = {**os.environ, "S3_VAR_DIR": str(tmp_path / "var"), "S3_LIVE_ENABLED": "0"}
    proc = subprocess.Popen(
        [
            sys.executable, "-m", "streamlit", "run", str(ROOT / "app" / "streamlit_app.py"),
            "--server.headless", "true", "--server.port", str(port),
            "--server.address", "127.0.0.1", "--browser.gatherUsageStats", "false",
        ],
        cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )  # fmt: skip
    url = f"http://127.0.0.1:{port}"
    deadline = time.monotonic() + 90
    while time.monotonic() < deadline:
        try:
            urllib.request.urlopen(url + "/_stcore/health", timeout=2)
            break
        except OSError:
            time.sleep(0.5)
    else:
        proc.kill()
        pytest.fail("Streamlit did not start")
    yield url, tmp_path / "var"
    proc.kill()
    proc.wait(timeout=30)


@pytest.fixture
def browser():
    with sync_api.sync_playwright() as pw:
        last = None
        for kw in ({"channel": "msedge"}, {}):
            try:
                b = pw.chromium.launch(**kw)
                break
            except Exception as exc:  # noqa: BLE001 - try the next browser
                last = exc
        else:
            pytest.skip(f"no browser for Playwright: {last}")
        yield b
        b.close()


def _settle(page):
    page.wait_for_timeout(800)
    page.wait_for_function(
        "!document.querySelector('[data-testid=\"stStatusWidget\"]')", timeout=60000
    )
    page.wait_for_timeout(800)


def _open_reports(browser, url):
    page = browser.new_page(accept_downloads=True, viewport={"width": 1440, "height": 900})
    page.goto(f"{url}/reports?mode=demo&run={RUN}")
    page.wait_for_selector(".s3-header", timeout=60000)
    box = page.get_by_label("Reviewer name")
    box.fill("Analyst A")
    box.press("Enter")
    _settle(page)
    page.get_by_text("Downloads").first.wait_for(timeout=60000)
    return page


def _download(page, name_prefix, tmp):
    with page.expect_download(timeout=60000) as info:
        page.get_by_role("button", name=name_prefix).click()
    download = info.value
    path = tmp / download.suggested_filename
    download.save_as(path)
    _settle(page)
    return download.suggested_filename, path.read_bytes()


def test_downloads_in_a_real_browser(server, browser, tmp_path, monkeypatch):
    url, var = server
    monkeypatch.setenv("S3_VAR_DIR", str(var))
    page = _open_reports(browser, url)
    assert page.get_by_role("button", name="Review package (zip)").is_disabled()

    name, md = _download(page, "Report (Markdown)", tmp_path)
    assert name == f"{RUN}-report-UNREVIEWED.md" and b"UNREVIEWED" in md
    name, js = _download(page, "AI analysis (JSON, unchanged)", tmp_path)
    saved = run_store.demo_entry(RUN)
    original = run_store.DEMO_DIR / RUN / "composer/investigation-report.json"
    assert js == original.read_bytes()  # the AI result is downloaded byte for byte
    assert saved["run_id"] == RUN

    # a reviewer decides in the same workspace (same name), then downloads again
    user = identity.SelfEnteredIdentity().current("Analyst A", {})
    svc = rv.ReviewService(run_store.load_demo(RUN), identity=user)
    for q in svc.run.questions:
        svc.save_decision(q["question_id"], "approve", "", "Analyst A", rv.has_candidates(q))
    svc.decide_report("approve", "Analyst A", "", True)
    page.close()
    page = _open_reports(browser, url)
    name, md2 = _download(page, "Report (Markdown)", tmp_path)
    assert name == f"{RUN}-report-APPROVED.md" and b"Report decision: **Approved**" in md2
    name, pkg = _download(page, "Review package (zip)", tmp_path)
    with zipfile.ZipFile(io.BytesIO(pkg)) as z:
        manifest = json.loads(z.read("manifest.json"))
        files = set(z.namelist())
        assert "review/audit-trail.jsonl" in files and f"{RUN}-report-APPROVED.md" in files
        assert manifest["report_state"] == "approved" and manifest["run_id"] == RUN
        for path, digest in manifest["files"].items():
            assert hashlib.sha256(z.read(path)).hexdigest() == digest

    events = [e for e in svc.audit.events() if e["event"] == "report.downloaded"]
    got = {(e["details"]["kind"], e["details"]["sha256"]) for e in events}
    pairs = (("markdown", md), ("ai_json", js), ("markdown", md2), ("review_package", pkg))
    for kind, data in pairs:
        assert (kind, hashlib.sha256(data).hexdigest()) in got
    assert svc.audit.verify()[0]
    page.close()


@pytest.mark.parametrize(
    ("size", "panel_open"),
    [((390, 844), False), ((412, 915), False), ((1440, 900), True)],
    ids=["iphone", "android", "desktop"],
)
def test_a_phone_visitor_sees_the_page_and_not_the_side_panel(server, browser, size, panel_open):
    """On a phone the side panel (reviewer name, password) must not cover the page at first."""
    url, _ = server
    page = browser.new_page(viewport={"width": size[0], "height": size[1]})
    page.goto(f"{url}/investigation?mode=demo&run={RUN}")
    page.wait_for_selector(".s3-header", state="attached", timeout=60000)
    _settle(page)
    panel = page.locator('[data-testid="stSidebar"]')
    assert panel.get_attribute("aria-expanded") == str(panel_open).lower()
    # what is really on top in the middle of the screen
    top = "document.elementFromPoint(150, 400).closest('[data-testid=\"stSidebar\"]') !== null"
    assert page.evaluate(top) is panel_open

    brand = page.locator(".s3-brand-sub")
    assert brand.inner_text() == "AI-Assisted Financial Screening"
    assert brand.bounding_box()["height"] < 20  # one line
    assert page.title() == "FINAI · AI-Assisted Financial Screening"
    assert not page.evaluate("document.documentElement.scrollWidth > innerWidth")

    # the author note is in the side panel, and at the end of the page while the panel is closed
    side, end = page.locator(".s3-project"), page.locator(".s3-footer")
    assert side.text_content().startswith("Personal project by Yu-Hao Cheng.")
    assert end.text_content().startswith("Personal project by Yu-Hao Cheng.")
    assert end.is_visible() is not panel_open
    if panel_open:
        assert side.is_visible()
        panel.hover()  # the button to close the panel appears under the pointer
        page.locator('[data-testid="stSidebarCollapseButton"] button').click()
        end.wait_for(state="visible", timeout=20000)

    if not panel_open:  # the panel can still be opened by hand
        page.locator('[data-testid="stSidebarCollapsedControl"] button').click()
        page.get_by_label("Reviewer name").wait_for(state="visible", timeout=20000)
        assert panel.get_attribute("aria-expanded") == "true"
    page.close()


@pytest.fixture
def four_view(monkeypatch):
    monkeypatch.setenv("S3_REPORT_VIEW", "four")


def test_status_colours_in_the_question_list(four_view, server, browser):
    """The list takes Markdown only, so theme.css finds a badge by the colour that Streamlit gives
    it. A new Streamlit version may change that colour; then this test fails."""
    url, _var = server
    page = browser.new_page(viewport={"width": 1440, "height": 1150})
    seen = {}
    for run_id in ("SBUX-2d77e3b4", "NVDA-2d77e3b4"):
        page.goto(f"{url}/investigation?mode=demo&run={run_id}")
        page.wait_for_selector(".st-key-s3_qnav label[data-baseweb=radio]", timeout=60000)
        _settle(page)
        badges = page.locator(".st-key-s3_qnav [data-testid=stCaptionContainer] span")
        seen |= dict(
            badges.evaluate_all(
                "els => els.map(e => { const s = getComputedStyle(e);"
                " return [e.innerText, [s.color, s.backgroundColor]] })"
            )
        )
    assert seen == {
        "Explanation found": ["rgb(16, 124, 16)", "rgb(223, 246, 221)"],
        "Figures verified": ["rgb(16, 124, 16)", "rgb(255, 255, 255)"],
        "Partial explanation": ["rgb(131, 94, 9)", "rgb(255, 244, 206)"],
        "Partly verified": ["rgb(131, 94, 9)", "rgb(255, 244, 206)"],
        "No confirmed explanation": ["rgb(36, 36, 36)", "rgb(240, 240, 240)"],
        "Not verified": ["rgb(196, 43, 28)", "rgb(253, 231, 233)"],
    }
