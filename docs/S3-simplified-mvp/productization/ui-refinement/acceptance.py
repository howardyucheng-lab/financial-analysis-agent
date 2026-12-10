"""Phase 3 acceptance in a real browser (Edge): Phase 1 features and Phase 2 UI on all four pages.

  python docs/S3-simplified-mvp/productization/ui-refinement/acceptance.py

No API call: the Workbench runs with the MOCK engine. Live data comes from a *copy* of the M4
var/ folder (the real SBUX run of 2026-12-10), so the original M4 records are never touched.
Specific-year selection reads the SEC filing list (free metadata, no model call).

Writes screenshots/ and result.json next to this file (or in the folder given as the first
argument); scratch data goes to its git-ignored var/.
"""

from __future__ import annotations

import hashlib
import json
import os
import secrets
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
M4_VAR = ROOT / "docs/S3-simplified-mvp/experiments/m4-live-orcl/var"
M4_RUN = "live-SBUX-20261210T082824Z-ccec46"
sys.path.insert(0, str(ROOT / "app" / "tools"))
from capture_screenshots import set_reviewer, settle, shoot  # noqa: E402


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def start_server(var: Path, code: str, log: Path) -> tuple[subprocess.Popen, int]:
    port = free_port()
    env = {
        **os.environ,
        "S3_VAR_DIR": str(var),
        "S3_LIVE_ENABLED": "1",
        "S3_LIVE_ENGINE": "mock",
        "S3_MOCK_SCENARIO": "success",
        "S3_MOCK_DELAY": "0.5",
        "S3_LIVE_ACCESS_CODE_SHA256": hashlib.sha256(code.encode()).hexdigest(),
        "PYTHONUTF8": "1",
    }
    proc = subprocess.Popen(
        [
            sys.executable, "-m", "streamlit", "run", str(ROOT / "app" / "streamlit_app.py"),
            "--server.headless", "true", "--server.port", str(port),
            "--server.address", "127.0.0.1", "--browser.gatherUsageStats", "false",
        ],
        cwd=ROOT, env=env, stdout=log.open("w", encoding="utf-8"), stderr=subprocess.STDOUT,
    )  # fmt: skip
    for _ in range(120):
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/_stcore/health", timeout=2)
            return proc, port
        except OSError:
            time.sleep(0.5)
    proc.kill()
    raise SystemExit("Workbench did not start")


def open_page(page, url: str) -> None:
    page.goto(url)
    page.wait_for_selector(".s3-disclaimer", timeout=60000)
    settle(page)


def tab(page, name: str) -> None:
    page.get_by_role("tab", name=name).click()
    settle(page)


def expand(page, prefix: str) -> None:
    for s in page.locator('[data-testid="stExpander"] summary').all():
        if s.inner_text().startswith(prefix) and s.is_visible():
            s.click()
            settle(page)


def overlaps(page) -> list[str]:
    """Markdown blocks whose text runs into the next element (the Phase 2 density regression)."""
    return page.evaluate(
        """() => { const bad = [];
        document.querySelectorAll('[data-testid="stMain"] .stElementContainer').forEach(c => {
          const n = c.nextElementSibling; const a = c.querySelector('.s3');
          if (a && n && n.classList.contains('stElementContainer') && n.offsetParent) {
            if (a.getBoundingClientRect().bottom > n.getBoundingClientRect().top + 0.5)
              bad.push(a.textContent.slice(0, 40)); } });
        return bad; }"""
    )


def header_colour(page) -> list[str]:
    return page.evaluate(
        """() => { const bar = document.querySelector('.st-key-s3_topbar');
        const name = document.querySelector('.s3-brand-name');
        return [getComputedStyle(bar).backgroundColor, getComputedStyle(name).color]; }"""
    )


def download_all(page, out: Path) -> dict:
    got = {}
    for label in ("Report (Markdown)", "AI analysis (JSON, unchanged)", "Review package (zip)"):
        with page.expect_download(timeout=60000) as info:
            page.get_by_role("button", name=label).click()
        d = info.value
        path = out / d.suggested_filename
        d.save_as(path)
        got[label] = {
            "file": d.suggested_filename,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        }
        settle(page)
    return got


def main() -> None:
    var = HERE / "var" / "workbench"
    dest = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE
    shots, out = dest / "screenshots", HERE / "var" / "downloads"
    if var.exists():
        shutil.rmtree(var)
    shutil.copytree(M4_VAR, var, ignore=shutil.ignore_patterns("downloads-*", "server-*.log"))
    for d in (shots, out):
        d.mkdir(parents=True, exist_ok=True)
    code = secrets.token_urlsafe(24)
    proc, port = start_server(var, code, HERE / "var" / "server.log")
    base = f"http://127.0.0.1:{port}"
    result: dict = {"checks": {}}
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel="msedge")
            page = browser.new_page(accept_downloads=True, viewport={"width": 1440, "height": 900})

            # Cached Demo: four pages, the trace on each route
            open_page(page, f"{base}/?mode=demo&run=MDLZ-da2f8ed9")
            result["checks"]["header_colour"] = header_colour(page)
            shoot(page, shots, "01-overview-demo-MDLZ")
            open_page(page, f"{base}/investigation?mode=demo&run=MDLZ-da2f8ed9&q=Q_OPI_001")
            result["checks"]["overlaps_investigation"] = overlaps(page)
            shoot(page, shots, "02-investigation-findings-MDLZ-Q_OPI_001")
            open_page(page, f"{base}/investigation?mode=demo&run=MDLZ-da2f8ed9&q=Q_OPM_001")
            tab(page, "Evidence Decision Trace")
            shoot(page, shots, "03-trace-sol-escalated-MDLZ-Q_OPM_001")
            open_page(page, f"{base}/investigation?mode=demo&run=VZ-1c7a5f6b&q=Q_REV_001")
            tab(page, "Evidence Decision Trace")
            expand(page, "Evidence-level trace")
            shoot(page, shots, "04-trace-evidence-rejected-VZ-Q_REV_001")
            open_page(page, f"{base}/investigation?mode=demo&run=UNP-1c7a5f6b&q=Q_OCF_003")
            tab(page, "Evidence Decision Trace")
            shoot(page, shots, "05-trace-reconciliation-not-applicable-UNP-Q_OCF_003")
            tab(page, "Human-supplied evidence (planned)")
            disabled = page.evaluate(
                """() => [...document.querySelectorAll('[data-testid="stMain"] input, '
                + '[data-testid="stMain"] textarea')].filter(e => e.offsetParent)
                .map(e => e.disabled)"""
            )
            result["checks"]["human_evidence_inputs_disabled"] = disabled
            shoot(page, shots, "06-human-supplied-evidence-planned")

            # Human review on a Cached Demo run, audit trail and downloads
            open_page(page, f"{base}/review?mode=demo&run=ORCL-1c7a5f6b&q=Q_CA_001")
            set_reviewer(page, "Acceptance Reviewer")
            for i, qid in enumerate(("Q_CA_001", "Q_CL_001")):
                if i:
                    page.get_by_label("Question to review").click()
                    page.get_by_role("option", name=qid, exact=False).click()
                    settle(page)
                form = page.locator('[data-testid="stForm"]').nth(0)
                form.get_by_text("Approve", exact=True).click()
                form.get_by_role("button").first.click()
                settle(page)
            report = page.locator('[data-testid="stForm"]').last
            report.get_by_text("Approve", exact=True).click()
            report.get_by_text("Approval means a person reviewed").click()
            report.get_by_role("button", name="Submit report decision").click()
            settle(page)
            result["checks"]["demo_audit_chain"] = page.locator(".s3-badge").filter(
                has_text="Hash chain verified"
            ).count() > 0  # fmt: skip
            shoot(page, shots, "07-review-center-demo-approved")
            page.get_by_role("link", name="Reports").click()
            settle(page)
            result["demo_downloads"] = download_all(page, out)
            shoot(page, shots, "08-reports-demo-approved")

            # Existing Live result (copy of the real M4 SBUX run)
            open_page(page, f"{base}/?mode=live&live={M4_RUN}")
            set_reviewer(page, "M4 Reviewer")
            shoot(page, shots, "09-overview-live-SBUX-real")
            page.get_by_role("link", name="Investigation").click()
            settle(page)
            page.get_by_text("Operating cash flow change", exact=True).first.click()
            settle(page)
            tab(page, "Evidence Decision Trace")
            expand(page, "Evidence-level trace")
            shoot(page, shots, "10-trace-live-SBUX-Q_OCF_001")
            page.get_by_role("link", name="Review Center").click()
            settle(page)
            result["checks"]["live_audit_chain"] = page.locator(".s3-badge").filter(
                has_text="Hash chain verified"
            ).count() > 0  # fmt: skip
            shoot(page, shots, "11-review-center-live-SBUX")
            page.get_by_role("link", name="Reports").click()
            settle(page)
            result["live_downloads"] = download_all(page, out)
            shoot(page, shots, "12-reports-live-SBUX")

            # Historical filing selection with the MOCK engine (no API)
            open_page(page, f"{base}/?mode=live")
            set_reviewer(page, "Acceptance Reviewer")
            page.get_by_role("textbox", name="Ticker").fill("SBUX")
            page.get_by_role("textbox", name="Ticker").press("Enter")
            settle(page)
            page.get_by_text("A specific fiscal year", exact=True).click()
            settle(page)
            page.get_by_role("button", name="Look up annual filings (SEC, free)").click()
            settle(page)
            page.get_by_label("Fiscal year (10-K period end)").click()
            page.get_by_role("option", name="Year ended 2025-09-28", exact=False).click()
            settle(page)
            shoot(page, shots, "13-live-specific-year-SBUX-FY2025")
            form = page.locator('[data-testid="stForm"]').first
            form.get_by_label("Operator access code").fill(code)
            form.get_by_role("button", name="Run Live Analysis").click()
            for _ in range(60):
                text = page.locator(".s3-panel").first.inner_text()
                if "Succeeded" in text or "Failed" in text:
                    break
                page.wait_for_timeout(1000)
            settle(page)
            shoot(page, shots, "14-live-specific-year-mock-run")
            runs = sorted((var / "runs").glob("live-SBUX-*"))
            sent = json.loads((runs[-1] / "output/mock-request.json").read_text(encoding="utf-8"))
            status = json.loads((runs[-1] / "status.json").read_text(encoding="utf-8"))
            result["mock_specific_year"] = {
                "run_id": status["run_id"],
                "state": status["state"],
                "engine": status["engine"],
                "graph_args": sent["args"],
                "committed_usd_simulated": status["ledger"]["committed_usd"],
                "per_run_limit_usd": status["per_run_limit_usd"],
            }
            browser.close()
    finally:
        proc.kill()
    for name, info in result.get("live_downloads", {}).items():
        if name == "AI analysis (JSON, unchanged)":
            saved = var / "runs" / M4_RUN / "output/composer/investigation-report.json"
            got = (out / info["file"]).read_bytes()
            result["checks"]["live_ai_json_unchanged"] = got == saved.read_bytes()
        if name == "Review package (zip)":
            result["checks"]["live_zip_members"] = zipfile.ZipFile(out / info["file"]).namelist()
    (dest / "result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
