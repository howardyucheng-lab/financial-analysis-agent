"""Four reports for the developer's reading test (B10), as one page that opens without the Workbench.  .venv-app/Scripts/python.exe sample_reports.py
Same data, same HTML code and same styles as the Investigation page; only the frame around the reports is written here."""
import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[3]; sys.path.insert(0, str(ROOT / "app")); os.environ["S3_REPORT_VIEW"] = "four"
from s3_ui import categories as cat, run_store, theme
from s3_ui.pages import category_view as view
from s3_ui.shell import esc
RUNS = ("SBUX-382dd147", "MDLZ-da2f8ed9", "NVDA-382dd147", "VZ-bb9bd377"); parts = []; view.html_block = lambda markup: parts.append(f'<div class="s3">{markup}</div>')
FRAME = "body{margin:0;background:#FAFAFA;color:#242424;font:14px/1.5 'Segoe UI',system-ui,sans-serif}main{max-width:1040px;margin:auto;padding:24px 16px 64px}nav a{margin-right:16px}h1{font-size:22px}h2{font-size:18px;margin:40px 0 8px;border-top:1px solid #E0E0E0;padding-top:24px}article{margin:0 0 32px}article>h4{font-size:16px;margin:24px 0 6px}"
for r in RUNS:
    run = run_store.load_demo(r); parts.append(f'<h2 id="{r}">{esc(run.company)} ({esc(r.split("-")[0])})</h2>')
    for q in run.questions:
        four = cat.shown(run, q["question_id"]); parts.append(f'<article><h4>{esc(q["question"])}</h4><p>{view.status_badges(four)}</p>'); view.render_categories(run, four, lambda _: ""); view.render_record(run, four, lambda _: ""); parts.append("</article>")
nav = "".join(f'<a href="#{r}">{esc(r.split("-")[0])}</a>' for r in RUNS)
(HERE / "sample-reports.html").write_text(f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Four-category reports</title><style>{theme.css()}{FRAME}</style></head><body><main><h1>Four-category reports: reading test</h1><p>Saved development results. Each question has four parts: facts, calculations, explanations, and items to confirm.</p><nav>{nav}</nav>{"".join(parts)}</main></body></html>', encoding="utf-8", newline="\n"); print((HERE / "sample-reports.html").stat().st_size)
