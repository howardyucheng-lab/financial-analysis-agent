"""Capture screenshots of the running Streamlit Workbench (real pages, not prototypes).

Usage (repo root, unified environment):
  .venv-app/Scripts/python.exe -m streamlit run app/streamlit_app.py --server.port 8502
  .venv-app/Scripts/python.exe app/tools/capture_screenshots.py --port 8502 --out <folder>
Uses the installed Microsoft Edge (Playwright channel "msedge"); no browser download.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

SHOTS = [
    ("01-overview-MDLZ-da2f8ed9", "overview", "MDLZ-da2f8ed9", None),
    ("02-investigation-MDLZ-Q_OPI_001", "investigation", "MDLZ-da2f8ed9", "Q_OPI_001"),
    ("03-investigation-MDLZ-Q_NPM_001-refusal", "investigation", "MDLZ-da2f8ed9", "Q_NPM_001"),
    ("04-overview-SHW-bb9bd377-original", "overview", "SHW-bb9bd377", None),
    ("05-overview-VZ-bb9bd377-original", "overview", "VZ-bb9bd377", None),
    ("06-investigation-VZ-bb9bd377-Q_NET_001", "investigation", "VZ-bb9bd377", "Q_NET_001"),
    ("07-investigation-VZ-1c7a5f6b-Q_NET_001", "investigation", "VZ-1c7a5f6b", "Q_NET_001"),
]


def settle(page) -> None:
    page.wait_for_timeout(800)
    page.wait_for_function(
        "!document.querySelector('[data-testid=\"stStatusWidget\"]')", timeout=60000
    )
    page.wait_for_timeout(1200)


def shoot(page, out: Path, name: str) -> None:
    for d in page.query_selector_all("details.s3-passage"):  # show offline passages
        d.evaluate("e => e.open = true")
    height = page.evaluate(
        'Math.max(...[...document.querySelectorAll(\'[data-testid="stMain"], '
        '[data-testid="stMainBlockContainer"]\')].map(e => e.scrollHeight), 900)'
    )
    page.set_viewport_size({"width": 1440, "height": min(int(height) + 80, 12000)})
    page.wait_for_timeout(1200)
    page.screenshot(path=str(out / f"{name}.png"), full_page=True)
    page.set_viewport_size({"width": 1440, "height": 900})
    print("saved", name)


def set_reviewer(page, name: str) -> None:
    box = page.get_by_label("Reviewer name")
    box.fill(name)
    box.press("Enter")
    settle(page)


def start_live(page, ticker: str, code: str) -> None:
    form = page.locator('[data-testid="stForm"]').first
    form.get_by_label("Ticker").fill(ticker)
    form.get_by_label("Operator access code").fill(code)
    form.get_by_role("button", name="Run Live Analysis").click()
    settle(page)


FINAL_LABELS = ("Succeeded", "Failed", "Timed out", "Stopped at budget limit")


def wait_final(page, timeout_s: int = 120) -> None:
    for _ in range(timeout_s):
        badges = page.locator(".s3-panel").first.inner_text()
        if any(label in badges for label in FINAL_LABELS):
            break
        page.wait_for_timeout(1000)
    settle(page)


def live_flow(page, port: int, out: Path, code: str) -> None:
    """M3, MOCK engine only (no API call): Live panel, refusals, states, Live review."""
    base = f"http://localhost:{port}"
    page.goto(f"{base}/overview?mode=live")
    page.wait_for_selector(".s3-disclaimer", timeout=60000)
    settle(page)
    set_reviewer(page, "Analyst A")
    shoot(page, out, "14-live-panel")
    start_live(page, "ORCL", "wrong-code")
    shoot(page, out, "15-live-refused-wrong-code")
    start_live(page, "ORCL", code)
    page.wait_for_timeout(2500)
    shoot(page, out, "16-live-running")
    wait_final(page)
    shoot(page, out, "17-live-succeeded")
    page.get_by_role("link", name="Review Center").click()
    settle(page)
    shoot(page, out, "18-live-review-center")
    for ticker, name in (("FAIL", "19-live-failed"), ("HANG", "20-live-timeout"),
                         ("BUDGET", "21-live-budget-stopped")):  # fmt: skip
        page.goto(f"{base}/overview?mode=live")
        page.wait_for_selector(".s3-disclaimer", timeout=60000)
        settle(page)
        set_reviewer(page, "Analyst A")
        start_live(page, ticker, code)
        wait_final(page, 180)
        shoot(page, out, name)
    page.goto(f"{base}/overview?mode=live")
    page.wait_for_selector(".s3-disclaimer", timeout=60000)
    settle(page)
    set_reviewer(page, "Analyst A")
    start_live(page, "ORCL", code)
    shoot(page, out, "22-live-refused-duplicate-and-budget")
    page.goto(f"{base}/review?mode=demo&run=ORCL-1c7a5f6b")
    page.wait_for_selector(".s3-disclaimer", timeout=60000)
    settle(page)
    set_reviewer(page, "Analyst B")
    shoot(page, out, "23-review-other-reviewer-workspace")


def review_flow(page, port: int, out: Path) -> None:
    """Drive the Review Center in the browser: validation error, approvals, supersession."""
    run = "ORCL-1c7a5f6b"
    page.goto(f"http://localhost:{port}/review?mode=demo&run={run}&q=Q_CA_001")
    page.wait_for_selector(".s3-header", timeout=60000)
    settle(page)
    shoot(page, out, "08-review-center-start")
    set_reviewer(page, "Analyst A")
    forms = page.locator('[data-testid="stForm"]')
    forms.nth(0).get_by_text("Reject", exact=True).click()
    forms.nth(0).get_by_role("button", name="Save decision").click()
    settle(page)
    shoot(page, out, "09-review-center-validation-error")
    for qid in ("Q_CA_001", "Q_CL_001"):
        if qid != "Q_CA_001":
            page.get_by_label("Question to review").click()
            page.get_by_role("option", name=qid, exact=False).click()
            settle(page)
        forms = page.locator('[data-testid="stForm"]')
        forms.nth(0).get_by_text("Approve", exact=True).click()
        forms.nth(0).get_by_role("button").click()
        settle(page)
    report = page.locator('[data-testid="stForm"]').nth(2)
    report.get_by_text("Approve", exact=True).click()
    report.get_by_text("Approval means a person reviewed").click()
    report.get_by_role("button", name="Submit report decision").click()
    settle(page)
    shoot(page, out, "10-review-center-approved")
    page.get_by_role("link", name="Reports").click()
    settle(page)
    shoot(page, out, "11-reports-approved")
    page.get_by_role("link", name="Review Center").click()
    settle(page)
    forms = page.locator('[data-testid="stForm"]')
    forms.nth(0).get_by_text("Further Investigation Required", exact=True).click()
    forms.nth(0).locator("textarea").fill("Lease liabilities need a second look.")
    forms.nth(0).get_by_role("button").click()
    settle(page)
    shoot(page, out, "12-review-center-superseded")
    page.get_by_role("link", name="Investigation").click()
    settle(page)
    shoot(page, out, "13-investigation-human-review")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8502)
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--flow", action="store_true", help="also drive the Review Center (M2)")
    ap.add_argument("--live-code", help="drive Live Analysis (M3, MOCK engine server only)")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge")
        page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        for name, path, run, q in SHOTS:
            if args.only and name not in args.only:
                continue
            url = f"http://localhost:{args.port}/{path}?mode=demo&run={run}" + (
                f"&q={q}" if q else ""
            )
            page.goto(url)
            page.wait_for_selector(".s3-header", timeout=60000)
            page.wait_for_load_state("networkidle")
            page.wait_for_function(
                "!document.querySelector('[data-testid=\"stStatusWidget\"]')", timeout=60000
            )
            settle(page)
            shoot(page, out, name)
        if args.flow:
            review_flow(page, args.port, out)
        if args.live_code:
            live_flow(page, args.port, out, args.live_code)
        browser.close()


if __name__ == "__main__":
    main()
