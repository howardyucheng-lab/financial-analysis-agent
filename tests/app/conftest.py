"""Shared setup for the S3 Workbench (app/) tests: no API key, no network, saved demo data only."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "app"
if str(APP) not in sys.path:
    sys.path.insert(0, str(APP))
