"""Shared setup for the S3 Workbench (app/) tests: no API key, no network, saved demo data only."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "app"
if str(APP) not in sys.path:
    sys.path.insert(0, str(APP))

import pytest  # noqa: E402


@pytest.fixture(autouse=True)
def _isolated_var(tmp_path, monkeypatch):
    """Reviews, audit trails and anchors go to a temporary folder, not the repository var/."""
    monkeypatch.setenv("S3_VAR_DIR", str(tmp_path / "var"))
    return tmp_path / "var"
