"""Edge check: MSFT is the default Cached Demo, MSFT and NVDA lead the selector, their pages render.

python docs/S3-simplified-mvp/productization/demo-msft-nvda/browser_check.py
"""

import json
import secrets
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "app" / "tools"))
sys.path.insert(0, str(ROOT / "docs/S3-simplified-mvp/productization/ui-refinement"))
from acceptance import open_page, start_server  # noqa: E402
from capture_screenshots import settle, shoot  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

PAGES = [
    ("01-overview-default", "/"),
    ("02-investigation-MSFT-Q_INV_001", "/investigation?mode=demo&run=MSFT-382dd147&q=Q_INV_001"),
    ("03-overview-NVDA", "/?mode=demo&run=NVDA-382dd147"),
    ("04-investigation-NVDA-Q_CA_002", "/investigation?mode=demo&run=NVDA-382dd147&q=Q_CA_002"),
    ("05-reports-NVDA", "/reports?mode=demo&run=NVDA-382dd147"),
]


def main() -> None:
    var, shots = HERE / "var" / "browser", HERE / "screenshots"
    var.mkdir(parents=True, exist_ok=True)
    shots.mkdir(exist_ok=True)
    proc, port = start_server(var, secrets.token_hex(8), var / "server.log")
    base, result = f"http://127.0.0.1:{port}", {}
    try:
        with sync_playwright() as pw:
            page = pw.chromium.launch(channel="msedge").new_page(
                viewport={"width": 1440, "height": 900}
            )
            for name, path in PAGES:
                open_page(page, base + path)
                settle(page)
                if name.startswith("01"):
                    page.get_by_test_id("stSelectbox").first.click()
                    page.wait_for_timeout(600)
                    opts = page.get_by_role("option").all_inner_texts()
                    result["selector_first_three"] = opts[:3]
                    page.keyboard.press("Escape")
                    settle(page)
                    result["default_header_has_msft"] = "MICROSOFT" in page.inner_text("body")
                body = page.inner_text("body")
                result[name] = {"exception": "Traceback" in body or "Error" in body.split("\n")[0]}
                shoot(page, shots, name)
    finally:
        proc.terminate()
    (HERE / "browser-result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
