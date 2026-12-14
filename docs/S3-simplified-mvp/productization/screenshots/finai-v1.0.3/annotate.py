"""Capture annotated FINAI screenshots (documentation tool; the app is not changed).

Numbered outlines are drawn in the screenshot browser only, just before each capture, so they follow
the real position of each section. Colours match the README architecture diagram:
blue = deterministic, orange = retrieval / LLM, grey dashed = information gap, green = human.

Usage (repo root), against a local server started on the Cached Demo with an EMPTY review folder
(the Review Center flow approves the ORCL demo):
  set S3_VAR_DIR to a scratch folder, then
  .venv-app/Scripts/python.exe -m streamlit run app/streamlit_app.py --server.port 8511
  .venv-app/Scripts/python.exe docs/S3-simplified-mvp/productization/screenshots/finai-v1.0.3/annotate.py --port 8511
Writes each screenshot twice next to this file: the original (NAME.png) and NAME-annotated.png.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4] / "app" / "tools"))

import capture_screenshots as cap  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

DET, AI, GAP, HUMAN = "#0B5CAD", "#C26A00", "#5F6B7A", "#1E7B3A"

# Each region: (number, label, colour, parts). A part is {"css": selector} or {"text": heading}; the
# outline covers the union of all parts. "panel": True widens a heading to its surrounding panel.
SIGNAL = [{"css": ".s3-signal-head"}, {"css": ".s3-kv"}]
SPECS = {
    "00-hero-investigation-MDLZ-Q_OPI_001": [
        (1, "Signal flagged by a fixed rule", DET, SIGNAL),
        (2, "Figures calculated in Python", DET, [{"text": "Operating income fell from", "in": ".s3-answer"}]),
        (3, "Authorized explanation, cited", AI, [{"text": "Management explained that", "in": ".s3-answer"}]),
        (4, "Information gap stated", GAP, [{"css": ".s3-missing"}]),
        (5, "Awaiting analyst review", HUMAN, [{"css": ".s3-statusline"}]),
    ],
    "02-investigation-MDLZ-Q_OPI_001": [
        (1, "Signal flagged by a fixed rule", DET, SIGNAL),
        (2, "Answer composed from templates", DET, [{"css": ".s3-answer"}]),
        (3, "LLM judgement per requirement", AI, [{"text": "AI · Evidence requirements", "panel": True}]),
        (4, "Figures linked to iXBRL facts", DET, [{"text": "Data · Verified financial figures", "panel": True}]),
        (5, "Authorized passages and citations", AI, [{"text": "AI · Authorized passages", "panel": True}]),
        (6, "Not authorized: for the analyst", GAP, [{"text": "Candidate evidence — not authorized"}, {"css": ".s3-candidate", "all": True}]),
        (7, "Human review", HUMAN, [{"text": "Human · Review", "panel": True}]),
    ],
    "03-trace-MDLZ-Q_OPI_001": [
        (1, "Six stages, from saved execution records", DET, [{"css": ".s3-trace"}]),
        (2, "LLM: initial assessment (MINI)", AI, [{"text": "MINI Initial Assessment", "only": ".s3-stage-detail"}]),
        (3, "Python: risk-based routing", DET, [{"text": "Python Risk-based Routing", "only": ".s3-stage-detail"}]),
        (4, "LLM: semantic review (SOL)", AI, [{"text": "SOL Semantic Review", "only": ".s3-stage-detail"}]),
        (5, "Python: evidence authorization", DET, [{"text": "Python Evidence Authorization", "only": ".s3-stage-detail"}]),
        (6, "Final decision: R2 partial", GAP, [{"text": "Final R2 Decision", "only": ".s3-stage-detail"}]),
        (7, "Every passage, stage by stage", DET, [{"text": "Evidence-level trace", "only": "[data-testid=stExpander]"}]),
    ],
    "01-overview-MDLZ-da2f8ed9": [
        (1, "Key figures from the 10-K", DET, [{"text": "Data · Key figures", "panel": True}]),
        (2, "Run status, model cost and AI answer status", AI, [{"text": "Run status", "panel": True}]),
        (3, "13 screening signals, rule by rule", DET, [{"text": "Data · Screening signals", "panel": True}]),
    ],
    "10-review-center-approved": [
        (1, "Decision per question", HUMAN, [{"text": "Review queue", "panel": True}]),
        (2, "AI result is read-only", AI, [{"text": "AI result (read-only)", "panel": True}]),
        (3, "Analyst decision", HUMAN, [{"text": "Human decision", "only": ".s3-layer"}, {"css": "[data-testid=stForm]"}]),
        (4, "Report approval gate", HUMAN, [{"text": "Report approval gate", "panel": True}]),
        (5, "Tamper-evident audit trail", DET, [{"text": "Audit trail", "panel": True}]),
    ],
    "11-reports-approved": [
        (1, "AI analysis", AI, [{"text": "AI analysis", "panel": True}]),
        (2, "Human approval", HUMAN, [{"text": "Human approval", "panel": True}]),
        (3, "Downloads", DET, [{"text": "Downloads"}, {"text": "Review package (zip)"}]),
        (4, "Every saved run listed", DET, [{"text": "Analysis history", "panel": True}]),
    ],
}

JS = """(specs) => {
  const norm = s => (s || '').replace(/\\s+/g, ' ').trim().toUpperCase();
  const visible = e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const byText = (part) => {
    const want = norm(part.text);
    const scope = part.in ? [...document.querySelectorAll(part.in)] : [document.querySelector('[data-testid=stMain]')];
    let m = [];
    for (const s of scope) m = m.concat([...s.querySelectorAll(part.only || '*')].filter(e =>
      visible(e) && !e.closest('.s3-header') && norm(e.innerText).startsWith(want)));
    m.sort((a, b) => norm(a.innerText).length - norm(b.innerText).length);
    const h = m[0];
    if (!h) return [];
    return [part.panel ? (h.closest('.s3-panel') || h) : h];
  };
  const els = (part) => part.css
    ? (part.all ? [...document.querySelectorAll(part.css)] : [document.querySelector(part.css)]).filter(Boolean).filter(visible)
    : byText(part);
  const missing = [];
  const layer = document.createElement('div');
  layer.id = 'finai-annotations';
  document.body.appendChild(layer);
  // Pass 1: find every section, then open a gap above each one for its label (the page is
  // only spaced out in the screenshot browser; no content is hidden or changed).
  const groups = specs.map(s => [s, s[3].flatMap(els)]);
  for (const [s, found] of groups) {
    if (!found.length) { missing.push(s[0] + ' ' + s[1]); continue; }
    const first = found.reduce((a, e) => e.getBoundingClientRect().top < a.getBoundingClientRect().top ? e : a);
    const m = parseFloat(getComputedStyle(first).marginTop) || 0;
    first.style.marginTop = (m + 34) + 'px';
  }
  for (const [s, found] of groups) {
    const [num, label, colour, parts, dashed] = s;
    if (!found.length) continue;
    const rs = found.map(e => e.getBoundingClientRect());
    const pad = 6;
    const top = Math.min(...rs.map(r => r.top)) - pad + scrollY, left = Math.min(...rs.map(r => r.left)) - pad + scrollX;
    const bottom = Math.max(...rs.map(r => r.bottom)) + pad + scrollY, right = Math.max(...rs.map(r => r.right)) + pad + scrollX;
    const box = document.createElement('div');
    Object.assign(box.style, {position: 'absolute', top: top + 'px', left: left + 'px', width: (right - left) + 'px',
      height: (bottom - top) + 'px', border: `3px ${dashed ? 'dashed' : 'solid'} ${colour}`, borderRadius: '8px',
      background: colour + '0D', zIndex: 99998, pointerEvents: 'none', boxSizing: 'border-box'});
    const tag = document.createElement('div');
    tag.innerHTML = `<span style="display:inline-flex;align-items:center;justify-content:center;width:22px;height:22px;border-radius:50%;background:#fff;color:${colour};font-weight:700;margin-right:6px">${num}</span>${label}`;
    Object.assign(tag.style, {position: 'absolute', top: Math.max(top - 29, 2) + 'px', left: (left + 10) + 'px',
      background: colour, color: '#fff', font: '600 13px "Segoe UI", system-ui, sans-serif', padding: '3px 10px 3px 4px',
      borderRadius: '14px', zIndex: 99999, pointerEvents: 'none', whiteSpace: 'nowrap',
      boxShadow: '0 1px 3px rgba(0,0,0,.25)', display: 'flex', alignItems: 'center'});
    layer.append(box, tag);
  }
  return missing;
}"""


def annotate(page, name: str) -> None:
    specs = [[n, label, colour, parts, colour == GAP] for n, label, colour, parts in SPECS[name]]
    missing = page.evaluate(JS, specs)
    if missing:
        raise SystemExit(f"{name}: sections not found: {missing}")


def expand(page) -> int:
    for d in page.query_selector_all("details.s3-passage"):
        d.evaluate("e => e.open = true")
    height = page.evaluate(
        'Math.max(...[...document.querySelectorAll(\'[data-testid="stMain"], '
        '[data-testid="stMainBlockContainer"]\')].map(e => e.scrollHeight), 900)'
    )
    page.set_viewport_size({"width": 1440, "height": min(int(height) + 80, 12000)})
    page.wait_for_timeout(1500)
    return int(height) + 80


def shoot(page, out: Path, name: str) -> None:
    if name not in SPECS:
        return  # other flow steps are not part of the annotated set
    expand(page)
    page.screenshot(path=str(out / f"{name}.png"), full_page=True)  # unannotated original
    annotate(page, name)
    expand(page)  # the label gaps make the page taller
    page.screenshot(path=str(out / f"{name}-annotated.png"), full_page=True)
    page.evaluate("document.getElementById('finai-annotations')?.remove()")
    page.set_viewport_size({"width": 1440, "height": 900})
    print("saved", name + "-annotated")


def hero(page, port: int, out: Path) -> None:
    name = "00-hero-investigation-MDLZ-Q_OPI_001"
    page.goto(f"http://localhost:{port}/investigation?mode=demo&run=MDLZ-da2f8ed9&q=Q_OPI_001")
    page.wait_for_selector(".s3-header", timeout=60000)
    cap.settle(page)
    expand(page)
    bottom = page.evaluate("document.querySelector('.s3-answer').getBoundingClientRect().bottom")
    page.screenshot(path=str(out / f"{name}.png"), clip={"x": 0, "y": 0, "width": 1440, "height": int(bottom) + 24})
    annotate(page, name)
    bottom = page.evaluate("document.querySelector('.s3-answer').getBoundingClientRect().bottom")
    page.screenshot(path=str(out / f"{name}-annotated.png"),
                    clip={"x": 0, "y": 0, "width": 1440, "height": int(bottom) + 24})
    page.evaluate("document.getElementById('finai-annotations')?.remove()")
    page.set_viewport_size({"width": 1440, "height": 900})
    print("saved", name + "-annotated")


def trace(page, port: int, out: Path) -> None:
    """Evidence Decision Trace tab for MDLZ Q_OPI_001, both expanders open, cropped to the findings."""
    name = "03-trace-MDLZ-Q_OPI_001"
    page.goto(f"http://localhost:{port}/investigation?mode=demo&run=MDLZ-da2f8ed9&q=Q_OPI_001")
    page.wait_for_selector(".s3-header", timeout=60000)
    cap.settle(page)
    page.get_by_role("tab", name="Evidence Decision Trace").click()
    cap.settle(page)
    for d in page.locator("[role=tabpanel]:not([hidden]) [data-testid=stExpander] details").all():
        if d.get_attribute("open") is None:
            d.locator("> summary").click()
            page.wait_for_timeout(800)
    cap.settle(page)
    clip_js = """() => { const top = document.querySelector('.s3-qhead').getBoundingClientRect().top - 12;
      const ex = [...document.querySelectorAll('[role=tabpanel]:not([hidden]) [data-testid=stExpander]')];
      const bottom = Math.max(...ex.map(e => e.getBoundingClientRect().bottom)) + 20;
      return {x: 0, y: top, width: 1440, height: bottom - top}; }"""
    expand(page)
    page.screenshot(path=str(out / f"{name}.png"), clip=page.evaluate(clip_js), full_page=True)
    annotate(page, name)
    expand(page)
    page.screenshot(path=str(out / f"{name}-annotated.png"), clip=page.evaluate(clip_js), full_page=True)
    page.evaluate("document.getElementById('finai-annotations')?.remove()")
    page.set_viewport_size({"width": 1440, "height": 900})
    print("saved", name + "-annotated")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8511)
    args = ap.parse_args()
    cap.shoot = shoot  # the Review Center flow calls cap.shoot at each step
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge")
        page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        hero(page, args.port, HERE)
        trace(page, args.port, HERE)
        for name, path, run, q in cap.SHOTS:
            if name not in SPECS:
                continue
            route = "" if path == "overview" else path  # Overview is the main page; /overview is not a page
            page.goto(f"http://localhost:{args.port}/{route}?mode=demo&run={run}" + (f"&q={q}" if q else ""))
            page.wait_for_selector(".s3-header", timeout=60000)
            cap.settle(page)
            shoot(page, HERE, name)
        cap.review_flow(page, args.port, HERE)
        browser.close()


if __name__ == "__main__":
    main()
