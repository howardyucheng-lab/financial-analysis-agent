"""The net margin question of two saved runs as the Investigation page shows it, in one page that opens without the Workbench.
  .venv-app/Scripts/python.exe sample_report.py  ->  sample-report.html      No model call; the saved runs are not changed."""
import os, sys  # noqa: E401
from pathlib import Path
from types import SimpleNamespace
HERE = Path(__file__).resolve().parent; EXP = HERE.parent; ROOT = HERE.parents[3]; sys.path[:0] = [str(ROOT / x) for x in ("app", "scripts", "src")]; os.environ["S3_REPORT_VIEW"] = "four"
import s3_presentation as P  # noqa: E402
from s3_ui import categories as cat, theme  # noqa: E402
from s3_ui.pages import category_view as view  # noqa: E402
from s3_ui.shell import esc  # noqa: E402
RUNS = {"Starbucks, the paid run of 2026-12-27 in which BC-88 was found": "v1.2-sbux-year-and-retrieval-live/live-SBUX", "Mondelez, an earlier saved run": "bc62-mdlz-e2e-attempt2/live-MDLZ"}
FRAME = "body{margin:0;background:#FAFAFA;color:#242424;font:14px/1.5 'Segoe UI',system-ui,sans-serif}main{max-width:1040px;margin:auto;padding:24px 16px 64px}h1{font-size:22px}h2{font-size:18px;margin:40px 0 8px;border-top:1px solid #E0E0E0;padding-top:24px}article{margin:0 0 32px}"
parts = []; view.html_block = lambda markup: parts.append(f'<div class="s3">{markup}</div>')
for title, folder in RUNS.items():
    data = P.build(EXP / folder, P.compose_run(EXP / folder)); run = SimpleNamespace(presentation=data, links={}, link_for=lambda _: ""); q = cat.shown(run, "Q_NPM_001")
    parts.append(f'<h2>{esc(title)}</h2><article><h3>{esc(q["question"])}</h3><p>{view.status_badges(q)}</p>'); view.render_categories(run, q, lambda _: ""); view.render_record(run, q, lambda _: ""); parts.append("</article>")
(HERE / "sample-report.html").write_text(f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Net margin report</title><style>{theme.css()}{FRAME}</style></head><body><main><h1>Net margin: three kinds of information</h1><p>Saved development results, shown with the changed report. The technical record at the end still holds the sentence that the model wrote.</p>{"".join(parts)}</main></body></html>', encoding="utf-8", newline="\n"); print((HERE / "sample-report.html").stat().st_size)
