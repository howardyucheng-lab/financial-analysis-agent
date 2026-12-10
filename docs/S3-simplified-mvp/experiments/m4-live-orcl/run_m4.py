"""M4: one real Live Analysis of ORCL through the Workbench, then the Live review flow, in Edge.

Approved by the developer on 2026-12-10: USD 0.20 per run (hard limit), USD 0.40 in total for M4,
at most two runs, stop after the first run that passes.

  python docs/S3-simplified-mvp/experiments/m4-live-orcl/run_m4.py --attempt 1

- Starts the Workbench with the real engine (S3_LIVE_ENGINE unset), per-run limit 0.20 and a
  daily limit of 0.40, so the Workbench itself refuses a third paid run.
- The operator access code is random for this script, passed to the server only as SHA-256 and
  never printed or saved.
- Live data goes to this folder's var/ (git-ignored); evidence/ gets copies that are checked for
  sensitive content before they are kept.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import secrets
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "app"))
sys.path.insert(0, str(ROOT / "app" / "tools"))
from capture_screenshots import set_reviewer, settle, shoot, start_live  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

REVIEWER = "M4 Reviewer"
FINAL = ("Succeeded", "Failed", "Timed out", "Stopped at budget limit", "Interrupted")


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def start_server(var: Path, code: str, log: Path, mock: str | None) -> tuple[subprocess.Popen, int]:
    port = free_port()
    env = {
        **os.environ,
        "S3_VAR_DIR": str(var),
        "S3_LIVE_ENABLED": "1",
        "S3_LIVE_ACCESS_CODE_SHA256": hashlib.sha256(code.encode()).hexdigest(),
        "S3_LIVE_PER_RUN_USD": "0.20",
        "S3_LIVE_DAILY_USD": "0.40",
        "S3_LIVE_TIMEOUT_S": "1200",
        "PYTHONUTF8": "1",
    }
    env.pop("S3_LIVE_ENGINE", None)  # the real engine
    if mock:  # rehearsal of this script: no API call
        env.update(
            S3_LIVE_ENGINE="mock",
            S3_MOCK_SCENARIO="success",
            S3_MOCK_DELAY="1",
            S3_MOCK_SOURCE=mock,
        )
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


def wait_final(page, limit_s: int) -> str:
    start = time.monotonic()
    while time.monotonic() - start < limit_s:
        text = page.locator(".s3-panel").first.inner_text()
        for label in FINAL:
            if label in text:
                settle(page)
                return label
        page.wait_for_timeout(5000)
    return "still running"


def review_all(page, shots: Path, tag: str) -> list[str]:
    """Approve every question in the Live Review Center, then approve the report."""
    page.get_by_role("link", name="Review Center").click()
    settle(page)
    shoot(page, shots, f"{tag}-30-live-review-start")
    picker = page.get_by_label("Question to review")
    picker.click()
    qids = [o.inner_text().split(" ")[0] for o in page.get_by_role("option").all()]
    page.keyboard.press("Escape")
    for i, qid in enumerate(qids):
        if i:
            page.get_by_label("Question to review").click()
            page.get_by_role("option", name=qid, exact=False).click()
            settle(page)
        form = page.locator('[data-testid="stForm"]').nth(0)
        form.get_by_text("Approve", exact=True).click()
        ack = form.get_by_text("I read why each candidate passage was not authorized.")
        if ack.count():
            ack.first.click()
        form.get_by_role("button").first.click()
        settle(page)
    report = page.locator('[data-testid="stForm"]').last
    report.get_by_text("Approve", exact=True).click()
    report.get_by_text("Approval means a person reviewed").click()
    report.get_by_role("button", name="Submit report decision").click()
    settle(page)
    shoot(page, shots, f"{tag}-31-live-review-approved")
    return qids


def downloads(page, shots: Path, tag: str, out: Path) -> dict:
    page.get_by_role("link", name="Reports").click()
    settle(page)
    got = {}
    for label in ("Report (Markdown)", "AI analysis (JSON, unchanged)", "Review package (zip)"):
        with page.expect_download(timeout=60000) as info:
            page.get_by_role("button", name=label).click()
        d = info.value
        path = out / d.suggested_filename
        d.save_as(path)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        got[label] = {"file": d.suggested_filename, "sha256": digest}
        settle(page)
    shoot(page, shots, f"{tag}-32-live-reports")
    return got


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--attempt", type=int, choices=(1, 2), required=True)
    ap.add_argument("--ticker", default="ORCL")
    ap.add_argument(
        "--rehearsal", metavar="DEMO_RUN", help="MOCK engine copying this Cached Demo run; no API"
    )
    args = ap.parse_args()
    tag = f"attempt{args.attempt}-{args.ticker}"
    base = HERE / ("var-rehearsal" if args.rehearsal else "var")
    var, out = base, base / f"downloads-{tag}"
    shots = base / "screenshots" if args.rehearsal else HERE / "screenshots"
    for d in (var, shots, out):
        d.mkdir(parents=True, exist_ok=True)
    code = secrets.token_urlsafe(24)
    proc, port = start_server(var, code, var / f"server-{tag}.log", args.rehearsal)
    result = {"attempt": args.attempt}
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel="msedge")
            page = browser.new_page(accept_downloads=True, viewport={"width": 1440, "height": 900})
            page.goto(f"http://127.0.0.1:{port}/overview?mode=live")
            page.wait_for_selector(".s3-disclaimer", timeout=60000)
            settle(page)
            set_reviewer(page, REVIEWER)
            shoot(page, shots, f"{tag}-01-live-panel")
            t0 = time.monotonic()
            start_live(page, args.ticker, code)
            page.wait_for_timeout(8000)
            shoot(page, shots, f"{tag}-02-live-running")
            state = wait_final(page, 1300)
            result["wall_seconds_ui"] = round(time.monotonic() - t0)
            result["final_state_ui"] = state
            shoot(page, shots, f"{tag}-03-live-final")
            if state == "Succeeded":
                result["questions_approved"] = review_all(page, shots, tag)
                result["downloads"] = downloads(page, shots, tag, out)
            browser.close()
    finally:
        proc.kill()
        proc.wait(timeout=30)
    (var / f"m4-{tag}.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
