"""Acceptance B7 and B9 in a real browser: every question of the ten demo results, at three widths.  .venv-app/Scripts/python.exe browser_check.py
One local server (no key, temporary data folder), five Edge windows. For each question: the four blocks are there, no error, no
warning about the runtime, nothing wider than the screen (all folded parts opened), and every line of the Markdown is on the page."""
import json, os, re, socket, subprocess, sys, tempfile, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[3]; sys.path.insert(0, str(ROOT / "app")); os.environ["S3_REPORT_VIEW"] = "four"
from s3_ui import categories as cat, run_store
WIDTHS = {"desktop": (1440, 900), "tablet": (820, 1180), "mobile": (390, 844)}; STREAMLIT = ("/investigation/_stcore/health", "/investigation/_stcore/host-config")     # Streamlit asks for these when a page is opened by its address; the previous commit has the same two 404 answers
CHART = "Unrecognized data set"     # the signal charts of the page, when the width changes right after loading; the previous commit does it too (RESULTS.zh-TW.md), so it is counted separately
CHARTS = "() => { const a = [...document.querySelectorAll('[data-testid=stVegaLiteChart]')]; return [a.length, a.filter(e => [...e.querySelectorAll('canvas, svg')].some(x => x.getBoundingClientRect().width > 50)).length]; }"
WINDOWS = 5; words = lambda t: " ".join(re.findall(r"\w+", t)); fig = lambda t: re.sub(r"\]\(https?://[^)\s]+\)", " ", t)
LOOK = """() => { document.querySelectorAll('details').forEach(d => d.open = true); const w = window.innerWidth, out = [];
  if (document.documentElement.scrollWidth > w + 1) out.push('page ' + document.documentElement.scrollWidth);
  document.querySelectorAll('.s3-cat, .s3-cat *, .s3-cat-summary *, .s3-cat-record *').forEach(e => { if (e.closest('.s3-scroll') && !e.matches('.s3-scroll')) return; const r = e.getBoundingClientRect(); if (r.width && (r.right > w + 1 || r.left < -1)) out.push(e.tagName + '.' + e.className + ' ' + Math.round(r.right)); });
  document.querySelectorAll('.s3-scroll').forEach(e => { if (e.scrollWidth > e.clientWidth + 1 && !['auto', 'scroll'].includes(getComputedStyle(e).overflowX)) out.push('table cannot scroll'); }); return out.slice(0, 5); }"""


def settle(page):
    page.wait_for_function("!document.querySelector('[data-testid=\"stStatusWidget\"]')", timeout=60000)


def work(job):
    url, items = job; out = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge")
        for run_id, qid in items:
            page = browser.new_page(viewport=dict(zip(("width", "height"), WIDTHS["desktop"]))); errors = []; page.on("pageerror", lambda e: errors.append(str(e)[:200])); page.on("console", lambda m: errors.append(m.text[:120] + " " + m.location["url"].replace(url, "")) if m.type == "error" and m.location["url"].replace(url, "") not in STREAMLIT else None)
            page.goto(f"{url}/investigation?mode=demo&run={run_id}&q={qid}"); page.wait_for_selector(".s3-cat.gap", timeout=60000); page.wait_for_selector(".s3-cat-record", state="attached", timeout=60000); settle(page); page.wait_for_timeout(250)
            run = run_store.load_demo(run_id); shown = cat.shown(run, qid); wide = {}
            for name, (w, h) in WIDTHS.items(): page.set_viewport_size({"width": w, "height": h}); page.wait_for_timeout(200); wide[name] = page.evaluate(LOOK)
            text = words(page.evaluate("document.querySelector('[data-testid=\"stMain\"]').textContent.replace(/\\u00a0/g, ' ')")); plain = text.replace(" ", ""); lines = [re.sub(r"^_(.+)_$", r"\1", x).replace("<br>", " ") for x in cat.to_markdown(run, shown) if x and not x.startswith("Numbers: ") and not re.fullmatch(r"[| :\-]+", x)]
            missing = [x[:120] for x in map(fig, lines) if words(x).replace(" ", "") not in plain]
            out.append({"run": run_id, "question": qid, "blocks": [page.locator(f".s3-cat.{k}").count() for k in cat.CATEGORIES], "titles": page.locator(".s3-cat h3").all_inner_texts(), "too_wide": {k: v for k, v in wide.items() if v}, "errors": [e for e in errors if not e.startswith(CHART)], "chart_messages": sum(e.startswith(CHART) for e in errors), "charts": page.evaluate(CHARTS), "exceptions": page.locator('[data-testid="stException"]').count(),
                        "runtime_warning": page.get_by_text("Runtime check failed").count(), "wrong_question": page.locator(".s3-cat-tag").count() == 0, "lines": len(lines), "lines_missing_on_the_page": missing}); page.close()
        browser.close()
    return out


def other_pages(url):
    """Overview, Review Center and Reports with the four-category view on; and the Markdown file as downloaded from the page."""
    out = []; run_id = "SBUX-382dd147"
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge")
        for name in ("overview", "review", "reports"):
            page = browser.new_page(viewport={"width": 1440, "height": 900}, accept_downloads=True); page.goto(f"{url}/{name}?mode=demo&run={run_id}"); page.wait_for_selector(".s3-header", timeout=60000); page.wait_for_timeout(1500); settle(page); wide = {}
            for size, (w, h) in WIDTHS.items(): page.set_viewport_size({"width": w, "height": h}); page.wait_for_timeout(200); wide[size] = page.evaluate(LOOK)
            row = {"page": name, "too_wide": {k: v for k, v in wide.items() if v}, "exceptions": page.locator('[data-testid="stException"]').count()}
            if name == "reports":
                page.set_viewport_size({"width": 1440, "height": 900})
                box = page.get_by_label("Reviewer name"); box.fill("Test Reviewer"); box.press("Enter"); page.wait_for_timeout(1500); settle(page)
                with page.expect_download(timeout=60000) as info: page.get_by_role("button", name="Report (Markdown)").click()
                data = Path(info.value.path()).read_bytes().decode("utf-8"); run = run_store.load_demo(run_id); row["downloaded_report_has_the_same_text_for_every_question"] = all("\n".join(cat.to_markdown(run, cat.shown(run, q["question_id"]))) in data for q in run.questions)
            out.append(row); page.close()
        browser.close()
    return out


def main():
    with socket.socket() as s: s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        env = {k: v for k, v in os.environ.items() if k not in ("OPENAI_API_KEY", "SEC_USER_AGENT")}; env.update(S3_VAR_DIR=str(Path(tmp) / "var"), S3_LIVE_ENABLED="0", S3_REPORT_VIEW="four")
        server = subprocess.Popen([sys.executable, "-m", "streamlit", "run", str(ROOT / "app/streamlit_app.py"), "--server.headless", "true", "--server.port", str(port), "--server.address", "127.0.0.1", "--browser.gatherUsageStats", "false"], cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); url = f"http://127.0.0.1:{port}"
        try:
            for _ in range(120):
                try: urllib.request.urlopen(url + "/_stcore/health", timeout=2); break
                except OSError: time.sleep(0.5)
            items = [(e["run_id"], q["question_id"]) for e in run_store.load_catalog() for q in run_store.load_demo(e["run_id"]).questions]
            with ThreadPoolExecutor(WINDOWS + 1) as ex: rest = ex.submit(other_pages, url); rows = [r for part in ex.map(work, [(url, items[i::WINDOWS]) for i in range(WINDOWS)]) for r in part]; pages = rest.result()
        finally: server.kill(); server.wait(30)
    titles = [f"{n}{t}" for n, _, t in cat.CATEGORIES.values()]; clean = lambda r: r["blocks"] == [1] * 4 and [re.sub(r"\s", "", t) for t in r["titles"]] == [re.sub(r"\s", "", t) for t in titles] and not (r["too_wide"] or r["errors"] or r["exceptions"] or r["runtime_warning"] or r["lines_missing_on_the_page"] or r["charts"][0] != r["charts"][1])
    out = {"questions": len(rows), "widths": {k: f"{w}x{h}" for k, (w, h) in WIDTHS.items()}, "views_checked": len(rows) * len(WIDTHS), "markdown_lines_found_on_the_page": sum(r["lines"] - len(r["lines_missing_on_the_page"]) for r in rows), "charts": sum(r["charts"][0] for r in rows), "charts_drawn": sum(r["charts"][1] for r in rows), "questions_with_the_known_chart_message": [[r["run"], r["question"]] for r in rows if r["chart_messages"]], "questions_with_a_problem": [r for r in rows if not clean(r)], "other_pages": pages}
    (HERE / "browser-check.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n"); print(json.dumps(out, ensure_ascii=False, indent=1)[:6000])


if __name__ == "__main__": main()
