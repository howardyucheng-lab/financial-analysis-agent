"""Acceptance checks run inside the S3 Workbench container (no API key, no network calls).

  python deploy/container_check.py image     # contents, frozen runtime, Cached Demo pages
  python deploy/container_check.py write     # save a review decision and an audit event to /data
  python deploy/container_check.py read      # after replacing the container: decision still there

Prints one JSON line and exits 1 on any failure.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))

from s3_ui import review as rv  # noqa: E402
from s3_ui import run_store, runtime_check  # noqa: E402

RUN, QID, REVIEWER = "MSFT-382dd147", "Q_INV_001", "Container Check"
DEFAULT_RUN, CATALOG_RUNS = "SBUX-2d77e3b4", 13  # tests/app/test_ui_demo_data.py compares them
EXCLUDED = ["docs/S3-simplified-mvp/experiments/demo-msft-nvda", "notebooks", "tests", ".env",
            "var", ".venv", ".venv-app", ".git", "app/tools"]  # fmt: skip


def _render(page: str, root: str) -> None:
    import sys
    from importlib import import_module

    sys.path.insert(0, root + "/app")
    from s3_ui import shell

    ctx = shell.context()
    shell.header(ctx)
    import_module(f"s3_ui.pages.{page}").render(ctx)


def image() -> dict:
    check = runtime_check.check()
    catalog = run_store.load_catalog()
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(ROOT / "app/streamlit_app.py"), default_timeout=60).run()
    pages = {}
    for page in ("investigation", "review", "reports"):
        sub = AppTest.from_function(_render, args=(page, str(ROOT)), default_timeout=60)
        sub.session_state["mode"] = "Cached Demo"
        sub.session_state["run"] = DEFAULT_RUN
        pages[page] = not sub.run().exception
    present = [p for p in EXCLUDED if (ROOT / p).exists()]
    return {
        "runtime": [check.ok, check.short, check.files],
        "catalog_runs": len(catalog),
        "first_two": [e["run_id"] for e in catalog[:2]],
        "default_run": at.session_state.run if "run" in at.session_state else None,
        "main_page_ok": not at.exception,
        "pages_ok": pages,
        "excluded_paths_present": present,
        "openai_key_set": bool(os.environ.get("OPENAI_API_KEY")),
        "var_dir": str(rv.var_dir()),
        "ok": check.ok
        and len(catalog) == CATALOG_RUNS
        and not at.exception
        and not present
        and at.session_state.run == DEFAULT_RUN
        and all(pages.values()),
    }


def service() -> rv.ReviewService:
    return rv.ReviewService(run_store.load_demo(RUN), runtime="382dd147")


def write() -> dict:
    svc = service()
    q = svc.run.question(QID)
    svc.save_decision(QID, "further_investigation", "Persistence check.", REVIEWER,
                      rv.has_candidates(q))  # fmt: skip
    ok, _ = svc.audit.verify()
    return {"saved": svc.decisions().get(QID, {}).get("decision"), "audit_ok": ok,
            "events": len(svc.audit.events()), "ok": ok}  # fmt: skip


def read() -> dict:
    svc = service()
    d = svc.decisions().get(QID, {})
    ok, _ = svc.audit.verify()
    files = sorted(p.name for p in Path(rv.var_dir()).rglob("*") if p.is_file())
    return {"decision": d.get("decision"), "reviewer": d.get("reviewer"), "audit_ok": ok,
            "events": len(svc.audit.events()), "data_files": files,
            "ok": d.get("decision") == "further_investigation" and ok}  # fmt: skip


if __name__ == "__main__":
    result = {"image": image, "write": write, "read": read}[sys.argv[1]]()
    print(json.dumps(result))
    sys.exit(0 if result["ok"] else 1)
