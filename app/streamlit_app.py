"""S3 Workbench (Streamlit V1, milestones M1 and M2).

Run from the repository root:  streamlit run app/streamlit_app.py
Reads saved engine outputs only; it never imports or changes the engine (scripts/, src/).
"""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))
from s3_ui import shell  # noqa: E402
from s3_ui.pages import investigation, overview, reports, review  # noqa: E402

st.set_page_config(page_title="S3 Workbench", layout="wide", initial_sidebar_state="expanded")
shell.inject_css()
ctx = shell.context()
shell.header(ctx)

pages = [
    st.Page(
        lambda: overview.render(ctx),
        title="Overview",
        icon=":material/dashboard:",
        url_path="overview",
        default=True,
    ),
    st.Page(
        lambda: investigation.render(ctx),
        title="Investigation",
        icon=":material/manage_search:",
        url_path="investigation",
    ),
    st.Page(
        lambda: review.render(ctx),
        title="Review Center",
        icon=":material/fact_check:",
        url_path="review",
    ),
    st.Page(
        lambda: reports.render(ctx),
        title="Reports",
        icon=":material/description:",
        url_path="reports",
    ),
]
shell.PAGES.update({page.url_path: page for page in pages})
current = st.navigation(pages)
shell.sidebar_status(ctx)
current.run()
